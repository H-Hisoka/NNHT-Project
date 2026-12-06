from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from core.grammar_parser import GrammarError
from core.models import EPS
from simulation.simulator import find_accepting_path
import ui.logic as L
from ui.draw import make_view_class
import verification.examples as ex


AutomatonView = make_view_class()


class GrammarSimulationPage:
    def _tab_grammar(self, page):
        examples = ttk.Frame(page)
        examples.pack(fill="x")
        ttk.Label(examples, text="Văn phạm mẫu").pack(side="left")
        self.example_combo = ttk.Combobox(examples, values=self.titles, state="readonly", width=36)
        self.example_combo.pack(side="left", padx=8)
        self.example_combo.bind("<<ComboboxSelected>>", self._update_example_note)
        ttk.Button(examples, text="Nạp ví dụ", command=self._guard(self.on_load_example)).pack(side="left")
        self.example_note = tk.StringVar()
        note = ttk.Label(page, textvariable=self.example_note, style="Muted.TLabel", justify="left")
        note.pack(fill="x", pady=(5, 14))
        note.bind("<Configure>", lambda event: note.configure(wraplength=max(event.width, 1)))

        body = ttk.PanedWindow(page, orient="horizontal")
        body.pack(fill="both", expand=True)
        editor = ttk.Frame(body, padding=(0, 0, 12, 0))
        model = ttk.Frame(body, padding=(12, 0, 0, 0))
        body.add(editor, weight=1)
        body.add(model, weight=2)

        ttk.Label(editor, text="Luật sinh", style="Section.TLabel").pack(anchor="w")
        ttk.Label(
            editor, text="Ví dụ:  A → aB | b | ε\nChữ hoa hoặc <Tên> là biến. # mở đầu chú thích.",
            style="Muted.TLabel", justify="left", wraplength=295,
        ).pack(anchor="w", pady=(3, 6))
        self.grammar_text = self._text(editor, height=6, wrap="word", editable=True)
        self.grammar_text.configure(width=32)
        self.grammar_text.pack(fill="x")
        self.grammar_text.edit_modified(False)
        self.grammar_dirty = False
        self._applied_grammar = ""
        self._applied_source_status = ""
        self._applied_feedback = ""
        self.grammar_text.bind("<<Modified>>", self._on_grammar_edit)
        self.grammar_text.bind("<Control-Return>", self._convert_from_editor)

        ttk.Button(
            editor, text="Phân loại và tạo NFA", style="Primary.TButton",
            command=self._guard(self.on_convert),
        ).pack(anchor="w", pady=(8, 4))
        self.grammar_feedback = tk.StringVar()
        feedback = ttk.Label(
            editor, textvariable=self.grammar_feedback, style="Muted.TLabel", wraplength=295,
        )
        feedback.pack(anchor="w", fill="x", pady=(0, 12))
        feedback.bind("<Configure>", lambda event: feedback.configure(wraplength=max(event.width, 1)))
        ttk.Label(
            editor, text="Phân loại và nhật ký chuyển đổi", style="Section.TLabel",
        ).pack(anchor="w", pady=(0, 5))
        self.info_text = self._text(editor, height=8, wrap="word")
        self.info_text.configure(width=32)
        self.info_text.pack(fill="both", expand=True)

        ttk.Label(model, text="Ôtômát từ văn phạm", style="Section.TLabel").pack(anchor="w", pady=(0, 5))
        views = ttk.Notebook(model)
        views.pack(fill="both", expand=True)
        diagram = ttk.Frame(views, padding=6)
        views.add(diagram, text="Sơ đồ")
        self.view1 = AutomatonView(diagram, height=270)
        self.view1.pack(fill="both", expand=True)
        for attr, title, help_text, wrap in (
            ("table_text", "Bảng δ", "Mỗi ô liệt kê các trạng thái có thể đến sau một ký hiệu.", "none"),
            ("definition_text", "Định nghĩa", "M = (Q, Σ, δ, q₀, F) và danh sách cung chuyển.", "word"),
            ("dot_text", "Mã DOT", "Sao chép mã DOT để mở sơ đồ trong Graphviz.", "none"),
        ):
            panel = ttk.Frame(views, padding=8)
            views.add(panel, text=title)
            ttk.Label(
                panel, text=help_text, style="Muted.TLabel", wraplength=320,
            ).pack(anchor="w", pady=(0, 6))
            output = self._text(panel, height=10, wrap=wrap)
            output.configure(width=28)
            output.pack(fill="both", expand=True)
            setattr(self, attr, output)

    def _update_example_note(self, _event=None):
        i = self.example_combo.current()
        self.example_note.set(ex.EXAMPLES[i].note if i >= 0 else "")

    def _convert_from_editor(self, _event):
        self._guard(self.on_convert)()
        return "break"

    def _on_grammar_edit(self, _event=None):
        if not self.grammar_text.edit_modified():
            return
        self.grammar_text.edit_modified(False)
        self.grammar_dirty = self.grammar_text.get("1.0", "end-1c") != self._applied_grammar
        if self.grammar_dirty:
            self.source_status.set("Văn phạm có chỉnh sửa chưa áp dụng")
            self.grammar_feedback.set("Nhấn Phân loại và tạo NFA để áp dụng thay đổi.")
        else:
            self.source_status.set(self._applied_source_status)
            self.grammar_feedback.set(self._applied_feedback)

    def on_load_example(self):
        example = ex.EXAMPLES[max(self.example_combo.current(), 0)]
        self._update_example_note()
        self._set(self.grammar_text, example.text)
        self.on_convert()

    def on_convert(self):
        raw = self.grammar_text.get("1.0", "end-1c")
        self._applied_grammar = raw
        self.grammar_dirty = False
        self.grammar_text.edit_modified(False)
        self.current_grammar_label = next(
            (e.title for e in ex.EXAMPLES if e.text.strip() == raw.strip()),
            "Văn phạm tự nhập",
        )
        try:
            report = self.ws.load(raw)
        except GrammarError as err:
            report = f"Lỗi đọc văn phạm\n\n{err}"
            feedback = "Cần sửa cú pháp trong phần Luật sinh."
            self._applied_source_status = "Văn phạm có lỗi cú pháp"
        else:
            if self.ws.nfa is None:
                feedback = "Xem lý do phân loại trong nhật ký bên dưới."
                self._applied_source_status = f"{self.current_grammar_label} · Chưa tạo NFA"
            else:
                count = len(self.ws.nfa.states)
                feedback = f"Đã tạo NFA với {count} trạng thái."
                self._applied_source_status = f"{self.current_grammar_label} · NFA {count} trạng thái"
        self._applied_feedback = feedback
        self.grammar_feedback.set(feedback)
        self.source_status.set(self._applied_source_status)
        self._set(self.info_text, report)
        nfa = self.ws.nfa
        self.view1.show(nfa)
        unavailable = "Kết quả sẽ hiển thị sau khi tạo được NFA."
        self._set(self.table_text, nfa.to_table() if nfa is not None else unavailable)
        self._set(self.definition_text, nfa.describe() if nfa is not None else unavailable)
        self._set(self.dot_text, nfa.to_dot("NFA") if nfa is not None else unavailable)
        self._reset_results()

    def _tab_sim(self, page):
        self._banner(page, "Theo dõi tập trạng thái của NFA sau mỗi ký hiệu. Để trống ô chuỗi để thử ε.")
        toolbar = ttk.Frame(page)
        toolbar.pack(fill="x")
        ttk.Label(toolbar, text="Chuỗi nhập").pack(side="left")
        self.sim_var = tk.StringVar(value="abb")
        entry = ttk.Entry(toolbar, textvariable=self.sim_var, width=20)
        entry.pack(side="left", padx=8)
        entry.bind("<Return>", self._guard(self.on_sim_all))
        ttk.Button(toolbar, text="Khởi tạo", command=self._guard(self.on_sim_reset)).pack(side="left")
        ttk.Button(toolbar, text="Bước tiếp", command=self._guard(self.on_sim_step)).pack(side="left", padx=6)
        ttk.Button(
            toolbar, text="Chạy hết", style="Primary.TButton", command=self._guard(self.on_sim_all),
        ).pack(side="left")

        details = ttk.Frame(page)
        details.pack(fill="x", pady=(6, 13))
        self.sim_alphabet = tk.StringVar()
        self.sim_status = tk.StringVar()
        ttk.Label(
            details, textvariable=self.sim_alphabet, style="Muted.TLabel", wraplength=510, justify="left",
        ).pack(side="left")
        self.sim_status_label = ttk.Label(details, textvariable=self.sim_status, style="Section.TLabel")
        self.sim_status_label.pack(side="right")

        ttk.Label(page, text="Sơ đồ NFA", style="Section.TLabel").pack(anchor="w")
        self.view2 = AutomatonView(page, height=150)
        self.view2.pack(fill="both", expand=True, pady=(5, 8))
        self.sim_cursor = tk.StringVar()
        ttk.Label(
            page, textvariable=self.sim_cursor, style="Muted.TLabel", wraplength=600,
        ).pack(anchor="w", pady=(0, 9))
        ttk.Label(page, text="Vết mô phỏng", style="Section.TLabel").pack(anchor="w", pady=(0, 5))
        self.trace_text = self._text(page, height=7, wrap="word")
        self.trace_text.pack(fill="x")
        self.sim_var.trace_add("write", self._on_sim_input)

    def _on_sim_input(self, *args):
        if self.stepper is not None:
            self._reset_simulation()

    def _reset_simulation(self):
        self.stepper = None
        nfa = self.ws.nfa
        self.view2.show(nfa)
        if nfa is not None:
            alphabet = "{" + ", ".join(sorted(nfa.alphabet)) + "}" if nfa.alphabet else "∅"
            self.sim_alphabet.set(f"Bảng chữ cái   Σ = {alphabet}")
        else:
            self.sim_alphabet.set("Chưa có NFA")
        self.sim_status.set("Sẵn sàng" if nfa is not None else "")
        self.sim_status_label.configure(foreground="#202820")
        self.sim_cursor.set("")
        self._set(self.trace_text, "")

    def on_sim_reset(self):
        if self._need_nfa():
            self.stepper = L.Stepper(self.ws.nfa, self.sim_var.get().strip())
            self._sim_refresh()

    def on_sim_step(self):
        if not self._need_nfa():
            return
        if self.stepper is None:
            self.stepper = L.Stepper(self.ws.nfa, self.sim_var.get().strip())
        self.stepper.step()
        self._sim_refresh()

    def on_sim_all(self):
        if not self._need_nfa():
            return
        if self.stepper is None:
            self.stepper = L.Stepper(self.ws.nfa, self.sim_var.get().strip())
        while not self.stepper.done:
            self.stepper.step()
        self._sim_refresh()

    def _sim_refresh(self):
        step = self.stepper
        self.view2.show(step.aut, highlight=step.cur)
        current = "{" + ", ".join(sorted(step.cur)) + "}" if step.cur else "∅"
        self.sim_cursor.set(
            f"Tập trạng thái hiện tại: {current} · Ký hiệu tiếp theo: "
            + (repr(step.w[step.pos]) if not step.done else "đã đọc hết chuỗi")
        )
        trace = [f"Chuỗi: {step.w or EPS}  ·  Độ dài: {len(step.w)}", "", *step.lines]
        color = "#202820"
        status = f"Đã đọc {step.pos}/{len(step.w)} ký hiệu"
        if step.done:
            if step.accepted:
                path = find_accepting_path(step.aut, step.w)
                route = step.aut.start + "".join(f" —{symbol}→ {end}" for _, symbol, end in path)
                trace += ["", f"Một đường đi chấp nhận: {route}"]
                status, color = "Chấp nhận", "#244e3e"
            else:
                trace += ["", f"Từ chối: tập trạng thái cuối {current} không giao với F."]
                status, color = "Từ chối", "#8b3728"
        self._set(self.trace_text, "\n".join(trace))
        self.trace_text.see("end")
        self.sim_status.set(status)
        self.sim_status_label.configure(foreground=color)
