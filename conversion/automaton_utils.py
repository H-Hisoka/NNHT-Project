from core.models import EPS, Automaton


def reverse_automaton(a: Automaton) -> Automaton:
    a.validate()
    new_start = "s_rev"
    while new_start in a.states:
        new_start += "'"
    res = Automaton(set(a.states) | {new_start}, set(a.alphabet), {}, new_start, {a.start})
    for (p, symbol), targets in a.delta.items():
        for q in targets:
            res.add_transition(q, symbol, p)
    for final in a.accepting:
        res.add_transition(new_start, EPS, final)
    return res
