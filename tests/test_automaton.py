"""Tests for the automaton itself: parsing, completion, quotient."""

import unittest

from minimization.automaton import (NFA, dfa_from_table, nfa_from_edges,
                                    parse_automaton)


class ParsingTest(unittest.TestCase):
    def test_reads_the_text_format(self):
        text = """states: 0 1 2
alphabet: a b
initial: 0
final: 2
transitions:
0 a 1
1 b 2
"""
        automaton = parse_automaton(text)
        self.assertEqual(len(automaton.states), 3)
        self.assertEqual(automaton.alphabet, ("a", "b"))
        self.assertEqual(automaton.initial, frozenset({0}))
        self.assertEqual(automaton.final, frozenset({2}))
        self.assertEqual(automaton.successors(0, "a"), frozenset({1}))

    def test_comments_and_blank_lines_are_ignored(self):
        text = """# an automaton
states: 0 1
alphabet: a

initial: 0
final: 1
transitions:
0 a 1   # a comment
"""
        automaton = parse_automaton(text)
        self.assertEqual(automaton.successors(0, "a"), frozenset({1}))

    def test_a_missing_initial_state_is_an_error(self):
        text = "states: 0\nalphabet: a\nfinal: 0\ntransitions:\n"
        with self.assertRaises(ValueError):
            parse_automaton(text)


class CompletionTest(unittest.TestCase):
    def test_complete_adds_one_sink_state(self):
        automaton = nfa_from_edges([0, 1], ["a", "b"], [(0, "a", 1)], [0], [1])
        self.assertFalse(automaton.is_complete())
        completed = automaton.complete()
        self.assertTrue(completed.is_complete())
        self.assertEqual(len(completed.states), 3)
        self.assertEqual(len(completed.final), 1)      # the sink is not final

    def test_complete_changes_nothing_when_already_complete(self):
        automaton = dfa_from_table({(0, "a"): 0, (0, "b"): 0}, ["a", "b"], [0])
        self.assertIs(automaton.complete(), automaton)

    def test_the_sink_is_never_final(self):
        automaton = nfa_from_edges([0], ["a"], [], [0], [0])
        completed = automaton.complete()
        self.assertNotIn(1, completed.final)


class QuotientTest(unittest.TestCase):
    def test_aggregate_merges_states(self):
        automaton = dfa_from_table({(0, "a"): 1, (0, "b"): 0,
                                    (1, "a"): 1, (1, "b"): 0},
                                   ["a", "b"], [1])
        quotient = automaton.aggregate({0: 0, 1: 1})
        self.assertEqual(len(quotient.states), 2)
        self.assertEqual(quotient.successors(0, "a"), frozenset({1}))

    def test_aggregate_can_only_shrink(self):
        automaton = dfa_from_table({(0, "a"): 0, (0, "b"): 1,
                                    (1, "a"): 1, (1, "b"): 1},
                                   ["a", "b"], [1])
        quotient = automaton.aggregate({0: 0, 1: 0})
        self.assertEqual(len(quotient.states), 1)
        self.assertTrue(quotient.accepts(("a", "b", "b")))


class BasicQueriesTest(unittest.TestCase):
    def test_accepts(self):
        automaton = dfa_from_table({(0, "a"): 1, (0, "b"): 0,
                                    (1, "a"): 1, (1, "b"): 0},
                                   ["a", "b"], [1])
        self.assertTrue(automaton.accepts(("a",)))
        self.assertTrue(automaton.accepts(("b", "a")))
        self.assertFalse(automaton.accepts(("b",)))

    def test_is_deterministic(self):
        deterministic = dfa_from_table({(0, "a"): 0}, ["a"], [0])
        self.assertTrue(deterministic.is_deterministic())
        nondeterministic = nfa_from_edges([0, 1], ["a"], [(0, "a", 0), (0, "a", 1)],
                                          [0], [1])
        self.assertFalse(nondeterministic.is_deterministic())

    def test_single_successor_rejects_nondeterminism(self):
        automaton = nfa_from_edges([0, 1], ["a"], [(0, "a", 0), (0, "a", 1)], [0], [1])
        with self.assertRaises(ValueError):
            automaton.single_successor(0, "a")

    def test_useless_states_are_found(self):
        # state 1 cannot be reached, and state 0 cannot reach a final state
        automaton = nfa_from_edges([0, 1, 2], ["a"],
                                   [(0, "a", 0), (1, "a", 2)], [0], [2])
        self.assertEqual(automaton.useless_states(), {0, 1, 2})

    def test_useful_states_are_kept(self):
        automaton = nfa_from_edges([0, 1, 2], ["a"],
                                   [(0, "a", 1), (1, "a", 2)], [0], [2])
        self.assertEqual(automaton.useless_states(), set())


if __name__ == "__main__":
    unittest.main()
