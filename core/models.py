from __future__ import annotations
from dataclasses import dataclass
EPS = "ε"

def fmt_symbols(symbols) -> str:
    if not symbols:
        return EPS
    if all(len(s) == 1 for s in symbols):
        return "".join(symbols)
    return " ".join(symbols)

# ---------------------------------------------------------------- Grammar
@dataclass(frozen=True)
class Production:
    lhs: tuple
    rhs: tuple

    def __str__(self) -> str:
        return f"{fmt_symbols(self.lhs)} → {fmt_symbols(self.rhs)}"


@dataclass
class Grammar:
    variables: set
    terminals: set
    productions: list
    start: str

    def rules_of(self, var: str) -> list:
        return [p for p in self.productions if p.lhs == (var,)]

    def to_text(self) -> str:
        order, groups = [], {}
        for p in self.productions:
            if p.lhs not in groups:
                groups[p.lhs] = []
                order.append(p.lhs)
            groups[p.lhs].append(fmt_symbols(p.rhs))
        return "\n".join(f"{fmt_symbols(l)} → {' | '.join(groups[l])}" for l in order)
    def validate(self) -> None:
        """Kiểm tra tính nhất quán của Q, Σ, q0, F và hàm chuyển δ."""
        if not self.states:
            raise ValueError("Automaton phải có ít nhất một trạng thái.")
        if EPS in self.alphabet:
            raise ValueError("ε là nhãn chuyển đặc biệt, không được nằm trong bảng chữ cái Σ.")
        if self.start not in self.states:
            raise ValueError(f"Trạng thái đầu '{self.start}' không thuộc Q.")
        unknown_finals = self.accepting - self.states
        if unknown_finals:
            raise ValueError("Trạng thái kết thúc không thuộc Q: "
                             + ", ".join(sorted(unknown_finals, key=str)))
        for (source, symbol), targets in self.delta.items():
            if source not in self.states:
                raise ValueError(f"Trạng thái nguồn '{source}' không thuộc Q.")
            if symbol != EPS and symbol not in self.alphabet:
                raise ValueError(f"Ký hiệu '{symbol}' trong δ không thuộc Σ.")
            if not targets:
                raise ValueError(f"δ({source}, {symbol}) không được là tập rỗng.")
            unknown_targets = set(targets) - self.states
            if unknown_targets:
                raise ValueError("Trạng thái đích không thuộc Q: "
                                 + ", ".join(sorted(unknown_targets, key=str)))

# -------------------------------------------------------------- Automaton
@dataclass
class Automaton:
    states: set
    alphabet: set
    delta: dict
    start: str
    accepting: set

    # ---- xây dựng
    def add_transition(self, p: str, a: str, q: str) -> None:
        self.delta.setdefault((p, a), set()).add(q)
        self.states.add(p)
        self.states.add(q)
        if a != EPS:
            self.alphabet.add(a)

    def copy(self) -> "Automaton":
        return Automaton(set(self.states), set(self.alphabet),
                         {k: set(v) for k, v in self.delta.items()},
                         self.start, set(self.accepting))
    def validate(self) -> None:
            """Kiểm tra tính nhất quán của Q, Σ, q0, F và hàm chuyển δ."""
            if not self.states:
                raise ValueError("Automaton phải có ít nhất một trạng thái.")
            if EPS in self.alphabet:
                raise ValueError("ε là nhãn chuyển đặc biệt, không được nằm trong bảng chữ cái Σ.")
            if self.start not in self.states:
                raise ValueError(f"Trạng thái đầu '{self.start}' không thuộc Q.")
            unknown_finals = self.accepting - self.states
            if unknown_finals:
                raise ValueError("Trạng thái kết thúc không thuộc Q: "
                                 + ", ".join(sorted(unknown_finals, key=str)))
            for (source, symbol), targets in self.delta.items():
                if source not in self.states:
                    raise ValueError(f"Trạng thái nguồn '{source}' không thuộc Q.")
                if symbol != EPS and symbol not in self.alphabet:
                    raise ValueError(f"Ký hiệu '{symbol}' trong δ không thuộc Σ.")
                if not targets:
                    raise ValueError(f"δ({source}, {symbol}) không được là tập rỗng.")
                unknown_targets = set(targets) - self.states
                if unknown_targets:
                    raise ValueError("Trạng thái đích không thuộc Q: "
                                     + ", ".join(sorted(unknown_targets, key=str)))
    

    # ---- hàm chuyển
    def step(self, q: str, a: str):
            """Hàm chuyển DFA. Với NFA nhiều đích, phải dùng move()."""
            targets = self.delta.get((q, a), set())
            if len(targets) > 1:
                raise ValueError(
                    f"δ({q}, {a}) có nhiều trạng thái đích; đây là NFA, hãy dùng move()."
                )
            return next(iter(targets)) if targets else None

    def move(self, S, a: str) -> set:
        out = set()
        for q in S:
            out |= self.delta.get((q, a), set())
        return out

    def eps_closure(self, S) -> set:
        closure, stack = set(S), list(S)
        while stack:
            q = stack.pop()
            for r in self.delta.get((q, EPS), ()):
                if r not in closure:
                    closure.add(r)
                    stack.append(r)
        return closure

    def has_epsilon(self) -> bool:
        return any(a == EPS for (_, a) in self.delta)

    def is_deterministic(self) -> bool:
        return (not self.has_epsilon()) and all(len(v) <= 1 for v in self.delta.values())

    # ---- hiển thị
    def ordered_states(self) -> list:
        return [self.start] + sorted(self.states - {self.start}, key=str)

    def transitions(self) -> list:
        return sorted(((p, a, q) for (p, a), qs in self.delta.items() for q in qs),
                      key=lambda t: (str(t[0]), t[1], str(t[2])))

    def describe(self) -> str:
        lines = [f"Q  = {{{', '.join(self.ordered_states())}}}",
                 f"Σ  = {{{', '.join(sorted(self.alphabet))}}}",
                 f"q0 = {self.start}",
                 f"F  = {{{', '.join(sorted(self.accepting, key=str))}}}",
                 "δ:"]
        for p, a, q in self.transitions():
            lines.append(f"   {p} --{a}--> {q}")
        return "\n".join(lines)

    def to_table(self) -> str:
        syms = sorted(self.alphabet) + ([EPS] if self.has_epsilon() else [])

        def label(s):
            return ("→" if s == self.start else " ") + ("*" if s in self.accepting else " ") + s

        rows = [["δ"] + syms]
        for s in self.ordered_states():
            row = [label(s)]
            for a in syms:
                t = self.delta.get((s, a))
                row.append("-" if not t else (next(iter(t)) if len(t) == 1
                                              else "{" + ",".join(sorted(t, key=str)) + "}"))
            rows.append(row)
        widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
        out = [" | ".join(c.ljust(w) for c, w in zip(r, widths)) for r in rows]
        out.insert(1, "-+-".join("-" * w for w in widths))
        return "\n".join(out) + "\n(→ trạng thái đầu, * trạng thái chấp nhận)"

    def to_dot(self, name: str = "FA") -> str:
        lines = [f"digraph {name} {{", "  rankdir=LR;", '  __start [shape=point];']
        for s in self.ordered_states():
            shape = "doublecircle" if s in self.accepting else "circle"
            lines.append(f'  "{s}" [shape={shape}];')
        lines.append(f'  __start -> "{self.start}";')
        merged = {}
        for p, a, q in self.transitions():
            merged.setdefault((p, q), []).append(a)
        for (p, q), labs in merged.items():
            lines.append(f'  "{p}" -> "{q}" [label="{",".join(sorted(labs))}"];')
        lines.append("}")
        return "\n".join(lines)