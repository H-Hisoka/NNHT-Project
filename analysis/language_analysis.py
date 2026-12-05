from collections import defaultdict, deque

from conversion.nfa_to_dfa import to_dfa
from core.models import Automaton


def _reachable(start, edges):
    seen = set(start)
    pending = list(seen)
    while pending:
        for state in edges[pending.pop()] - seen:
            seen.add(state)
            pending.append(state)
    return seen


def language_properties(automaton: Automaton) -> tuple[bool, bool]:
    """Return (empty, finite). Only cycles on a successful path matter."""
    dfa = to_dfa(automaton)
    forward, reverse = defaultdict(set), defaultdict(set)
    for (source, _), targets in dfa.delta.items():
        forward[source].update(targets)
        for target in targets:
            reverse[target].add(source)
    useful = _reachable({dfa.start}, forward) & _reachable(dfa.accepting, reverse)
    if not useful:
        return True, True

    incoming = {state: len(reverse[state] & useful) for state in useful}
    pending = deque(state for state in useful if incoming[state] == 0)
    removed = 0
    while pending:
        removed += 1
        for target in forward[pending.popleft()] & useful:
            incoming[target] -= 1
            if incoming[target] == 0:
                pending.append(target)
    return False, removed == len(useful)


def shortest_difference(first: Automaton, second: Automaton) -> tuple[str, ...] | None:
    """Return a shortest distinguishing word, or None for equivalent automata."""
    left, right = to_dfa(first), to_dfa(second)
    alphabet = sorted(left.alphabet | right.alphabet)
    start = (left.start, right.start)
    pending = deque([start])
    parent = {start: None}
    while pending:
        pair = pending.popleft()
        a, b = pair
        if (a in left.accepting) != (b in right.accepting):
            word = []
            while parent[pair] is not None:
                pair, symbol = parent[pair]
                word.append(symbol)
            return tuple(reversed(word))
        for symbol in alphabet:
            target = (left.step(a, symbol), right.step(b, symbol))
            if target not in parent:
                parent[target] = pair, symbol
                pending.append(target)
    return None
