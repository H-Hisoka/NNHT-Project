import re

from core.models import EPS, Grammar, Production


VARIABLE = r"[A-Z][0-9]*'*"
TOKEN = re.compile(VARIABLE + r"|\S")
ARROW = re.compile(r"->|→")


def parse_grammar(text: str) -> Grammar:
    productions = []
    variables = set()
    terminals = set()
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        parts = ARROW.split(line)
        if len(parts) != 2 or not re.fullmatch(VARIABLE, parts[0].strip()):
            raise ValueError(f"Dòng {number} cần có dạng S → aS | ε.")
        lhs = parts[0].strip()
        variables.add(lhs)
        for alternative in parts[1].split("|"):
            alternative = alternative.strip()
            if not alternative:
                raise ValueError(f"Dòng {number} có vế phải trống. Dùng ε cho chuỗi rỗng.")
            rhs = () if alternative == EPS else tuple(TOKEN.findall(alternative))
            if any(symbol in {EPS, "<", ">", "→", "'"} for symbol in rhs):
                raise ValueError(f"Dòng {number} có ký hiệu không hợp lệ. ε phải đứng riêng.")
            for symbol in rhs:
                if re.fullmatch(VARIABLE, symbol):
                    variables.add(symbol)
                else:
                    terminals.add(symbol)
            productions.append(Production((lhs,), rhs))
    if not productions:
        raise ValueError("Hãy nhập ít nhất một luật sinh.")
    return Grammar(variables, terminals, productions, productions[0].lhs[0])


def classify(grammar: Grammar) -> tuple[str, list[str]]:
    directions = set()
    for production in grammar.productions:
        if len(production.lhs) != 1 or production.lhs[0] not in grammar.variables:
            return "not-regular", [f"Vế trái phải là một biến. Luật: {production}."]
        positions = [index for index, symbol in enumerate(production.rhs)
                     if symbol in grammar.variables]
        if not positions or len(production.rhs) == 1:
            continue
        if len(positions) > 1 or positions[0] not in (0, len(production.rhs) - 1):
            return "not-regular", [f"Biến phải đứng ở một đầu của vế phải. Luật: {production}."]
        directions.add("left-linear" if positions[0] == 0 else "right-linear")
    if len(directions) > 1:
        return "not-regular", ["Văn phạm trộn luật tuyến tính trái và tuyến tính phải."]
    return next(iter(directions), "both"), []
