"""A small command line interface, so the algorithms can be watched running.

    python3 -m minimization.cli examples
    python3 -m minimization.cli demo
    python3 -m minimization.cli run examples/ends-with-ab.txt
    python3 -m minimization.cli counterexample 6
    python3 -m minimization.cli signature examples/ends-with-ab.txt
"""

import sys
import time

from .almeida import AlmeidaMinimizer
from .automaton import parse_automaton
from .dfa import DFAMinimizer
from .examples import (counterexample, ends_with_ab, even_zeros, nfa_ambiguous,
                       nfa_with_duplicates, redundant_pair)
from .nfa import NFAMinimizer
from .signature import sigma_l_partition, sigma_l_words


def minimise_any(automaton):
    """Pick the right algorithm for the automaton and run it."""
    if automaton.is_deterministic():
        minimizer = DFAMinimizer(automaton)
    else:
        minimizer = NFAMinimizer(automaton)
    result = minimizer.minimize()
    return result, minimizer


def command_examples():
    print("Built-in automata, before and after minimisation")
    print("")
    print("%-20s %8s %8s %10s" % ("automaton", "before", "after", "algorithm"))
    for automaton in (ends_with_ab(), even_zeros(), redundant_pair(),
                      nfa_with_duplicates(), nfa_ambiguous()):
        result, minimizer = minimise_any(automaton)
        kind = "Algorithm 2" if automaton.is_deterministic() else "Algorithm 3"
        print("%-20s %8d %8d %10s"
              % (automaton.name, len(automaton.complete().states),
                 len(result.states), kind))


def command_demo():
    """Show Algorithm 2 colouring the associated graph, step by step."""
    automaton = ends_with_ab()
    print(automaton.describe())
    print("")
    minimizer = DFAMinimizer(automaton)
    print("Starting colours (B = different, W = same, G = not decided yet):")
    states = list(automaton.states)
    for p in states:
        row = []
        for q in states:
            if q < p:
                row.append("  ")
            else:
                row.append({"black": "B ", "white": "W ", "grey": "G "}[
                    minimizer.colour_of(p, q)])
        print("   %d  %s" % (p, "".join(row)))
    print("")
    minimizer.minimize()
    print("Iterations of the main loop:")
    for number, entry in enumerate(minimizer.log, 1):
        p, q = entry["pair"]
        verdict = "same" if entry["equivalent"] else "different"
        print("   %2d. pair <%d,%d> is %-9s  black pairs %3d -> %3d"
              % (number, p, q, verdict, entry["black_before"], entry["black_after"]))
    print("")
    print("Classes of states that can be merged:")
    block_of = minimizer.block_of()
    groups = {}
    for state, block in block_of.items():
        groups.setdefault(block, []).append(state)
    for block in sorted(groups):
        print("   {%s}" % ", ".join(str(s) for s in sorted(groups[block])))
    print("")
    print("Result: %d states instead of %d"
          % (len(minimizer.result().states), len(automaton.states)))
    print(minimizer.result().describe())


def command_run(path):
    with open(path) as handle:
        automaton = parse_automaton(handle.read(), name=path.split("/")[-1])
    print(automaton.describe())
    started = time.perf_counter()
    result, minimizer = minimise_any(automaton)
    elapsed = (time.perf_counter() - started) * 1000
    print("")
    print(result.describe())
    print("")
    print("States: %d -> %d" % (len(automaton.states), len(result.states)))
    for key, value in minimizer.statistics().items():
        print("  %-14s %s" % (key, value))
    print("  %-14s %.2f ms" % ("time", elapsed))


def command_counterexample(n):
    """The family of Sect. 3.1: Algorithm 1 slows down, Algorithm 2 does not."""
    automaton = counterexample(n)
    print(automaton.name)
    print("  states   %d  (6n + 1 with n = %d)" % (len(automaton.states), n))
    print("")
    started = time.perf_counter()
    old = AlmeidaMinimizer(automaton)
    old_result = old.minimize()
    old_time = (time.perf_counter() - started) * 1000
    started = time.perf_counter()
    new = DFAMinimizer(automaton)
    new_result = new.minimize()
    new_time = (time.perf_counter() - started) * 1000
    print("%-22s %10s %10s %12s" % ("", "EQUIV calls", "time", "states"))
    print("%-22s %10d %9.2f ms %12d"
          % ("Algorithm 1", old.equiv_calls, old_time, len(old_result.states)))
    print("%-22s %10d %9.2f ms %12d"
          % ("Algorithm 2", new.equiv_calls, new_time, len(new_result.states)))
    print("")
    print("Both answers agree: %s" % (len(old_result.states) == len(new_result.states)))


def command_signature(path):
    with open(path) as handle:
        automaton = parse_automaton(handle.read(), name=path.split("/")[-1])
    print("Signature of every state (the smallest word it accepts):")
    words = sigma_l_words(automaton)
    for state in automaton.states:
        word = words[state]
        print("   %d  %s" % (state, "(accepts nothing)" if word is None
                             else '"%s"' % (word if word else "empty word")))
    print("")
    print("Classes of the signature:")
    bucket_of = sigma_l_partition(automaton)
    groups = {}
    for state, bucket in bucket_of.items():
        groups.setdefault(bucket, []).append(state)
    for bucket in sorted(groups):
        print("   {%s}" % ", ".join(str(s) for s in sorted(groups[bucket])))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        argv = ["examples"]
    command, rest = argv[0], argv[1:]
    if command == "examples":
        command_examples()
    elif command == "demo":
        command_demo()
    elif command == "run" and rest:
        command_run(rest[0])
    elif command == "counterexample" and rest:
        command_counterexample(int(rest[0]))
    elif command == "signature" and rest:
        command_signature(rest[0])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
