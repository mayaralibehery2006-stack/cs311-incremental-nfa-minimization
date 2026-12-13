# Incremental NFA minimization

An implementation of the paper

> C. Bianchini, A. Policriti, B. Riccardi, R. Romanello,
> **Incremental NFA minimization**,
> *Theoretical Computer Science* 1004 (2024) 114621.
> DOI: [10.1016/j.tcs.2024.114621](https://doi.org/10.1016/j.tcs.2024.114621)

The paper is in this repository as `paper/Bianchini-2024-Incremental-NFA-minimization.pdf`
(open access, CC BY).

Course: CS311, individual final project.

---

## 1. The problem, in plain words

A finite automaton can have states that do exactly the same job. If two states
accept exactly the same words, we can glue them into one state and the automaton
gets smaller without changing the language it accepts.

For deterministic automata this has a clean answer: the minimal automaton is
unique (the Myhill-Nerode theorem) and Hopcroft's algorithm finds it in
O(m log n). For nondeterministic automata there is no unique smallest automaton,
and finding the smallest one is PSPACE-complete. So for nondeterministic
automata the paper minimizes with respect to **bisimulation** instead: a relation
that implies "accepts the same language", and that can be computed efficiently.

There are two ways to compute it:

* **top down (refinement)**: start with one big group of states and split it
  until every group is clean. Fast (Paige-Tarjan, O(m log n)) but the automata
  in the middle of the computation are not correct: they accept the wrong
  language until the very end.
* **bottom up (aggregation)**: start with every state alone and merge groups
  until nothing more can be merged. Slower, but **every intermediate automaton
  is still equivalent to the input**, so the process can be stopped and resumed.
  That is what "incremental" means in the title.

The paper belongs to the second family.

## 2. What the paper does

1. **Algorithm 1** is the earlier algorithm by Almeida et al. (2014). It has a
   mistake: when a visit reaches a pair of states that is already known to be
   different, the recursion stops and everything learned on the way is thrown
   away. The paper gives a family of automata `T_n` (Sect. 3.1) on which the
   algorithm needs a cubic number of steps instead of the claimed quadratic one.
2. **Algorithm 2** fixes it for deterministic automata. Draw a graph whose
   vertices are the pairs of states. Colour a pair BLACK when the two states
   differ, WHITE when they are the same, GREY when it is not decided yet. The
   algorithm keeps the part of the graph it visited, reverses it, and colours
   BLACK every vertex that can reach the distinguishable pair it stopped at. The
   result runs in O(nm).
3. **Algorithms 3 and 4** extend the same idea to nondeterministic automata.
   The graph becomes bipartite: pairs on the left, "a move we are still waiting
   to answer" on the right. A pair turns BLACK when **one** successor is BLACK,
   and WHITE only when **all** successors are WHITE; the right side has the
   opposite rule. A counter `DOUBTS` and a procedure `RELAX` spread the BLACK
   colour as soon as no doubt is left. The result runs in O(nm), which improves
   on the previous best incremental algorithm for this problem, the one of
   Björklund and Cleophas, by a factor r (the degree of nondeterminism).
4. **Algorithm 5** introduces a **signature** of a state: a cheap label computed
   before minimising. Two states that can be merged must have the same label, so
   pairs with different labels are coloured BLACK at once and never looked at.
   The paper's simple signature is `sigma_l(p)`, the lexicographically smallest
   among the shortest words accepted from p, and it can be computed for all
   states in time proportional to the size of the automaton.

## 3. How to run it

Nothing to install: standard library only, Python 3.8 or newer.

```bash
python3 -m unittest discover -s tests -t .   # the test suite
python3 -m minimization.cli examples         # the built-in automata
python3 -m minimization.cli demo             # Algorithm 2 colouring a graph, step by step
python3 -m minimization.cli counterexample 6 # Sect. 3.1: Algorithm 1 against Algorithm 2
python3 -m minimization.cli run examples/ends-with-ab.txt
python3 -m minimization.cli signature examples/even-zeros.txt
python3 -m benchmarks.verify                 # 600 random automata against slow reference code
python3 -m benchmarks.benchmark              # the four tables below, into benchmarks/results.json
```

An input file looks like this (states and symbols are just names):

```
states: 0 1 2 3
alphabet: a b
initial: 0
final: 2
transitions:
0 a 1
0 b 0
1 a 1
1 b 2
2 a 1
2 b 0
3 a 1
3 b 0
```

## 4. Results

All numbers below come from `python3 -m benchmarks.benchmark` on the machine
used for the project, and are saved in `benchmarks/results.json`.

### 4.1 The family of Sect. 3.1: the paper's point, measured

`T_n` is the automaton from Sect. 3.1 (6n+1 states). Algorithm 1 is the earlier
one, Algorithm 2 is the paper's deterministic algorithm. Both give the same
answer; the difference is the work.

| n | states | after | Algorithm 1: EQUIV calls | Algorithm 1: time | Algorithm 2: EQUIV calls | Algorithm 2: time |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 13 | 5 | 200 | 0 ms | 144 | 0 ms |
| 3 | 19 | 6 | 844 | 1 ms | 330 | 1 ms |
| 4 | 25 | 7 | 2648 | 3 ms | 592 | 3 ms |
| 5 | 31 | 8 | 8217 | 8 ms | 930 | 6 ms |
| 6 | 37 | 9 | 22488 | 20 ms | 1344 | 10 ms |
| 8 | 49 | 11 | 157840 | 136 ms | 2400 | 28 ms |
| 10 | 61 | 13 | 991264 | 865 ms | 3760 | 61 ms |
| 12 | 73 | 15 | 5729832 | 4883 ms | 5424 | 122 ms |

At 73 states Algorithm 1 needs 5,729,832 recursive calls and
4.9 seconds; Algorithm 2 needs 5,424 calls and
0.12 seconds. Doubling n multiplies the work of Algorithm 1 by
about 6 and the work of Algorithm 2 by about 2.

### 4.2 Random deterministic automata

| states | pairs | after | EQUIV calls | time |
| --- | --- | --- | --- | --- |
| 8 | 64 | 8 | 25 | 0.11 ms |
| 12 | 144 | 10 | 84 | 0.36 ms |
| 16 | 256 | 16 | 140 | 0.71 ms |
| 20 | 400 | 19 | 170 | 1.22 ms |
| 24 | 576 | 24 | 264 | 2.20 ms |
| 32 | 1024 | 32 | 528 | 7.23 ms |
| 48 | 2304 | 48 | 1267 | 35.25 ms |

### 4.3 Random nondeterministic automata (Algorithm 3)

| states | degree | after | EQUIV calls | time |
| --- | --- | --- | --- | --- |
| 4 | 2 | 4 | 51 | 0.08 ms |
| 6 | 2 | 6 | 74 | 0.12 ms |
| 8 | 2 | 8 | 140 | 0.21 ms |
| 10 | 2 | 10 | 254 | 0.36 ms |
| 12 | 2 | 12 | 328 | 0.46 ms |

Random automata rarely contain states that can be merged, so the size does not
change much. The next table is the interesting one: several copies of the same
automaton, which minimisation must fold back to one copy.

| states in one copy | copies | states before | states after | time |
| --- | --- | --- | --- | --- |
| 3 | 2 | 6 | 1 | 0.39 ms |
| 3 | 3 | 9 | 3 | 0.54 ms |
| 3 | 4 | 12 | 2 | 1.05 ms |
| 4 | 2 | 8 | 4 | 0.44 ms |
| 4 | 3 | 12 | 3 | 0.90 ms |
| 4 | 4 | 16 | 3 | 1.57 ms |
| 5 | 2 | 10 | 5 | 0.51 ms |
| 5 | 3 | 15 | 5 | 1.23 ms |
| 5 | 4 | 20 | 5 | 2.54 ms |

### 4.4 The signature as a preprocessing step (Sect. 6)

| automaton | states | signature classes | EQUIV calls without | EQUIV calls with |
| --- | --- | --- | --- | --- |
| T4 (Sect. 3.1) | 25 | 4 | 592 | 293 |
| T6 (Sect. 3.1) | 37 | 4 | 1344 | 668 |
| 4 copies of a 4-state DFA | 16 | 4 | 150 | 54 |
| random DFA, 16 states | 16 | 7 | 111 | 53 |
| random DFA, 24 states | 24 | 5 | 258 | 143 |

Using `sigma_l` as a preprocessing step about halves the number of recursive
calls, and it never makes the algorithm slower.

### 4.5 Correctness

`python3 -m benchmarks.verify` minimises 300 random deterministic and 300 random
nondeterministic automata and compares the answer with a slow reference written
in a completely different way (a greatest fixed point for bisimulation, Moore's
algorithm for deterministic automata). It also checks that the language does not
change on any word up to length 6. Result: **600 automata, 0 failures.**

The test suite has 79 tests: the known examples, the counterexample family, the
random comparisons, the colouring invariants, the signature, and the
incremental behaviour (stopping the main loop early must still give an
equivalent automaton, and never a bigger one).

## 5. What is simplified, and what is different from the paper

Being explicit about this, because a viva will ask.

1. **Python, not pseudocode.** The algorithms are written to be read next to the
   pseudocode, not to be fast. Running times show the shape of the growth, not
   the constants the paper's O(nm) hides.
2. **Complete automata.** Sect. 2.2 assumes that every state has a move for
   every symbol. We add one non-final sink state when the input is not complete
   (`NFA.complete()`), which is exactly the construction the paper allows.
3. **Algorithm 1 needed a small repair to be correct.** The printed pseudocode
   uses the name `E` for two different sets (the pairs known to be different,
   and the pairs found equal during the current visit) and it skips a child that
   is already known to be different instead of returning "different". Written
   literally it is not correct: on random automata it merges a final state with
   a non-final one. Our version keeps the three sets apart, which is the
   smallest change that makes the baseline correct. What the paper criticises is
   kept: the pairs found equal during a visit that ends in "different" are
   thrown away, and that is what makes it cubic on `T_n`. The README of the
   experiments shows the cubic behaviour, so the baseline still makes the
   paper's point.
4. **Vertices of the associated graph are unordered pairs.** The paper's `COLOR`
   primitive is symmetric, so `<p,q>` and `<q,p>` are the same vertex. Writing
   them the same way also makes the reverse visit able to walk back through a
   pair met in the other order.
5. **Recursion instead of an explicit stack.** The pseudocode is recursive and
   so is the code, which keeps it readable. The recursion limit is raised inside
   `minimize()`, so automata of a few hundred states are fine; a much bigger
   automaton would need an explicit stack.
6. **Algorithm 5 for several final states.** The paper writes it for a
   deterministic automaton with a single final state and says it generalises.
   The generalisation is small: all final states have the empty word as
   signature, so they start together in the first bucket. `sigma_l_words` also
   returns the words themselves, which the linear-time algorithm does not need;
   it is there for the demos and the tests.
7. **The signature is used only for deterministic automata**, because Algorithm 5
   is written for them. Using it for nondeterministic automata is left as future
   work, as the paper does.
8. **Not implemented:** the paper's experiments are left as future work, so
   there is nothing to compare against beyond the slow reference code; and we do
   not compare with Hopcroft or Paige-Tarjan, which solve a different (refinement)
   problem.

## 6. The files

```
minimization/automaton.py    the automaton: parsing, completion, quotient, reachability
minimization/almeida.py      Algorithm 1, the baseline by Almeida et al.
minimization/dfa.py          Algorithm 2, deterministic case (the colouring)
minimization/nfa.py          Algorithms 3 and 4, nondeterministic case (bipartite graph, DOUBTS, RELAX)
minimization/signature.py    Algorithm 5, the signature sigma_l
minimization/examples.py     the counterexample family T_n and the small examples
minimization/cli.py          the command line interface
tests/                       79 unit tests, and oracle.py with the slow reference algorithms
examples/                    four input files and a saved sample output
benchmarks/benchmark.py      the four tables above
benchmarks/verify.py         the 600-automaton correctness check
benchmarks/results.json      the numbers quoted in this README
paper/                       the paper itself
QUESTIONS.md                 likely questions in the discussion, with short answers
SUBMISSION.md                what to hand in, and how to put the code on GitHub
```

## 7. Reference

```bibtex
@article{bianchini2024incremental,
  title   = {Incremental NFA minimization},
  author  = {Bianchini, Christian and Policriti, Alberto and Riccardi, Brian and Romanello, Riccardo},
  journal = {Theoretical Computer Science},
  volume  = {1004},
  pages   = {114621},
  year    = {2024},
  doi     = {10.1016/j.tcs.2024.114621}
}
```
