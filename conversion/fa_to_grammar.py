from __future__ import annotations
import string
from conversion.automaton_utils import reverse_automaton
from core.models import EPS, Automaton, Grammar, Production

def _names(aut: Automaton) -> dict:
    others = sorted(aut.states - {aut.start}, key=str)
    mp = {aut.start: "S"}
    pool = [c for c in string.ascii_uppercase if c != "S"]
    if len(others) <= len(pool):
        mp.update(dict(zip(others, pool)))
    else:
        mp.update({s: f"Q{i}" for i, s in enumerate(others, 1)})
    return mp

def fa_to_right_linear(aut: Automaton) -> Grammar:
    aut.validate()
    mp = _names(aut)
    prods = []
    for (p, a), qs in aut.delta.items():
        for q in qs:
            prods.append(Production((mp[p],), (mp[q],) if a == EPS else (a, mp[q])))
    for f in aut.accepting:
        prods.append(Production((mp[f],), ()))
    prods.sort(key=lambda r: (r.lhs[0] != "S", r.lhs[0], r.rhs))
    return Grammar(set(mp.values()), set(aut.alphabet), prods, "S")


def fa_to_left_linear(aut: Automaton) -> Grammar:
    g = fa_to_right_linear(reverse_automaton(aut))      # sinh L^R, tuyến tính phải
    prods = []
    for p in g.productions:
        rhs = p.rhs
        if rhs and rhs[-1] in g.variables:
            prods.append(Production(p.lhs, (rhs[-1],) + tuple(reversed(rhs[:-1]))))
        else:
            prods.append(Production(p.lhs, tuple(reversed(rhs))))
    return Grammar(set(g.variables), set(g.terminals), prods, g.start)