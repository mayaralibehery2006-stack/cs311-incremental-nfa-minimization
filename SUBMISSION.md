# What to hand in

Course: CS311, individual final project.
Paper: Bianchini, Policriti, Riccardi, Romanello, *Incremental NFA minimization*,
Theoretical Computer Science 1004 (2024) 114621, DOI 10.1016/j.tcs.2024.114621.
15 pages, open access.

## 1. The five things to submit

1. The paper, as PDF: `paper/Bianchini-2024-Incremental-NFA-minimization.pdf`.
2. The presentation: `CS311-Bianchini-Incremental-NFA-Minimization.pptx`, with
   **your own voice** on every slide.
3. The link to the GitHub repository.
4. The DOI: `10.1016/j.tcs.2024.114621`.
5. The link to the release, `v1.0`.

## 2. Recording your voice (do this first, it takes the longest)

The narration is already in the speaker notes of every slide. You only have to
read it out loud.

1. Open the `.pptx` in PowerPoint.
2. Go to **Slide Show → Record Slide Show → Start Recording from Beginning**
   (in newer versions: **Record**, top right).
3. Read the notes for one slide, then click to the next slide.
4. When you finish, save the file: the recording stays inside it.
5. Check that every slide has a small speaker icon in the corner.

Rules from the brief: the voice must be yours. No text-to-speech, no AI voice.
Speak slowly. If you make a mistake, just record that slide again.

Tip: do it one slide at a time instead of all fifteen at once. The narration is
about two thousand words, so the whole talk is around thirteen minutes. If you
want it shorter, you can skip the last paragraph of any note; every note ends with
a sentence that can stand alone.

## 3. Putting the code on GitHub

Repository name, exactly:

```
cs311-incremental-nfa-minimization
```

Steps:

1. Go to <https://github.com/new>.
2. Repository name: `cs311-incremental-nfa-minimization`
3. Choose **Public**.
4. Click **Create repository**.
5. On the new page click **uploading an existing file**.
6. Unzip the project folder, then drag **everything inside it** into the page. The
   `README.md` must be at the top level, not inside another folder.
7. Commit message: `Implement Algorithms 1-5 of Bianchini et al. 2024, tests, experiments`.
8. Click **Commit changes**.
9. On the repository page click **Releases** on the right, then **Create a new
   release**.
10. In the **Tag** box type `v1.0` and confirm **Create new tag: v1.0 on main**.
11. Title: `v1.0`. Click **Publish release**.
12. Copy the repository link and the release link. These go in the submission.

More than one commit is fine and looks better: code first, then the README and the
tests.

## 4. Before you submit, check these

- [ ] `python3 -m unittest discover -s tests -t .` says **79 tests, OK**.
- [ ] `python3 -m minimization.cli demo` prints the colouring and the result.
- [ ] `python3 -m benchmarks.verify` says **600 automata checked, 0 failures**.
- [ ] The repository page shows `README.md`, `minimization/`, `tests/`,
      `examples/`, `benchmarks/`, `paper/`, `QUESTIONS.md`, `requirements.txt`.
- [ ] The release `v1.0` exists and is visible on the repository page.
- [ ] The presentation has your voice on all fifteen slides.
- [ ] You can explain the three colours and DOUBTS without reading.

## 5. The one-minute version, if you are asked to summarise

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
