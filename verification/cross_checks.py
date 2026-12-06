"""Bộ kiểm tra các chức năng còn được giữ lại trong đồ án.

Các nhóm kiểm tra: A (Grammar/NFA), B (NFA/DFA), C (FA/Grammar),
F (rỗng/vô hạn), G (tương đương), J (từ chối văn phạm không chính quy).
"""
from __future__ import annotations

import sys

import verification.examples as ex
from analysis.language_analysis import equivalent, is_empty_graph, is_empty_theorem, is_infinite_graph, is_infinite_theorem
from conversion.fa_to_grammar import fa_to_left_linear, fa_to_right_linear
from simulation.generator import derive_all, sigma_star
from core.grammar_parser import parse_grammar
from conversion.grammar_to_nfa import NotRegularGrammar, grammar_to_nfa
from conversion.nfa_to_dfa import to_dfa
from simulation.simulator import accepts

K_DEFAULT = 6


def _nfa(key):
    g = parse_grammar(ex.BY_KEY[key].text)
    return g, grammar_to_nfa(g)[0]


def _first_diff(words, f, h):
    for w in words:
        if f(w) != h(w):
            return w
    return None


def check_A(k):
    out = []
    for e in ex.REGULAR:
        g, nfa = _nfa(e.key)
        derived = set(derive_all(g, k))
        bad = _first_diff(sigma_star(g.terminals, k), lambda w: w in derived, lambda w: accepts(nfa, w))
        out.append((e.key, bad is None, f"|L(G)∩Σ^≤{k}|={len(derived)}" if bad is None else f"khác nhau ở {bad!r}"))
    return out


def check_B(k):
    out = []
    for e in ex.REGULAR:
        g, nfa = _nfa(e.key)
        dfa = to_dfa(nfa)
        bad = _first_diff(sigma_star(g.terminals, k), lambda w: accepts(nfa, w), lambda w: accepts(dfa, w))
        out.append((e.key, bad is None, f"NFA {len(nfa.states)} -> DFA {len(dfa.states)} trạng thái"
                    if bad is None else f"khác nhau ở {bad!r}"))
    return out


def check_C(k):
    out = []
    for e in ex.REGULAR:
        g, nfa = _nfa(e.key)
        base = set(derive_all(g, k))
        gr, gl = fa_to_right_linear(nfa), fa_to_left_linear(nfa)
        ok_r, ok_l = set(derive_all(gr, k)) == base, set(derive_all(gl, k)) == base
        out.append((e.key, ok_r and ok_l, f"phải:{'ok' if ok_r else 'LỖI'}, trái:{'ok' if ok_l else 'LỖI'}"))
    return out


def check_F(k):
    out = []
    for e in ex.REGULAR:
        _, nfa = _nfa(e.key)
        er, et = is_empty_graph(nfa), is_empty_theorem(nfa)
        ir, it = is_infinite_graph(nfa), is_infinite_theorem(nfa)
        out.append((e.key, er == et and ir == it,
                    f"rỗng={er}/{et}, vô hạn={ir}/{it} (đồ thị/định lý)"))
    # ngôn ngữ hữu hạn và ngôn ngữ rỗng để thử cả hai nhánh
    fin = grammar_to_nfa(parse_grammar("S -> aA | b\nA -> b"))[0]
    emp = grammar_to_nfa(parse_grammar("S -> aS"))[0]
    for name, a, want_empty, want_inf in (("hữu hạn {b,ab}", fin, False, False), ("rỗng S→aS", emp, True, False)):
        er, et, ir, it = is_empty_graph(a), is_empty_theorem(a), is_infinite_graph(a), is_infinite_theorem(a)
        out.append((name, er == et == want_empty and ir == it == want_inf, f"rỗng={er}/{et}, vô hạn={ir}/{it}"))
    return out


def check_G(k):
    out = []
    for kr, kl in ex.SAME_LANGUAGE_PAIRS:
        ok, w, who = equivalent(_nfa(kr)[1], _nfa(kl)[1])
        out.append((f"{kr} ≡ {kl}", ok, "tương đương" if ok else f"khác ở {w!r}"))
    for e in ex.RIGHT_LINEAR:               # FA -> văn phạm TRÁI -> NFA phải tương đương với NFA gốc
        _, nfa = _nfa(e.key)
        back = grammar_to_nfa(fa_to_left_linear(nfa))[0]
        ok, w, _ = equivalent(nfa, back)
        out.append((f"{e.key} ≡ (FA→trái→NFA)", ok, "tương đương" if ok else f"khác ở {w!r}"))
    # phản ví dụ: hai ngôn ngữ khác nhau phải bị phát hiện
    ok, w, who = equivalent(_nfa("ab_plus")[1], _nfa("a_plus_b_plus")[1])
    out.append(("ab+ ≢ a+b+ (phát hiện)", (not ok) and w == "aab", f"chuỗi phản chứng ngắn nhất: {w!r}"))
    return out


def check_J(k):
    out = []
    for e in ex.REJECTED:
        try:
            grammar_to_nfa(parse_grammar(e.text))
            out.append((e.key, False, "lẽ ra phải bị từ chối"))
        except NotRegularGrammar as err:
            out.append((e.key, True, err.reasons[0][:70]))
    return out



CHECKS = [
    ("A", "Văn phạm sinh được ⇔ NFA chấp nhận", check_A),
    ("B", "NFA ≡ DFA", check_B),
    ("C", "Grammar → NFA → Grammar' (phải, trái)", check_C),
    ("F", "Rỗng/vô hạn: đồ thị vs định lý", check_F),
    ("G", "Tương đương văn phạm trái/phải", check_G),
    ("J", "Từ chối văn phạm không phải loại 3", check_J),
]


def run_all(k: int = K_DEFAULT, only: str | None = None, verbose: bool = True) -> bool:
    total, failed = 0, 0
    for cid, title, fn in CHECKS:
        if only and cid != only.upper():
            continue
        results = fn(k)
        n_ok = sum(1 for _, ok, _ in results if ok)
        total += len(results)
        failed += len(results) - n_ok
        print(f"\n[{cid}] {title}   ({n_ok}/{len(results)} đạt)")
        for name, ok, detail in results:
            if verbose or not ok:
                print(f"    {'✔' if ok else '✘'} {name:<34} {detail}")
    print(f"\nTỔNG KẾT: {total - failed}/{total} phép kiểm tra đạt" + ("" if not failed else f", {failed} LỖI"))
    return failed == 0


if __name__ == "__main__":
    sys.exit(0 if run_all(int(sys.argv[1]) if len(sys.argv) > 1 else K_DEFAULT) else 1)
