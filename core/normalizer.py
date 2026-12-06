from __future__ import annotations
from core.models import Grammar, Production

def normalize_right_linear(g: Grammar) -> tuple[Grammar, list]:
    """Đưa văn phạm tuyến tính phải về dạng A→aB, A→a hoặc A→ε."""
    g.validate()
    for production in g.productions:
        if len(production.lhs) != 1 or production.lhs[0] not in g.variables:
            raise ValueError(f"Không thể chuẩn hóa luật có vế trái không phải một biến: {production}")
        if any(symbol in g.variables for symbol in production.rhs[:-1]):
            raise ValueError(f"Văn phạm không tuyến tính phải tại luật: {production}")

    log, used, new_vars, out = [], set(g.variables), set(g.variables), []

    def fresh(base: str) -> str:
        k = 1
        while f"{base}_{k}" in used:
            k += 1
        name = f"{base}_{k}"
        used.add(name)
        new_vars.add(name)
        return name

    for p in g.productions:
        A, rhs = p.lhs[0], p.rhs
        B = rhs[-1] if rhs and rhs[-1] in g.variables else None
        w = rhs[:-1] if B else rhs
        if len(w) <= 1:
            out.append(p)
            continue
        cur, made = A, []
        for idx, a in enumerate(w):
            if idx == len(w) - 1:
                new = Production((cur,), (a,) + ((B,) if B else ()))
            else:
                nxt = fresh(A)
                new = Production((cur,), (a, nxt))
                cur = nxt
            out.append(new)
            made.append(str(new))
        log.append(f"Tách '{p}' thành: " + "; ".join(made))
    seen, uniq = set(), []
    for p in out:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    return Grammar(new_vars, set(g.terminals), uniq, g.start), log



def reverse_grammar(g: Grammar) -> Grammar:
    g.validate()
    for production in g.productions:
        if len(production.lhs) != 1 or production.lhs[0] not in g.variables:
            raise ValueError(f"Không thể đảo luật có vế trái không phải một biến: {production}")
        if any(symbol in g.variables for symbol in production.rhs[1:]):
            raise ValueError(f"Văn phạm không tuyến tính trái tại luật: {production}")
    prods = []
    for p in g.productions:
        rhs = p.rhs
        if rhs and rhs[0] in g.variables:
            prods.append(Production(p.lhs, tuple(reversed(rhs[1:])) + (rhs[0],)))
        else:
            prods.append(Production(p.lhs, tuple(reversed(rhs))))
    return Grammar(set(g.variables), set(g.terminals), prods, g.start)