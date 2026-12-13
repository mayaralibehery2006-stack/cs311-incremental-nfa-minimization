# Likely questions, and short answers

Read these out loud once or twice before the discussion. Every answer is written
to be said in one breath. If you forget a detail, say the first sentence and stop.

---

**1. What is the problem in your project?**
A finite automaton often has states that do exactly the same job. We want to merge
them so the automaton gets smaller, without changing the language it accepts.

**2. What does "minimise" mean for a deterministic automaton?**
There is a unique smallest deterministic automaton for a language (Myhill-Nerode),
and it can be computed in O(m log n). Hopcroft's algorithm does it.

**3. Why is the nondeterministic case different?**
There is no unique smallest nondeterministic automaton, and finding the smallest
one is PSPACE-complete. So the paper minimises with respect to bisimulation
instead, which is computable.

**4. What is bisimulation?**
A relation on states with three conditions: the two states agree on being final;
every move of the first can be answered by a move of the second; and every move of
the second can be answered by a move of the first.

**5. Why is bisimulation the right thing to compute?**
Bisimilar states accept exactly the same language, so merging them is safe. And
for deterministic automata, bisimilar means exactly the classical notion of
equivalent states.

**6. What are the two families of algorithms for this?**
Refinement (top down) starts with one big group and splits it. Aggregation (bottom
up) starts with single states and merges them. Hopcroft is refinement; this paper
is aggregation.

**7. What does "incremental" mean?**
In aggregation every intermediate automaton is still equivalent to the input. So
you can stop the computation, keep a partially minimised automaton, and continue
later. With refinement only the final result is correct.

**8. What was the mistake in the older algorithm (Almeida et al.)?**
When a visit finds that two states are different, the recursion stops and
everything learned on the way is thrown away. So the same work is done again and
again, and on a special family of automata the time grows with the cube of the
size instead of the square.

**9. How does the paper fix it?**
It turns the pairs of states into a graph and colours the vertices. When a visit
stops at a black vertex, it reverses the part it visited and colours black
everything that can reach it. The work is kept, not thrown away.

**10. What do the three colours mean?**
Black means the two states are different, white means they are the same, and grey
means it is not decided yet.

**11. Why is the deterministic algorithm quadratic?**
The graph has n squared vertices and n times m arcs, and each vertex is visited at
most three times: going down, coming back, and in the reverse walk. So the total
work is O(nm).

**12. Why does the nondeterministic case need a different graph?**
Because one bad move does not make two states different: the other state may
answer it with a different move. So a pair is different only when a move cannot be
answered at all.

**13. What is the bipartite graph?**
Two kinds of vertex. On the left, the pairs of states. On the right, a move that
is waiting for an answer: we chose p to p' on x, and we still need an answer from
q.

**14. Why are the rules on the two sides opposite?**
A pair turns black if one move fails, because one bad move is enough. A pair turns
white only when every move is answered. The right side is the mirror image of
that.

**15. What are DOUBTS and RELAX?**
DOUBTS counts the neighbours that could still turn black. When a doubt disappears,
RELAX colours the neighbour black and runs again from there, so black spreads
through the graph.

**16. What is the signature of a state?**
A cheap label computed before minimising. Two states that can be merged must have
the same label, so pairs with different labels are black from the start. The
paper's signature is the smallest word the state accepts, shortest first and then
alphabetically.

**17. How do you compute the signature quickly?**
With a breadth-first search backwards from the final states we get the length of
the shortest accepted word for every state. Then one pass gives the first symbol
of the signature and the bucket of the next state. The whole thing is linear in
the size of the automaton.

**18. What did you implement?**
All the algorithms of the paper in Python: Algorithm 1 as the baseline, Algorithm
2 for deterministic automata, Algorithms 3 and 4 for nondeterministic ones with
the colouring, and Algorithm 5 for the signature. Plus tests, examples, and the
benchmarks.

**19. How did you check that your code is correct?**
Two ways. Seventy-nine unit tests, and slow reference implementations written in a
completely different way: a fixed point for bisimulation and Moore's algorithm for
deterministic automata. On six hundred random automata the fast code and the slow
code agree, and the language never changes.

**20. What do your experiments show?**
On the paper's family of automata both algorithms give the same answer, but with
73 states the older one needs 5.7 million recursive calls and about five seconds,
while the paper's one needs five thousand four hundred calls and about a tenth of
a second. So the fix is real.

**21. What are the limitations of your work?**
It is Python, so the times show the shape of the growth, not the constants of the
paper. The automata are small. I did not compare with Hopcroft's algorithm,
because it solves a different problem. And the signature is only used for
deterministic automata.

**22. What is different between your code and the paper?**
The printed Algorithm 1 uses one set for two different things and skips a child
that is already known to be different, which is not correct. I keep three sets
apart so the baseline is correct, and I keep the behaviour the paper criticises,
so it is still cubic on their family. Everything else follows the paper.

**23. Why did you add a sink state?**
The paper assumes complete automata, where every state has a move for every
symbol. If the input is not complete I add one non-final sink state, which is the
construction the paper allows and does not change the language.

**24. If you had more time, what would you do next?**
Compare with Hopcroft and Paige-Tarjan on bigger automata, try other signatures,
and use the signature for nondeterministic automata too. The paper lists the same
things as future work.

---

## The whole project in sixty seconds

An automaton can have states that do exactly the same job. We want to merge them so
it gets smaller, without changing the language.

Refinement algorithms split groups of states until every group is clean. They are
fast, but in the middle of the computation the automaton is wrong. Aggregation
does the opposite: it starts with single states and merges, so every automaton on
the way is still correct. That is the family of this paper.

The paper takes an older aggregation algorithm that had a mistake, turns it into a
colouring problem on a graph of pairs of states, and fixes it. Then it extends the
same idea to nondeterministic automata with a bipartite graph, where a pair is
black if one move fails and white only if every move is answered.

I implemented all of it in Python, tested it against slow reference code on six
hundred random automata, and measured the paper's own counterexample: at 73 states
the old algorithm takes five seconds and the new one a tenth of a second.

## Key words to have ready

bisimulation, partition aggregation, partition refinement, incremental, associated
graph, colouring, black / white / grey, DOUBTS, RELAX, signature, degree of
nondeterminism, O(nm).
