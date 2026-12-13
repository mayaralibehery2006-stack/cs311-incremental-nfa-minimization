"""The experiments behind the results in the README and in the slides.

    python3 -m benchmarks.benchmark

Every table is measured here and written to benchmarks/results.json, so the
numbers quoted in the README can always be traced back to a run.

The four experiments:

    1. the family of automata of Sect. 3.1: Algorithm 1 against Algorithm 2
    2. random deterministic automata of growing size
    3. random nondeterministic automata
    4. the signature of Sect. 6 used as a preprocessing step
"""

import json
import random
import time

from minimization.almeida import AlmeidaMinimizer
from minimization.dfa import DFAMinimizer
from minimization.examples import (counterexample, duplicate_states,
                                   random_dfa, random_nfa)
from minimization.nfa import NFAMinimizer
from minimization.signature import sigma_l_partition


def timed(function, *arguments):
    """Run a function and return (result, milliseconds)."""
    started = time.perf_counter()
    result = function(*arguments)
    return result, (time.perf_counter() - started) * 1000.0


def best_of(runs, function, *arguments):
    """The best of a few runs: the smallest time, not the lucky one."""
    times = []
    result = None
    for _ in range(runs):
        result, milliseconds = timed(function, *arguments)
        times.append(milliseconds)
    return result, min(times)


# ----------------------------------------------------------------------
# Table 1: the counterexample family of Sect. 3.1
# ----------------------------------------------------------------------
def counterexample_table(sizes=(2, 3, 4, 5, 6, 8, 10, 12)):
    rows = []
    for n in sizes:
        automaton = counterexample(n)

        def run_old():
            minimizer = AlmeidaMinimizer(automaton)
            return minimizer, minimizer.minimize()

        def run_new():
            minimizer = DFAMinimizer(automaton)
            return minimizer, minimizer.minimize()

        (old, old_result), old_ms = best_of(1, run_old)
        (new, new_result), new_ms = best_of(3, run_new)
        rows.append({
            "n": n,
            "states": len(automaton.states),
            "states_after": len(new_result.states),
            "almeida_calls": old.equiv_calls,
            "almeida_ms": old_ms,
            "new_calls": new.equiv_calls,
            "new_ms": new_ms,
        })
    return rows


# ----------------------------------------------------------------------
# Table 2: random deterministic automata, growing size
# ----------------------------------------------------------------------
def deterministic_table(sizes=(8, 12, 16, 20, 24, 32, 48), seed=1):
    rng = random.Random(seed)
    rows = []
    for states in sizes:
        automaton = random_dfa(rng, states=states)

        def run():
            minimizer = DFAMinimizer(automaton)
            return minimizer, minimizer.minimize()

        (minimizer, result), milliseconds = best_of(3, run)
        rows.append({
            "states": states,
            "pairs": states * states,
            "states_after": len(result.states),
            "equiv_calls": minimizer.equiv_calls,
            "milliseconds": milliseconds,
        })
    return rows


# ----------------------------------------------------------------------
# Table 3: random nondeterministic automata
# ----------------------------------------------------------------------
def nondeterministic_table(sizes=(4, 6, 8, 10, 12), degree=2, seed=2):
    rng = random.Random(seed)
    rows = []
    for states in sizes:
        automaton = random_nfa(rng, states=states, degree=degree)

        def run():
            minimizer = NFAMinimizer(automaton)
            return minimizer, minimizer.minimize()

        (minimizer, result), milliseconds = best_of(3, run)
        rows.append({
            "states": len(minimizer.automaton.states),
            "degree": degree,
            "states_after": len(result.states),
            "equiv_calls": minimizer.equiv_calls,
            "milliseconds": milliseconds,
        })
    return rows


# ----------------------------------------------------------------------
# Table 3b: nondeterministic automata glued together from copies
# ----------------------------------------------------------------------
def nondeterministic_copies_table(seed=4):
    """Several copies of one NFA: minimisation must fold them back."""
    rng = random.Random(seed)
    rows = []
    for base_states in (3, 4, 5):
        for copies in (2, 3, 4):
            base = random_nfa(rng, states=base_states, degree=2)
            automaton = duplicate_states(base, copies)

            def run():
                minimizer = NFAMinimizer(automaton)
                return minimizer, minimizer.minimize()

            (minimizer, result), milliseconds = best_of(3, run)
            rows.append({
                "base_states": base_states,
                "copies": copies,
                "states": len(automaton.states),
                "states_after": len(result.states),
                "milliseconds": milliseconds,
            })
    return rows


# ----------------------------------------------------------------------
# Table 4: the signature as a preprocessing step
# ----------------------------------------------------------------------
def signature_table(seed=3):
    rng = random.Random(seed)
    cases = [("T4 (Sect. 3.1)", counterexample(4)),
             ("T6 (Sect. 3.1)", counterexample(6)),
             ("4 copies of a 4-state DFA", duplicate_states(random_dfa(rng, states=4), 4)),
             ("random DFA, 16 states", random_dfa(rng, states=16)),
             ("random DFA, 24 states", random_dfa(rng, states=24))]
    rows = []
    for name, automaton in cases:
        plain = DFAMinimizer(automaton)
        plain.minimize()
        signature = sigma_l_partition(automaton)
        signed = DFAMinimizer(automaton, signature=signature)
        signed.minimize()
        rows.append({
            "automaton": name,
            "states": len(automaton.states),
            "signature_classes": len(set(signature.values())),
            "calls_without": plain.equiv_calls,
            "calls_with": signed.equiv_calls,
        })
    return rows


def main():
    results = {}
    started = time.perf_counter()

    print("Table 1. The family of Sect. 3.1: Algorithm 1 against Algorithm 2")
    print("-" * 78)
    results["counterexample"] = counterexample_table()
    print("%4s %8s %8s %14s %12s %10s" %
          ("n", "states", "after", "Alg 1 calls", "Alg 1 time", "Alg 2 calls"))
    for row in results["counterexample"]:
        print("%4d %8d %8d %14d %9.2f ms %10d"
              % (row["n"], row["states"], row["states_after"],
                 row["almeida_calls"], row["almeida_ms"], row["new_calls"]))

    print("")
    print("Table 2. Random deterministic automata")
    print("-" * 78)
    results["deterministic"] = deterministic_table()
    print("%8s %8s %8s %14s %12s" %
          ("states", "pairs", "after", "EQUIV calls", "time"))
    for row in results["deterministic"]:
        print("%8d %8d %8d %14d %9.2f ms"
              % (row["states"], row["pairs"], row["states_after"],
                 row["equiv_calls"], row["milliseconds"]))

    print("")
    print("Table 3. Random nondeterministic automata (degree 2)")
    print("-" * 78)
    results["nondeterministic"] = nondeterministic_table()
    print("%8s %8s %14s %12s" % ("states", "after", "EQUIV calls", "time"))
    for row in results["nondeterministic"]:
        print("%8d %8d %14d %9.2f ms"
              % (row["states"], row["states_after"], row["equiv_calls"],
                 row["milliseconds"]))

    print("")
    print("Table 3b. Several copies of the same NFA")
    print("-" * 78)
    results["nondeterministic_copies"] = nondeterministic_copies_table()
    print("%8s %8s %10s %8s %12s" %
          ("base", "copies", "states", "after", "time"))
    for row in results["nondeterministic_copies"]:
        print("%8d %8d %10d %8d %9.2f ms"
              % (row["base_states"], row["copies"], row["states"],
                 row["states_after"], row["milliseconds"]))

    print("")
    print("Table 4. The signature of Sect. 6 as a preprocessing step")
    print("-" * 78)
    results["signature"] = signature_table()
    print("%-28s %8s %8s %12s %10s" %
          ("automaton", "states", "classes", "calls", "with sign."))
    for row in results["signature"]:
        print("%-28s %8d %8d %12d %10d"
              % (row["automaton"], row["states"], row["signature_classes"],
                 row["calls_without"], row["calls_with"]))

    results["total_ms"] = (time.perf_counter() - started) * 1000.0
    with open("benchmarks/results.json", "w") as handle:
        json.dump(results, handle, indent=2)
    print("")
    print("Saved to benchmarks/results.json (%.1f seconds)"
          % (results["total_ms"] / 1000.0))


if __name__ == "__main__":
    main()
