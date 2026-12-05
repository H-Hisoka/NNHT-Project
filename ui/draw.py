from collections import defaultdict
from math import cos, hypot, pi, sin
import tkinter as tk
from tkinter import ttk

from core.models import EPS, Automaton


def state_order(automaton: Automaton) -> list[str]:
    return sorted(automaton.states, key=lambda state: (state != automaton.start, state))


def state_labels(automaton: Automaton) -> dict[str, str]:
    states = state_order(automaton)
    compact = any(len(state) > 9 for state in states)
    return {state: f"q{index}" if compact else state for index, state in enumerate(states)}


class AutomatonGraph(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, style="Paper.TFrame")
        self.canvas = tk.Canvas(self, bg="#f4f7fa", height=295, highlightthickness=0)
        horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        vertical = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=horizontal.set, yscrollcommand=vertical.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.automaton = None
        self.canvas.bind("<Configure>", lambda _event: self.redraw())

    def show(self, automaton):
        self.automaton = automaton
        self.redraw()
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)

    def edge_label(self, x, y, text):
        canvas = self.canvas
        item = canvas.create_text(x, y, text=text, fill="#324966", font=("Segoe UI", 9),
                                  width=105)
        x0, y0, x1, y1 = canvas.bbox(item)
        backing = canvas.create_rectangle(x0 - 2, y0 - 1, x1 + 2, y1 + 1,
                                          fill="#f4f7fa", outline="")
        canvas.tag_lower(backing, item)

    def redraw(self):
        canvas, automaton = self.canvas, self.automaton
        canvas.delete("all")
        if automaton is None:
            canvas.configure(scrollregion=(0, 0, 0, 0))
            return

        states = state_order(automaton)
        labels = state_labels(automaton)
        radius = 31 if max(map(len, labels.values())) > 5 else 25
        orbit_x = max(140, 108 * len(states) / (2 * pi)) if len(states) > 1 else 0
        orbit_y = 0
        if len(states) > 2:
            orbit_y = radius + 19 if len(states) <= 4 else orbit_x * 0.78
        width = max(canvas.winfo_width(), 2 * orbit_x + 220)
        height = max(canvas.winfo_height(), 2 * orbit_y + 2 * radius + 66)
        coords = {}
        for index, state in enumerate(states):
            angle = pi + index * 2 * pi / len(states)
            coords[state] = (width / 2 + orbit_x * cos(angle),
                             height / 2 + 13 + orbit_y * sin(angle))

        edges = defaultdict(set)
        for (source, symbol), targets in automaton.delta.items():
            for target in targets:
                edges[source, target].add(symbol)

        edge_labels = []
        for (source, target), symbols in sorted(edges.items()):
            x1, y1 = coords[source]
            x2, y2 = coords[target]
            label = ", ".join(sorted(symbols, key=lambda symbol: (symbol != EPS, symbol)))
            if source == target:
                canvas.create_line(x1 - 14, y1 - radius + 3,
                                   x1 - 37, y1 - radius - 43,
                                   x1 + 37, y1 - radius - 43,
                                   x1 + 14, y1 - radius + 3,
                                   smooth=True, arrow="last", fill="#55708a", width=1.6)
                edge_labels.append((x1, y1 - radius - 38, label))
                continue
            distance = hypot(x2 - x1, y2 - y1)
            dx, dy = (x2 - x1) / distance, (y2 - y1) / distance
            offset = 25 if (target, source) in edges else 0
            canvas.create_line(x1 + dx * radius - dy * offset / 2,
                               y1 + dy * radius + dx * offset / 2,
                               (x1 + x2) / 2 - dy * offset,
                               (y1 + y2) / 2 + dx * offset,
                               x2 - dx * radius - dy * offset / 2,
                               y2 - dy * radius + dx * offset / 2,
                               smooth=True, arrow="last", fill="#55708a", width=1.6)
            edge_labels.append(((x1 + x2) / 2 - dy * (offset + 10),
                                (y1 + y2) / 2 + dx * (offset + 10), label))

        for x, y, label in edge_labels:
            self.edge_label(x, y, label)

        start_x, start_y = coords[automaton.start]
        canvas.create_line(start_x - radius - 50, start_y, start_x - radius, start_y,
                           arrow="last", fill="#0b7166", width=2)
        for state in states:
            x, y = coords[state]
            accepting = state in automaton.accepting
            outline = "#0b7166" if accepting else "#365676"
            canvas.create_oval(x - radius, y - radius, x + radius, y + radius,
                               fill="#e0f5ee" if accepting else "#ffffff",
                               outline=outline, width=2)
            if accepting:
                inner = radius - 5
                canvas.create_oval(x - inner, y - inner, x + inner, y + inner,
                                   outline=outline)
            canvas.create_text(x, y, text=labels[state], fill="#16314a",
                               font=("Consolas", 11, "bold"))
        canvas.configure(scrollregion=(0, 0, width, height))
