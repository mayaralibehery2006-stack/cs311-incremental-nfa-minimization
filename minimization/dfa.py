"""Algorithm 2 of the paper: minimization of deterministic automata.

The idea in one sentence: draw a graph whose vertices are the pairs of states,
colour a vertex BLACK when the two states are different and WHITE when they are
the same, and keep visiting until every vertex is coloured.

Vocabulary used below, straight from the paper:

    associated graph   vertices are the pairs <p,q>, and there is an arc
                       <p,q> -> <delta(p,x), delta(q,x)> for every symbol x
    BLACK              the two states of the pair are distinguishable
    WHITE              the two states of the pair are equivalent
    GREY               not decided yet
    visited graph      the part of the associated graph touched by the current
                       call of EQUIV; the paper calls it G

Why the graph matters: in Almeida et al.'s version, when a visit hits a
distinguishable pair the recursion stops and everything learned on the way is
thrown away, which can cost a cubic number of steps.  Here the visited graph is
kept, reversed, and every vertex that can reach the distinguishable pair is
coloured BLACK as well.  That is the fix.
"""

import sys

BLACK = "black"
WHITE = "white"
GREY = "grey"


class DFAMinimizer:
    """Algorithm 2: MINIMIZEDFA(Q, Sigma, delta, F)."""

    def __init__(self, automaton, signature=None):
        if not automaton.is_deterministic():
            raise ValueError("Algorithm 2 needs a deterministic automaton")
        self.automaton = automaton.complete()
        self.symbols = sorted(self.automaton.alphabet)
        # signature: optional dict state -> label.  Two states with different
        # labels cannot be equivalent (Lemma 5), so those pairs start BLACK.
        self.signature = signature
        self.colour = {}
        self.arcs_out = {}
        self.black_vertex = None
        self.equiv_calls = 0
        self.arcs = 0
        self.iterations = 0
        self.log = []
        self.initialise()

    # ------------------------------------------------------------------
    # colours.  The paper's COLOR primitive works on unordered pairs: setting
    # the colour of <p,q> sets the colour of <q,p> at the same time.
    # ------------------------------------------------------------------
    @staticmethod
    def _key(p, q):
        return (p, q) if p <= q else (q, p)

    def colour_of(self, p, q):
        return self.colour.get(self._key(p, q), GREY)

    def paint(self, p, q, colour):
        self.colour[self._key(p, q)] = colour

    def initialise(self):
        """Lines 2-8: BLACK for trivially distinguishable, WHITE on the diagonal."""
        final = self.automaton.final
        for p in self.automaton.states:
            for q in self.automaton.states:
                if p > q:
                    continue
                if (p in final) != (q in final):
                    self.paint(p, q, BLACK)
                elif self.signature is not None and self.signature[p] != self.signature[q]:
                    self.paint(p, q, BLACK)
                elif p == q:
                    self.paint(p, q, WHITE)
                else:
                    self.paint(p, q, GREY)

    # ------------------------------------------------------------------
    # lines 9-16: the main loop
    # ------------------------------------------------------------------
    def minimize(self, max_iterations=None):
        """Run the loop and return the quotient automaton.

        max_iterations stops the loop early: the automaton we get back is
        smaller than the input and still accepts the same language.  That is the
        "incremental" property of the paper.
        """
        sys.setrecursionlimit(max(sys.getrecursionlimit(), 20000))
        states = list(self.automaton.states)
        self.iterations = 0
        for p in states:
            for q in states:
                if p >= q or self.colour_of(p, q) != GREY:
                    continue
                if max_iterations is not None and self.iterations >= max_iterations:
                    return self.result()
                self.iterations += 1
                black_before = self.count(BLACK)
                self.arcs_out = {}         # line 11: G <- EMPTYGRAPH
                self.black_vertex = None
                equivalent = self.equiv(p, q)          # line 12
                if not equivalent:                     # lines 13-15
                    self.visit(self.black_vertex)
                self.log.append({
                    "pair": (p, q),
                    "equivalent": equivalent,
                    "black_before": black_before,
                    "black_after": self.count(BLACK),
                    "arcs": self.arcs,
                })
        return self.result()

    # ------------------------------------------------------------------
    # lines 19-37: EQUIV, the recursive visit
    # ------------------------------------------------------------------
    def equiv(self, p, q):
        """Resolve the pair <p,q>: True when the two states are equivalent.

        Vertices are unordered pairs, because the colour of <p,q> and <q,p> is
        always the same.  Writing them the same way is what makes the graph
        small and lets VISIT walk back through a pair seen in the other order.
        """
        self.equiv_calls += 1
        vertex = self._key(p, q)
        colour = self.colour_of(p, q)
        if colour == BLACK:                   # lines 22-24
            self.black_vertex = vertex
            return False
        if colour == WHITE:                   # lines 25-26
            return True
        self.paint(p, q, WHITE)               # line 28: here the pair is GREY and fresh
        for symbol in self.symbols:           # lines 30-34
            px = self.automaton.single_successor(p, symbol)
            qx = self.automaton.single_successor(q, symbol)
            self.add_arc(vertex, self._key(px, qx))   # line 32
            if not self.equiv(px, qx):        # line 33
                return False
        return True

    def add_arc(self, source, target):
        self.arcs += 1
        self.arcs_out.setdefault(source, set()).add(target)

    # ------------------------------------------------------------------
    # line 15: VISIT, the black colouring of the visited graph
    # ------------------------------------------------------------------
    def visit(self, start):
        """Colour BLACK every vertex that can reach `start` in the visited graph.

        The arcs in self.visited point forward, so we walk them backwards from
        the black vertex we stopped at.  This is the step that recovers the
        information Almeida et al.'s version loses.
        """
        backwards = {}
        for source, targets in self.arcs_out.items():
            for target in targets:
                backwards.setdefault(target, set()).add(source)
        stack = [start]
        seen = set()
        while stack:
            vertex = stack.pop()
            if vertex in seen:
                continue
            seen.add(vertex)
            self.paint(vertex[0], vertex[1], BLACK)
            stack.extend(backwards.get(vertex, ()))

    # ------------------------------------------------------------------
    # lines 16-17: build Q/W
    # ------------------------------------------------------------------
    def count(self, colour):
        """How many unordered pairs currently have this colour."""
        return sum(1 for value in self.colour.values() if value == colour)

    def white_pairs(self):
        return sorted(pair for pair, colour in self.colour.items() if colour == WHITE)

    def block_of(self):
        """Equivalence classes of the WHITE pairs, as connected components."""
        parent = {state: state for state in self.automaton.states}

        def find(state):
            while parent[state] != state:
                parent[state] = parent[parent[state]]
                state = parent[state]
            return state

        for (p, q) in self.white_pairs():
            root_p, root_q = find(p), find(q)
            if root_p != root_q:
                parent[root_p] = root_q

        block_of, roots = {}, {}
        for state in self.automaton.states:
            root = find(state)
            block_of[state] = roots.setdefault(root, len(roots))
        return block_of

    def result(self, name="minimised"):
        return self.automaton.aggregate(self.block_of(), name=name)

    def statistics(self):
        return {
            "states": len(self.automaton.states),
            "pairs": len(self.automaton.states) ** 2,
            "iterations": self.iterations,
            "equiv_calls": self.equiv_calls,
            "arcs": self.arcs,
        }


def minimise(automaton, signature=None, max_iterations=None):
    """Convenience wrapper: minimise a DFA in one call."""
    minimizer = DFAMinimizer(automaton, signature=signature)
    return minimizer.minimize(max_iterations=max_iterations), minimizer
