import unittest


from DFA_PROJECT1 import (
    build_bpe_token_dfa,
    bpe_tokenize,
    detokenize,
    make_universal_base_dfa,
)


class TestBPETokenizationDFA(unittest.TestCase):

    def test_paper_example_2(self):
        alphabet = {"a", "b"}
        dictionary = [("a", "a"), ("b", "a")]
        dfa = build_bpe_token_dfa(make_universal_base_dfa(alphabet), dictionary)

        self.assertTrue(dfa.accepts(["a"]))
        self.assertTrue(dfa.accepts(["aa"]))
        self.assertTrue(dfa.accepts(["ba"]))
        self.assertFalse(dfa.accepts(["b", "a"]))

    def test_tokenizer_and_dfa_agree(self):
        alphabet = {"a", "b", "c"}
        dictionary = [
            ("a", "a"), ("a", "b"), ("b", "c"),
            ("ab", "c"), ("bc", "ab")
        ]
        dfa = build_bpe_token_dfa(make_universal_base_dfa(alphabet), dictionary)
        text = "aaaaacbcabc"
        tokens = bpe_tokenize(text, alphabet, dictionary)

        self.assertEqual(detokenize(tokens), text)
        self.assertTrue(dfa.accepts(tokens))

    def test_single_merge(self):
        alphabet = {"a", "b"}
        dictionary = [("a", "a")]
        dfa = build_bpe_token_dfa(make_universal_base_dfa(alphabet), dictionary)

        self.assertTrue(dfa.accepts(["aa", "aa"]))
        self.assertFalse(dfa.accepts(["a", "a"]))

    def test_empty_string(self):
        alphabet = {"a", "b"}
        dfa = build_bpe_token_dfa(
            make_universal_base_dfa(alphabet),
            [("a", "a")]
        )
        self.assertTrue(dfa.accepts([]))

    def test_reject_non_proper_dictionary(self):
        alphabet = {"a", "b"}
        with self.assertRaises(ValueError):
            build_bpe_token_dfa(
                make_universal_base_dfa(alphabet),
                [("ab", "a")]
            )


if __name__ == "__main__":
    unittest.main()





