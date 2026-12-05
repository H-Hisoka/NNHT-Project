import tkinter as tk
from tkinter import ttk
from tkinter.font import Font
from tkinter.scrolledtext import ScrolledText

from analysis.language_analysis import language_properties, shortest_difference
from conversion.grammar_to_nfa import NotRegularGrammar
from core.models import EPS
from simulation.simulator import accepts, format_trace, simulate
from ui.draw import AutomatonGraph, state_labels, state_order
from ui.logic import (KIND_LABELS, conversion_steps, convert, generation_text,
                      reverse_conversion_text)
from verification.cross_checks import format_checks, run_checks
from verification.examples import EXAMPLES


BACKGROUND = "#eaf0f5"
PAPER = "#ffffff"
INK = "#132d45"
MUTED = "#50657a"
ACCENT = "#097368"
ERROR = "#a82d42"
BORDER = "#cfdae4"
NAVY = "#152c43"
FONT = "Segoe UI"
MACHINES = ("NFA", "DFA", "DFA đầy đủ")
INPUT_ERRORS = (ValueError, NotRegularGrammar)


def label(parent, text="", *, size=10, color=INK, bold=False, background=PAPER):
    return tk.Label(parent, text=text, anchor="w", justify="left", bg=background,
                    fg=color, font=(FONT, size, "bold" if bold else "normal"))


def text_area(parent, *, code=False, height=8, readonly=True):
    return ScrolledText(parent, height=height, width=1, wrap="word", relief="flat",
                        bg="#f4f7fa", fg=INK, insertbackground=INK, padx=12, pady=9,
                        undo=not readonly, font=("Consolas" if code else FONT, 11),
                        state="disabled" if readonly else "normal")


def set_text(widget, value, *, readonly=True):
    widget.configure(state="normal")
    widget.delete("1.0", "end")
    widget.insert("1.0", value)
    if readonly:
        widget.configure(state="disabled")
    else:
        widget.edit_reset()
        widget.edit_modified(False)


class Workbench:
    def __init__(self, root):
        self.root = root
        self.result = None
        self.result_source = None
        root.title("Văn phạm chính quy và ôtômát hữu hạn")
        root.geometry("1120x740")
        root.minsize(900, 630)
        root.configure(bg=BACKGROUND)
        self.configure_styles()
        self.build()
        self.root.bind("<Control-Return>", self.convert_shortcut)
        self.load_example()

    def configure_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(".", background=PAPER, foreground=INK, font=(FONT, 10))
        style.configure("Paper.TFrame", background=PAPER)
        style.configure("TButton", background="#edf2f7", bordercolor=BORDER, padding=(12, 7))
        style.map("TButton", background=[("active", "#dfe9f1")])
        style.configure("Accent.TButton", background=ACCENT, bordercolor=ACCENT,
                        foreground=PAPER, padding=(13, 8))
        style.map("Accent.TButton", background=[("active", "#0c6159")])
        style.configure("TNotebook", borderwidth=0, background=PAPER)
        style.configure("TNotebook.Tab", background="#edf2f7", padding=(11, 8))
        style.map("TNotebook.Tab", background=[("selected", "#dbf1eb")],
                  foreground=[("selected", "#075d54")])
        style.configure("Treeview", rowheight=27, background=PAPER,
                        fieldbackground=PAPER, bordercolor=BORDER)
        style.configure("Treeview.Heading", background="#eaf0f5", padding=(5, 5),
                        font=(FONT, 9, "bold"))

    def card(self, parent, padx=16, pady=14):
        return tk.Frame(parent, bg=PAPER, padx=padx, pady=pady, highlightthickness=1,
                        highlightbackground=BORDER)

    def build(self):
        header = tk.Frame(self.root, bg=NAVY, padx=24, pady=15)
        header.pack(fill="x")
        label(header, "Văn phạm chính quy và ôtômát hữu hạn", size=21, bold=True,
              color=PAPER, background=NAVY).pack(fill="x")
        label(header, "Chuyển đổi giữa văn phạm, NFA và DFA", color="#bacfdf",
              background=NAVY).pack(fill="x", pady=(3, 0))

        body = tk.Frame(self.root, bg=BACKGROUND)
        body.pack(fill="both", expand=True, padx=16, pady=16)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        editor = self.card(body)
        editor.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        editor.grid_propagate(False)
        editor.configure(width=282)
        editor.columnconfigure(0, weight=1)
        editor.rowconfigure(4, weight=1)
        self.build_editor(editor)

        view = self.card(body, padx=13, pady=12)
        view.grid(row=0, column=1, sticky="nsew")
        self.summary = label(view, size=11, bold=True, color=ACCENT)
        self.summary.pack(fill="x", pady=(0, 10))
        self.tabs = ttk.Notebook(view)
        self.tabs.pack(fill="both", expand=True)
        self.tabs.enable_traversal()
        self.build_automata(self.add_tab("Ôtômát"))
        self.build_conversion(self.add_tab("Chuyển đổi"))
        self.build_simulation(self.add_tab("Mô phỏng"))
        self.build_language(self.add_tab("Ngôn ngữ"))
        self.build_comparison(self.add_tab("So sánh"))
        self.build_verification(self.add_tab("Kiểm thử"))

    def build_editor(self, panel):
        label(panel, "Văn phạm G₁", size=15, bold=True).grid(row=0, column=0, sticky="ew")
        label(panel, "Ví dụ mẫu", bold=True).grid(row=1, column=0, sticky="ew", pady=(15, 5))
        self.examples = ttk.Combobox(panel, state="readonly",
                                     values=[example.title for example in EXAMPLES])
        self.examples.current(0)
        self.examples.grid(row=2, column=0, sticky="ew")
        self.examples.bind("<<ComboboxSelected>>", lambda _event: self.load_example())
        label(panel, "Luật sinh", bold=True).grid(row=3, column=0, sticky="ew", pady=(14, 5))
        self.editor = text_area(panel, code=True, readonly=False)
        self.editor.grid(row=4, column=0, sticky="nsew")
        self.editor.bind("<<Modified>>", self.editor_changed)
        syntax = label(panel, "Mỗi dòng viết một luật. Dùng → hoặc ->, dấu | để tách nhánh "
                       "và ε cho chuỗi rỗng. Biến ở vế trái của dòng đầu là biến bắt đầu.",
                       color=MUTED)
        syntax.configure(wraplength=242)
        syntax.grid(row=5, column=0, sticky="ew", pady=(10, 12))
        ttk.Button(panel, text="Chuyển đổi văn phạm", style="Accent.TButton",
                   command=self.run_conversion).grid(row=6, column=0, sticky="ew")
        self.status = label(panel, color=MUTED)
        self.status.configure(wraplength=242)
        self.status.grid(row=7, column=0, sticky="ew", pady=(9, 0))

    def add_tab(self, name):
        panel = tk.Frame(self.tabs, bg=PAPER, padx=8, pady=12)
        self.tabs.add(panel, text=name)
        return panel

    def build_automata(self, panel):
        toolbar = tk.Frame(panel, bg=PAPER)
        toolbar.pack(fill="x")
        self.machine = ttk.Combobox(toolbar, state="readonly", values=MACHINES, width=13)
        self.machine.current(0)
        self.machine.pack(side="left", padx=(0, 10))
        self.machine.bind("<<ComboboxSelected>>", lambda _event: self.refresh_automata())
        self.metadata = label(toolbar, color=MUTED)
        self.metadata.pack(side="left", fill="x", expand=True)

        pane = ttk.Panedwindow(panel, orient="vertical")
        pane.pack(fill="both", expand=True, pady=(10, 0))
        graph_panel = tk.Frame(pane, bg=PAPER)
        label(graph_panel, "Đồ thị chuyển trạng thái", bold=True).pack(fill="x", pady=(0, 5))
        self.graph = AutomatonGraph(graph_panel)
        self.graph.pack(fill="both", expand=True)
        pane.add(graph_panel, weight=3)

        table_panel = tk.Frame(pane, bg=PAPER, pady=5)
        label(table_panel, "Bảng chuyển trạng thái   ·   → Bắt đầu   ·   ★ Chấp nhận",
              bold=True).grid(row=0, column=0, sticky="ew", pady=(0, 5))
        self.table = ttk.Treeview(table_panel, show="headings", height=5)
        self.table.tag_configure("even", background="#f1f5f9")
        vertical = ttk.Scrollbar(table_panel, orient="vertical", command=self.table.yview)
        horizontal = ttk.Scrollbar(table_panel, orient="horizontal", command=self.table.xview)
        self.table.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.table.grid(row=1, column=0, sticky="nsew")
        vertical.grid(row=1, column=1, sticky="ns")
        horizontal.grid(row=2, column=0, sticky="ew")
        table_panel.columnconfigure(0, weight=1)
        table_panel.rowconfigure(1, weight=1)
        pane.add(table_panel, weight=2)

    def build_conversion(self, panel):
        options = ("Văn phạm → NFA → DFA", "Ôtômát đang chọn → Văn phạm")
        self.direction = ttk.Combobox(panel, state="readonly", values=options, width=36)
        self.direction.current(0)
        self.direction.pack(anchor="w", pady=(0, 8))
        self.direction.bind("<<ComboboxSelected>>", lambda _event: self.refresh_conversion())
        self.conversion_output = text_area(panel, code=True)
        self.conversion_output.pack(fill="both", expand=True)

    def build_simulation(self, panel):
        label(panel, "Chuỗi kiểm tra trên NFA", size=13, bold=True).pack(fill="x")
        label(panel, "Để trống hoặc nhập ε để mô phỏng chuỗi rỗng.", color=MUTED).pack(
            fill="x", pady=(4, 10))
        toolbar = tk.Frame(panel, bg=PAPER)
        toolbar.pack(fill="x")
        self.word = ttk.Entry(toolbar, font=("Consolas", 11))
        self.word.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 8))
        self.word.bind("<Return>", lambda _event: self.run_simulation())
        ttk.Button(toolbar, text="Mô phỏng", style="Accent.TButton",
                   command=self.run_simulation).pack(side="left")
        self.simulation_status = label(panel, bold=True, color=ACCENT)
        self.simulation_status.pack(fill="x", pady=(9, 6))
        self.simulation_output = text_area(panel, code=True)
        self.simulation_output.pack(fill="both", expand=True)

    def build_language(self, panel):
        self.language_status = label(panel, size=13, bold=True)
        self.language_status.pack(fill="x", pady=(0, 8))
        toolbar = tk.Frame(panel, bg=PAPER)
        toolbar.pack(fill="x", pady=(0, 9))
        label(toolbar, "Độ dài tối đa").pack(side="left", padx=(0, 8))
        self.max_length = ttk.Spinbox(toolbar, from_=0, to=12, width=5)
        self.max_length.set("4")
        self.max_length.pack(side="left", ipady=4, padx=(0, 8))
        self.max_length.bind("<Return>", lambda _event: self.run_generation())
        ttk.Button(toolbar, text="Sinh chuỗi", style="Accent.TButton",
                   command=self.run_generation).pack(side="left")
        self.generation_output = text_area(panel, code=True)
        self.generation_output.pack(fill="both", expand=True)

    def build_comparison(self, panel):
        label(panel, "Văn phạm G₂", size=13, bold=True).pack(fill="x", pady=(0, 6))
        self.other_editor = text_area(panel, code=True, height=6, readonly=False)
        set_text(self.other_editor, "S → aS | bS | aA\nA → b", readonly=False)
        self.other_editor.pack(fill="both", expand=True, pady=(0, 8))
        self.other_editor.bind("<<Modified>>", self.other_changed)
        ttk.Button(panel, text="So sánh với G₁", style="Accent.TButton",
                   command=self.run_comparison).pack(anchor="w", pady=(0, 8))
        self.comparison_output = text_area(panel, height=5)
        self.comparison_output.pack(fill="both", expand=True)

    def build_verification(self, panel):
        label(panel, "Đối chiếu dẫn xuất, chuyển đổi và mô phỏng", size=13, bold=True).pack(fill="x")
        label(panel, "Kiểm tra các ví dụ mẫu và đầu vào sai. Duyệt chuỗi đến độ dài 4.",
              color=MUTED).pack(fill="x", pady=(4, 9))
        ttk.Button(panel, text="Chạy kiểm thử", style="Accent.TButton",
                   command=self.run_verification).pack(anchor="w", pady=(0, 8))
        self.verification_output = text_area(panel)
        self.verification_output.pack(fill="both", expand=True)

    def load_example(self):
        example = EXAMPLES[self.examples.current()]
        set_text(self.editor, example.grammar, readonly=False)
        self.word.delete(0, "end")
        if example.accepted:
            self.word.insert(0, example.accepted[0] or EPS)
        self.run_conversion()

    def editor_changed(self, _event):
        if self.editor.edit_modified():
            self.editor.edit_modified(False)
            if self.source() != self.result_source:
                self.clear_results()
                self.status.configure(text="Đã sửa G₁. Chuyển đổi để cập nhật kết quả.", fg=MUTED)

    def other_changed(self, _event):
        if self.other_editor.edit_modified():
            self.other_editor.edit_modified(False)
            set_text(self.comparison_output, "")

    def source(self):
        return self.editor.get("1.0", "end-1c")

    def convert_shortcut(self, _event):
        self.run_conversion()
        return "break"

    def clear_results(self):
        self.result = None
        self.result_source = None
        self.summary.configure(text="Chưa có kết quả")
        self.metadata.configure(text="")
        self.table.delete(*self.table.get_children())
        self.table.configure(columns=())
        self.graph.show(None)
        self.simulation_status.configure(text="")
        self.language_status.configure(text="")
        for output in (self.conversion_output, self.simulation_output,
                       self.generation_output, self.comparison_output):
            set_text(output, "")

    def run_conversion(self):
        self.clear_results()
        source = self.source()
        try:
            self.result = convert(source)
        except INPUT_ERRORS as error:
            self.status.configure(text=str(error), fg=ERROR)
            return
        self.result_source = source
        self.status.configure(text="Đã cập nhật kết quả.", fg=ACCENT)
        self.summary.configure(text=f"{KIND_LABELS[self.result.info.kind]}    "
                                    f"·    Biến đầu {self.result.grammar.start}")
        empty, finite = language_properties(self.result.dfa)
        language = "Rỗng (∅)" if empty else "Hữu hạn" if finite else "Vô hạn"
        self.language_status.configure(text=f"Ngôn ngữ của G₁   ·   {language}")
        self.refresh_automata()

    def refresh_automata(self):
        if self.result is None:
            return
        machine = self.result.automaton(self.machine.get())
        self.metadata.configure(text=f"{len(machine.states)} trạng thái   ·   "
                                     f"{len(machine.alphabet)} ký hiệu   ·   "
                                     f"{len(machine.accepting)} chấp nhận")
        self.graph.show(machine)
        self.fill_table(machine)
        self.refresh_conversion()

    def fill_table(self, machine):
        symbols = sorted(machine.alphabet)
        if any(symbol == EPS for _, symbol in machine.delta):
            symbols.append(EPS)
        columns = ["state", *(f"symbol_{index}" for index in range(len(symbols)))]
        self.table.delete(*self.table.get_children())
        self.table.configure(columns=columns)
        font = Font(root=self.root, font=ttk.Style(self.root).lookup("Treeview", "font"))
        widths = [155, *([85] * len(symbols))]
        aliases = state_labels(machine)
        for index, state in enumerate(state_order(machine)):
            name = state if aliases[state] == state else f"{aliases[state]} = {state}"
            markers = ("→ " if state == machine.start else "") + (
                "★ " if state in machine.accepting else "")
            destinations = [", ".join(aliases[target] for target in
                                      sorted(machine.move({state}, symbol))) or "—"
                            for symbol in symbols]
            values = (markers + name, *destinations)
            for column_index, value in enumerate(values):
                widths[column_index] = max(widths[column_index], font.measure(value) + 18)
            self.table.insert("", "end", values=values, tags=("even",) if index % 2 == 0 else ())
        for index, (column, title, width) in enumerate(
                zip(columns, ("Trạng thái", *symbols), widths)):
            self.table.heading(column, text=title)
            self.table.column(column, width=width, minwidth=width, anchor="center" if index else "w",
                              stretch=bool(index) or not symbols)
        self.table.xview_moveto(0)
        self.table.yview_moveto(0)

    def refresh_conversion(self):
        if self.result is None:
            return
        if self.direction.current() == 0:
            output = conversion_steps(self.result)
        else:
            machine = self.machine.get()
            output = machine + "\n\n" + reverse_conversion_text(self.result.automaton(machine))
        set_text(self.conversion_output, output)

    def require_result(self, output):
        if self.result is not None and self.result_source == self.source():
            return True
        set_text(output, "Hãy chuyển đổi G₁ trước.")
        return False

    def run_simulation(self):
        self.simulation_status.configure(text="")
        if not self.require_result(self.simulation_output):
            return
        entered = self.word.get()
        word = "" if entered == EPS else entered
        try:
            result = simulate(self.result.nfa, word)
        except ValueError as error:
            self.simulation_status.configure(text="Ký hiệu ngoài bảng chữ cái", fg=ERROR)
            set_text(self.simulation_output, str(error))
            return
        self.simulation_status.configure(text="Chấp nhận" if result.accepted else "Từ chối",
                                         fg=ACCENT if result.accepted else ERROR)
        set_text(self.simulation_output, format_trace(result, word))

    def run_generation(self):
        if self.require_result(self.generation_output):
            try:
                output = generation_text(self.result.grammar, self.max_length.get())
            except ValueError as error:
                output = str(error)
            set_text(self.generation_output, output)

    def run_comparison(self):
        if not self.require_result(self.comparison_output):
            return
        try:
            other = convert(self.other_editor.get("1.0", "end-1c"))
        except INPUT_ERRORS as error:
            set_text(self.comparison_output, f"G₂ · {error}")
            return
        difference = shortest_difference(self.result.dfa, other.dfa)
        if difference is None:
            output = "Tương đương\nG₁ và G₂ sinh cùng một ngôn ngữ."
        else:
            word = "".join(difference)
            accepted = "G₁" if accepts(self.result.dfa, word) else "G₂"
            rejected = "G₂" if accepted == "G₁" else "G₁"
            output = (f"Khác ngôn ngữ\nPhản ví dụ ngắn nhất · {word or EPS}\n"
                      f"{accepted} chấp nhận, {rejected} từ chối.")
        set_text(self.comparison_output, output)

    def run_verification(self):
        set_text(self.verification_output, format_checks(run_checks()))


def main():
    root = tk.Tk()
    Workbench(root)
    root.mainloop()
