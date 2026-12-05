from core.models import Automaton


def trace(automaton: Automaton, word: str) -> list[set[str]]:
    """Return the active states before scanning and after each symbol."""
    states = automaton.eps_closure({automaton.start})
    steps = [states]
    for symbol in word:
        states = automaton.eps_closure(automaton.move(states, symbol))
        steps.append(states)
    return steps
