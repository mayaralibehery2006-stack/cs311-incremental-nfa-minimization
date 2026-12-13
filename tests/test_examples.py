"""Tests for the built-in examples, including the family of Sect. 3.1."""

import unittest

from minimization.examples import (counterexample, ends_with_ab, even_zeros,
                                   nfa_ambiguous, nfa_with_duplicates,
                                   redundant_pair)


class CounterexampleTest(unittest.TestCase):
    def test_size_is_six_n_plus_one(self):
        for n in range(1, 6):
            self.assertEqual(len(counterexample(n).states), 6 * n + 1)

    def test_it_is_a_complete_deterministic_automaton(self):
        automaton = counterexample(3)
        self.assertTrue(automaton.is_deterministic())
        self.assertTrue(automaton.is_complete())

    def test_it_has_exactly_one_final_state(self):
        self.assertEqual(len(counterexample(4).final), 1)

    def test_every_state_is_reachable(self):
        automaton = counterexample(3)
        self.assertEqual(len(automaton.reachable_states()), len(automaton.states))


class SmallExamplesTest(unittest.TestCase):
    def test_ends_with_ab_has_a_duplicate_state(self):
        automaton = ends_with_ab()
        self.assertEqual(len(automaton.states), 4)
        self.assertEqual(automaton.successors(0, "a"), automaton.successors(3, "a"))
        self.assertEqual(automaton.successors(0, "b"), automaton.successors(3, "b"))

    def test_even_zeros_counts_correctly(self):
        automaton = even_zeros()
        self.assertTrue(automaton.accepts(("0", "0")))
        self.assertFalse(automaton.accepts(("0",)))

    def test_redundant_pair_is_complete(self):
        self.assertTrue(redundant_pair().is_complete())

    def test_the_two_nfas_are_nondeterministic(self):
        self.assertFalse(nfa_with_duplicates().is_deterministic())
        self.assertFalse(nfa_ambiguous().is_deterministic())

    def test_the_nfa_examples_are_complete(self):
        self.assertTrue(nfa_with_duplicates().is_complete())
        self.assertTrue(nfa_ambiguous().is_complete())


if __name__ == "__main__":
    unittest.main()
