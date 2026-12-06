"""Điểm chạy chính cho đồ án Finite Automaton và Grammar."""
from __future__ import annotations

import argparse
import sys

import verification.examples as ex
from analysis.language_analysis import equivalent, is_empty_graph, is_empty_theorem, is_infinite_graph, is_infinite_theorem
from verification.cross_checks import run_all
from demo import run_demo
from conversion.fa_to_grammar import fa_to_left_linear, fa_to_right_linear
from simulation.generator import derive_all, format_derivation, language_up_to, sigma_star
from core.grammar_parser import GrammarError, classify, describe_kind, parse_grammar
from conversion.grammar_to_nfa import NotRegularGrammar, grammar_to_nfa
from conversion.nfa_to_dfa import to_dfa
from simulation.simulator import accepts, format_trace, simulate

MENU = """
================ FINITE AUTOMATON & GRAMMAR ================
 1. Chọn ví dụ có sẵn / nhập văn phạm
 2. Phân loại và chuẩn hóa văn phạm
 3. Hiển thị Grammar → NFA
 4. Mô phỏng một chuỗi
 5. Đối chứng văn phạm với NFA
 6. Chuyển NFA → DFA
 7. Chuyển FA → Grammar (phải / trái)
 8. Phân tích rỗng, vô hạn và tương đương
 9. Chạy bộ kiểm thử
10. Chạy demo tổng hợp
 0. Thoát
"""


class Session:
    def __init__(self):
        self.grammar = None
        self.nfa = None
        self.label = ""
        self.load_example("ab_plus")

    def load_text(self, text: str, label: str):
        g = parse_grammar(text)
        self.grammar, self.label = g, label
        try:
            self.nfa = grammar_to_nfa(g)[0]
        except NotRegularGrammar as err:
            self.nfa = None
            print("Văn phạm không phải loại 3, không thể chuyển sang FA:")
            for reason in err.reasons:
                print("  -", reason)

    def load_example(self, key: str):
        self.load_text(ex.BY_KEY[key].text, ex.BY_KEY[key].title)

    def need_nfa(self) -> bool:
        if self.nfa is None:
            print("Chưa có NFA. Hãy chọn hoặc nhập một văn phạm chính quy.")
            return False
        return True


def ask_int(prompt: str, default: int) -> int:
    value = input(f"{prompt} [{default}]: ").strip()
    return int(value) if value.isdigit() else default


def do_choose(s: Session):
    print("  0. Nhập văn phạm mới (mỗi dòng 'A -> aB | b | ε', kết thúc bằng dòng trống)")
    for i, example in enumerate(ex.EXAMPLES, 1):
        print(f"  {i:>2}. {example.title:<42} {example.note[:60]}")
    n = ask_int("Chọn", 1)
    if n == 0:
        lines = []
        while True:
            line = input("  > ")
            if not line.strip():
                break
            lines.append(line)
        s.load_text("\n".join(lines), "văn phạm nhập tay")
    else:
        s.load_example(ex.EXAMPLES[min(max(n, 1), len(ex.EXAMPLES)) - 1].key)
    print("Văn phạm hiện tại:\n" + s.grammar.to_text())


def do_classify(s: Session):
    kind, reasons = classify(s.grammar)
    print("Loại:", describe_kind(kind))
    for reason in reasons:
        print("  -", reason)
    if kind != "not-regular":
        _, info = grammar_to_nfa(s.grammar)
        print("\nVăn phạm sau chuẩn hóa:\n" + info.normalized.to_text())
        print("\nNhật ký chuyển đổi:\n  " + "\n  ".join(info.log))


def do_nfa(s: Session):
    if s.need_nfa():
        print(s.nfa.describe() + "\n\n" + s.nfa.to_table() + "\n\n" + s.nfa.to_dot())


def do_simulate(s: Session):
    if s.need_nfa():
        word = input("Nhập chuỗi (để trống = ε): ").strip()
        try:
            print(format_trace(simulate(s.nfa, word), word))
        except ValueError as err:
            print("Lỗi:", err)


def do_compare(s: Session):
    if not s.need_nfa():
        return
    k = ask_int("Độ dài tối đa k", 6)
    derived = derive_all(s.grammar, k)
    for word in language_up_to(s.grammar, k)[:15]:
        print(f"  {word or 'ε':<8}: {format_derivation(derived[word])}")
    words = list(sigma_star(s.grammar.terminals, k))
    mismatches = [word for word in words if (word in derived) != accepts(s.nfa, word)]
    print(f"Đã so sánh {len(words)} chuỗi; văn phạm sinh {len(derived)} chuỗi => "
          + ("khớp trong phạm vi kiểm tra" if not mismatches else f"lệch tại {mismatches[:10]}"))


def do_dfa(s: Session):
    if s.need_nfa():
        dfa = to_dfa(s.nfa)
        print(dfa.describe() + "\n\n" + dfa.to_table())


def do_fa_to_grammar(s: Session):
    if s.need_nfa():
        print("Văn phạm tuyến tính phải:\n" + fa_to_right_linear(s.nfa).to_text())
        print("\nVăn phạm tuyến tính trái:\n" + fa_to_left_linear(s.nfa).to_text())


def do_analysis(s: Session):
    if not s.need_nfa():
        return
    print(f"Rỗng: đồ thị={is_empty_graph(s.nfa)}, theo định lý={is_empty_theorem(s.nfa)}")
    print(f"Vô hạn: đồ thị={is_infinite_graph(s.nfa)}, theo định lý={is_infinite_theorem(s.nfa)}")
    if input("So sánh tương đương với ví dụ khác? (y/n) ").strip().lower() == "y":
        examples = [e for e in ex.REGULAR if e.key != "ab_plus"]
        for i, example in enumerate(examples, 1):
            print(f"  {i}. {example.title}")
        index = ask_int("Chọn ví dụ", 1)
        chosen = examples[min(max(index, 1), len(examples)) - 1]
        other = grammar_to_nfa(parse_grammar(chosen.text))[0]
        ok, word, who = equivalent(s.nfa, other)
        print("Tương đương" if ok else
              f"Không tương đương; chuỗi phản chứng ngắn nhất {word!r} (chỉ L{1 if who == 'a' else 2} chấp nhận)")


ACTIONS = {
    "1": do_choose, "2": do_classify, "3": do_nfa, "4": do_simulate,
    "5": do_compare, "6": do_dfa, "7": do_fa_to_grammar, "8": do_analysis,
    "9": lambda s: run_all(ask_int("Độ dài tối đa k", 6)),
    "10": lambda s: run_demo(),
}


def menu():
    session = Session()
    while True:
        print(MENU)
        print(f"Văn phạm hiện tại: {session.label}")
        try:
            choice = input("Chọn chức năng: ").strip()
        except EOFError:
            return
        if choice == "0":
            return
        action = ACTIONS.get(choice)
        if action is None:
            print("Lựa chọn không hợp lệ.")
            continue
        try:
            action(session)
        except (GrammarError, ValueError) as err:
            print("Lỗi:", err)


def main():
    parser = argparse.ArgumentParser(description="Đồ án Finite Automaton và Grammar")
    parser.add_argument("--demo", action="store_true", help="chạy demo tổng hợp")
    parser.add_argument("--checks", action="store_true", help="chạy bộ kiểm thử các chức năng còn lại")
    parser.add_argument("--gui", action="store_true", help="mở giao diện Tkinter")
    parser.add_argument("--menu", action="store_true", help="dùng menu dòng lệnh")
    parser.add_argument("--example", default="ab_plus", help="khóa ví dụ cho --demo")
    parser.add_argument("-k", type=int, default=6, help="độ dài tối đa khi đối chứng")
    args = parser.parse_args()
    if args.demo:
        run_demo(args.example, args.k)
    elif args.checks:
        sys.exit(0 if run_all(args.k) else 1)
    elif args.menu:
        menu()
    else:
        try:
            from ui.app import main as gui_main
        except ImportError as err:
            if args.gui:
                sys.exit(f"Không mở được giao diện ({err}). Linux: sudo apt install python3-tk")
            print(f"Không mở được giao diện ({err}); chuyển sang menu dòng lệnh.")
            menu()
        else:
            gui_main()


if __name__ == "__main__":
    main()
