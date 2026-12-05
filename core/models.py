from dataclasses import dataclass


EPS = "ε"


def fmt_symbols(symbols):
    return " ".join(symbols) or EPS


@dataclass(frozen=True)
class Production:
    lhs: tuple[str, ...]
    rhs: tuple[str, ...]

    def __str__(self):
        return f"{fmt_symbols(self.lhs)} → {fmt_symbols(self.rhs)}"


@dataclass
class Grammar:
    variables: set[str]
    terminals: set[str]
    productions: list[Production]
    start: str


@dataclass
class Automaton:
    states: set[str]
    alphabet: set[str]
    delta: dict[tuple[str, str], set[str]]
    start: str
    accepting: set[str]

    def add_transition(self, source, symbol, target):
        self.states.update((source, target))
        if symbol != EPS:
            self.alphabet.add(symbol)
        self.delta.setdefault((source, symbol), set()).add(target)

    def move(self, states, symbol):
        return {target for state in states
                for target in self.delta.get((state, symbol), ())}

    def eps_closure(self, states):
        closure = set(states)
        pending = list(closure)
        while pending:
            for target in self.delta.get((pending.pop(), EPS), ()):
                if target not in closure:
                    pending.append(target)
                    closure.add(target)
        return closure

    def step(self, state, symbol):
        return next(iter(self.delta.get((state, symbol), ())), None)

    def is_deterministic(self):
        return all(symbol != EPS and len(targets) <= 1
                   for (_, symbol), targets in self.delta.items())

    def copy(self):
        return Automaton(set(self.states), set(self.alphabet),
                         {key: set(targets) for key, targets in self.delta.items()},
                         self.start, set(self.accepting))
