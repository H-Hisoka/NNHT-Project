from __future__ import annotations
import math
from collections import deque
from core.models import Automaton


def node_radius(aut: Automaton) -> int:
    longest = max((len(s) for s in aut.states), default=1)
    return int(min(50, max(24, 6 + longest * 4)))


def compute_layout(aut: Automaton, r: int | None = None, min_w: int = 0, min_h: int = 0):
    r = r or node_radius(aut)
    adj = {s: set() for s in aut.states}
    for (p, _), qs in aut.delta.items():
        adj[p] |= qs
    layer, queue = {aut.start: 0}, deque([aut.start])
    while queue:
        s = queue.popleft()
        for t in sorted(adj[s], key=str):
            if t not in layer:
                layer[t] = layer[s] + 1
                queue.append(t)
    extra = max(layer.values()) + 1
    for s in sorted(aut.states - set(layer), key=str):   # trạng thái không đạt tới được
        layer[s] = extra
    layers = {}
    for s, l in layer.items():
        layers.setdefault(l, []).append(s)
    margin, dx, dy = r + 62, 2 * r + 76, 2 * r + 74
    max_count = max(len(v) for v in layers.values())
    steps = len(layers) - 1
    height = max(min_h, 2 * margin + (max_count - 1) * dy)
    width = max(min_w, 2 * margin + steps * dx)
    pos = {}
    for l, states in layers.items():
        states.sort(key=str)
        for i, s in enumerate(states):
            pos[s] = ((width - steps * dx) / 2 + l * dx,
                      height / 2 + (i - (len(states) - 1) / 2) * dy)
    return pos, (width, height)


def _unit(dx: float, dy: float):
    d = math.hypot(dx, dy) or 1.0
    return dx / d, dy / d


def edge_shapes(aut: Automaton, pos: dict, r: int) -> list:
    labels = {}
    for p, a, q in aut.transitions():
        labels.setdefault((p, q), []).append(a)
    directions = {s: [] for s in aut.states}
    directions[aut.start].append((-1, 0))
    for p, q in labels:
        if p != q:
            x1, y1 = pos[p]
            x2, y2 = pos[q]
            ux, uy = _unit(x2 - x1, y2 - y1)
            directions[p].append((ux, uy))
            directions[q].append((-ux, -uy))
    shapes = []
    for (p, q), labs in labels.items():
        label = ", ".join(sorted(labs))
        x1, y1 = pos[p]
        x2, y2 = pos[q]
        if p == q:                                   # vòng lặp trên đỉnh
            # Chọn phía cách xa các cạnh khác để vòng lặp không che mũi tên vào.
            ux, uy = min(((0, -1), (0, 1), (1, 0), (-1, 0)), key=lambda d: max(
                (d[0] * dx + d[1] * dy for dx, dy in directions[p]), default=-1))
            tx, ty = -uy, ux
            rim = math.sqrt(r ** 2 - 14 ** 2)
            pts = [(x1 + ux * radius + tx * tangent, y1 + uy * radius + ty * tangent)
                   for radius, tangent in ((rim, -14), (r + 39, -28), (r + 39, 28), (rim, 14))]
            offset = r + 43 + (10 if ux else 0)
            shapes.append(dict(points=pts, smooth=True, label=label, label_xy=(x1 + ux * offset, y1 + uy * offset)))
            continue
        ux, uy = _unit(x2 - x1, y2 - y1)
        nx, ny = -uy, ux
        # Uốn các cạnh hai chiều và cạnh vượt qua một cột trạng thái.
        offset = r + 40 if abs(x2 - x1) > 2 * r + 76 else 36 if (q, p) in labels else 0
        if offset:
            cx, cy = (x1 + x2) / 2 + nx * offset, (y1 + y2) / 2 + ny * offset
            sx, sy = _unit(cx - x1, cy - y1)
            ex, ey = _unit(cx - x2, cy - y2)
            pts = [(x1 + sx * r, y1 + sy * r), (cx, cy), (x2 + ex * r, y2 + ey * r)]
            shapes.append(dict(points=pts, smooth=True, label=label, label_xy=(cx, cy)))
        else:
            pts = [(x1 + ux * r, y1 + uy * r), (x2 - ux * r, y2 - uy * r)]
            shapes.append(dict(points=pts, smooth=False, label=label,
                               label_xy=((x1 + x2) / 2 + nx * 12, (y1 + y2) / 2 + ny * 12)))
    return shapes


def make_view_class():
    import tkinter as tk
    from tkinter import font, ttk

    class AutomatonView(ttk.Frame):
        """Sơ đồ ôtômát có cuộn và xem tên đầy đủ của trạng thái."""

        def __init__(self, master, height: int = 300):
            super().__init__(master)
            self._automaton = None
            self._highlight = frozenset()
            self._caption = ""
            self._selected = None
            self._visible_states = []
            self._has_scroll = False
            self._has_abbreviations = False
            self._small_label = font.Font(self, family="Segoe UI", size=9, weight="bold")
            self._node_label = font.Font(self, family="Segoe UI", size=11, weight="bold")
            self.diagram_note = tk.StringVar(self)
            self.legend = ttk.Label(self, textvariable=self.diagram_note, style="Muted.TLabel", justify="left")
            self.legend.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(4, 0))
            self.canvas = tk.Canvas(self, bg="#ffffff", width=260, height=height,
                                    highlightthickness=1, highlightbackground="#dddcd3",
                                    highlightcolor="#537a67", takefocus=True,
                                    xscrollincrement=28, yscrollincrement=28)
            hs = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
            vs = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
            self.canvas.configure(xscrollcommand=hs.set, yscrollcommand=vs.set)
            self.canvas.grid(row=0, column=0, sticky="nsew")
            vs.grid(row=0, column=1, sticky="ns")
            hs.grid(row=1, column=0, sticky="ew")
            self.columnconfigure(0, weight=1)
            self.rowconfigure(0, weight=1)
            self.canvas.bind("<Configure>", self._resize)
            self.canvas.bind("<Button-1>", self._inspect)
            self.canvas.bind("<MouseWheel>", lambda event: self._wheel(event, self.canvas.yview_scroll))
            self.canvas.bind("<Shift-MouseWheel>", lambda event: self._wheel(event, self.canvas.xview_scroll))
            for key, direction, count in (("Left", self.canvas.xview_scroll, -1), ("Right", self.canvas.xview_scroll, 1),
                                          ("Up", self.canvas.yview_scroll, -1), ("Down", self.canvas.yview_scroll, 1)):
                self.canvas.bind(f"<{key}>", lambda _event, scroll=direction, step=count: scroll(step, "units"))
            self._show_legend()

        @staticmethod
        def _wheel(event, scroll):
            scroll(-1 if event.delta > 0 else 1, "units")
            return "break"

        def _resize(self, event):
            self.legend.configure(wraplength=max(80, event.width - 6))
            self._draw()
            self._show_legend()

        def show(self, aut, highlight=(), caption: str = ""):
            changed = aut is not self._automaton
            self._automaton = aut
            self._highlight = frozenset(highlight)
            self._caption = caption
            if changed:
                self._selected = None
            self._draw()
            self._show_legend()
            if changed:
                self.canvas.xview_moveto(0)
                self.canvas.yview_moveto(0)

        def _show_legend(self):
            if not self._automaton:
                self.diagram_note.set(self._caption)
                return
            legend = ["Mũi tên vào: bắt đầu", "Vòng đôi: chấp nhận"]
            if self._highlight:
                legend.append("Màu hổ phách: đang hoạt động")
            if self._selected is not None:
                legend.append(f"Đang xem: {self._selected}")
            elif self._has_abbreviations:
                legend.append("Bấm đỉnh để xem tên đầy đủ")
            if self._has_scroll:
                legend.append("Cuộn để xem toàn bộ")
            note = "   ·   ".join(legend)
            self.diagram_note.set(f"{self._caption}\n{note}" if self._caption else note)

        def _inspect(self, _event):
            self.canvas.focus_set()
            tag = next((tag for tag in self.canvas.gettags("current") if tag.startswith("state:")), "")
            self._selected = self._visible_states[int(tag[6:])] if tag else None
            self._show_legend()

        def _draw(self):
            aut = self._automaton
            c = self.canvas
            c.delete("all")
            width, height = max(1, c.winfo_width() - 2), max(1, c.winfo_height() - 2)
            if aut is None:
                c.configure(scrollregion=(0, 0, width, height))
                c.create_text(width / 2, height / 2, text="Chưa có sơ đồ ôtômát", fill="#62665d",
                              font=("Segoe UI", 10))
                return
            r = node_radius(aut)
            pos, (w, h) = compute_layout(aut, r, min_w=width, min_h=height)
            self._has_abbreviations = False
            self._visible_states = list(pos)
            shapes = edge_shapes(aut, pos, r)
            for sh in shapes:
                flat = [v for pt in sh["points"] for v in pt]
                c.create_line(*flat, smooth=sh["smooth"], arrow="last", fill="#626e64", width=1.6,
                              arrowshape=(9, 12, 4))
            for sh in shapes:
                label_id = c.create_text(*sh["label_xy"], text=sh["label"], fill="#244e3e",
                                         font=self._small_label, width=120)
                x1, y1, x2, y2 = c.bbox(label_id)
                background = c.create_rectangle(x1 - 2, y1, x2 + 2, y2, fill="#ffffff", outline="")
                c.tag_lower(background, label_id)
            sx, sy = pos[aut.start]
            c.create_line(sx - r - 39, sy, sx - r, sy, arrow="last", width=2,
                          fill="#244e3e", arrowshape=(9, 12, 4))
            for index, (s, (x, y)) in enumerate(pos.items()):
                tag = f"state:{index}"
                active = s in self._highlight
                fill, outline = ("#f7e3b5", "#835620") if active else ("#edf4ef", "#244e3e")
                c.create_oval(x - r, y - r, x + r, y + r, fill=fill, outline=outline, width=2, tags=(tag,))
                if s in aut.accepting:
                    c.create_oval(x - r + 5, y - r + 5, x + r - 5, y + r - 5,
                                  outline=outline, width=1.5, tags=(tag,))
                limit = 2 * r - 17
                lettering = self._node_label if self._node_label.measure(s) <= limit else self._small_label
                name = s
                if lettering.measure(name) > limit:
                    self._has_abbreviations = True
                    name = name[:limit]
                    while lettering.measure(name + "…") > limit:
                        name = name[:-1]
                    name += "…"
                c.create_text(x, y, text=name, font=lettering, fill="#202820", tags=(tag,))
            x1, y1, x2, y2 = c.bbox("all")
            left, top, right, bottom = min(0, x1 - 8), min(0, y1 - 8), max(w, x2 + 8), max(h, y2 + 8)
            c.configure(scrollregion=(left, top, right, bottom))
            self._has_scroll = right - left > width + 2 or bottom - top > height + 2

    return AutomatonView
