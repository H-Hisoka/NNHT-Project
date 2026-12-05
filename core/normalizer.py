from core.models import Grammar, Production


def reverse_grammar(grammar: Grammar) -> Grammar:
    productions = [Production(rule.lhs, rule.rhs[::-1])
                   for rule in grammar.productions]
    return Grammar(set(grammar.variables), set(grammar.terminals),
                   productions, grammar.start)


def normalize_right_linear(grammar: Grammar) -> tuple[Grammar, list[str]]:
    variables = set(grammar.variables)
    productions = []
    log = []
    index = 1
    for rule in grammar.productions:
        lhs = rule.lhs
        rhs = rule.rhs
        replacements = []
        while len(rhs) > 2 or (len(rhs) == 2 and rhs[1] not in variables):
            while f"Q{index}" in variables:
                index += 1
            variable = f"Q{index}"
            variables.add(variable)
            replacements.append(Production(lhs, (rhs[0], variable)))
            lhs, rhs = (variable,), rhs[1:]
        replacements.append(Production(lhs, rhs))
        productions.extend(replacements)
        if len(replacements) > 1:
            log.append(f"Tách {rule} thành " + ", ".join(map(str, replacements)))
    return Grammar(variables, set(grammar.terminals), productions, grammar.start), log
