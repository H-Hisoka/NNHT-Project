"""gui.py - Giao diện Tkinter cho đồ án Finite Automaton và Grammar.

Chạy:  python main.py --gui   (hoặc  python -m ui)
Phần xử lý nằm ở ui/logic.py, phần vẽ ở ui/draw.py.
Linux: nếu báo thiếu tkinter, cài bằng  sudo apt install python3-tk
"""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText

import verification.examples as ex
import ui.logic as L
from ui.draw import make_view_class
from core.grammar_parser import GrammarError
from conversion.nfa_to_dfa import to_dfa, complete_dfa

AutomatonView = make_view_class()
MONO = "TkFixedFont"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Finite Automaton & Grammar - Ngôn ngữ hình thức")
        self.geometry("1360x860")
        self.minsize(1120, 700)
        self._setup_style()
        self.ws = L.Workspace()
        self.stepper = None
        self.titles = [e.title for e in ex.EXAMPLES]
        self.regular_idx = [i for i, e in enumerate(ex.EXAMPLES) if e.regular]
        self.regular_titles = [ex.EXAMPLES[i].title for i in self.regular_idx]

        # Thanh tiêu đề giúp người demo nhìn thấy luồng xử lý và nguồn dữ liệu hiện tại.
        header = ttk.LabelFrame(self, text="CÁCH ĐỌC HỆ THỐNG", padding=(10, 6))
        header.pack(fill="x", padx=8, pady=(8, 3))
        ttk.Label(
            header,
            text="HỆ THỐNG MÔ PHỎNG VÀ PHÂN TÍCH NGÔN NGỮ HÌNH THỨC",
            style="Hero.TLabel",
        ).pack(anchor="w", pady=(0, 5))
        ttk.Label(
            header,
            text="LUỒNG CHÍNH   1. Grammar → NFA   →   2. Mô phỏng / 3. Đối chứng   →   4. NFA ↔ DFA",
            style="Flow.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            header,
            text="CÁC CHỨC NĂNG KHÁC   5. Phân tích ngôn ngữ   |   6. Kiểm thử tổng hợp",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(3, 6))
        self.source_status = tk.StringVar(value="NGUỒN DỮ LIỆU   Chưa nạp văn phạm")
        ttk.Label(header, textvariable=self.source_status, style="Status.TLabel").pack(anchor="w")

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=8, pady=(3, 8))
        tabs = (
            (self._tab_grammar, "1. Grammar → NFA"),
            (self._tab_sim, "2. Mô phỏng"),
            (self._tab_compare, "3. Đối chứng"),
            (self._tab_dfa, "4. NFA ↔ DFA"),
            (self._tab_analysis, "5. Phân tích"),
            (self._tab_checks, "6. Kiểm thử"),
        )
        for build, name in tabs:
            frame = ttk.Frame(nb, padding=10)
            nb.add(frame, text=name)
            build(frame)
        self.example_combo.current(0)
        self.on_load_example()

    def _setup_style(self):
        """Thiết lập giao diện thống nhất, dễ đọc khi trình chiếu."""
        self.configure(background="#eef2f7")
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background="#eef2f7")
        style.configure("TLabel", background="#eef2f7", foreground="#243247", font=("Segoe UI", 10))
        style.configure("TLabelframe", background="#f7f9fc", bordercolor="#cbd5e1", relief="solid")
        style.configure("TLabelframe.Label", background="#f7f9fc", foreground="#334a68", font=("Segoe UI", 9, "bold"))
        style.configure("Hero.TLabel", background="#f7f9fc", foreground="#183153", font=("Segoe UI", 15, "bold"))
        style.configure("Flow.TLabel", background="#f7f9fc", foreground="#1d4e89", font=("Segoe UI", 10, "bold"))
        style.configure("Muted.TLabel", background="#f7f9fc", foreground="#64748b", font=("Segoe UI", 9))
        style.configure("Status.TLabel", background="#e5f3eb", foreground="#17633b", padding=(8, 5), font=("Segoe UI", 9, "bold"))
        style.configure("TButton", padding=(10, 6), font=("Segoe UI", 9, "bold"), background="#e2eaf4", foreground="#1e3a5f")
        style.map("TButton", background=[("active", "#cbdcf0"), ("pressed", "#b8cde5")])
        style.configure("TNotebook", background="#eef2f7", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(12, 8), font=("Segoe UI", 9, "bold"), background="#dfe7f1", foreground="#40536b")
        style.map("TNotebook.Tab", background=[("selected", "#ffffff"), ("active", "#edf3fa")], foreground=[("selected", "#174a7e")])
        style.configure("Treeview", rowheight=27, font=("Segoe UI", 9), background="#ffffff", fieldbackground="#ffffff")
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#e4ebf4", foreground="#263b53", padding=(6, 7))
        style.map("Treeview", background=[("selected", "#cfe2f7")], foreground=[("selected", "#142d4e")])
        self.option_add("*Font", ("Segoe UI", 10))

    # ------------------------------------------------------------ tiện ích
    @staticmethod
    def _banner(parent, text):
        """Mô tả ngắn: tab làm gì, cần dữ liệu nào và tạo ra kết quả gì."""
        panel = ttk.LabelFrame(parent, text="MỤC ĐÍCH • ĐẦU VÀO • KẾT QUẢ", padding=(12, 8))
        panel.pack(fill="x", pady=(0, 10))
        ttk.Label(
            panel, text=text, foreground="#334155",
            font=("Segoe UI", 9), wraplength=1240, justify="left"
        ).pack(anchor="w", fill="x")

    @staticmethod
    def _text(parent, height=10, wrap="none"):
        t = ScrolledText(parent, height=height, wrap=wrap, font=MONO)
        return t

    @staticmethod
    def _set(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)

    def _need_nfa(self) -> bool:
        if self.ws.nfa is None:
            messagebox.showwarning("Chưa có NFA", "Văn phạm hiện tại chưa chuyển được sang NFA "
                                   "(chưa nạp hoặc không phải loại 3). Hãy sửa ở tab 1.")
            return False
        return True

    def _second_nfa(self):
        idx = self.regular_idx[self.second_combo.current() if self.second_combo.current() >= 0 else 0]
        return L.build_example_nfa(idx)

    def _guard(self, fn):
        def run(*a):
            try:
                fn(*a)
            except (GrammarError, ValueError) as err:
                messagebox.showerror("Lỗi", str(err))
        return run

    # ------------------------------------------------------------ tab 1
    def _tab_grammar(self, f):
        self._banner(f, "VAI TRÒ: Điểm bắt đầu của luồng chính. ĐẦU VÀO: văn phạm do bạn nhập hoặc chọn ví dụ. XỬ LÝ: phân loại → chuẩn hóa → chuyển Grammar thành NFA. ĐẦU RA: sơ đồ NFA, bảng δ và nhật ký chuyển đổi. Các chức năng khác sử dụng kết quả tại đây.")
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text="Ví dụ:").pack(side="left")
        self.example_combo = ttk.Combobox(top, values=self.titles, state="readonly", width=48)
        self.example_combo.pack(side="left", padx=6)
        ttk.Button(top, text="Nạp ví dụ", command=self._guard(self.on_load_example)).pack(side="left")
        ttk.Button(top, text="Phân loại + chuyển sang NFA", command=self._guard(self.on_convert)).pack(side="left", padx=10)
        body = ttk.PanedWindow(f, orient="horizontal")
        body.pack(fill="both", expand=True, pady=6)
        left = ttk.Frame(body)
        right = ttk.Frame(body)
        body.add(left, weight=2)
        body.add(right, weight=3)
        ttk.Label(left, text="Văn phạm (mỗi dòng: A -> aB | b | ε ; chữ HOA là biến):").pack(anchor="w")
        self.grammar_text = self._text(left, height=9)
        self.grammar_text.pack(fill="x")
        ttk.Label(left, text="Phân loại, chuẩn hóa và nhật ký chuyển đổi:").pack(anchor="w", pady=(8, 0))
        self.info_text = self._text(left, height=14, wrap="word")
        self.info_text.pack(fill="both", expand=True)
        self.view1 = AutomatonView(right, height=320)
        self.view1.pack(fill="both", expand=True)
        ttk.Label(right, text="Bảng chuyển trạng thái δ:").pack(anchor="w", pady=(6, 0))
        self.table_text = self._text(right, height=8)
        self.table_text.pack(fill="x")

    def on_load_example(self):
        i = max(self.example_combo.current(), 0)
        self._set(self.grammar_text, ex.EXAMPLES[i].text)
        self.on_convert()

    def on_convert(self):
        self.stepper = None
        try:
            report = self.ws.load(self.grammar_text.get("1.0", "end"))
        except GrammarError as err:
            self.ws.grammar = self.ws.nfa = None
            self.source_status.set("Nguồn hiện tại: văn phạm có lỗi cú pháp — hãy kiểm tra lại Tab 1")
            self._set(self.info_text, f"Lỗi đọc văn phạm: {err}")
            self.view1.show(None)
            self.view2.show(None)
            self.view4.show(None)
            self._set(self.table_text, "")
            return
        self._set(self.info_text, report)
        raw = self.grammar_text.get("1.0", "end").strip()
        matching = next((e.title for e in ex.EXAMPLES if e.text.strip() == raw), None)
        self.current_grammar_label = matching or "Văn phạm nhập tay / đã chỉnh sửa"
        if self.ws.nfa is None:
            self.source_status.set(f"Nguồn hiện tại: {self.current_grammar_label} | KHÔNG phải văn phạm chính quy — chưa tạo NFA")
        else:
            alpha = ", ".join(sorted(self.ws.grammar.terminals)) or "∅"
            self.source_status.set(
                f"Nguồn hiện tại: {self.current_grammar_label} | Σ = {{{alpha}}} | "
                f"NFA: {len(self.ws.nfa.states)} trạng thái | Đã có dữ liệu đầu vào cho các chức năng liên quan"
            )
        self.view1.show(self.ws.nfa, caption="NFA thu được (vòng đôi = trạng thái chấp nhận)")
        self._set(self.table_text, self.ws.nfa.to_table() if self.ws.nfa else "")
        self.view2.show(self.ws.nfa)
        self.view4.show(self.ws.nfa)
        self._set(self.trace_text, "")
        self.sim_status.set("")

    # ------------------------------------------------------------ tab 2
    def _tab_sim(self, f):
        self._banner(f, "VAI TRÒ: Kiểm tra một chuỗi trên NFA. CẦN: NFA hợp lệ đã tạo ở Tab 1. NHẬP: chuỗi thuộc bảng chữ cái Σ; để trống là ε. KẾT QUẢ: tập trạng thái sau mỗi ký tự và kết luận CHẤP NHẬN / TỪ CHỐI.")
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text="Chuỗi nhập (để trống = ε):").pack(side="left")
        self.sim_var = tk.StringVar(value="abb")
        ttk.Entry(top, textvariable=self.sim_var, width=26).pack(side="left", padx=6)
        ttk.Button(top, text="Bắt đầu / Reset", command=self._guard(self.on_sim_reset)).pack(side="left")
        ttk.Button(top, text="Bước tiếp", command=self._guard(self.on_sim_step)).pack(side="left", padx=4)
        ttk.Button(top, text="Chạy hết", command=self._guard(self.on_sim_all)).pack(side="left")
        self.sim_status = tk.StringVar()
        ttk.Label(top, textvariable=self.sim_status, font=("TkDefaultFont", 11, "bold")).pack(side="left", padx=14)
        self.view2 = AutomatonView(f, height=320)
        self.view2.pack(fill="both", expand=True, pady=6)
        self.trace_text = self._text(f, height=9)
        self.trace_text.pack(fill="x")

    def on_sim_reset(self):
        if not self._need_nfa():
            return
        self.stepper = L.Stepper(self.ws.nfa, self.sim_var.get().strip())
        self._sim_refresh()

    def on_sim_step(self):
        if not self._need_nfa():
            return
        if self.stepper is None:
            self.on_sim_reset()
            return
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
        s = self.stepper
        self.view2.show(self.ws.nfa, highlight=s.cur, caption=f"Đã đọc {s.pos}/{len(s.w)} ký tự (ô vàng = tập trạng thái hiện tại)")
        self._set(self.trace_text, "\n".join(s.lines))
        self.sim_status.set(("CHẤP NHẬN" if s.accepted else "TỪ CHỐI") if s.done else f"đang đọc... ({s.pos}/{len(s.w)})")

    # ------------------------------------------------------------ tab 3
    def _tab_compare(self, f):
        self._banner(f, "VAI TRÒ: Đối chiếu văn phạm G với NFA tạo ở Tab 1. CHƯƠNG TRÌNH: liệt kê các chuỗi trong Σ* có độ dài ≤ k, rồi kiểm tra G có sinh và NFA có nhận từng chuỗi hay không. PHẠM VI: đây là kiểm tra hữu hạn đến k; không có sai lệch trong phạm vi này chưa đủ để kết luận L(G) = L(M) với mọi chuỗi.")
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text="Độ dài tối đa k:").pack(side="left")
        self.k_var = tk.IntVar(value=6)
        ttk.Spinbox(top, from_=1, to=9, textvariable=self.k_var, width=4).pack(side="left", padx=6)
        ttk.Button(top, text="Đối chiếu Σ* đến độ dài k", command=self._guard(self.on_compare)).pack(side="left")
        self.cmp_summary = tk.StringVar()
        ttk.Label(top, textvariable=self.cmp_summary, font=("TkDefaultFont", 10, "bold")).pack(side="left", padx=12)
        cols = ("w", "g", "m", "ok")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=14)
        for c, t, w in (("w", "Chuỗi", 260), ("g", "Văn phạm sinh được", 160), ("m", "NFA chấp nhận", 140), ("ok", "Khớp", 80)):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="center")
        self.tree.tag_configure("bad", background="#f8c6c6")
        self.tree.tag_configure("yes", background="#d9f2d9")
        self.tree.pack(fill="both", expand=True, pady=6)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        ttk.Label(f, text="Dẫn xuất của chuỗi đang chọn:").pack(anchor="w")
        self.deriv_text = self._text(f, height=4, wrap="word")
        self.deriv_text.pack(fill="x")
        self._derivs = {}

    def on_compare(self):
        if not self._need_nfa():
            return
        rows, summary = L.compare_rows(self.ws, int(self.k_var.get()))
        self.tree.delete(*self.tree.get_children())
        self._derivs = {}
        for w, in_g, in_m, ok, deriv in rows:
            tag = "bad" if not ok else ("yes" if in_g else "")
            iid = self.tree.insert("", "end", values=(w, "có" if in_g else "không", "có" if in_m else "không",
                                                       "✔" if ok else "✘"), tags=(tag,))
            self._derivs[iid] = deriv
        self.cmp_summary.set(summary)

    def _on_tree_select(self, _event=None):
        sel = self.tree.selection()
        if sel:
            self._set(self.deriv_text, self._derivs.get(sel[0], ""))

    # ------------------------------------------------------------ tab 4
    def _tab_dfa(self, f):
        self._banner(f, "VAI TRÒ: Chuyển đổi giữa các mô hình biểu diễn ngôn ngữ chính quy. CẦN: NFA từ Tab 1. CHỨC NĂNG: NFA → DFA bằng phương pháp tập con; hoặc FA → văn phạm tuyến tính phải / trái.")
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Button(top, text="NFA → DFA", command=self._guard(self.on_dfa)).pack(side="left")
        ttk.Button(top, text="FA → Grammar (phải + trái)", command=self._guard(self.on_fa_to_grammar)).pack(side="left", padx=6)
        ttk.Button(top, text="Hiện lại NFA", command=self._guard(lambda: self.view4.show(self.ws.nfa))).pack(side="left")
        self.view4 = AutomatonView(f, height=300)
        self.view4.pack(fill="both", expand=True, pady=6)
        self.out4 = self._text(f, height=11)
        self.out4.pack(fill="x")

    def on_dfa(self):
        if not self._need_nfa():
            return
        d = complete_dfa(to_dfa(self.ws.nfa))
        self.view4.show(d, caption=f"DFA đầy đủ: {len(d.states)} trạng thái (mỗi trạng thái là một tập trạng thái của NFA)")
        self._set(self.out4, f"NFA {len(self.ws.nfa.states)} trạng thái → DFA đầy đủ {len(d.states)} trạng thái\n"
                             "DFA đầy đủ có chuyển trạng thái xác định cho mọi ký hiệu trong Σ; nếu cần, trạng thái bẫy ∅ được thêm vào.\n\n"
                             + d.to_table())

    def on_fa_to_grammar(self):
        if self._need_nfa():
            self._set(self.out4, L.grammar_texts(self.ws.nfa))

    # ------------------------------------------------------------ tab 5
    def _tab_analysis(self, f):
        self._banner(f, "Phân tích tính chất ngôn ngữ: kiểm tra rỗng, hữu hạn/vô hạn và so sánh tương đương. FA2 có thể chọn từ danh sách mẫu hoặc tự nhập đầy đủ Q, Σ, q0, F và δ. Nếu không tương đương, chương trình đưa ra chuỗi phản chứng ngắn nhất.")
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Button(top, text="Rỗng / vô hạn", command=self._guard(self.on_empty_inf)).pack(side="left")
        ttk.Label(top, text="   Cách nhập FA2:").pack(side="left")
        self.fa2_mode = tk.StringVar(value="Mẫu có sẵn")
        self.fa2_mode_combo = ttk.Combobox(
            top, textvariable=self.fa2_mode,
            values=("Mẫu có sẵn", "Nhập FA2 thủ công"), state="readonly", width=22
        )
        self.fa2_mode_combo.pack(side="left", padx=6)
        self.fa2_mode_combo.bind("<<ComboboxSelected>>", self._toggle_fa2_mode)
        ttk.Button(top, text="Kiểm tra tương đương", command=self._guard(self.on_equiv)).pack(side="left", padx=8)

        self.fa2_sample_frame = ttk.Frame(f)
        ttk.Label(self.fa2_sample_frame, text="Chọn ngôn ngữ mẫu L2:").pack(side="left")
        self.cmp_combo = ttk.Combobox(self.fa2_sample_frame, values=self.regular_titles, state="readonly", width=48)
        self.cmp_combo.current(1 if len(self.regular_titles) > 1 else 0)
        self.cmp_combo.pack(side="left", padx=6)
        self.fa2_sample_frame.pack(fill="x", pady=(8, 4))

        self.fa2_manual_frame = ttk.LabelFrame(f, text="KHAI BÁO FA2 THỦ CÔNG", padding=(8, 6))
        help_text = (
            "Nhập theo mẫu bên dưới. Q, Sigma và Final là danh sách phân cách bằng dấu phẩy. "
            "Mỗi dòng chuyển trạng thái có dạng: trạng_thái_đầu,ký_hiệu,trạng_thái_đến. "
            "Dùng ε cho chuyển epsilon; dùng - nếu tập ký hiệu hoặc tập trạng thái kết thúc rỗng."
        )
        ttk.Label(self.fa2_manual_frame, text=help_text, wraplength=1200, justify="left").pack(anchor="w", pady=(0, 4))
        self.fa2_manual_text = self._text(self.fa2_manual_frame, height=9, wrap="none")
        self.fa2_manual_text.pack(fill="x", expand=False)
        self._set(self.fa2_manual_text, "Q: p0,p1\nSigma: a,b\nStart: p0\nFinal: p1\nTransitions:\np0,a,p1\np1,b,p1\n")

        self.out6 = self._text(f, height=17)
        self.out6.pack(fill="both", expand=True, pady=8)

    def _toggle_fa2_mode(self, _event=None):
        if self.fa2_mode.get() == "Nhập FA2 thủ công":
            self.fa2_sample_frame.pack_forget()
            self.fa2_manual_frame.pack(fill="x", pady=(8, 4))
        else:
            self.fa2_manual_frame.pack_forget()
            self.fa2_sample_frame.pack(fill="x", pady=(8, 4))

    @staticmethod
    def _parse_manual_fa2(raw: str):
        """Đọc FA2 từ Q, Sigma, Start, Final và danh sách chuyển trạng thái."""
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
        if self._need_nfa():
            self._set(self.out6, L.analysis_text(self.ws.nfa, self._label1()))

    def on_equiv(self):
        if not self._need_nfa():
            return
        if self.fa2_mode.get() == "Nhập FA2 thủ công":
            n2 = self._parse_manual_fa2(self.fa2_manual_text.get("1.0", "end"))
            label2 = "FA2 nhập tay"
        else:
            idx = self.regular_idx[self.cmp_combo.current() if self.cmp_combo.current() >= 0 else 0]
            e, _, n2 = L.build_example_nfa(idx)
            label2 = e.title
        self._set(self.out6, L.analysis_text(self.ws.nfa, self._label1(), n2, label2))

    # ------------------------------------------------------------ tab 6
    def _tab_checks(self, f):
        self._banner(f, "VAI TRÒ: Bộ kiểm thử dành cho các chức năng còn được giữ lại: Grammar ↔ NFA, NFA ↔ DFA, phân tích ngôn ngữ và từ chối văn phạm không chính quy. Kết quả đạt / lỗi được in bên dưới. Đây là kiểm thử trên các ca đã thiết kế, không thay thế chứng minh toán học cho mọi đầu vào.")
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text="Độ dài tối đa k:").pack(side="left")
        self.chk_k = tk.IntVar(value=5)
        ttk.Spinbox(top, from_=1, to=8, textvariable=self.chk_k, width=4).pack(side="left", padx=6)
        ttk.Button(top, text="Chạy toàn bộ kiểm tra", command=self._guard(self.on_checks)).pack(side="left")
        self.checks_output = self._text(f, height=30)
        self.checks_output.pack(fill="both", expand=True, pady=8)

    def on_checks(self):
        self.configure(cursor="watch")
        self.update_idletasks()
        try:
            self._set(self.checks_output, L.checks_text(int(self.chk_k.get())))
        finally:
            self.configure(cursor="")


def main():
    App().mainloop()


if __name__ == "__main__":
    main()
