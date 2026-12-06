from __future__ import annotations
import tkinter as tk
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText

import verification.examples as ex
import ui.logic as L
from ui.draw import make_view_class
from ui.grammar_sim import GrammarSimulationPage
from core.grammar_parser import GrammarError
from conversion.nfa_to_dfa import to_dfa, complete_dfa

AutomatonView = make_view_class()
PAPER = "#f5f3ee"
SURFACE = "#ffffff"
INK = "#202820"
MUTED = "#556056"
FOREST = "#244e3e"
RAIL = "#192e26"
LINE = "#dddcd3"


class App(GrammarSimulationPage, tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Finite Automaton & Grammar - Ngôn ngữ hình thức")
        width = min(1340, self.winfo_screenwidth() - 48)
        height = min(860, self.winfo_screenheight() - 100)
        self.geometry(f"{width}x{height}+{max(0, (self.winfo_screenwidth() - width) // 2)}+24")
        self.minsize(1024, 660)
        self._setup_style()
        self.ws = L.Workspace()
        self.stepper = None
        self.titles = [e.title for e in ex.EXAMPLES]
        self.regular_idx = [i for i, e in enumerate(ex.EXAMPLES) if e.regular]
        self.regular_titles = [ex.EXAMPLES[i].title for i in self.regular_idx]

        self.source_status = tk.StringVar(value="Chưa nạp văn phạm")
        self._build_shell()
        self.example_combo.current(0)
        self.on_load_example()

    def _build_shell(self):
        sidebar = ttk.Frame(self, style="Rail.TFrame", width=205)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        ttk.Label(sidebar, text="Ngôn ngữ\nhình thức", style="Brand.TLabel").pack(
            anchor="w", padx=20, pady=(26, 18)
        )
        tk.Frame(sidebar, bg="#3c5247", height=1).pack(fill="x", padx=20, pady=(0, 12))

        main = ttk.Frame(self)
        main.pack(side="left", fill="both", expand=True)
        header = ttk.Frame(main, padding=(24, 15, 24, 10))
        header.pack(fill="x")
        self.page_title = tk.StringVar()
        ttk.Label(header, textvariable=self.page_title, style="Hero.TLabel").pack(anchor="w")
        footer = ttk.Frame(main, style="Footer.TFrame", padding=(24, 6))
        footer.pack(side="bottom", fill="x")
        ttk.Label(footer, text="Văn phạm đang dùng", style="FooterKey.TLabel").pack(side="left", padx=(0, 12))
        ttk.Label(footer, textvariable=self.source_status, style="Footer.TLabel").pack(side="left", fill="x", expand=True)

        content = ttk.Frame(main, padding=(24, 0, 24, 12))
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=1)
        content.rowconfigure(0, weight=1)
        self._pages = {}
        self._navigation = {}
        self._current_page = None
        pages = (
            ("Văn phạm → NFA", "Văn phạm và NFA", self._tab_grammar),
            ("Mô phỏng chuỗi", "Mô phỏng chuỗi trên NFA", self._tab_sim),
            ("Đối chiếu chuỗi", "Đối chiếu văn phạm với NFA", self._tab_compare),
            ("Chuyển đổi mô hình", "Chuyển đổi mô hình", self._tab_dfa),
            ("Phân tích ngôn ngữ", "Phân tích ngôn ngữ", self._tab_analysis),
            ("Kiểm thử", "Kiểm thử đồ án", self._tab_checks),
            ("Demo tổng hợp", "Demo tổng hợp", self._tab_demo),
        )
        for index, (name, title, build) in enumerate(pages, 1):
            if index == 6:
                tk.Frame(sidebar, bg="#3c5247", height=1).pack(fill="x", padx=20, pady=10)
            button = ttk.Button(sidebar, text=name, style="Nav.TButton", command=lambda page=name: self._show_page(page))
            button.pack(fill="x", padx=10, pady=2)
            self._navigation[name] = button
            page = ttk.Frame(content)
            page.grid(row=0, column=0, sticky="nsew")
            page.grid_remove()
            self._pages[name] = (page, title)
            self.bind(f"<Control-Key-{index}>", lambda _event, key=name: self._show_page(key))
            build(page)
        self._show_page(pages[0][0])

    def _show_page(self, name):
        if self._current_page == name:
            return
        if self._current_page is not None:
            self._pages[self._current_page][0].grid_remove()
            self._navigation[self._current_page].configure(style="Nav.TButton")
        page, title = self._pages[name]
        page.grid()
        self.page_title.set(title)
        self._navigation[name].configure(style="Selected.Nav.TButton")
        self._current_page = name

    def _setup_style(self):
        self.configure(background=PAPER)
        self.option_add("*TCombobox*Listbox.font", ("Segoe UI", 10))
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10))
        style.configure("TFrame", background=PAPER)
        style.configure("TLabel", background=PAPER, foreground=INK, font=("Segoe UI", 10))
        style.configure("Hero.TLabel", font=("Segoe UI Semibold", 23), foreground=INK)
        style.configure("Section.TLabel", font=("Segoe UI Semibold", 10), foreground=FOREST)
        style.configure("Muted.TLabel", foreground=MUTED, font=("Segoe UI", 10))
        style.configure("TLabelframe", background=PAPER, bordercolor=LINE, relief="solid")
        style.configure("TLabelframe.Label", background=PAPER, foreground=FOREST, font=("Segoe UI Semibold", 10))
        style.configure("TRadiobutton", background=PAPER, foreground=INK)
        style.map("TRadiobutton", background=[("active", PAPER)])
        style.configure("Rail.TFrame", background=RAIL)
        style.configure("Brand.TLabel", background=RAIL, foreground="#f9f7ed", font=("Georgia", 21))
        style.configure("Footer.TFrame", background="#eae8df")
        style.configure("Footer.TLabel", background="#eae8df", foreground=INK, font=("Segoe UI", 9))
        style.configure("FooterKey.TLabel", background="#eae8df", foreground=FOREST, font=("Segoe UI Semibold", 9))
        style.configure("TButton", padding=(10, 6), font=("Segoe UI Semibold", 10), background=SURFACE,
                        bordercolor=LINE, lightcolor=SURFACE, darkcolor=LINE, foreground=INK, focusthickness=1)
        style.map("TButton", background=[("pressed", "#e1e8df"), ("active", "#ecefe8")],
                  foreground=[("disabled", "#788078")], bordercolor=[("focus", FOREST)])
        style.configure("Primary.TButton", background=FOREST, bordercolor=FOREST,
                        lightcolor=FOREST, darkcolor=FOREST, foreground=SURFACE)
        style.map("Primary.TButton", background=[("disabled", "#e5e7df"), ("pressed", RAIL), ("active", "#33624e")])
        style.configure("Nav.TButton", anchor="w", padding=(12, 9), relief="flat", foreground="#e1e9df",
                        background=RAIL, bordercolor=RAIL, lightcolor=RAIL, darkcolor=RAIL)
        style.map("Nav.TButton", background=[("active", "#2e493c")], bordercolor=[("focus", "#a5bbab")])
        style.configure("Selected.Nav.TButton", foreground="#fff9e8", background="#38594a",
                        lightcolor="#38594a", darkcolor="#38594a", bordercolor="#38594a")
        style.map("Selected.Nav.TButton", background=[("active", "#456756")])
        for name in ("TEntry", "TCombobox", "TSpinbox"):
            style.configure(name, padding=(6, 4), foreground=INK, fieldbackground=SURFACE, bordercolor=LINE)
            style.map(name, bordercolor=[("focus", FOREST)], fieldbackground=[("readonly", SURFACE)])
        style.configure("TNotebook", background=PAPER, bordercolor=LINE, borderwidth=1, tabmargins=(0, 0, 0, 0))
        style.configure("TNotebook.Tab", padding=(11, 6), font=("Segoe UI Semibold", 10), background="#eae8df", foreground=MUTED)
        style.map("TNotebook.Tab", background=[("selected", SURFACE), ("active", "#f0f0e9")], foreground=[("selected", FOREST)])
        style.configure("Treeview", rowheight=27, font=("Segoe UI", 10), background=SURFACE, fieldbackground=SURFACE,
                        foreground=INK, bordercolor=LINE)
        style.configure("Treeview.Heading", font=("Segoe UI Semibold", 10), background="#eae8df", foreground=INK, padding=(7, 6))
        style.map("Treeview", background=[("selected", "#cee1d2")], foreground=[("selected", INK)])
        style.configure("TPanedwindow", background=PAPER, sashwidth=9)
        style.configure("Sash", sashthickness=9)
        style.configure("TScrollbar", background="#e5e7de", bordercolor=LINE, troughcolor=PAPER, arrowsize=12)

    # ------------------------------------------------------------ tiện ích
    @staticmethod
    def _banner(parent, text):
        label = ttk.Label(parent, text=text, style="Muted.TLabel", wraplength=735, justify="left")
        label.pack(anchor="w", fill="x", pady=(0, 13))
        label.bind("<Configure>", lambda event: label.configure(wraplength=max(300, event.width)))

    @staticmethod
    def _text(parent, height=10, wrap="none", editable=False):
        widget = ScrolledText(parent, height=height, width=1, wrap=wrap,
                              font=("Consolas", 11), background=SURFACE, foreground=INK,
                              insertbackground=INK, selectbackground="#cee1d2", selectforeground=INK,
                              relief="flat", bd=0, padx=10, pady=8, highlightthickness=1,
                              highlightbackground=LINE, highlightcolor=FOREST, undo=editable)
        widget.editable = editable
        widget.configure(state="normal" if editable else "disabled")
        if wrap == "none":
            bar = ttk.Scrollbar(widget.frame, orient="horizontal", command=widget.xview)
            widget.configure(xscrollcommand=bar.set)
            bar.pack(side="bottom", fill="x", before=widget.vbar)
        return widget

    @staticmethod
    def _set(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.mark_set("insert", "1.0")
        widget.see("1.0")
        if not widget.editable:
            widget.configure(state="disabled")

    def _need_nfa(self) -> bool:
        if self.grammar_dirty:
            messagebox.showwarning("Văn phạm đã thay đổi", "Hãy áp dụng nội dung mới ở mục Văn phạm → NFA.", parent=self)
            self._show_page("Văn phạm → NFA")
            return False
        if self.ws.nfa is None:
            messagebox.showwarning("Chưa có NFA", "Hãy nạp ví dụ chính quy hoặc chỉnh văn phạm ở mục Văn phạm → NFA.", parent=self)
            self._show_page("Văn phạm → NFA")
            return False
        return True

    def _reset_results(self):
        self._reset_simulation()
        self._reset_compare()
        self._reset_conversion()
        self._reset_analysis()

    def _guard(self, fn):
        def run(*a):
            try:
                return fn(*a)
            except (GrammarError, ValueError) as err:
                messagebox.showerror("Kiểm tra dữ liệu nhập", str(err), parent=self)
        return run

    # ------------------------------------------------------------ tab 3
    def _tab_compare(self, f):
        self._banner(f, "Kiểm tra từng chuỗi từ ε đến độ dài k xem văn phạm có sinh chuỗi đó và NFA có chấp nhận hay không.")
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text="Độ dài tối đa (k)").pack(side="left")
        self.k_var = tk.StringVar(value="6")
        length = ttk.Spinbox(top, from_=0, to=9, textvariable=self.k_var, width=5)
        length.pack(side="left", padx=(8, 12))
        length.bind("<Return>", lambda _event: self._guard(self.on_compare)())
        ttk.Button(top, text="Đối chiếu", style="Primary.TButton",
                   command=self._guard(self.on_compare)).pack(side="left")

        self.cmp_filter = tk.StringVar(value="Tất cả")
        results_filter = ttk.Combobox(top, state="readonly", width=20, textvariable=self.cmp_filter,
                                      values=("Tất cả", "Được văn phạm sinh", "Có sai lệch"))
        results_filter.pack(side="right")
        ttk.Label(top, text="Hiển thị").pack(side="right", padx=8)
        results_filter.bind("<<ComboboxSelected>>", lambda _event: self._show_compare_page(0))
        self.cmp_summary = tk.StringVar()
        ttk.Label(f, textvariable=self.cmp_summary, style="Muted.TLabel").pack(fill="x", pady=(9, 6))

        cols = ("w", "g", "m", "ok")
        grid = ttk.Frame(f)
        grid.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(grid, columns=cols, show="headings", height=8, selectmode="browse")
        for c, t, w in (("w", "Chuỗi", 220), ("g", "Văn phạm sinh", 145),
                        ("m", "NFA chấp nhận", 145), ("ok", "Đối chiếu", 100)):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, minwidth=90, anchor="w" if c == "w" else "center")
        self.tree.tag_configure("bad", background="#f8e9e3", foreground="#823828")
        self.tree.tag_configure("yes", background="#e8f2ec", foreground="#244e3e")
        self.tree.tag_configure("alternate", background="#f7f7f3")
        scrollbar = ttk.Scrollbar(grid, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        pager = ttk.Frame(f)
        pager.pack(fill="x", pady=(6, 8))
        self.cmp_page = tk.StringVar()
        ttk.Label(pager, textvariable=self.cmp_page, style="Muted.TLabel").pack(side="left")
        self.cmp_next = ttk.Button(pager, text="Trang sau ›", command=lambda: self._show_compare_page(self._cmp_page + 1))
        self.cmp_next.pack(side="right")
        self.cmp_prev = ttk.Button(pager, text="‹ Trang trước", command=lambda: self._show_compare_page(self._cmp_page - 1))
        self.cmp_prev.pack(side="right", padx=(0, 6))

        self.cmp_detail = tk.StringVar(value="Dẫn xuất")
        ttk.Label(f, textvariable=self.cmp_detail, style="Section.TLabel").pack(anchor="w", pady=(0, 4))
        self.deriv_text = self._text(f, height=3, wrap="word")
        self.deriv_text.pack(fill="x", pady=(0, 6))
        ttk.Label(f, text="Kết quả chỉ áp dụng trong phạm vi độ dài đã chọn.",
                  style="Muted.TLabel").pack(anchor="w")
        self._reset_compare()

    def _reset_compare(self):
        self._cmp_rows = []
        self.cmp_summary.set("Chọn k rồi bấm Đối chiếu để xem kết quả.")
        self._show_compare_page(0)

    def on_compare(self):
        if not self._need_nfa():
            return
        try:
            k = int(self.k_var.get())
        except ValueError:
            raise ValueError("Độ dài k phải là số nguyên từ 0 đến 9.") from None
        if not 0 <= k <= 9:
            raise ValueError("Độ dài k phải là số nguyên từ 0 đến 9.")
        alphabet_size = len(self.ws.grammar.terminals)
        counts = [1] + [alphabet_size ** n for n in range(1, k + 1)]
        total = sum(counts)
        if total > 50_000:
            while sum(counts) > 50_000:
                counts.pop()
            raise ValueError(f"Với {alphabet_size} ký hiệu, k = {k} cần đối chiếu {total:,} chuỗi. "
                             f"Chọn k ≤ {len(counts) - 1} để giữ kết quả trong giới hạn 50.000 chuỗi của giao diện.")
        self.configure(cursor="watch")
        self.update_idletasks()
        try:
            self._cmp_rows, _ = L.compare_rows(self.ws, k)
        finally:
            self.configure(cursor="")
        total = len(self._cmp_rows)
        generated = sum(row[1] for row in self._cmp_rows)
        mismatches = sum(not row[3] for row in self._cmp_rows)
        self.cmp_summary.set(f"k = {k}   ·   {total} chuỗi   ·   {generated} dẫn xuất được   ·   {mismatches} sai lệch")
        self.cmp_filter.set("Tất cả")
        self._show_compare_page(0)

    def _show_compare_page(self, page):
        rows = self._cmp_rows
        mode = self.cmp_filter.get()
        if mode == "Được văn phạm sinh":
            rows = [row for row in rows if row[1]]
        elif mode == "Có sai lệch":
            rows = [row for row in rows if not row[3]]
        page_size = 100
        self._cmp_page = page
        start = page * page_size
        end = min(start + page_size, len(rows))
        self.tree.delete(*self.tree.get_children())
        self._derivs = {}
        for index, (w, in_g, in_m, ok, deriv) in enumerate(rows[start:end]):
            tag = "bad" if not ok else "yes" if in_g else "alternate" if index % 2 else ""
            iid = self.tree.insert("", "end", values=(w, "Có" if in_g else "Không", "Có" if in_m else "Không",
                                                       "Khớp" if ok else "Sai lệch"), tags=(tag,))
            self._derivs[iid] = (w, deriv)
        self.tree.yview_moveto(0)
        self.cmp_page.set(f"Dòng {start + 1}–{end} / {len(rows)}" if rows else "Không có chuỗi để hiển thị.")
        self.cmp_prev.configure(state="normal" if start else "disabled")
        self.cmp_next.configure(state="normal" if end < len(rows) else "disabled")
        self._on_tree_select()

    def _on_tree_select(self, _event=None):
        selection = self.tree.selection()
        item = self._derivs.get(selection[0]) if selection else None
        self.cmp_detail.set(f"Dẫn xuất của {item[0]}" if item else "Dẫn xuất")
        self._set(self.deriv_text, item[1] if item else "Chọn một dòng trong bảng để xem dẫn xuất của chuỗi.")

    # ------------------------------------------------------------ tab 4
    def _tab_dfa(self, f):
        self._banner(f, "Dựng DFA bằng phương pháp tập con hoặc sinh văn phạm tương đương từ ôtômát đang hiển thị.")
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Button(top, text="Dựng DFA đầy đủ", style="Primary.TButton",
                   command=self._guard(self.on_dfa)).pack(side="left")
        ttk.Button(top, text="Xem NFA", command=self._reset_conversion).pack(side="left", padx=6)
        ttk.Button(top, text="Sinh văn phạm trái và phải", command=self._guard(self.on_fa_to_grammar)).pack(side="left")
        self.dot_button = ttk.Button(top, text="Sao chép DOT", command=self._guard(self._copy_conversion_dot))
        self.dot_button.pack(side="right")
        self.convert_status = tk.StringVar()
        ttk.Label(f, textvariable=self.convert_status, style="Section.TLabel").pack(fill="x", pady=(8, 6))

        split = ttk.PanedWindow(f, orient="vertical")
        split.pack(fill="both", expand=True)
        self.view4 = AutomatonView(split, height=205)
        split.add(self.view4, weight=3)
        self.conversion_result = ttk.Notebook(split)
        split.add(self.conversion_result, weight=2)
        outputs = []
        for title, wrap in (("Bảng chuyển δ", "none"), ("Thành phần", "word"),
                            ("Tuyến tính phải", "word"), ("Tuyến tính trái", "word")):
            pane = ttk.Frame(self.conversion_result, padding=(1, 5, 1, 1))
            self.conversion_result.add(pane, text=title)
            output = self._text(pane, height=7, wrap=wrap)
            output.pack(fill="both", expand=True)
            outputs.append(output)
        self.out4, self.convert_details, self.right_grammar, self.left_grammar = outputs

    def _reset_conversion(self):
        self._display_conversion(self.ws.nfa, "NFA", "NFA tạo từ văn phạm đang dùng.")

    def _display_conversion(self, aut, kind, details):
        self._conversion_automaton, self._conversion_kind = aut, kind
        self.dot_button.configure(state="normal" if aut else "disabled")
        self.conversion_result.select(0)
        if aut:
            self.convert_status.set(f"{kind}   ·   {len(aut.states)} trạng thái   ·   {len(aut.transitions())} cung chuyển")
        else:
            self.convert_status.set("Hãy chuyển một văn phạm chính quy thành NFA để bắt đầu.")
        self.view4.show(aut)
        self._set(self.out4, aut.to_table() if aut else "")
        self._set(self.convert_details, f"{details}\n\n{aut.describe()}" if aut else "")
        self._set(self.right_grammar, "Bấm Sinh văn phạm trái và phải để chuyển ôtômát hiện tại.")
        self._set(self.left_grammar, "Bấm Sinh văn phạm trái và phải để chuyển ôtômát hiện tại.")

    def on_dfa(self):
        if not self._need_nfa():
            return
        nfa = self.ws.nfa
        subsets = to_dfa(nfa)
        complete = complete_dfa(subsets)
        details = f"NFA ({len(nfa.states)} trạng thái) → DFA đầy đủ ({len(complete.states)} trạng thái)."
        if nfa.is_deterministic():
            details += "\nNFA đầu vào đã có tính xác định nên giữ các tên trạng thái hiện có."
        else:
            details += ("\nMỗi tên trong ngoặc nhọn là một tập trạng thái của NFA. Trạng thái đầu lấy bao đóng ε của q₀; "
                        "mỗi bước đọc ký hiệu rồi lấy bao đóng ε. Một tập chấp nhận nếu chứa ít nhất một trạng thái trong F của NFA.")
        traps = complete.states - subsets.states
        if traps:
            details += f"\nThêm trạng thái bẫy {next(iter(traps))} cho các ô còn thiếu trong bảng δ."
        self._display_conversion(complete, "DFA", details)

    def on_fa_to_grammar(self):
        from conversion.fa_to_grammar import fa_to_left_linear, fa_to_right_linear

        if not self._need_nfa():
            return
        aut, kind = self._conversion_automaton, self._conversion_kind
        for target, grammar, form in ((self.right_grammar, fa_to_right_linear(aut), "A → aB"),
                                      (self.left_grammar, fa_to_left_linear(aut), "A → Ba")):
            self._set(target, f"Nguồn: {kind} đang hiển thị\nDạng luật đặc trưng: {form}\nBiến bắt đầu: {grammar.start}\n\n"
                              + (grammar.to_text() or "Không có luật sinh."))
        self.conversion_result.select(2)

    def _copy_conversion_dot(self):
        aut, kind = self._conversion_automaton, self._conversion_kind
        self.clipboard_clear()
        self.clipboard_append(aut.to_dot(kind))
        self.convert_status.set(f"Đã sao chép mã Graphviz DOT của {kind}.")

    # ------------------------------------------------------------ tab 5
    def _tab_analysis(self, f):
        self._banner(f, "Phân tích ngôn ngữ L₁ của NFA đang dùng hoặc đối chiếu với ngôn ngữ L₂ của một FA khác.")
        body = ttk.Frame(f)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=2, minsize=290)
        body.columnconfigure(1, weight=3, minsize=410)
        body.rowconfigure(0, weight=1)

        properties = ttk.LabelFrame(body, text="Tính chất của L₁", padding=12)
        properties.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.analysis_source = tk.StringVar()
        ttk.Label(properties, textvariable=self.analysis_source, style="Muted.TLabel", wraplength=260).pack(anchor="w")
        ttk.Button(properties, text="Kiểm tra rỗng và vô hạn", command=self._guard(self.on_empty_inf)).pack(anchor="w", pady=(8, 12))
        self.analysis_status = tk.StringVar(value="Chưa phân tích")
        ttk.Label(properties, textvariable=self.analysis_status, style="Section.TLabel", wraplength=260).pack(anchor="w", pady=(0, 8))
        self.out6 = self._text(properties, height=10, wrap="word")
        self.out6.pack(fill="both", expand=True)

        equivalence = ttk.LabelFrame(body, text="Tương đương với L₂", padding=12)
        equivalence.grid(row=0, column=1, sticky="nsew")
        modes = ttk.Frame(equivalence)
        modes.pack(fill="x", pady=(0, 8))
        self.fa2_mode = tk.StringVar(value="Mẫu có sẵn")
        for mode in ("Mẫu có sẵn", "Nhập FA2 thủ công"):
            ttk.Radiobutton(modes, text=mode, value=mode, variable=self.fa2_mode,
                            command=self._toggle_fa2_mode).pack(side="left", padx=(0, 12))

        inputs = ttk.Frame(equivalence)
        inputs.pack(fill="x")
        self.fa2_sample_frame = ttk.Frame(inputs)
        self.cmp_combo = ttk.Combobox(self.fa2_sample_frame, values=self.regular_titles, state="readonly", width=30)
        self.cmp_combo.current(1 if len(self.regular_titles) > 1 else 0)
        self.cmp_combo.pack(fill="x")
        self.cmp_combo.bind("<<ComboboxSelected>>", self._preview_fa2)
        self.fa2_preview = self._text(self.fa2_sample_frame, height=7, wrap="word")
        self.fa2_preview.pack(fill="x", pady=(6, 0))

        self.fa2_manual_frame = ttk.Frame(inputs)
        ttk.Label(self.fa2_manual_frame, text="Mỗi dòng chuyển có dạng q,a,p. Dùng ε cho chuyển rỗng và - cho tập rỗng.",
                  style="Muted.TLabel", wraplength=355, justify="left").pack(anchor="w")
        self.fa2_manual_text = self._text(self.fa2_manual_frame, height=8, editable=True)
        self.fa2_manual_text.pack(fill="x", pady=(6, 0))
        self._set(self.fa2_manual_text, "Q: p0,p1\nSigma: a,b\nStart: p0\nFinal: p1\nTransitions:\np0,a,p1\np1,b,p1\n")
        self.fa2_manual_text.edit_modified(False)
        self.fa2_manual_text.bind("<<Modified>>", self._on_fa2_edit, add="+")

        ttk.Button(equivalence, text="Kiểm tra tương đương", style="Primary.TButton",
                   command=self._guard(self.on_equiv)).pack(anchor="w", pady=(10, 12))
        self.equiv_status = tk.StringVar()
        ttk.Label(equivalence, textvariable=self.equiv_status, style="Section.TLabel", wraplength=355).pack(anchor="w", pady=(0, 8))
        self.equiv_output = self._text(equivalence, height=6, wrap="word")
        self.equiv_output.pack(fill="both", expand=True)
        self._toggle_fa2_mode()

    def _reset_analysis(self):
        source = self._label1() if self.ws.nfa is not None else "Cần tạo NFA từ văn phạm"
        self.analysis_source.set(f"L₁ · {source}")
        self.analysis_status.set("Chưa phân tích")
        self._set(self.out6,
                  "Rỗng · Kiểm tra có đường đi từ trạng thái đầu đến một trạng thái chấp nhận hay không.\n\n"
                  "Vô hạn · Tìm chu trình trong phần DFA vừa đi được từ trạng thái đầu, vừa đi tới trạng thái chấp nhận.\n\n"
                  "Hai tính chất được kiểm tra lại theo Định lý 6 dựa trên số trạng thái DFA.")
        self._reset_equiv()

    def _reset_equiv(self):
        self.equiv_status.set("Chưa so sánh")
        self._set(self.equiv_output,
                  "Duyệt theo chiều rộng trên các cặp trạng thái của hai DFA. Cặp đầu tiên có kết quả chấp nhận khác nhau cho chuỗi phản chứng ngắn nhất.")

    def _on_fa2_edit(self, _event=None):
        if self.fa2_manual_text.edit_modified():
            self.fa2_manual_text.edit_modified(False)
            self._reset_equiv()

    def _preview_fa2(self, _event=None):
        example = ex.EXAMPLES[self.regular_idx[max(self.cmp_combo.current(), 0)]]
        self._set(self.fa2_preview, example.text.replace("->", "→") + "\n\n" + example.note)
        self._reset_equiv()

    def _toggle_fa2_mode(self, _event=None):
        if self.fa2_mode.get() == "Nhập FA2 thủ công":
            self.fa2_sample_frame.pack_forget()
            self.fa2_manual_frame.pack(fill="x")
            self._reset_equiv()
        else:
            self.fa2_manual_frame.pack_forget()
            self.fa2_sample_frame.pack(fill="x")
            self._preview_fa2()

    @staticmethod
    def _parse_manual_fa2(raw: str):
        from core.models import Automaton, EPS

        fields = {}
        transitions = []
        in_transitions = False
        for line_no, raw_line in enumerate(raw.splitlines(), 1):
            line = raw_line.split("#", 1)[0].strip()
            if not line:
                continue
            if in_transitions:
                parts = [part.strip() for part in line.split(",")]
                if len(parts) != 3 or not all(parts):
                    raise ValueError(f"Dòng {line_no}: chuyển trạng thái phải có dạng q,a,p (3 thành phần, phân cách bằng dấu phẩy).")
                transitions.append(tuple(parts))
                continue
            if ":" not in line:
                raise ValueError(f"Dòng {line_no}: thiếu dấu ':' trong phần khai báo.")
            key, value = line.split(":", 1)
            key = key.strip().lower()
            if key in {"transitions", "transition", "delta", "δ"}:
                if value.strip():
                    raise ValueError(f"Dòng {line_no}: hãy để trống sau 'Transitions:' và nhập mỗi chuyển trạng thái ở một dòng riêng.")
                in_transitions = True
                continue
            if key not in {"q", "sigma", "alphabet", "start", "final", "accepting"}:
                raise ValueError(f"Dòng {line_no}: trường '{key}' không hợp lệ. Dùng Q, Sigma, Start, Final, Transitions.")
            if key in fields:
                raise ValueError(f"Dòng {line_no}: trường '{key}' bị khai báo lặp.")
            fields[key] = value.strip()

        required = {"q", "start"}
        missing = required - fields.keys()
        if missing:
            raise ValueError("Thiếu trường bắt buộc: " + ", ".join(sorted(missing)) + ".")
        if "sigma" in fields and "alphabet" in fields:
            raise ValueError("Chỉ khai báo một trong hai trường Sigma hoặc Alphabet.")
        if "final" in fields and "accepting" in fields:
            raise ValueError("Chỉ khai báo một trong hai trường Final hoặc Accepting.")
        if "sigma" not in fields and "alphabet" not in fields:
            raise ValueError("Thiếu trường Sigma: hãy khai báo bảng chữ cái, có thể dùng '-' nếu rỗng.")
        if "final" not in fields and "accepting" not in fields:
            raise ValueError("Thiếu trường Final: hãy khai báo trạng thái kết thúc, có thể dùng '-' nếu rỗng.")

        def parse_set(value, field_name):
            if value.strip() in {"", "-", "∅"}:
                return set()
            values = [item.strip() for item in value.split(",")]
            if any(not item for item in values):
                raise ValueError(f"Trường {field_name} có phần tử rỗng hoặc dấu phẩy thừa.")
            if len(values) != len(set(values)):
                raise ValueError(f"Trường {field_name} có phần tử bị lặp.")
            return set(values)

        states = parse_set(fields["q"], "Q")
        alphabet = parse_set(fields.get("sigma", fields.get("alphabet", "")), "Sigma")
        accepting = parse_set(fields.get("final", fields.get("accepting", "")), "Final")
        if EPS in alphabet:
            raise ValueError("Ký hiệu ε chỉ dùng trong chuyển trạng thái rỗng. Hãy bỏ ε khỏi Sigma.")
        start = fields["start"].strip()
        if not start:
            raise ValueError("Trạng thái bắt đầu không được để trống.")
        if start not in states:
            raise ValueError(f"Trạng thái bắt đầu '{start}' không thuộc Q.")
        unknown_finals = accepting - states
        if unknown_finals:
            raise ValueError("Trạng thái kết thúc không thuộc Q: " + ", ".join(sorted(unknown_finals)) + ".")

        aut = Automaton(set(states), set(alphabet), {}, start, set(accepting))
        for source, symbol, target in transitions:
            if source not in states:
                raise ValueError(f"Trạng thái nguồn '{source}' không thuộc Q.")
            if target not in states:
                raise ValueError(f"Trạng thái đích '{target}' không thuộc Q.")
            if symbol != EPS and symbol not in alphabet:
                raise ValueError(f"Ký hiệu '{symbol}' không thuộc Sigma. Nếu là epsilon, hãy ghi ε.")
            aut.add_transition(source, symbol, target)
        return aut

    def _label1(self):
        return getattr(self, "current_grammar_label", "văn phạm hiện tại")

    def on_empty_inf(self):
        if not self._need_nfa():
            return
        from analysis.language_analysis import (
            is_empty_graph, is_empty_theorem, is_infinite_graph, is_infinite_theorem, reachable,
        )

        nfa = self.ws.nfa
        dfa = to_dfa(nfa)
        dfa_size = len(dfa.states)
        empty, infinite = is_empty_graph(nfa), is_infinite_graph(dfa)
        empty_check, infinite_check = is_empty_theorem(dfa), is_infinite_theorem(dfa)
        reachable_finals = reachable(nfa) & nfa.accepting
        finals = "{" + ", ".join(sorted(reachable_finals)) + "}" if reachable_finals else "∅"
        language = "Ngôn ngữ rỗng" if empty else ("Ngôn ngữ vô hạn" if infinite else "Ngôn ngữ hữu hạn")
        if (empty, infinite) != (empty_check, infinite_check):
            language = "Hai phương pháp cho kết quả khác nhau"
        self.analysis_status.set(language)
        self._set(self.out6, "\n".join((
            "XÉT TÍNH RỖNG",
            f"Đồ thị · Trạng thái chấp nhận đi được từ q₀: {finals}.",
            f"Định lý 6 · {'Không có' if empty_check else 'Có'} chuỗi được nhận với 0 ≤ |w| < {dfa_size}.",
            "",
            "XÉT TÍNH VÔ HẠN",
            f"Đồ thị · {'Có' if infinite else 'Không có'} chu trình trên đường đi từ trạng thái đầu đến một trạng thái chấp nhận của DFA.",
            f"Định lý 6 · {'Có' if infinite_check else 'Không có'} chuỗi được nhận với {dfa_size} ≤ |w| < {2 * dfa_size}.",
            "",
            f"n = {dfa_size} (số trạng thái của DFA dùng trong Định lý 6).",
        )))

    def on_equiv(self):
        if not self._need_nfa():
            return
        from analysis.language_analysis import equivalent

        self._reset_equiv()
        if self.fa2_mode.get() == "Nhập FA2 thủ công":
            self.fa2_manual_text.edit_modified(False)
            n2 = self._parse_manual_fa2(self.fa2_manual_text.get("1.0", "end"))
            label2 = "FA2 nhập tay"
        else:
            idx = self.regular_idx[self.cmp_combo.current() if self.cmp_combo.current() >= 0 else 0]
            e, _, n2 = L.build_example_nfa(idx)
            label2 = e.title
        n1 = self.ws.nfa
        same, word, accepts_word = equivalent(n1, n2)
        alphabet = ", ".join(sorted(n1.alphabet | n2.alphabet))
        alphabet_set = "{" + alphabet + "}" if alphabet else "∅"
        details = [f"L₁ · {self._label1()}", f"L₂ · {label2}", f"Σ₁ ∪ Σ₂ = {alphabet_set}", ""]
        if same:
            self.equiv_status.set("Hai ngôn ngữ tương đương")
            details.append("Mọi cặp trạng thái đi được đều có cùng kết quả chấp nhận.")
        else:
            self.equiv_status.set("Hai ngôn ngữ khác nhau")
            witness = repr(word) if word else "ε (chuỗi rỗng)"
            winner, loser = ("L₁", "L₂") if accepts_word == "a" else ("L₂", "L₁")
            details.extend((f"Chuỗi phản chứng ngắn nhất · {witness}", f"{winner} chấp nhận. {loser} từ chối."))
        self._set(self.equiv_output, "\n".join(details))

    # ------------------------------------------------------------ tab 6
    def _tab_checks(self, f):
        self._banner(f, "Chạy bộ ca kiểm thử có sẵn. Các nhóm chuyển đổi so sánh chuỗi đến độ dài k trên từng mẫu.")
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text="Độ dài tối đa k").pack(side="left")
        self.chk_k = tk.StringVar(value="5")
        ttk.Spinbox(top, from_=0, to=8, textvariable=self.chk_k, width=4).pack(side="left", padx=(6, 12))
        ttk.Button(top, text="Chạy cả bộ kiểm thử", style="Primary.TButton", command=self._guard(self.on_checks)).pack(side="left")
        self.checks_status = tk.StringVar(value="Chưa chạy")
        ttk.Label(top, textvariable=self.checks_status, style="Section.TLabel").pack(side="left", padx=14)

        self.checks_table = ttk.Treeview(f, columns=("name", "ok", "failed"), show="headings", height=6,
                                        selectmode="browse")
        for key, label, width in (("name", "Nhóm kiểm thử", 420), ("ok", "Đạt", 75), ("failed", "Lỗi", 75)):
            self.checks_table.heading(key, text=label)
            self.checks_table.column(key, width=width, stretch=key == "name", anchor="w" if key == "name" else "center")
        self.checks_table.pack(fill="x", pady=(10, 12))
        self.checks_table.bind("<<TreeviewSelect>>", self._show_check_group)
        self.checks_table.tag_configure("failed", foreground="#a1282e")

        from verification.cross_checks import CHECKS
        self.checks_groups = {}
        for key, title, _ in CHECKS:
            self.checks_table.insert("", "end", iid=key, values=(f"{key}   {title}", "—", "—"))

        ttk.Label(f, text="Chi tiết nhóm đang chọn", style="Section.TLabel").pack(anchor="w", pady=(0, 6))
        self.checks_output = self._text(f, height=10, wrap="word")
        self.checks_output.pack(fill="both", expand=True)
        self._set(self.checks_output, "Sau khi chạy, chọn một nhóm để đọc kết quả từng ca.")

    @staticmethod
    def _read_check_limit(value):
        try:
            k = int(value)
        except ValueError:
            raise ValueError("Độ dài k phải là số nguyên từ 0 đến 8.") from None
        if not 0 <= k <= 8:
            raise ValueError("Độ dài k phải là số nguyên từ 0 đến 8.")
        return k

    def on_checks(self):
        from verification.cross_checks import CHECKS

        k = self._read_check_limit(self.chk_k.get())
        self.configure(cursor="watch")
        self.update_idletasks()
        try:
            self.checks_groups = {key: run(k) for key, _, run in CHECKS}
        finally:
            self.configure(cursor="")
        passed = failed = 0
        for key, title, _ in CHECKS:
            cases = self.checks_groups[key]
            ok = sum(case_ok for _, case_ok, _ in cases)
            errors = len(cases) - ok
            passed += ok
            failed += errors
            self.checks_table.item(key, values=(f"{key}   {title}", ok, errors), tags=("failed",) if errors else ())
        self.checks_status.set(f"k = {k}   ·   {passed}/{passed + failed} ca đạt   ·   {failed} lỗi")
        if not self.checks_table.selection():
            self.checks_table.selection_set(next(iter(self.checks_groups)))
        self._show_check_group()

    def _show_check_group(self, _event=None):
        selected = self.checks_table.selection()
        cases = self.checks_groups.get(selected[0]) if selected else None
        if cases is not None:
            self._set(self.checks_output, "\n\n".join(
                f"{'ĐẠT' if ok else 'LỖI'}  ·  {ex.BY_KEY[name].title if name in ex.BY_KEY else name}\n{detail}"
                for name, ok, detail in cases
            ))

    def _tab_demo(self, f):
        self._banner(f, "Dùng một văn phạm mẫu để theo dõi các bước từ phân loại đến phân tích và kiểm thử.")
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text="Văn phạm mẫu").pack(side="left")
        self.demo_combo = ttk.Combobox(top, values=self.titles, state="readonly", width=29)
        self.demo_combo.current(0)
        self.demo_combo.pack(side="left", padx=(6, 14))
        ttk.Label(top, text="Độ dài tối đa k").pack(side="left")
        self.demo_k = tk.StringVar(value="5")
        ttk.Spinbox(top, from_=0, to=8, textvariable=self.demo_k, width=4).pack(side="left", padx=(6, 12))
        ttk.Button(top, text="Chạy demo", style="Primary.TButton", command=self._guard(self.on_demo)).pack(side="left")

        body = ttk.PanedWindow(f, orient="horizontal")
        body.pack(fill="both", expand=True, pady=(12, 0))
        guide = ttk.Frame(body, padding=(0, 0, 10, 0))
        report = ttk.Frame(body, padding=(10, 0, 0, 0))
        body.add(guide, weight=0)
        body.add(report, weight=1)
        ttk.Label(guide, text="Các bước", style="Section.TLabel").pack(anchor="w", pady=(0, 6))
        self.demo_steps = ttk.Treeview(guide, show="tree", height=9, selectmode="browse")
        self.demo_steps.column("#0", width=262, minwidth=180)
        self.demo_steps.pack(fill="both", expand=True)
        self.demo_steps.bind("<<TreeviewSelect>>", self._show_demo_step)
        self.demo_status = tk.StringVar(value="Kết quả demo")
        ttk.Label(report, textvariable=self.demo_status, style="Section.TLabel", wraplength=430).pack(anchor="w", pady=(0, 6))
        self.demo_output = self._text(report, height=16)
        self.demo_output.configure(width=32)
        self.demo_output.pack(fill="both", expand=True)
        self.demo_sections = []
        self._set(self.demo_output, "Chọn văn phạm và chạy demo để xem kết quả theo từng bước.")

    def on_demo(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from demo import run_demo

        k = self._read_check_limit(self.demo_k.get())
        example = ex.EXAMPLES[max(self.demo_combo.current(), 0)]
        transcript = StringIO()
        self.configure(cursor="watch")
        self.update_idletasks()
        try:
            with redirect_stdout(transcript):
                run_demo(example.key, k)
        finally:
            self.configure(cursor="")

        chunks = transcript.getvalue().split("=" * 72)
        self.demo_sections = [(heading.strip(), detail.strip()) for heading, detail in zip(chunks[1::2], chunks[2::2])]
        self.demo_steps.delete(*self.demo_steps.get_children())
        names = (
            "Đọc và phân loại văn phạm", "Chuẩn hóa và dựng NFA", "Mô phỏng chuỗi",
            "Đối chiếu văn phạm với NFA", "Chuyển NFA → DFA", "Chuyển FA → Văn phạm",
            "Phân tích ngôn ngữ", "Tổng kết kiểm thử",
        )
        for i, title in enumerate(names[:len(self.demo_sections)]):
            self.demo_steps.insert("", "end", iid=str(i), text=title)
        self.demo_steps.selection_set("0")
        self._show_demo_step()

    def _show_demo_step(self, _event=None):
        selected = self.demo_steps.selection()
        if selected:
            heading, detail = self.demo_sections[int(selected[0])]
            self.demo_status.set(self.demo_steps.item(selected[0], "text"))
            lines = heading.splitlines()[1:]
            self._set(self.demo_output, "\n\n".join((*lines, detail)))


def main():
    App().mainloop()


if __name__ == "__main__":
    main()
