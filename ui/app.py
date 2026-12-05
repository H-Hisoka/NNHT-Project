import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

from conversion.grammar_to_nfa import NotRegularGrammar
from core.models import EPS
from simulation.simulator import trace
from ui.logic import EXAMPLES, KIND_LABELS, convert, grammar_text, transition_rows


BACKGROUND = "#edf2f0"
PAPER = "#ffffff"
INK = "#172f2a"
MUTED = "#4c625b"
GREEN = "#16604d"
ERROR = "#a12a34"
BORDER = "#d5e0db"
FONT = "Segoe UI"
MONO = ("Consolas", 11)


class Workbench:
    def __init__(self, root):
        self.root = root
        self.nfa = None
        self.root.title("Văn phạm & Ôtômát")
        self.root.geometry("1050x700")
        self.root.minsize(860, 650)
        self.root.configure(bg=BACKGROUND)
        self.configure_styles()
        self.build()
        self.load_example()
        self.run_conversion()
        self.run_test()
        self.root.bind("<Control-Return>", lambda _event: self.run_conversion())

    def configure_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(".", font=(FONT, 10), foreground=INK)
        style.configure("TButton", padding=(12, 7))
        style.configure("Accent.TButton", background=GREEN, foreground=PAPER,
                        bordercolor=GREEN, padding=(16, 8))
        style.map("Accent.TButton", background=[("active", "#20765e")])
        style.configure("TNotebook", background=PAPER, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(13, 7), background=BACKGROUND)
        style.map("TNotebook.Tab", background=[("selected", "#dcece5")])
        style.configure("Treeview", rowheight=28, background=PAPER,
                        fieldbackground=PAPER, bordercolor=BORDER)
        style.configure("Treeview.Heading", background=BACKGROUND,
                        font=(FONT, 10, "bold"), padding=6)

    def label(self, parent, text, *, size=10, tone=INK, bold=False, bg=PAPER):
        return tk.Label(parent, text=text, bg=bg, fg=tone, anchor="w",
                        justify="left", font=(FONT, size, "bold" if bold else "normal"))

    def card(self, parent, padding):
        return tk.Frame(parent, bg=PAPER, padx=padding, pady=padding,
                        highlightbackground=BORDER, highlightthickness=1)

    def build(self):
        header = tk.Frame(self.root, bg="#133c32", padx=26, pady=16)
        header.pack(fill="x")
        self.label(header, "Văn phạm & Ôtômát", size=23, bold=True,
                   tone=PAPER, bg="#133c32").pack(fill="x")
        self.label(header, "Chuyển văn phạm chính quy sang NFA, DFA và kiểm tra chuỗi",
                   tone="#cae4da", bg="#133c32").pack(fill="x", pady=(2, 0))

        body = tk.Frame(self.root, bg=BACKGROUND)
        body.pack(fill="both", expand=True, padx=24, pady=20)
        body.columnconfigure(0, weight=1, minsize=310)
        body.columnconfigure(1, weight=2, minsize=460)
        body.rowconfigure(0, weight=1)
        editor = self.card(body, 16)
        editor.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        results = self.card(body, 16)
        results.grid(row=0, column=1, sticky="nsew")
        self.build_editor(editor)
        self.build_results(results)

    def build_editor(self, panel):
        self.label(panel, "Văn phạm đầu vào", size=15, bold=True).pack(fill="x")
        self.label(panel, "Mỗi dòng một luật · Biến đầu lấy từ dòng đầu tiên",
                   tone=MUTED).pack(fill="x", pady=(3, 12))
        chooser = ttk.Combobox(panel, state="readonly", values=list(EXAMPLES))
        chooser.current(0)
        chooser.pack(fill="x")
        chooser.bind("<<ComboboxSelected>>", lambda _event: self.select_example(chooser.get()))
        self.editor = ScrolledText(panel, width=28, height=8, wrap="word", font=MONO,
                                   undo=True, bg="#f7faf8", fg=INK, insertbackground=INK,
                                   relief="flat", padx=10, pady=10)
        self.editor.pack(fill="both", expand=True, pady=(12, 9))
        self.editor.bind("<<Modified>>", self.editor_changed)
        syntax = self.label(panel, "Dùng -> hoặc →, dấu | để tách nhánh, ε cho chuỗi rỗng.",
                            tone=MUTED)
        syntax.configure(wraplength=270)
        syntax.pack(fill="x")
        ttk.Button(panel, text="Chuyển đổi", style="Accent.TButton",
                   command=self.run_conversion).pack(anchor="w", pady=(12, 0))
        self.status = self.label(panel, "", tone=MUTED)
        self.status.pack(fill="x", pady=(8, 0))
        panel.bind("<Configure>", lambda event: self.status.configure(wraplength=event.width - 36))

    def build_results(self, panel):
        self.label(panel, "Kết quả", size=15, bold=True).pack(fill="x")
        self.summary = self.label(panel, "", tone=GREEN)
        self.summary.pack(fill="x", pady=(3, 10))
        self.tabs = ttk.Notebook(panel)
        self.tabs.pack(fill="both", expand=True)
        self.tables = {}
        for name in ("NFA", "DFA"):
            page = tk.Frame(self.tabs, bg=PAPER)
            self.tabs.add(page, text=name)
            metadata = self.label(page, "", tone=MUTED)
            metadata.pack(fill="x", pady=8)
            page.bind("<Configure>", lambda event, label=metadata:
                      label.configure(wraplength=max(100, event.width - 12)))
            table = ttk.Treeview(page, columns=("source", "symbol", "target"),
                                 show="headings", height=7)
            for key, title, width in (("source", "Trạng thái nguồn", 140),
                                      ("symbol", "Ký hiệu", 72),
                                      ("target", "Trạng thái đích", 140)):
                table.heading(key, text=title)
                table.column(key, width=width, anchor="center")
            scroll = ttk.Scrollbar(page, orient="vertical", command=table.yview)
            table.configure(yscrollcommand=scroll.set)
            scroll.pack(side="right", fill="y")
            table.pack(fill="both", expand=True)
            self.tables[name] = metadata, table
        self.details = {}
        for name in ("Các bước", "Văn phạm tương đương"):
            field = ScrolledText(self.tabs, height=7, font=(FONT, 10), wrap="word",
                                 bg="#f7faf8", fg=INK, relief="flat", padx=10, pady=10,
                                 state="disabled")
            self.tabs.add(field, text=name)
            self.details[name] = field

        self.label(panel, "Kiểm tra chuỗi", size=12, bold=True).pack(fill="x", pady=(13, 4))
        row = tk.Frame(panel, bg=PAPER)
        row.pack(fill="x")
        self.word = ttk.Entry(row)
        self.word.insert(0, "aab")
        self.word.pack(side="left", fill="x", expand=True, ipady=4)
        self.word.bind("<Return>", lambda _event: self.run_test())
        self.test_button = ttk.Button(row, text="Kiểm tra", command=self.run_test)
        self.test_button.pack(side="right", padx=(8, 0))
        self.verdict = self.label(panel, "Để trống để thử chuỗi ε.", tone=MUTED)
        self.verdict.pack(fill="x", pady=(6, 0))
        panel.bind("<Configure>", lambda event: self.verdict.configure(wraplength=event.width - 36))

    def load_example(self, name=next(iter(EXAMPLES))):
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", EXAMPLES[name])
        self.editor.edit_reset()
        self.editor.edit_modified(False)

    def select_example(self, name):
        self.load_example(name)
        self.run_conversion()

    def editor_changed(self, _event):
        if self.editor.edit_modified():
            self.editor.edit_modified(False)
            self.clear_results()
            self.status.configure(text="Đã sửa văn phạm. Hãy chuyển đổi lại.", fg=MUTED)

    def set_details(self, name, text):
        field = self.details[name]
        field.configure(state="normal")
        field.delete("1.0", "end")
        field.insert("1.0", text)
        field.configure(state="disabled")

    def clear_results(self):
        self.nfa = None
        self.summary.configure(text="Chưa có kết quả")
        for metadata, table in self.tables.values():
            metadata.configure(text="")
            table.delete(*table.get_children())
        for name in self.details:
            self.set_details(name, "")
        self.test_button.state(["disabled"])
        self.verdict.configure(text="Để trống để thử chuỗi ε.", fg=MUTED)

    def run_conversion(self):
        self.clear_results()
        try:
            nfa, dfa, info = convert(self.editor.get("1.0", "end-1c"))
        except (ValueError, NotRegularGrammar) as error:
            self.status.configure(text=str(error), fg=ERROR)
            return
        self.nfa = nfa
        self.summary.configure(text=KIND_LABELS[info.kind])
        for name, automaton in (("NFA", nfa), ("DFA", dfa)):
            metadata, table = self.tables[name]
            accepting = ", ".join(sorted(automaton.accepting)) or "∅"
            metadata.configure(text=f"{len(automaton.states)} trạng thái"
                               f"   ·   Đầu: {automaton.start}   ·   Chấp nhận: {accepting}")
            for row in transition_rows(automaton):
                table.insert("", "end", values=row)
        self.set_details("Các bước", "\n".join(info.log))
        self.set_details("Văn phạm tương đương", grammar_text(nfa))
        self.status.configure(text="Đã chuyển đổi.", fg=GREEN)
        self.test_button.state(["!disabled"])

    def run_test(self):
        if self.nfa is None:
            return
        entered = self.word.get().strip()
        word = "" if entered == EPS else entered
        unknown = set(word) - self.nfa.alphabet
        if unknown:
            self.verdict.configure(text="Ngoài bảng chữ cái: " + ", ".join(sorted(unknown)),
                                   fg=ERROR)
            return
        accepted = bool(trace(self.nfa, word)[-1] & self.nfa.accepting)
        verdict = "Chấp nhận" if accepted else "Từ chối"
        self.verdict.configure(text=f"{verdict} · {word or EPS}",
                               fg=GREEN if accepted else ERROR)


def main():
    root = tk.Tk()
    Workbench(root)
    root.mainloop()
