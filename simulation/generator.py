from __future__ import annotations
from collections import deque
from itertools import product
from core.models import Grammar, fmt_symbols

def derive_all(g: Grammar, max_len: int) -> dict:
    g.validate()
    if not isinstance(max_len, int) or isinstance(max_len, bool) or max_len < 0:
        raise ValueError("max_len phải là số nguyên không âm.")
    start = (g.start,)
    parent, queue, found = {start: None}, deque([start]), {}
    cap = max_len + len(g.variables) + 3
    while queue:
        form = queue.popleft()
        idx = next((i for i, s in enumerate(form) if s in g.variables), None)
        if idx is None:
            w = "".join(form)
            found.setdefault(w, form)
            continue
        for p in g.productions:
            if p.lhs != (form[idx],):
                continue
            new = form[:idx] + p.rhs + form[idx + 1:]
            terms = sum(1 for s in new if s not in g.variables)
            if terms > max_len or len(new) > cap or new in parent:
                continue
            parent[new] = (form, p)
            queue.append(new)
    result = {}
    for w, form in found.items():
        chain, cur = [], form
        while cur is not None:
            chain.append(fmt_symbols(cur))
            cur = parent[cur][0] if parent[cur] else None
        result[w] = list(reversed(chain))
    return result

def language_up_to(g: Grammar, max_len: int) -> list:
    return sorted(derive_all(g, max_len), key=lambda s: (len(s), s))


def sigma_star(alphabet, max_len: int):
    if not isinstance(max_len, int) or isinstance(max_len, bool) or max_len < 0:
        raise ValueError("max_len phải là số nguyên không âm.")
    syms = sorted(alphabet)
    for n in range(max_len + 1):
        for tup in product(syms, repeat=n):
            yield "".join(tup)

def format_derivation(forms: list) -> str:
    return " ⇒ ".join(forms)
