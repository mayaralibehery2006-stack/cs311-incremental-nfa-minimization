"""Tests for Algorithm 1, the baseline by Almeida et al."""

import random
import unittest

from minimization.almeida import AlmeidaMinimizer, minimise
from minimization.dfa import DFAMinimizer, minimise as minimise_dfa
from minimization.examples import counterexample, random_dfa
from tests.oracle import moore_state_count


class CorrectnessTest(unittest.TestCase):
    def test_random_automata_match_moore(self):
        rng = random.Random(3)
        for _ in range(40):
            automaton = random_dfa(rng, states=rng.choice([3, 4, 5, 6]))
            result, _ = minimise(automaton)
            self.assertEqual(len(result.states), moore_state_count(automaton),
                             automaton.describe())

    def test_it_agrees_with_algorithm_2(self):
        for n in (2, 3, 4, 5):
            automaton = counterexample(n)
            old, _ = minimise(automaton)
            new, _ = minimise_dfa(automaton)
            self.assertEqual(len(old.states), len(new.states))

    def test_a_nondeterministic_automaton_is_refused(self):
        from minimization.examples import nfa_ambiguous
        with self.assertRaises(ValueError):
            AlmeidaMinimizer(nfa_ambiguous())


class CostTest(unittest.TestCase):
    """Sect. 3.1: on T_n Algorithm 1 needs far more work than Algorithm 2."""

    def calls(self, n):
        minimizer = AlmeidaMinimizer(counterexample(n))
        minimizer.minimize()
        return minimizer.equiv_calls

    def test_the_work_grows_much_faster_than_the_automaton(self):
        small, large = self.calls(3), self.calls(6)
        # the automaton grows by a factor of 2, the work by much more than 4
        self.assertGreater(large / small, 10)

    def test_algorithm_2_needs_far_fewer_calls_on_the_same_automata(self):
        automaton = counterexample(6)
        old = AlmeidaMinimizer(automaton)
        old.minimize()
        new = DFAMinimizer(automaton)
        new.minimize()
        self.assertGreater(old.equiv_calls, 5 * new.equiv_calls)

    def test_statistics_are_reported(self):
        minimizer = AlmeidaMinimizer(counterexample(2))
        minimizer.minimize()
        statistics = minimizer.statistics()
        self.assertGreater(statistics["equiv_calls"], 0)
        self.assertEqual(statistics["states"], 13)


if __name__ == "__main__":
    unittest.main()
