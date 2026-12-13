"""Algorithms 3 and 4 of the paper: minimization of nondeterministic automata.

In the deterministic case a pair of states is different as soon as one visit
reaches a pair of states that is already known to be different.  With
nondeterminism that is no longer true: a state may have several moves on the
same symbol, and one bad move does not make the states different, because the
other state may answer it with a different move.

The paper solves this by turning the associated graph into a bipartite graph:

    V0   the pairs <p,q>                              (the states we care about)
    V1   triples <p',q,x> and <p,q',x>                (a move we are waiting to answer)

Read <p',q,x> as: "we chose the move p --x--> p' out of p, and we are still
waiting for an answer q --x--> q' out of q".  So a vertex of V1 is a question,
and its successors in V0 are the possible answers.

The two sides need opposite rules, which is the whole trick of the paper:

    V0 turns BLACK as soon as ONE successor is BLACK   (one bad move is enough)
    V0 turns WHITE only when ALL successors are WHITE  (every move must be answered)
    V1 is the mirror image of that

DOUBTS(v) counts the successors that could still turn BLACK, and RELAX spreads
BLACK as soon as a doubt disappears.
"""

import sys

BLACK = "black"
WHITE = "white"
GREY = "grey"
UNSEEN = "unseen"


class NFAMinimizer:
    """Algorithms 3 and 4: MINIMIZENFA(Q, Sigma, delta, F)."""

    def __init__(self, automaton):
        self.automaton = automaton.complete()
        self.symbols = sorted(self.automaton.alphabet)
        self.colour = {}
        self.doubts = {}
        self.visited = {}
        self._neighbours = {}
        self.equiv_calls = 0
        self.relax_calls = 0
        self.iterations = 0
        self.initialise()

    # ------------------------------------------------------------------
    # the bipartite graph of Definition 5
    # ------------------------------------------------------------------
    def neighbours(self, vertex):
        """ADJ of the associated graph, computed once and remembered.

        A vertex is either a pair (p, q) of V0 or a triple (p, q, x, side) of V1.
        side is "L" when the left move was chosen and "R" when it was the right.
        """
        cached = self._neighbours.get(vertex)
        if cached is not None:
            return cached
        if len(vertex) == 2:
            p, q = vertex
            out = []
            for symbol in self.symbols:
                for p_next in sorted(self.automaton.successors(p, symbol)):
                    out.append((p_next, q, symbol, "L"))
                for q_next in sorted(self.automaton.successors(q, symbol)):
                    out.append((p, q_next, symbol, "R"))
        elif vertex[3] == "L":
            p_next, q, symbol, _side = vertex
            out = [(p_next, q_next)
                   for q_next in sorted(self.automaton.successors(q, symbol))]
        else:
            p, q_next, symbol, _side = vertex
            out = [(p_next, q_next)
                   for p_next in sorted(self.automaton.successors(p, symbol))]
        self._neighbours[vertex] = out
        return out

    # ------------------------------------------------------------------
    # colours of V0.  V1 starts with no colour at all and keeps its colour
    # between iterations of the main loop.
    # ------------------------------------------------------------------
    def colour_of(self, vertex):
        return self.colour.get(vertex, UNSEEN)

    def initialise(self):
        """Lines 2-8: BLACK for trivially distinguishable, WHITE on the diagonal."""
        final = self.automaton.final
        for p in self.automaton.states:
            for q in self.automaton.states:
                if (p in final) != (q in final):
                    self.colour[(p, q)] = BLACK
                elif p == q:
                    self.colour[(p, q)] = WHITE
        # everything else stays UNSEEN, which is the bottom colour of the paper

    # ------------------------------------------------------------------
    # lines 9-17: the main loop
    # ------------------------------------------------------------------
    def minimize(self, max_iterations=None):
        sys.setrecursionlimit(max(sys.getrecursionlimit(), 20000))
        self.iterations = 0
        for p in self.automaton.states:
            for q in self.automaton.states:
                if max_iterations is not None and self.iterations >= max_iterations:
                    return self.result()
                self.iterations += 1
                self.visited = {}                 # line 10: G <- EMPTYGRAPH
                self.equiv_left((p, q))           # line 11
                for vertex in self.touched():     # lines 12-15
                    if len(vertex) == 2 and self.colour_of(vertex) != BLACK:
                        self.colour[vertex] = WHITE
        return self.result()

    # ------------------------------------------------------------------
    # Algorithm 4, left side: EQUIVLEFT
    # ------------------------------------------------------------------
    def equiv_left(self, vertex):
        self.equiv_calls += 1
        colour = self.colour_of(vertex)
        if colour != UNSEEN:                      # lines 2-3
            return colour
        self.colour[vertex] = GREY                # line 5
        self.doubts[vertex] = 0                   # line 6
        for neighbour in self.neighbours(vertex):  # lines 8-15
            if self.colour_of(vertex) == BLACK:
                break
            result = self.equiv_right(neighbour)
            if result == BLACK:                   # lines 10-12
                self.colour[vertex] = BLACK
                self.doubts[vertex] = 0
            elif result == GREY:                  # lines 13-15
                self.add_arc(neighbour, vertex)
                self.doubts[vertex] = 1
        if self.colour_of(vertex) == GREY and self.doubts[vertex] == 0:
            self.colour[vertex] = WHITE           # lines 17-19
        if self.colour_of(vertex) == BLACK:
            self.relax(vertex)                    # lines 21-22
        return self.colour[vertex]

    # ------------------------------------------------------------------
    # Algorithm 4, right side: EQUIVRIGHT
    # ------------------------------------------------------------------
    def equiv_right(self, vertex):
        self.equiv_calls += 1
        colour = self.colour_of(vertex)
        if colour != UNSEEN:                      # lines 26-27
            return colour
        self.colour[vertex] = GREY                # line 29
        self.doubts[vertex] = 0                   # line 30
        for neighbour in self.neighbours(vertex):  # lines 32-39
            if self.colour_of(vertex) == WHITE:
                break
            result = self.equiv_left(neighbour)
            if result == WHITE:                   # lines 34-36
                self.colour[vertex] = WHITE
                self.doubts[vertex] = 0
            elif result == GREY:                  # lines 37-39
                self.add_arc(neighbour, vertex)
                self.doubts[vertex] += 1
        if self.colour_of(vertex) == GREY and self.doubts[vertex] == 0:
            self.colour[vertex] = BLACK           # lines 41-43
        if self.colour_of(vertex) == BLACK:
            self.relax(vertex)                    # lines 45-46
        return self.colour[vertex]

    # ------------------------------------------------------------------
    # Algorithm 3, lines 19-25: RELAX
    # ------------------------------------------------------------------
    def relax(self, vertex):
        """Spread BLACK through the visited graph, but only where no doubt is left."""
        self.relax_calls += 1
        for waiting in list(self.visited.get(vertex, ())):
            if self.colour_of(waiting) == BLACK:
                continue
            self.doubts[waiting] -= 1
            if self.doubts[waiting] <= 0:
                self.colour[waiting] = BLACK
                self.relax(waiting)

    def add_arc(self, source, target):
        """ADDARC(G, v, u): the arc is stored reversed, as the paper does."""
        self.visited.setdefault(source, set()).add(target)

    def touched(self):
        """The vertices of the visited graph G, both ends of every arc."""
        vertices = set(self.visited)
        for targets in self.visited.values():
            vertices |= targets
        return vertices

    # ------------------------------------------------------------------
    # lines 16-17: build Q/W
    # ------------------------------------------------------------------
    def white_pairs(self):
        return sorted(vertex for vertex, colour in self.colour.items()
                      if len(vertex) == 2 and colour == WHITE)

    def block_of(self):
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
        left = len(self.automaton.states) ** 2
        return {
            "states": len(self.automaton.states),
            "left_vertices": left,
            "iterations": self.iterations,
            "equiv_calls": self.equiv_calls,
            "relax_calls": self.relax_calls,
        }


def minimise(automaton, max_iterations=None):
    """Convenience wrapper: minimise an NFA (or a DFA) in one call."""
    minimizer = NFAMinimizer(automaton)
    return minimizer.minimize(max_iterations=max_iterations), minimizer
