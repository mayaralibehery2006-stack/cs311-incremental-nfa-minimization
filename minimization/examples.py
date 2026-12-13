"""Small automata used by the demos, the tests and the experiments."""

import random

from .automaton import NFA, dfa_from_table, nfa_from_edges


# ----------------------------------------------------------------------
# Sect. 3.1 of the paper: the family of automata that fools Algorithm 1
# ----------------------------------------------------------------------
def counterexample(n):
    """The automaton T_n of Sect. 3.1, with exactly 6n + 1 states.

    It is built from five pieces:

        T_n     a binary tree whose 2n leaves are split into A_n and B_n
        G_n     any n-state automaton, here a simple cycle
        G_n'    a copy of G_n
        q_T     one final state, with self-loops
        q_F     one non-final state, with self-loops

    Every leaf of A_n goes to G_n on 0 and to q_T on 1; every leaf of B_n goes
    to G_n' on 0 and to q_F on 1.  So a pair (a, b) with a in A_n and b in B_n
    looks mergeable at first: both go to (a copy of) the same automaton on 0.
    Only on 1 does it become clear that they differ, and by then Algorithm 1 has
    already walked through all of G_n and G_n'.
    """
    edges = []

    # the tree: split the last leaf until there are exactly 2n of them
    leaves = [0]
    next_state = 1
    while len(leaves) < 2 * n:
        leaf = leaves.pop()
        left, right = next_state, next_state + 1
        next_state += 2
        edges.append((leaf, "0", left))
        edges.append((leaf, "1", right))
        leaves.extend([left, right])
    set_a, set_b = leaves[:n], leaves[n:]

    # G_n and its copy G_n', both simple cycles with no final state
    cycle = list(range(next_state, next_state + n))
    next_state += n
    copy = list(range(next_state, next_state + n))
    next_state += n
    for index in range(n):
        for symbol in ("0", "1"):
            edges.append((cycle[index], symbol, cycle[(index + 1) % n]))
            edges.append((copy[index], symbol, copy[(index + 1) % n]))

    # the two sinks
    q_true, q_false = next_state, next_state + 1
    next_state += 2
    for symbol in ("0", "1"):
        edges.append((q_true, symbol, q_true))
        edges.append((q_false, symbol, q_false))

    for leaf in set_a:
        edges.append((leaf, "0", cycle[0]))
        edges.append((leaf, "1", q_true))
    for leaf in set_b:
        edges.append((leaf, "0", copy[0]))
        edges.append((leaf, "1", q_false))

    return nfa_from_edges(range(next_state), ["0", "1"], edges, [0], [q_true],
                          name="T%d" % n)


# ----------------------------------------------------------------------
# hand-made examples, small enough to follow on paper
# ----------------------------------------------------------------------
def ends_with_ab():
    """Words over {a,b} that end in ab: 4 states, 3 after minimisation.

    State 3 does exactly what state 0 does, so the two can be merged.
    """
    transitions = {
        (0, "a"): 1, (0, "b"): 0,
        (1, "a"): 1, (1, "b"): 2,
        (2, "a"): 1, (2, "b"): 0,
        (3, "a"): 1, (3, "b"): 0,
    }
    return dfa_from_table(transitions, ["a", "b"], [2], name="ends-with-ab")


def even_zeros():
    """Words over {0,1} with an even number of 0s: 4 states, 2 after."""
    transitions = {}
    for state in range(4):
        for symbol in ("0", "1"):
            transitions[(state, symbol)] = (state + 1) % 4 if symbol == "0" else state
    return dfa_from_table(transitions, ["0", "1"], [0, 2], name="even-zeros")


def redundant_pair():
    """Two copies of a small automaton: 6 states, 3 after minimisation."""
    transitions = {
        (0, "a"): 1, (0, "b"): 2,
        (1, "a"): 1, (1, "b"): 1,
        (2, "a"): 1, (2, "b"): 2,
        (3, "a"): 4, (3, "b"): 5,
        (4, "a"): 4, (4, "b"): 4,
        (5, "a"): 4, (5, "b"): 5,
    }
    return dfa_from_table(transitions, ["a", "b"], [1, 4], name="redundant-pair")


def nfa_with_duplicates():
    """An NFA where two states have exactly the same moves."""
    edges = [
        (0, "a", 1), (0, "a", 2), (0, "b", 4),
        (1, "b", 3), (1, "a", 1),
        (2, "b", 3), (2, "a", 1),
        (3, "a", 3), (3, "b", 3),
        (4, "a", 4), (4, "b", 4),
    ]
    return nfa_from_edges(range(5), ["a", "b"], edges, [0], [3], name="nfa-duplicates")


def nfa_ambiguous():
    """An NFA where the states that merge are not copies of each other.

    States 1, 2 and 4 have different moves, but every move of one can be
    answered by a move of the others, so all three are bisimilar and merge.
    """
    edges = [
        (0, "a", 1), (0, "a", 2), (0, "b", 0),
        (1, "b", 3), (1, "a", 1),
        (2, "b", 3), (2, "a", 4),
        (3, "a", 3), (3, "b", 3),
        (4, "a", 4), (4, "b", 3),
    ]
    return nfa_from_edges(range(5), ["a", "b"], edges, [0], [3], name="nfa-ambiguous")


# ----------------------------------------------------------------------
# random automata, used by the tests and by the experiments
# ----------------------------------------------------------------------
def random_dfa(rng, states=6, alphabet=("a", "b"), final_count=None):
    """A random complete deterministic automaton."""
    transitions = {}
    for state in range(states):
        for symbol in alphabet:
            transitions[(state, symbol)] = rng.randrange(states)
    if final_count is None:
        final_count = rng.randint(1, max(1, states // 2))
    final = rng.sample(range(states), final_count)
    return dfa_from_table(transitions, list(alphabet), final, name="random-dfa")


def random_nfa(rng, states=6, alphabet=("a", "b"), degree=2):
    """A random automaton where each state may have several moves per symbol."""
    edges = []
    for state in range(states):
        for symbol in alphabet:
            for target in rng.sample(range(states),
                                     rng.randint(1, min(degree, states))):
                edges.append((state, symbol, target))
    final = rng.sample(range(states), rng.randint(1, states))
    return nfa_from_edges(range(states), list(alphabet), edges, [0], final,
                          name="random-nfa")


def duplicate_states(automaton, copies=2):
    """Several copies of the same automaton glued together at the start.

    Every copy has the same behaviour, so minimisation must fold them back to
    the size of the original automaton.
    """
    size = len(automaton.states)
    transitions = {}
    for (state, symbol), targets in automaton.transitions.items():
        for copy in range(copies):
            new_state = state + copy * size
            transitions[(new_state, symbol)] = frozenset(
                target + copy * size for target in targets)
    for copy in range(copies):
        for symbol in automaton.alphabet:
            transitions.setdefault((0 + copy * size, symbol), frozenset())
    edges = [(state, symbol, target)
             for (state, symbol), targets in transitions.items()
             for target in targets]
    # all copies start together, which is what makes them mergeable
    return nfa_from_edges(range(size * copies), automaton.alphabet, edges, [0],
                          [state + copy * size
                           for state in automaton.final
                           for copy in range(copies)],
                          name=automaton.name + "-x%d" % copies)
