"""Tests for Algorithm 5 and the signature sigma_l."""

import itertools
import random
import unittest

from minimization.automaton import dfa_from_table
from minimization.examples import counterexample, ends_with_ab, even_zeros, random_dfa
from minimization.signature import distances, sigma_l_partition, sigma_l_words
from tests.oracle import coarsest_bisimulation


class SignatureWordTest(unittest.TestCase):
    def test_every_signature_is_accepted(self):
        rng = random.Random(8)
        for _ in range(20):
            automaton = random_dfa(rng, states=rng.choice([3, 4, 5]))
            for state, word in sigma_l_words(automaton).items():
                if word is None:
                    continue
                single = automaton.__class__(
                    states=automaton.states, alphabet=automaton.alphabet,
                    transitions=automaton.transitions, initial=[state],
                    final=automaton.final)
                self.assertTrue(single.accepts(tuple(word)), (state, word))

    def test_the_signature_is_a_shortest_word(self):
        automaton = even_zeros()
        words = sigma_l_words(automaton)
        self.assertEqual(words[0], "")
        self.assertEqual(words[1], "0")
        self.assertEqual(words[2], "")
        self.assertEqual(words[3], "0")

    def test_the_signature_is_lexicographically_smallest(self):
        # in ends-with-ab: state 2 is final, state 1 accepts "b", "ba", "bba",
        # and state 0 accepts "ab", "bab", ...: shortest first, then alphabetically
        automaton = ends_with_ab()
        words = sigma_l_words(automaton)
        self.assertEqual(words[2], "")
        self.assertEqual(words[1], "b")
        self.assertEqual(words[0], "ab")

    def test_a_state_that_accepts_nothing_has_no_signature(self):
        automaton = dfa_from_table({(0, "a"): 0, (1, "a"): 1}, ["a"], [1])
        words = sigma_l_words(automaton)
        self.assertIsNone(words[0])            # state 0 can never reach state 1
        self.assertEqual(words[1], "")


class DistanceTest(unittest.TestCase):
    def test_final_states_are_at_distance_zero(self):
        automaton = even_zeros()
        dist = distances(automaton)
        for state in automaton.final:
            self.assertEqual(dist[state], 0)

    def test_unreachable_final_states_are_none(self):
        automaton = counterexample(1)
        dist = distances(automaton)
        self.assertIsNotNone(dist[min(automaton.final)])


class PartitionTest(unittest.TestCase):
    def test_states_with_the_same_signature_are_in_the_same_bucket(self):
        automaton = ends_with_ab()
        bucket_of = sigma_l_partition(automaton)
        words = sigma_l_words(automaton)
        for p in automaton.states:
            for q in automaton.states:
                self.assertEqual(bucket_of[p] == bucket_of[q], words[p] == words[q])

    def test_the_partition_refines_bisimulation(self):
        rng = random.Random(21)
        for _ in range(20):
            automaton = random_dfa(rng, states=rng.choice([3, 4, 5]))
            bucket_of = sigma_l_partition(automaton)
            relation = coarsest_bisimulation(automaton)
            for p in automaton.states:
                for q in automaton.states:
                    if bucket_of[p] != bucket_of[q]:
                        self.assertNotIn((p, q), relation)

    def test_several_final_states_share_one_bucket(self):
        automaton = even_zeros()          # two final states, both accept the empty word
        bucket_of = sigma_l_partition(automaton)
        self.assertEqual(bucket_of[0], bucket_of[2])

    def test_a_nondeterministic_automaton_is_refused(self):
        from minimization.examples import nfa_ambiguous
        with self.assertRaises(ValueError):
            sigma_l_partition(nfa_ambiguous())


if __name__ == "__main__":
    unittest.main()
