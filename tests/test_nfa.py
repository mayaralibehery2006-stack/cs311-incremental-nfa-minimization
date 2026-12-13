"""Tests for Algorithms 3 and 4, the nondeterministic case."""

import random
import unittest

from minimization.automaton import nfa_from_edges
from minimization.dfa import minimise as minimise_dfa
from minimization.examples import (counterexample, even_zeros,
                                   nfa_ambiguous, nfa_with_duplicates,
                                   random_dfa, random_nfa)
from minimization.nfa import BLACK, NFAMinimizer, WHITE, minimise
from tests.oracle import coarsest_bisimulation, language_difference


def partition(block_of):
    groups = {}
    for state, block in block_of.items():
        groups.setdefault(block, set()).add(state)
    return frozenset(frozenset(group) for group in groups.values())


def partition_of_relation(relation, states):
    parent = {state: state for state in states}

    def find(state):
        while parent[state] != state:
            state = parent[state]
        return state

    for (p, q) in relation:
        root_p, root_q = find(p), find(q)
        if root_p != root_q:
            parent[root_p] = root_q
    return partition({state: find(state) for state in states})


class KnownExamplesTest(unittest.TestCase):
    def test_the_duplicate_nfa_goes_from_five_states_to_four(self):
        result, _ = minimise(nfa_with_duplicates())
        self.assertEqual(len(result.states), 4)

    def test_the_ambiguous_nfa_merges_three_states(self):
        result, _ = minimise(nfa_ambiguous())
        self.assertEqual(len(result.states), 3)

    def test_a_deterministic_automaton_also_works(self):
        result, _ = minimise(even_zeros())
        self.assertEqual(len(result.states), 2)


class AgreementTest(unittest.TestCase):
    def test_random_nfas_match_the_slow_reference(self):
        rng = random.Random(4242)
        for _ in range(40):
            automaton = random_nfa(rng, states=rng.choice([3, 4, 5]),
                                   degree=rng.choice([1, 2, 3]))
            completed = automaton.complete()
            expected = partition_of_relation(coarsest_bisimulation(completed),
                                             list(completed.states))
            minimizer = NFAMinimizer(automaton)
            minimizer.minimize()
            self.assertEqual(partition(minimizer.block_of()), expected,
                             completed.describe())

    def test_the_language_does_not_change(self):
        rng = random.Random(11)
        for _ in range(25):
            automaton = random_nfa(rng, states=rng.choice([3, 4, 5]))
            result, _ = minimise(automaton)
            self.assertIsNone(language_difference(automaton, result, length=5))

    def test_deterministic_input_gives_the_same_answer_as_algorithm_2(self):
        rng = random.Random(5)
        for _ in range(20):
            automaton = random_dfa(rng, states=rng.choice([3, 4, 5, 6]))
            from_dfa, _ = minimise_dfa(automaton)
            from_nfa, _ = minimise(automaton)
            self.assertEqual(len(from_dfa.states), len(from_nfa.states))


class ColouringTest(unittest.TestCase):
    def test_trivially_distinguishable_pairs_start_black(self):
        minimizer = NFAMinimizer(nfa_ambiguous())
        self.assertEqual(minimizer.colour_of((0, 3)), BLACK)
        self.assertEqual(minimizer.colour_of((3, 0)), BLACK)

    def test_the_diagonal_starts_white(self):
        minimizer = NFAMinimizer(nfa_ambiguous())
        for state in minimizer.automaton.states:
            self.assertEqual(minimizer.colour_of((state, state)), WHITE)

    def test_left_vertices_have_triplet_successors(self):
        minimizer = NFAMinimizer(nfa_ambiguous())
        successors = minimizer.neighbours((0, 0))
        self.assertTrue(successors)
        self.assertTrue(all(len(vertex) == 4 for vertex in successors))

    def test_a_triplet_leads_back_to_pairs(self):
        minimizer = NFAMinimizer(nfa_ambiguous())
        triplet = (1, 0, "a", "L")
        successors = minimizer.neighbours(triplet)
        self.assertTrue(all(len(vertex) == 2 for vertex in successors))

    def test_doubts_are_cleared_at_the_end(self):
        minimizer = NFAMinimizer(nfa_ambiguous())
        minimizer.minimize()
        for state in minimizer.automaton.states:
            self.assertIn(minimizer.colour_of((state, state)), (WHITE, BLACK))


class IncrementalityTest(unittest.TestCase):
    def test_stopping_early_keeps_the_language(self):
        automaton = nfa_ambiguous()
        for iterations in (1, 2, 3):
            result, _ = minimise(automaton, max_iterations=iterations)
            self.assertIsNone(language_difference(automaton, result, length=5))

    def test_stopping_early_never_grows_the_automaton(self):
        automaton = counterexample(3)
        for iterations in (1, 2, 4, 8, 50):
            result, _ = minimise(automaton, max_iterations=iterations)
            self.assertLessEqual(len(result.states), len(automaton.states))


class InputTest(unittest.TestCase):
    def test_an_incomplete_automaton_is_completed_first(self):
        automaton = nfa_from_edges([0, 1], ["a", "b"], [(0, "a", 1)], [0], [1])
        minimizer = NFAMinimizer(automaton)
        self.assertTrue(minimizer.automaton.is_complete())

    def test_statistics_are_reported(self):
        minimizer = NFAMinimizer(nfa_ambiguous())
        minimizer.minimize()
        statistics = minimizer.statistics()
        self.assertEqual(statistics["states"], 5)
        self.assertEqual(statistics["left_vertices"], 25)
        self.assertGreater(statistics["equiv_calls"], 0)


if __name__ == "__main__":
    unittest.main()
