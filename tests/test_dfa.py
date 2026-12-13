"""Tests for Algorithm 2, the deterministic case."""

import random
import unittest

from minimization.automaton import dfa_from_table, nfa_from_edges
from minimization.dfa import BLACK, DFAMinimizer, WHITE, minimise
from minimization.examples import (counterexample, ends_with_ab, even_zeros,
                                   random_dfa, redundant_pair)
from minimization.signature import sigma_l_partition
from tests.oracle import language_difference, moore_state_count


class KnownExamplesTest(unittest.TestCase):
    def test_ends_with_ab_goes_from_four_states_to_three(self):
        result, _ = minimise(ends_with_ab())
        self.assertEqual(len(result.states), 3)

    def test_even_zeros_goes_from_four_states_to_two(self):
        result, _ = minimise(even_zeros())
        self.assertEqual(len(result.states), 2)

    def test_redundant_pair_goes_from_six_states_to_two(self):
        result, _ = minimise(redundant_pair())
        self.assertEqual(len(result.states), 2)

    def test_a_one_state_automaton_stays_one_state(self):
        automaton = dfa_from_table({(0, "a"): 0}, ["a"], [0])
        result, _ = minimise(automaton)
        self.assertEqual(len(result.states), 1)


class AgreementTest(unittest.TestCase):
    def test_random_automata_match_moore(self):
        rng = random.Random(2024)
        for _ in range(40):
            automaton = random_dfa(rng, states=rng.choice([3, 4, 5, 6, 7]))
            result, _ = minimise(automaton)
            self.assertEqual(len(result.states), moore_state_count(automaton),
                             automaton.describe())

    def test_the_counterexample_family_matches_moore(self):
        for n in (2, 3, 4, 5):
            automaton = counterexample(n)
            result, _ = minimise(automaton)
            self.assertEqual(len(result.states), moore_state_count(automaton))

    def test_the_language_does_not_change(self):
        rng = random.Random(7)
        for _ in range(25):
            automaton = random_dfa(rng, states=rng.choice([3, 4, 5]))
            result, _ = minimise(automaton)
            self.assertIsNone(language_difference(automaton, result, length=5))


class ColouringTest(unittest.TestCase):
    def test_the_diagonal_starts_white(self):
        minimizer = DFAMinimizer(ends_with_ab())
        for state in minimizer.automaton.states:
            self.assertEqual(minimizer.colour_of(state, state), WHITE)

    def test_final_and_non_final_start_black(self):
        minimizer = DFAMinimizer(ends_with_ab())
        self.assertEqual(minimizer.colour_of(0, 2), BLACK)
        self.assertEqual(minimizer.colour_of(2, 0), BLACK)

    def test_the_colour_is_symmetric(self):
        minimizer = DFAMinimizer(ends_with_ab())
        self.assertEqual(minimizer.colour_of(0, 1), minimizer.colour_of(1, 0))

    def test_every_pair_ends_coloured(self):
        minimizer = DFAMinimizer(counterexample(2))
        minimizer.minimize()
        for pair, colour in minimizer.colour.items():
            self.assertIn(colour, (BLACK, WHITE))

    def test_a_merged_pair_is_white(self):
        minimizer = DFAMinimizer(ends_with_ab())
        minimizer.minimize()
        self.assertEqual(minimizer.colour_of(0, 3), WHITE)
        self.assertEqual(minimizer.colour_of(0, 1), BLACK)


class SignatureTest(unittest.TestCase):
    def test_pre_colouring_gives_the_same_answer(self):
        rng = random.Random(99)
        for _ in range(20):
            automaton = random_dfa(rng, states=rng.choice([4, 5, 6]))
            plain, _ = minimise(automaton)
            with_signature, _ = minimise(automaton,
                                         signature=sigma_l_partition(automaton))
            self.assertEqual(len(plain.states), len(with_signature.states))

    def test_the_signature_never_makes_more_work(self):
        automaton = counterexample(4)
        _, plain = minimise(automaton)
        _, signed = minimise(automaton, signature=sigma_l_partition(automaton))
        self.assertLessEqual(signed.equiv_calls, plain.equiv_calls)


class IncrementalityTest(unittest.TestCase):
    def test_stopping_early_still_gives_an_equivalent_automaton(self):
        automaton = counterexample(3)
        for iterations in (1, 2, 5):
            result, _ = minimise(automaton, max_iterations=iterations)
            self.assertIsNone(language_difference(automaton, result, length=5))

    def test_stopping_early_is_never_worse_than_the_input(self):
        automaton = counterexample(3)
        sizes = []
        for iterations in (1, 2, 3, 10, 100):
            result, _ = minimise(automaton, max_iterations=iterations)
            sizes.append(len(result.states))
            self.assertLessEqual(len(result.states), len(automaton.states))
        self.assertEqual(sizes, sorted(sizes, reverse=True))

    def test_more_iterations_means_more_pairs_decided(self):
        automaton = counterexample(3)
        _, one = minimise(automaton, max_iterations=1)
        _, many = minimise(automaton)
        self.assertLess(one.iterations, many.iterations)


class InputTest(unittest.TestCase):
    def test_a_nondeterministic_automaton_is_refused(self):
        broken = nfa_from_edges([0, 1], ["a"], [(0, "a", 0), (0, "a", 1)], [0], [1])
        with self.assertRaises(ValueError):
            DFAMinimizer(broken)

    def test_an_incomplete_automaton_is_completed_first(self):
        automaton = dfa_from_table({(0, "a"): 1}, ["a", "b"], [1])
        minimizer = DFAMinimizer(automaton)
        self.assertTrue(minimizer.automaton.is_complete())


if __name__ == "__main__":
    unittest.main()
