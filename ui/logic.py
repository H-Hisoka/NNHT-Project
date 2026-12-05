from dataclasses import dataclass

from conversion.fa_to_grammar import fa_to_left_linear, fa_to_right_linear
from conversion.grammar_to_nfa import ConversionInfo, grammar_to_nfa
from conversion.nfa_to_dfa import complete_dfa, to_dfa
from core.grammar_parser import parse_grammar
from core.models import EPS, Automaton, Grammar, fmt_symbols
from simulation.generator import derive_all, format_derivation


KIND_LABELS = {
    "right-linear": "Tuyến tính phải",
    "left-linear": "Tuyến tính trái",
    "both": "Tuyến tính trái và phải",
}


@dataclass
class Conversion:
    grammar: Grammar
    nfa: Automaton
    dfa: Automaton
    info: ConversionInfo

    def automaton(self, name: str) -> Automaton:
        if name == "NFA":
            return self.nfa
        if name == "DFA đầy đủ":
            return complete_dfa(self.dfa)
        return self.dfa


def convert(text: str) -> Conversion:
    grammar = parse_grammar(text)
    nfa, info = grammar_to_nfa(grammar)
    return Conversion(grammar, nfa, to_dfa(nfa), info)


def grammar_text(grammar: Grammar) -> str:
    alternatives = {}
    for production in grammar.productions:
        alternatives.setdefault(production.lhs[0], []).append(fmt_symbols(production.rhs))
    # A unit loop keeps the start variable explicit when it has no outgoing rules.
    alternatives.setdefault(grammar.start, [grammar.start])
    variables = sorted(alternatives, key=lambda variable: (variable != grammar.start, variable))
    return "\n".join(f"{lhs} → {' | '.join(alternatives[lhs])}" for lhs in variables)


def reverse_conversion_text(automaton: Automaton) -> str:
    sections = []
    for title, grammar in (("Tuyến tính phải", fa_to_right_linear(automaton)),
                           ("Tuyến tính trái", fa_to_left_linear(automaton))):
        body = grammar_text(grammar)
        sections.append(f"{title}   ·   Biến đầu {grammar.start}\n{body}")
    return "\n\n".join(sections)


def conversion_steps(result: Conversion) -> str:
    info = result.info
    normalized = grammar_text(info.normalized)
    return (
        f"{KIND_LABELS[info.kind]}\n\n"
        f"Luật sau chuẩn hóa dùng để chuyển đổi\n{normalized}\n\n"
        "Văn phạm → NFA\n" + "\n".join(info.log) +
        "\n\nNFA → DFA\n"
        "Mỗi trạng thái DFA biểu diễn một tập trạng thái NFA. "
        "Sau mỗi ký hiệu, lấy bao đóng ε của tập đích. "
        f"Kết quả có {len(result.dfa.states)} trạng thái. "
        "Chọn DFA đầy đủ để bổ sung trạng thái chết khi cần."
    )


def generation_text(grammar: Grammar, length_text: str) -> str:
    try:
        max_length = int(length_text)
    except ValueError:
        raise ValueError("Độ dài phải là số nguyên không âm.") from None
    if not 0 <= max_length <= 12:
        raise ValueError("Nhập độ dài từ 0 đến 12.")
    # Bound the number of candidate words before starting a synchronous derivation.
    alphabet_size = len(grammar.terminals)
    if sum(alphabet_size ** length for length in range(max_length + 1)) > 10000:
        raise ValueError("Có quá nhiều chuỗi ứng viên cho bảng chữ cái này. Hãy giảm độ dài.")
    derived = derive_all(grammar, max_length)
    if not derived:
        return f"Không có chuỗi nào có độ dài ≤ {max_length}."
    lines = [f"{len(derived)} chuỗi có độ dài ≤ {max_length}\n"]
    for word in sorted(derived, key=lambda value: (len(value), value)):
        lines.append(f"{word or EPS}   ·   {format_derivation(derived[word])}")
    return "\n".join(lines)
