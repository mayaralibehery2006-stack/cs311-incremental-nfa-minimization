"""Algorithm 1 of the paper: the earlier algorithm by Almeida et al. (2014).

This is the baseline.  It is here for two reasons: it is what the paper starts
from, and the experiments compare it with the new algorithm on the family of
automata from Sect. 3.1, where it needs a cubic number of steps.

It is the same idea as Algorithm 2, but it keeps two plain sets instead of a
graph:

    E   pairs of states that are known to be distinguishable (the memo table)
    H   pairs of states we are busy with further up in the recursion (history)

The mistake the paper fixes is at line 10: every time the main loop looks at a
new pair, E is emptied.  Whatever was learned about the pairs visited so far is
thrown away, so the same work is done again and again.

The pseudocode in the paper is written for a deterministic automaton, and so is
this code.
"""


class AlmeidaMinimizer:
    """Algorithm 1: MINIMIZEALMEIDA(Q, Sigma, delta, F)."""

    def __init__(self, automaton):
        if not automaton.is_deterministic():
            raise ValueError("Algorithm 1 is written for deterministic automata")
        self.automaton = automaton.complete()
        self.symbols = sorted(self.automaton.alphabet)
        self.parent = {state: state for state in self.automaton.states}
        self.different = set()   # pairs known to be distinguishable
        self.history = set()     # pairs on the current recursion path
        self.equivalent = set()  # pairs found equivalent during the current call
        self.equiv_calls = 0
        self.unions = 0

    # ------------------------------------------------------------------
    # union-find, used by FIND and UNION of the paper
    # ------------------------------------------------------------------
    def find(self, state):
        while self.parent[state] != state:
            self.parent[state] = self.parent[self.parent[state]]
            state = self.parent[state]
        return state

    def union(self, first, second):
        root_first, root_second = self.find(first), self.find(second)
        if root_first != root_second:
            self.parent[root_first] = root_second
            self.unions += 1

    # ------------------------------------------------------------------
    # lines 2-4
    # ------------------------------------------------------------------
    def initialise(self):
        final = self.automaton.final
        for state in self.automaton.states:
            self.parent[state] = state
        # line 4: pairs that differ just because one state is final and the
        # other is not.  These are known from the start and never forgotten.
        self.different = {(p, q) for p in self.automaton.states
                          for q in self.automaton.states
                          if (p in final) != (q in final)}

    # ------------------------------------------------------------------
    # lines 6-19
    # ------------------------------------------------------------------
    def minimize(self):
        self.initialise()
        for p in self.automaton.states:
            for q in self.automaton.states:
                if self.find(p) == self.find(q):
                    continue                       # line 9: same class already
                if (p, q) in self.different:
                    continue
                self.history = set()               # line 11
                self.equivalent = set()            # line 10
                if self.equiv(p, q):               # line 12
                    for (first, second) in list(self.equivalent):   # lines 13-14
                        self.union(first, second)
                else:
                    self.different |= self.history  # line 16
        return self.result()

    # ------------------------------------------------------------------
    # lines 20-37: EQUIV
    # ------------------------------------------------------------------
    def equiv(self, p, q):
        self.equiv_calls += 1
        if (p, q) in self.different:               # lines 21-22
            return False
        if (p, q) in self.history:                 # lines 23-24
            return True
        self.history.add((p, q))                   # line 26
        self.history.add((q, p))
        for symbol in self.symbols:                # lines 27-32
            p_next = self.find(self.automaton.single_successor(p, symbol))
            q_next = self.find(self.automaton.single_successor(q, symbol))
            if p_next != q_next and not self.equiv(p_next, q_next):   # lines 29-31
                return False
        self.history.discard((p, q))               # line 34
        self.history.discard((q, p))
        self.equivalent.add((p, q))                # line 35
        self.equivalent.add((q, p))
        return True

    # ------------------------------------------------------------------
    # line 18: the classes
    # ------------------------------------------------------------------
    def block_of(self):
        block_of, roots = {}, {}
        for state in self.automaton.states:
            root = self.find(state)
            block_of[state] = roots.setdefault(root, len(roots))
        return block_of

    def result(self, name="minimised-almeida"):
        return self.automaton.aggregate(self.block_of(), name=name)

    def statistics(self):
        return {
            "states": len(self.automaton.states),
            "equiv_calls": self.equiv_calls,
            "unions": self.unions,
        }


def minimise(automaton):
    """Convenience wrapper: run Algorithm 1 in one call."""
    minimizer = AlmeidaMinimizer(automaton)
    return minimizer.minimize(), minimizer
