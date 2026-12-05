from dataclasses import dataclass


@dataclass(frozen=True)
class Example:
    title: str
    grammar: str
    accepted: tuple[str, ...]
    rejected: tuple[str, ...]
    kind: str
    finite: bool


EXAMPLES = (
    Example("Kết thúc bằng ab", "S → aS | bS | aA\nA → b",
            ("ab", "aab", "bab", "abab"), ("", "a", "ba", "aba"),
            "right-linear", False),
    Example("Tuyến tính trái · a*b", "S → A b\nA → A a | ε",
            ("b", "ab", "aaab"), ("", "a", "ba", "bb"),
            "left-linear", False),
    Example("Luật đơn vị và ε", "S → A | ε\nA → S | 0A | 0",
            ("", "0", "000"), ("1", "01"), "right-linear", False),
    Example("Tập hữu hạn · {ε, ab, ba}", "S → ε | ab | ba",
            ("", "ab", "ba"), ("a", "b", "abab"), "both", True),
    Example("Ngôn ngữ rỗng", "S → aS | A\nA → A",
            (), ("", "a", "aa"), "right-linear", True),
)


INVALID_EXAMPLES = (
    ("Thiếu mũi tên", "S aS", "Dòng 1"),
    ("Vế phải trống", "S → a |", "vế phải trống"),
    ("ε đi cùng ký hiệu", "S → aε", "ε phải đứng riêng"),
    ("Trộn trái và phải", "S → aS | S b", "trộn luật"),
    ("Hai biến ở vế phải", "S → AS\nA → a", "một đầu"),
)
