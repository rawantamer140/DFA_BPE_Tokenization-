"""
Constructing a BPE Tokenization DFA
Based on:
Martin Berglund, Willeke Martens, Brink van der Merwe,
"Constructing a BPE tokenization DFA", Theoretical Computer Science (2026).

This implementation focuses on the paper's main construction:
Algorithm 2 (Applying a merge), repeated for every rule in a proper
BPE dictionary, as described in Section 3.

The default example uses the universal DFA for Sigma*, exactly as in
Example 2 / Figure 3 of the paper.
"""

from dataclasses import dataclass, field
from typing import Dict, Hashable, Iterable, List, Optional, Sequence, Set, Tuple


State = Hashable
TransitionKey = Tuple[State, str]


@dataclass
class DFA:
    """A deterministic finite automaton with a partial transition function."""

    states: Set[State]
    alphabet: Set[str]
    start_state: State
    transitions: Dict[TransitionKey, State] = field(default_factory=dict)
    final_states: Set[State] = field(default_factory=set)

    def __post_init__(self) -> None:
        # The initial state must be part of the declared state set.
        if self.start_state not in self.states:
            raise ValueError("The start state must belong to states.")

        # Every accepting state must also be a declared state.
        if not self.final_states.issubset(self.states):
            raise ValueError("Every final state must belong to states.")

        # Check that every transition refers to declared states and symbols.
        for (source, symbol), target in self.transitions.items():
            if source not in self.states or target not in self.states:
                raise ValueError("A transition uses an unknown state.")
            if symbol not in self.alphabet:
                raise ValueError(f"Transition symbol {symbol!r} is not in alphabet.")

    def transition(self, state: State, token: str) -> Optional[State]:
        """Return the destination state, or None when the transition is absent."""
        return self.transitions.get((state, token))

    def accepts(self, token_sequence: Sequence[str]) -> bool:
        """Check whether a sequence of tokens is accepted by this DFA."""
        current_state = self.start_state

        # Read tokens one by one, following the partial transition function.
        for token in token_sequence:
            next_state = self.transition(current_state, token)

            # A missing transition means that this token sequence is rejected.
            if next_state is None:
                return False

            # Move the automaton to the state reached by the current token.
            current_state = next_state

        # A sequence is accepted exactly when its final state is accepting.
        return current_state in self.final_states

    def run(self, token_sequence: Sequence[str]) -> Optional[State]:
        """Return the reached state, or None if the run gets stuck."""
        current_state = self.start_state

        # Simulate the complete run without checking final-state membership.
        for token in token_sequence:
            current_state = self.transition(current_state, token)
            if current_state is None:
                return None

        return current_state


def make_universal_base_dfa(base_alphabet: Iterable[str]) -> DFA:
    """
    Build the one-state DFA for Sigma*.

    Every base symbol loops from q0 back to q0, and q0 is accepting.
    This is the universal base DFA used in the paper's Figure 3 example.
    """
    symbols = set(base_alphabet)

    # A one-state automaton is enough to accept every possible base string.
    states = {"q0"}

    # Each base symbol has a self-loop on the only state.
    transitions = {("q0", symbol): "q0" for symbol in symbols}

    # The only state is accepting, including for the empty string.
    return DFA(
        states=states,
        alphabet=symbols,
        start_state="q0",
        transitions=transitions,
        final_states={"q0"},
    )


def validate_proper_dictionary(
    base_alphabet: Iterable[str],
    dictionary: Sequence[Tuple[str, str]],
) -> None:
    """
    Check the proper-dictionary condition from Definition 3.

    Each side of a merge rule must already be a token: either a base
    symbol or a token created by an earlier rule.
    """
    known_tokens = set(base_alphabet)

    # Rules are processed in priority order, from first to last.
    for rule_number, (left, right) in enumerate(dictionary, start=1):

        # Empty merge components are not valid BPE tokens.
        if not left or not right:
            raise ValueError(f"Rule {rule_number} contains an empty token.")

        # Both components must have been available before this rule.
        if left not in known_tokens or right not in known_tokens:
            raise ValueError(
                f"Dictionary is not proper at rule {rule_number}: "
                f"{left!r} and {right!r} must be existing tokens."
            )

        # The concatenation is the new token introduced by this rule.
        merged_token = left + right

        # Adding it makes it available to later rules.
        known_tokens.add(merged_token)


def apply_merge(dfa: DFA, left: str, right: str) -> DFA:
    """
    Apply one BPE merge to a context-invariant token DFA.

    This function implements Algorithm 2 in the paper:
    1. Find every path s1 --left--> s2 --right--> s3.
    2. Add a transition s1 --(left+right)--> s3.
    3. Create fresh copies of the relevant middle states.
    4. Copy the permitted outgoing transitions to each fresh state.
    5. Redirect transitions on 'left' to the fresh copies.

    The input DFA is not modified; a new DFA is returned.
    """
    merged_token = left + right

    # Keep the old state set: these are the states used to compute S.
    old_states = set(dfa.states)

    # Copy transitions so that the original DFA remains unchanged.
    new_transitions = dict(dfa.transitions)

    # The set S contains all triples (s1, s2, s3) reading left then right.
    triples = []

    # Examine every state as a possible starting point s1.
    for s1 in old_states:
        s2 = dfa.transition(s1, left)

        # Continue only if the first transition on 'left' exists.
        if s2 is None:
            continue

        # Find the state reached after reading 'right' from s2.
        s3 = dfa.transition(s2, right)

        # Store the complete two-transition path when it exists.
        if s3 is not None:
            triples.append((s1, s2, s3))

    # S2 contains the middle states that must receive fresh copies.
    middle_states = {s2 for _, s2, _ in triples}

    # Step 1 of Algorithm 2: add a direct transition labelled left+right.
    for s1, s2, s3 in triples:
        key = (s1, merged_token)

        # A conflicting transition would violate the expected deterministic
        # construction assumptions, so report it instead of silently changing it.
        existing_target = new_transitions.get(key)
        if existing_target is not None and existing_target != s3:
            raise ValueError(
                "Conflicting transition while applying merge "
                f"{left!r} + {right!r} from state {s1!r}."
            )

        # The merged token skips the former intermediate state s2.
        new_transitions[key] = s3

    # Step 2: add the newly created merged token to the token alphabet.
    new_alphabet = set(dfa.alphabet)
    new_alphabet.add(merged_token)

    # Store the original state corresponding to each fresh state.
    fresh_state_for = {}

    # Copy the state set before adding fresh states.
    new_states = set(old_states)

    # Fresh states inherit the accepting status of their original states.
    new_final_states = set(dfa.final_states)

    # Create one fresh state for each distinct middle state in S2.
    for index, middle_state in enumerate(sorted(middle_states, key=repr), start=1):
        fresh_state = ("fresh", repr(middle_state), index)

        # Avoid accidental name collisions with user-provided state names.
        while fresh_state in new_states:
            index += 1
            fresh_state = ("fresh", repr(middle_state), index)

        # Remember which original state this fresh state copies.
        fresh_state_for[middle_state] = fresh_state

        # Add the fresh state to the automaton.
        new_states.add(fresh_state)

        # If the original middle state was accepting, its copy is accepting too.
        if middle_state in dfa.final_states:
            new_final_states.add(fresh_state)

    # Step 3: copy outgoing transitions from each middle state to its fresh copy.
    for middle_state, fresh_state in fresh_state_for.items():

        # Inspect all original outgoing transitions from this middle state.
        for (source, symbol), target in dfa.transitions.items():

            # Only copy transitions that leave the current middle state.
            if source != middle_state:
                continue

            # Algorithm 2 excludes the right token from every fresh state.
            if symbol == right:
                continue

            # When left == right, Algorithm 2 also excludes the merged token.
            if left == right and symbol == merged_token:
                continue

            # The fresh state inherits every other permitted outgoing edge.
            new_transitions[(fresh_state, symbol)] = target

    # Step 4: redirect every transition on 'left' whose target is in S2.
    # Include fresh states too, because Algorithm 2's final loop uses the
    # updated state set after fresh states have been created.
    for source in list(new_states):

        # Find the current destination on the left token.
        target = new_transitions.get((source, left))

        # Redirect only when the destination is one of the copied middle states.
        if target in fresh_state_for:
            new_transitions[(source, left)] = fresh_state_for[target]

    # Return the DFA produced by this single merge operation.
    return DFA(
        states=new_states,
        alphabet=new_alphabet,
        start_state=dfa.start_state,
        transitions=new_transitions,
        final_states=new_final_states,
    )


def build_bpe_token_dfa(
    base_dfa: DFA,
    dictionary: Sequence[Tuple[str, str]],
    validate_dictionary: bool = True,
) -> DFA:
    """
    Construct the DFA for correct BPE tokenizations of a regular language.

    This is the iterative construction from Section 3:
    start with the base DFA, then apply Algorithm 2 once per dictionary rule.
    """
    current_dfa = base_dfa

    # Validate that the dictionary obeys the paper's proper-dictionary condition.
    if validate_dictionary:
        validate_proper_dictionary(base_dfa.alphabet, dictionary)

    # Process rules in their listed order; earlier rules have higher priority.
    for left, right in dictionary:

        # Merge this rule into the DFA constructed from all previous rules.
        current_dfa = apply_merge(current_dfa, left, right)

    # The resulting DFA recognizes the correct BPE tokenizations.
    return current_dfa


def bpe_tokenize(
    text: str,
    base_alphabet: Iterable[str],
    dictionary: Sequence[Tuple[str, str]],
) -> List[str]:
    """
    Implement Algorithm 1 (HuggingFace BPE semantics) for sample tokenization.

    For each priority-ordered rule, repeatedly merge matching adjacent
    tokens from left to right (the leftmost occurrence first).
    """
    base_symbols = set(base_alphabet)

    # Every input character must belong to the base alphabet.
    unknown_symbols = set(text) - base_symbols
    if unknown_symbols:
        raise ValueError(f"Input contains symbols outside the base alphabet: {unknown_symbols}")

    # Start with the base tokenization: one token per input character.
    tokens = list(text)

    # Process each merge rule in decreasing priority order.
    for left, right in dictionary:
        index = 0

        # Keep scanning until the current rule has no applicable pair left.
        while index < len(tokens) - 1:

            # Merge only adjacent tokens that match the current rule exactly.
            if tokens[index] == left and tokens[index + 1] == right:

                # Replace the two tokens with their concatenation.
                tokens[index:index + 2] = [left + right]

                # Stay at this index to check whether a new leftmost pair formed.
                # This matches the greedy left-to-right inner loop of Algorithm 1.
            else:
                # Move right when the current adjacent pair does not match.
                index += 1

    # Return the final sequence of BPE tokens.
    return tokens


def detokenize(tokens: Sequence[str]) -> str:
    """Convert a token sequence back to its original character string."""
    return "".join(tokens)


def print_automaton(dfa: DFA) -> None:
    """Print states, alphabet, start/final states, and transitions clearly."""
    print("\n========== Constructed Token DFA ==========")
    print("States:", sorted(dfa.states, key=repr))
    print("Alphabet:", sorted(dfa.alphabet))
    print("Start state:", dfa.start_state)
    print("Final states:", sorted(dfa.final_states, key=repr))
    print("Transitions:")

    # Sort transitions to make program output stable and easy to compare.
    for (source, token), target in sorted(
        dfa.transitions.items(),
        key=lambda item: (repr(item[0][0]), item[0][1]),
    ):
        print(f"  {source!r} --{token!r}--> {target!r}")


def run_tests() -> None:
    """Run several test cases required by the project specification."""

    # Test 1: Example 2 from the paper, using alphabet {a, b}.
    alphabet_1 = {"a", "b"}
    dictionary_1 = [("a", "a"), ("b", "a")]
    dfa_1 = build_bpe_token_dfa(
        make_universal_base_dfa(alphabet_1),
        dictionary_1,
    )

    # The one-character string 'a' remains a single token and must be accepted.
    assert dfa_1.accepts(["a"])

    # The string 'aa' is tokenized as one 'aa' token by the first rule.
    assert dfa_1.accepts(["aa"])

    # The string 'ba' is tokenized as one 'ba' token by the second rule.
    assert dfa_1.accepts(["ba"])

    # The string 'baa' is tokenized according to the ordered merge rules.
    correct_baa = bpe_tokenize("baa", alphabet_1, dictionary_1)
    assert correct_baa == ["b", "aa"]
    assert dfa_1.accepts(correct_baa)

    # The sequence ['b', 'a'] is not correct because the rule b+a has priority.
    assert not dfa_1.accepts(["b", "a"])

    # Test 2: the paper's longer illustrative dictionary and input string.
    alphabet_2 = {"a", "b", "c"}
    dictionary_2 = [
        ("a", "a"),
        ("a", "b"),
        ("b", "c"),
        ("ab", "c"),
        ("bc", "ab"),
    ]
    dfa_2 = build_bpe_token_dfa(
        make_universal_base_dfa(alphabet_2),
        dictionary_2,
    )
    input_2 = "aaaaacbcabc"
    tokens_2 = bpe_tokenize(input_2, alphabet_2, dictionary_2)

    # The tokenization must reconstruct the exact original input string.
    assert detokenize(tokens_2) == input_2

    # The constructed DFA must accept the tokenization produced by Algorithm 1.
    assert dfa_2.accepts(tokens_2)

    # Test 3: a simple single-rule dictionary.
    alphabet_3 = {"a", "b"}
    dictionary_3 = [("a", "a")]
    dfa_3 = build_bpe_token_dfa(
        make_universal_base_dfa(alphabet_3),
        dictionary_3,
    )

    # 'aaaa' is tokenized as ['aa', 'aa'] under the rule a+a.
    assert dfa_3.accepts(["aa", "aa"])

    # ['a', 'a'] is not a correct tokenization because the merge is applicable.
    assert not dfa_3.accepts(["a", "a"])

    # Test 4: empty input is accepted by the universal language DFA.
    assert dfa_3.accepts([])

    print("All tests passed successfully.")


def read_user_input() -> Tuple[Set[str], List[Tuple[str, str]], str]:
    """Read the alphabet, ordered merge rules, and input text from the user."""
    print("\n========== Interactive BPE Tokenization DFA ==========")
    print("Enter base alphabet symbols separated by commas.")
    print("For this implementation, each base symbol must be one character.")
    alphabet_text = input("Base alphabet (example: a,b,c): ").strip()
    base_alphabet = {item.strip() for item in alphabet_text.split(",") if item.strip()}

    if not base_alphabet:
        raise ValueError("The base alphabet cannot be empty.")
    if any(len(symbol) != 1 for symbol in base_alphabet):
        raise ValueError("Every base alphabet symbol must be exactly one character.")

    rule_count_text = input("Number of BPE merge rules: ").strip()
    rule_count = int(rule_count_text)
    if rule_count < 0:
        raise ValueError("The number of rules cannot be negative.")

    dictionary: List[Tuple[str, str]] = []
    print("Enter each rule as LEFT,RIGHT (example: a,a). Keep the priority order.")
    for rule_number in range(1, rule_count + 1):
        rule_text = input(f"Rule {rule_number}: ").strip()
        parts = [part.strip() for part in rule_text.split(",")]
        if len(parts) != 2 or not parts[0] or not parts[1]:
            raise ValueError("Each rule must contain exactly two non-empty tokens separated by a comma.")
        dictionary.append((parts[0], parts[1]))

    input_text = input("Enter the text you want to tokenize: ")
    return base_alphabet, dictionary, input_text


def main() -> None:
    """Interact with the user, build the BPE DFA, and display its results."""
    try:
        # Collect the problem settings directly from the user in the terminal.
        base_alphabet, dictionary, sample_text = read_user_input()

        # Build the universal base DFA and apply every user-provided merge rule.
        base_dfa = make_universal_base_dfa(base_alphabet)
        token_dfa = build_bpe_token_dfa(base_dfa, dictionary)

        # Apply Algorithm 1 to tokenize the text entered by the user.
        sample_tokens = bpe_tokenize(sample_text, base_alphabet, dictionary)

        # Display the input, generated tokens, and reconstructed original text.
        print("\n========== Results ==========")
        print("Input string:", sample_text)
        print("BPE tokens:", sample_tokens)
        print("Reconstructed string:", detokenize(sample_tokens))

        # Check whether the generated BPE tokenization is accepted by the DFA.
        print("Generated tokenization accepted by DFA:", token_dfa.accepts(sample_tokens))

        # Let the user test a token sequence of their own against the DFA.
        custom_answer = input("\nWould you like to test your own token sequence? (y/n): ").strip().lower()
        if custom_answer == "y":
            print("Enter tokens separated by commas (example: b,aa). Leave empty for an empty sequence.")
            custom_text = input("Your token sequence: ").strip()
            custom_tokens = [token.strip() for token in custom_text.split(",") if token.strip()]
            print("Your token sequence:", custom_tokens)
            print("Accepted by DFA:", token_dfa.accepts(custom_tokens))

        # Print the complete DFA so its states and transitions can be inspected.
        print_automaton(token_dfa)

        # Run the built-in tests to confirm that the implementation still works.
        run_tests()

    except (ValueError, TypeError) as error:
        # Show clear input/validation errors instead of an unexplained traceback.
        print(f"\nInput error: {error}")
        print("Please run the program again and enter the values in the requested format.")


# Execute the demonstration only when this file is run directly.
if __name__ == "__main__":
    main()
