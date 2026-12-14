Constructing a BPE Tokenization DFA

📌 Project Overview

This project implements a Deterministic Finite Automaton (DFA) for Byte Pair Encoding (BPE) tokenization.

BPE is a tokenization technique that starts with individual characters and repeatedly merges adjacent tokens according to an ordered list of merge rules.

The project demonstrates how a DFA can be constructed and updated to recognize valid BPE token sequences.

🎯 Project Objectives

- Understand the relationship between DFA and BPE tokenization.
- Build a DFA with a given alphabet.
- Validate an ordered BPE merge dictionary.
- Apply merge rules to construct an updated DFA.
- Tokenize input strings using BPE rules.
- Test the implementation with example inputs.

🛠️ Technologies Used

- Programming Language: Python
- Concepts: Deterministic Finite Automata (DFA), Byte Pair Encoding (BPE), state transitions, tokenization, and validation.

⚙️ Main Features

- DFA Construction: Creates a base DFA with a start state and transitions.
- Dictionary Validation: Checks that merge rules use valid tokens and are correctly defined.
- Merge Application: Applies merge rules and updates the DFA with new tokens, transitions, and states.
- BPE Tokenization: Splits an input string into tokens according to the ordered merge rules.
- Detokenization: Combines a sequence of tokens back into a string.
- Automaton Display: Prints the DFA states, alphabet, start state, final states, and transitions.
- Testing: Runs built-in tests to check the implementation.

📂 Project Structure

Constructing-BPE-Tokenization-DFA/
│
├── main.py
└── README.md

"main.py" contains the DFA implementation, BPE merge algorithm, tokenization functions, user input handling, and tests.

«If your Python file has a different name, replace "main.py" with its actual filename.»

🚀 Getting Started

Prerequisites

- Python 3.10 or later is recommended.
- No external packages are required if the code uses only Python's standard library.

Installation

1. Download or clone the project repository.
2. Open the project folder in Visual Studio Code or another Python editor.
3. Open a terminal in the project directory.

Run the Project

Execute the following command:

python main.py

On some Windows installations, you may need:

py main.py

Follow the instructions displayed in the terminal.

🧑‍💻 How to Use

The program asks the user to:

1. Enter the base alphabet, separated by commas.
2. Enter the number of BPE merge rules.
3. Enter each merge rule as a pair of tokens.
4. Enter the input string to tokenize.
5. Optionally enter a custom token sequence to test against the DFA.

The program then builds the DFA, applies the merge rules in order, displays the tokenization result, and prints the automaton's details.

📝 Example

Suppose the base alphabet is:

a,b

The merge rules are:

a,a
b,a

The input string is:

baa

The first rule merges two adjacent "a" tokens into "aa".

The resulting tokenization is:

["b", "aa"]

The original string can be reconstructed by joining the tokens:

baa

Note: The order of merge rules matters because BPE applies higher-priority rules before lower-priority rules.

🧪 Testing

The project includes a "run_tests()" function that checks selected examples and verifies expected behavior using assertions.

To execute the built-in tests, run the program and follow its instructions if the test function is called from "main()".

A successful test run displays:

All tests passed successfully.

🧠 Key Concepts

- DFA: A finite-state machine that processes input symbols through deterministic transitions.
- BPE: A tokenization method that merges adjacent token pairs according to an ordered dictionary.
- State Transition: A movement from one DFA state to another after reading a token.
- Merge Rule: A pair of tokens that can be combined into a new token.
- Final State: A state that indicates acceptance of an input sequence.

📚 Reference

Berglund, M., Martens, W., and van der Merwe, B. (2026).

Constructing a BPE Tokenization DFA.

Theoretical Computer Science.

This project is based on the paper's approach to constructing a DFA for BPE tokenization.

👩‍💻 Author

Developed as an academic project exploring the implementation of BPE tokenization using Deterministic Finite Automata (DFA).
