from dataclasses import dataclass

from analysis.language_analysis import language_properties, shortest_difference
from conversion.fa_to_grammar import fa_to_left_linear, fa_to_right_linear
from conversion.grammar_to_nfa import NotRegularGrammar, grammar_to_nfa
from conversion.nfa_to_dfa import complete_dfa
from core.models import EPS
from simulation.generator import derive_all, sigma_star
from simulation.simulator import accepts, simulate
from ui.logic import convert, grammar_text
from verification.examples import EXAMPLES, INVALID_EXAMPLES


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


def check_example(example, max_length):
    result = convert(example.grammar)
    nfa, dfa = result.nfa, result.dfa
    completed = complete_dfa(dfa)
    derived = derive_all(result.grammar, max_length)
    if result.info.kind != example.kind:
        return False, "Phân loại văn phạm sai."
    if language_properties(completed) != (not example.accepted, example.finite):
        return False, "Sai kết quả rỗng hoặc hữu hạn."
    if any(completed.step(state, symbol) is None for state in completed.states
           for symbol in completed.alphabet):
        return False, "DFA đầy đủ còn thiếu cạnh."
    for word, expected in [(word, True) for word in example.accepted] + [
            (word, False) for word in example.rejected]:
        actual = accepts(nfa, word)
        if actual != expected:
            return False, f"Sai kết quả tại chuỗi {word or EPS}."
        if set(word) <= nfa.alphabet:
            run = simulate(nfa, word)
            if run.accepted != expected or len(run.steps) != len(word) + 1:
                return False, f"Sai dấu vết tại chuỗi {word or EPS}."
            if expected and (run.path is None or
                             "".join(symbol for _, symbol, _ in run.path if symbol != EPS) != word):
                return False, f"Sai đường đi chấp nhận tại chuỗi {word or EPS}."
    count = 0
    for word in sigma_star(nfa.alphabet, max_length):
        count += 1
        expected = word in derived
        if any(accepts(machine, word) != expected for machine in (nfa, dfa, completed)):
            return False, f"Dẫn xuất và ôtômát bất đồng tại chuỗi {word or EPS}."
    for name, machine in (("DFA", dfa), ("DFA đầy đủ", completed)):
        if shortest_difference(nfa, machine) is not None:
            return False, f"{name} nhận ngôn ngữ khác NFA."
    for convert_back in (fa_to_right_linear, fa_to_left_linear):
        grammar = convert_back(nfa)
        round_trip, _ = grammar_to_nfa(grammar)
        reparsed = convert(grammar_text(grammar))
        if any(shortest_difference(nfa, machine) is not None
               for machine in (round_trip, reparsed.nfa)):
            return False, "Chuyển FA về văn phạm làm thay đổi ngôn ngữ."
    return True, f"Đối chiếu {count} chuỗi; chuyển đổi hai chiều giữ nguyên ngôn ngữ."


def check_invalid(source, expected_message):
    try:
        convert(source)
    except (ValueError, NotRegularGrammar) as error:
        return expected_message in str(error), str(error)
    return False, "Đầu vào sai được chấp nhận."


def check_pair(first, second, expected):
    witness = shortest_difference(convert(first).dfa, convert(second).dfa)
    detail = "Tương đương" if witness is None else f"Phản ví dụ ngắn nhất {''.join(witness) or EPS}"
    return witness == expected, detail


def run_checks(max_length=4):
    results = []

    def record(name, test, *args):
        try:
            passed, detail = test(*args)
        except Exception as error:
            passed, detail = False, f"{type(error).__name__} · {error}"
        results.append(Check(name, passed, detail))

    for example in EXAMPLES:
        record(example.title, check_example, example, max_length)
    for name, source, expected in INVALID_EXAMPLES:
        record(name, check_invalid, source, expected)
    record("Hai văn phạm cùng ngôn ngữ", check_pair, "S → aS | ε", "A → A a | ε", None)
    record("Phản ví dụ ε", check_pair, "S → ε", "S → a", ())
    record("So sánh trên hợp bảng chữ cái", check_pair, "S → a", "S → b", ("a",))
    return results


def format_checks(results):
    passed = sum(result.passed for result in results)
    lines = [f"{passed}/{len(results)} nhóm kiểm thử đạt\n"]
    for result in results:
        lines.append(f"{'ĐẠT' if result.passed else 'LỖI'}   ·   {result.name}\n{result.detail}\n")
    return "\n".join(lines)


def main():
    results = run_checks()
    print(format_checks(results))
    return int(not all(result.passed for result in results))


if __name__ == "__main__":
    raise SystemExit(main())
