"""Minimization of finite state automata by partition aggregation.

This is an implementation of

    C. Bianchini, A. Policriti, B. Riccardi, R. Romanello,
    "Incremental NFA minimization",
    Theoretical Computer Science 1004 (2024) 114621,
    DOI 10.1016/j.tcs.2024.114621

The four algorithms of the paper live in four modules:

    almeida.py    Algorithm 1   the earlier algorithm by Almeida et al. (baseline)
    dfa.py        Algorithm 2   minimization of deterministic automata
    nfa.py        Algorithms 3 and 4   minimization of nondeterministic automata
    signature.py  Algorithm 5   the signature sigma_l of a state

automaton.py holds the automaton itself, examples.py the small automata used by
the demos and the tests, cli.py the command line interface.
"""

from .automaton import NFA, dfa_from_table, nfa_from_edges, parse_automaton
from .almeida import AlmeidaMinimizer
from .dfa import DFAMinimizer
from .nfa import NFAMinimizer
from .signature import sigma_l_partition, sigma_l_words

__all__ = [
    "NFA", "dfa_from_table", "nfa_from_edges", "parse_automaton",
    "AlmeidaMinimizer", "DFAMinimizer", "NFAMinimizer",
    "sigma_l_partition", "sigma_l_words",
]
