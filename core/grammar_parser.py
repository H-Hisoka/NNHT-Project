from __future__ import annotations
import re
from core.models import Grammar, Production, fmt_symbols

ARROW = re.compile(r"->|→")
EPS_WORDS = {"ε", "λ", "eps", "epsilon"}


class GrammarError(Exception):
    """Lỗi cú pháp khi đọc văn phạm."""

def _tokenize(text: str) -> list:
    tokens, i = [], 0
    while i < len(text):
        c = text[i]
        if c.isspace():
            i += 1
        elif c == "<":
            j = text.find(">", i)
            if j == -1:
                raise GrammarError(f"Thiếu dấu '>' trong {text!r}")
            name = text[i + 1:j].strip()
            if not name:
                raise GrammarError("Tên ký hiệu trong <> không được để trống.")
            tokens.append((name, True))
            i = j + 1
        else:
            tokens.append((c, c.isupper()))
            i += 1
    return tokens

def parse_grammar(text: str, start: str | None = None) -> Grammar:
    prods, variables, terminals = [], set(), set()
    first_lhs = None
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#")[0].strip()
        if not line:
            continue
        m = ARROW.search(line)
        if not m:
            raise GrammarError(f"Dòng {no}: thiếu '->' hoặc '→': {raw!r}")
        lhs_tokens = _tokenize(line[:m.start()])
        if not lhs_tokens:
            raise GrammarError(f"Dòng {no}: vế trái rỗng")
        if not any(is_var for _, is_var in lhs_tokens):
            raise GrammarError(f"Dòng {no}: vế trái phải chứa ít nhất một biến")
        for alt in line[m.end():].split("|"):
            alt = alt.strip()
            if not alt:
                raise GrammarError(
                    f"Dòng {no}: nhánh vế phải rỗng; hãy ghi ε nếu muốn biểu diễn chuỗi rỗng."
                )
            rhs_tokens = [] if alt in EPS_WORDS else _tokenize(alt)
            if any(symbol in {"ε", "λ"} for symbol, _ in rhs_tokens):
                raise GrammarError(
                    f"Dòng {no}: ε/λ phải đứng riêng một nhánh, không được ghép với ký hiệu khác."
                )
            lhs = tuple(s for s, _ in lhs_tokens)
            rhs = tuple(s for s, _ in rhs_tokens)
            for s, is_var in lhs_tokens + rhs_tokens:
                (variables if is_var else terminals).add(s)
            prods.append(Production(lhs, rhs))
        if first_lhs is None:
            first_lhs = next(s for s, v in lhs_tokens if v)
    if not prods:
        raise GrammarError("Văn phạm rỗng")
    if start is None:
        start = "S" if "S" in variables else first_lhs
    if start not in variables:
        raise GrammarError(f"Biến bắt đầu '{start}' không xuất hiện trong tập biến V.")
    # loại luật trùng, giữ thứ tự
    seen, uniq = set(), []
    for p in prods:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    grammar = Grammar(variables, terminals, uniq, start)
    try:
        grammar.validate()
    except ValueError as err:
        raise GrammarError(str(err)) from err
    return grammar


# ------------------------------------------------------------- phân loại
def _right_form(p: Production, variables) -> bool:
    return not any(s in variables for s in p.rhs[:-1])

def _left_form(p: Production, variables) -> bool:
    return not any(s in variables for s in p.rhs[1:])

def classify(g: Grammar) -> tuple[str, list]:
    g.validate()
    reasons, right_bad, left_bad = [], [], []
    structural = False
    for p in g.productions:
        if len(p.lhs) != 1 or p.lhs[0] not in g.variables:
            structural = True
            reasons.append(f"Luật '{p}': vế trái không phải một biến đơn "
                           f"(không phải văn phạm loại 2/3 theo Chomsky)")
            continue
        r_ok, l_ok = _right_form(p, g.variables), _left_form(p, g.variables)
        if not r_ok:
            right_bad.append(p)
        if not l_ok:
            left_bad.append(p)
        if not r_ok and not l_ok:
            structural = True
            nvars = sum(1 for s in p.rhs if s in g.variables)
            why = (f"vế phải có {nvars} biến" if nvars >= 2 else "biến nằm giữa chuỗi")
            reasons.append(f"Luật '{p}': {why}, không có dạng A→wB, A→Bw hay A→w")
    if structural:
        return "not-regular", reasons
    if not right_bad and not left_bad:
        return "both", []
    if not right_bad:
        return "right-linear", []
    if not left_bad:
        return "left-linear", []
    reasons.append("Văn phạm trộn lẫn tuyến tính phải ("
                   + ", ".join(str(p) for p in left_bad[:3])
                   + ") và tuyến tính trái ("
                   + ", ".join(str(p) for p in right_bad[:3])
                   + "): theo định nghĩa chương 4 không phải văn phạm chính quy")
    return "not-regular", reasons

def describe_kind(kind: str) -> str:
    return {"right-linear": "tuyến tính phải (loại 3 - chính quy)",
            "left-linear": "tuyến tính trái (loại 3 - chính quy)",
            "both": "chính quy (mọi luật dạng A → w)",
            "not-regular": "KHÔNG phải văn phạm chính quy"}[kind]