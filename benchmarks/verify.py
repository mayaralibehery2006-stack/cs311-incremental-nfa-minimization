"""A correctness check on a few hundred random automata.

    python3 -m benchmarks.verify

Each random automaton is minimised twice: with the algorithm of the paper and
with a slow reference written in a completely different way (a greatest fixed
point for bisimulation, Moore's algorithm for deterministic automata).  The two
answers must be the same partition, and the language must not change.
"""

import random

from minimization.automaton import dfa_from_table
from minimization.dfa import DFAMinimizer
from minimization.examples import random_dfa, random_nfa
from minimization.nfa import NFAMinimizer
from tests.oracle import coarsest_bisimulation, language_difference, moore_state_count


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


def check_deterministic(trials=300, seed=17):
    rng = random.Random(seed)
    failures = 0
    for _ in range(trials):
        automaton = random_dfa(rng, states=rng.choice([3, 4, 5, 6, 7, 8]))
        minimizer = DFAMinimizer(automaton)
        result = minimizer.minimize()
        if len(result.states) != moore_state_count(automaton):
            failures += 1
            print("deterministic failure:")
            print(automaton.describe())
        if language_difference(automaton, result, length=6) is not None:
            failures += 1
            print("language changed:")
            print(automaton.describe())
    return failures


def check_nondeterministic(trials=300, seed=19):
    rng = random.Random(seed)
    failures = 0
    for _ in range(trials):
        automaton = random_nfa(rng, states=rng.choice([3, 4, 5, 6]),
                               degree=rng.choice([1, 2, 3]))
        completed = automaton.complete()
        expected = partition_of_relation(coarsest_bisimulation(completed),
                                         list(completed.states))
        minimizer = NFAMinimizer(automaton)
        result = minimizer.minimize()
        if partition(minimizer.block_of()) != expected:
            failures += 1
            print("nondeterministic failure:")
            print(completed.describe())
        if language_difference(automaton, result, length=6) is not None:
            failures += 1
            print("language changed:")
            print(automaton.describe())
    return failures


def main():
    print("Checking the deterministic algorithm against Moore's algorithm...")
    deterministic = check_deterministic()
    print("Checking the nondeterministic algorithm against the fixed point...")
    nondeterministic = check_nondeterministic()
    total = 300 + 300
    failures = deterministic + nondeterministic
    print("")
    print("automata checked : %d" % total)
    print("failures         : %d" % failures)
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
