from conversion.fa_to_grammar import fa_to_left_linear, fa_to_right_linear
from conversion.grammar_to_nfa import grammar_to_nfa
from conversion.nfa_to_dfa import to_dfa
from core.grammar_parser import parse_grammar
from core.models import EPS


EXAMPLES = {
    "Kết thúc bằng ab": "S → aS | bS | aA\nA → b",
    "Tuyến tính trái": "S → A b\nA → A a | ε",
    "Chuỗi rỗng và ký tự 0": "S → A | ε\nA → 0A | 0",
}

KIND_LABELS = {
    "right-linear": "Tuyến tính phải",
    "left-linear": "Tuyến tính trái",
    "both": "Tuyến tính trái và phải",
}


def convert(text):
    nfa, info = grammar_to_nfa(parse_grammar(text))
    return nfa, to_dfa(nfa), info


def transition_rows(automaton):
    for (source, symbol), targets in sorted(automaton.delta.items()):
        for target in sorted(targets):
            yield source, symbol, target


def grammar_text(automaton):
    sections = []
    for title, grammar in (("Tuyến tính phải", fa_to_right_linear(automaton)),
                           ("Tuyến tính trái", fa_to_left_linear(automaton))):
        alternatives = {}
        for production in grammar.productions:
            alternatives.setdefault(production.lhs[0], []).append(
                " ".join(production.rhs) or EPS)
        lines = [f"{lhs} → {' | '.join(parts)}"
                 for lhs, parts in alternatives.items()]
        sections.append(f"{title} · Biến đầu {grammar.start}\n" +
                        ("\n".join(lines) or "Không có luật sinh."))
    return "\n\n".join(sections)
