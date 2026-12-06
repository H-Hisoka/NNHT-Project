from __future__ import annotations
from collections import deque
from core.models import Automaton

def subset_name(S) -> str:
    return "{" + ",".join(sorted(S, key=str)) + "}"


def to_dfa(nfa: Automaton) -> Automaton:
    nfa.validate()
    if nfa.is_deterministic():
        return nfa.copy()
    start_set = frozenset(nfa.eps_closure({nfa.start}))
    # Tránh trùng tên khi trạng thái gốc chứa dấu phẩy/dấu ngoặc.
    name_to_subset = {}

    def name_of(states):
        base = subset_name(states)
        candidate, suffix = base, 1
        while candidate in name_to_subset and name_to_subset[candidate] != states:
            candidate = f"{base}#{suffix}"
            suffix += 1
        name_to_subset[candidate] = states
        return candidate

    start_name = name_of(start_set)
    dfa = Automaton({start_name}, set(nfa.alphabet), {}, start_name, set())
    queue, seen = deque([start_set]), {start_set}
    while queue:
        S = queue.popleft()
        name = name_of(S)
        if S & nfa.accepting:
            dfa.accepting.add(name)
        for a in sorted(nfa.alphabet):
            T = frozenset(nfa.eps_closure(nfa.move(S, a)))
            if not T:
                continue
            dfa.add_transition(name, a, name_of(T))
            if T not in seen:
                seen.add(T)
                queue.append(T)
    return dfa

def complete_dfa(dfa: Automaton, alphabet=None) -> Automaton:
    """Hoàn chỉnh DFA bằng trạng thái bẫy trên toàn bộ alphabet yêu cầu."""
    dfa.validate()
    if not dfa.is_deterministic():
        raise ValueError("complete_dfa chỉ nhận DFA; hãy gọi to_dfa() trước.")
    alpha = set(dfa.alphabet) | set(alphabet or ())
    res = dfa.copy()
    res.alphabet = alpha
    trap = "∅"
    while trap in res.states:
        trap += "'"
    need = False
    for s in list(res.states):
        for a in alpha:
            if res.step(s, a) is None:
                res.add_transition(s, a, trap)
                need = True
    if need:
        for a in alpha:
            res.add_transition(trap, a, trap)
    return res
