"""Section 6 of the paper: signatures of states.

A signature is a cheap label we compute for every state before minimising.  Two
states that can be merged must have the same signature, so pairs with different
signatures can be coloured BLACK straight away and never looked at again.

The paper's simple signature sigma_l is:

    l*(p)     the length of the shortest word accepted from p (infinity if none)
    L*(p)     the shortest words accepted from p
    sigma_l   the lexicographically smallest word of L*(p)

So every state is labelled with the smallest word it accepts, in the order:
shorter first, then alphabetically.  Two states that accept the same language
accept the same words, so they get the same label: sigma_l is a signature.

Algorithm 5 computes the partition of the states by sigma_l in time proportional
to the size of the automaton, without ever writing the words down.  The idea is
that sigma_l(p) = x . sigma_l(p') for the smallest x that leads to a state one
step closer to a final state (Corollary 1).  So we only need, for each state,
the first symbol of its label and the bucket of the state that symbol leads to.

The paper writes Algorithm 5 for a deterministic automaton with one final state
and says it generalises to several final states.  The generalisation is small:
all final states get the empty word, so they start in one bucket together.
"""


def distances(automaton):
    """l*(p) for every state: shortest distance to a final state, or None."""
    backwards = {state: set() for state in automaton.states}
    for (state, symbol), targets in automaton.transitions.items():
        for target in targets:
            backwards[target].add(state)

    dist = {state: None for state in automaton.states}
    queue = []
    for state in automaton.states:
        if state in automaton.final:
            dist[state] = 0
            queue.append(state)
    head = 0
    while head < len(queue):
        state = queue[head]
        head += 1
        for previous in backwards[state]:
            if dist[previous] is None:
                dist[previous] = dist[state] + 1
                queue.append(previous)
    return dist


def first_symbols(automaton, dist):
    """The first symbol of sigma_l(p) for every state with a finite distance.

    For a final state the answer is the empty word, written as None here.
    """
    succ = {state: None for state in automaton.states}
    for state in automaton.states:
        if dist[state] is None or dist[state] == 0:
            continue
        for symbol in sorted(automaton.alphabet):
            target = automaton.single_successor(state, symbol)
            if dist[target] is not None and dist[target] + 1 == dist[state]:
                succ[state] = symbol
                break
    return succ


def sigma_l_partition(automaton):
    """Algorithm 5: the classes of the relation =sigma_l.

    Returns a dict state -> bucket number.  Two states get the same number
    exactly when they have the same signature.
    """
    if not automaton.is_deterministic():
        raise ValueError("Algorithm 5 is written for deterministic automata")
    automaton = automaton.complete()
    dist = distances(automaton)
    succ = first_symbols(automaton, dist)

    # bucket 1 is the class of the final states, whose signature is the empty word
    buckets = [set(state for state in automaton.states if dist[state] == 0)]
    bucket_of = {state: 1 for state in buckets[0]}

    def signature_key(state):
        """SIG(p) = <first symbol, bucket of the successor>, plus the distance.

        The distance is not part of SIG in the paper: states are only compared
        inside an interval of states at the same distance.  Sorting by distance
        first does exactly that, and it is easier to read.
        """
        symbol = succ[state]
        target = automaton.single_successor(state, symbol)
        return (dist[state], symbol, bucket_of[target])

    # states are inspected distance by distance: 1, 2, 3, ... and infinity last
    finite = [state for state in automaton.states if dist[state] is not None]
    finite.sort(key=lambda state: dist[state])
    index = 0
    while index < len(finite) and dist[finite[index]] == 0:
        index += 1                       # skip the final states, already in bucket 1
    next_bucket = 2
    while index < len(finite):
        end = index
        while end + 1 < len(finite) and dist[finite[end + 1]] == dist[finite[index]]:
            end += 1
        interval = sorted(finite[index:end + 1], key=signature_key)
        current = None
        for state in interval:
            key = signature_key(state)
            if key != current:
                if current is not None:
                    next_bucket += 1
                current = key
            bucket_of[state] = next_bucket
        next_bucket += 1
        index = end + 1

    unreachable = [state for state in automaton.states if dist[state] is None]
    if unreachable:
        for state in unreachable:
            bucket_of[state] = next_bucket
    return bucket_of


def sigma_l_words(automaton):
    """The signature itself, as a word, for reading and for the tests.

    Returns a dict state -> the lexicographically smallest shortest accepted
    word, or None when the state accepts nothing.
    """
    automaton = automaton.complete()
    dist = distances(automaton)
    succ = first_symbols(automaton, dist)
    words = {}

    def word_of(state, seen):
        if dist[state] is None:
            return None
        if dist[state] == 0:
            return ""
        if state in seen:                 # cannot happen: distance always drops
            raise RuntimeError("cycle in the signature recursion")
        symbol = succ[state]
        target = automaton.single_successor(state, symbol)
        return symbol + word_of(target, seen | {state})

    for state in automaton.states:
        words[state] = word_of(state, set())
    return words
