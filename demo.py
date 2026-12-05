from core.models import EPS
from simulation.simulator import format_trace, simulate
from ui.logic import conversion_steps, convert, generation_text
from verification.cross_checks import format_checks, run_checks
from verification.examples import EXAMPLES


def main():
    example = EXAMPLES[0]
    result = convert(example.grammar)
    print(f"Ví dụ · {example.title}\n{example.grammar}\n")
    print(conversion_steps(result))
    print("\nMô phỏng\n")
    for word in (example.accepted[1], example.rejected[2]):
        print(format_trace(simulate(result.nfa, word), word), end="\n\n")
    print(generation_text(result.grammar, 3))
    print(f"\n{EPS} biểu diễn chuỗi rỗng.\n")
    results = run_checks()
    print(format_checks(results))
    return int(not all(check.passed for check in results))


if __name__ == "__main__":
    raise SystemExit(main())
