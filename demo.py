"""Demo tổng hợp các chức năng chính còn được giữ lại."""
from __future__ import annotations

import verification.examples as ex
from analysis.language_analysis import equivalent, is_empty_graph, is_empty_theorem, is_infinite_graph, is_infinite_theorem
from verification.cross_checks import run_all
from conversion.fa_to_grammar import fa_to_left_linear, fa_to_right_linear
from simulation.generator import derive_all, language_up_to, sigma_star
from core.grammar_parser import classify, describe_kind, parse_grammar
from conversion.grammar_to_nfa import NotRegularGrammar, grammar_to_nfa
from conversion.nfa_to_dfa import to_dfa
from simulation.simulator import accepts, format_trace, simulate


def head(title: str) -> None:
    print("\n" + "=" * 72 + f"\n{title}\n" + "=" * 72)


def run_demo(key: str = "ab_plus", k: int = 6) -> None:
    example = ex.BY_KEY[key]
    head(f"ĐỌC VÀ PHÂN LOẠI VĂN PHẠM\n{example.title}")
    grammar = parse_grammar(example.text)
    print(grammar.to_text())
    print(f"V={sorted(grammar.variables)}  T={sorted(grammar.terminals)}  S={grammar.start}")
    kind, reasons = classify(grammar)
    print("Loại:", describe_kind(kind))
    for reason in reasons:
        print("  -", reason)
    if kind == "not-regular":
        print("Văn phạm không phải loại 3 nên không thể chuyển sang FA.")
        return

    head("CHUẨN HÓA VÀ CHUYỂN GRAMMAR → NFA")
    nfa, info = grammar_to_nfa(grammar)
    print(info.normalized.to_text())
    print("\nCác bước chuyển đổi:")
    for line in info.log:
        print("  •", line)
    print("\n" + nfa.describe() + "\n" + nfa.to_table())

    head("MÔ PHỎNG CHUỖI")
    words = language_up_to(grammar, 4)
    samples = (words[:2] + ["", "ba", "abbb"]) if words else ["", "a"]
    for word in samples:
        try:
            print(format_trace(simulate(nfa, word), word))
        except ValueError as err:
            print(f"Chuỗi {word!r}: {err}")

    head("ĐỐI CHIẾU VĂN PHẠM VỚI NFA")
    derived = derive_all(grammar, k)
    words_to_check = list(sigma_star(grammar.terminals, k))
    mismatches = [word for word in words_to_check if (word in derived) != accepts(nfa, word)]
    print(f"Đã đối chiếu {len(words_to_check)} chuỗi; văn phạm sinh {len(derived)} chuỗi.")
    print("Kết quả:", "khớp trong phạm vi kiểm tra" if not mismatches else f"lệch tại {mismatches[:10]}")

    head("CHUYỂN NFA → DFA")
    dfa = to_dfa(nfa)
    print(dfa.describe() + "\n" + dfa.to_table())

    head("CHUYỂN FA → VĂN PHẠM")
    print("Tuyến tính phải:\n" + fa_to_right_linear(nfa).to_text())
    print("\nTuyến tính trái:\n" + fa_to_left_linear(nfa).to_text())

    head("PHÂN TÍCH NGÔN NGỮ")
    print(f"Rỗng: đồ thị={is_empty_graph(nfa)}, theo định lý={is_empty_theorem(nfa)}")
    print(f"Vô hạn: đồ thị={is_infinite_graph(nfa)}, theo định lý={is_infinite_theorem(nfa)}")
    for right_key, left_key in ex.SAME_LANGUAGE_PAIRS:
        right = grammar_to_nfa(parse_grammar(ex.BY_KEY[right_key].text))[0]
        left = grammar_to_nfa(parse_grammar(ex.BY_KEY[left_key].text))[0]
        ok, word, _ = equivalent(right, left)
        print(f"{right_key} ≡ {left_key}: {ok}" + (f"; phản chứng={word!r}" if not ok else ""))

    head("TỔNG KẾT KIỂM THỬ")
    run_all(k, verbose=False)


if __name__ == "__main__":
    run_demo()
