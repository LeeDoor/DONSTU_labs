"""Графический интерфейс для демонстрации численного интегрирования."""

import math
import tkinter as tk
from tkinter import messagebox, ttk

import math_methods as mm


A, B = 0.0, 3.0
METHODS = [
    ("Левые прямоугольники", lambda n: mm.rectangle_rule(mm.integrand, A, B, n, "left")),
    ("Правые прямоугольники", lambda n: mm.rectangle_rule(mm.integrand, A, B, n, "right")),
    ("Средние прямоугольники", lambda n: mm.rectangle_rule(mm.integrand, A, B, n, "midpoint")),
    ("Метод трапеций", lambda n: mm.trapezoid_rule(mm.integrand, A, B, n)),
    ("Симпсон, формула 1 (1/3)", lambda n: mm.simpson_one(mm.integrand, A, B, n)),
    ("Симпсон, формула 2 (3/8)", lambda n: mm.simpson_two(mm.integrand, A, B, n)),
]


class IntegrationApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Численное интегрирование")
        self.geometry("1000x720")
        self.minsize(800, 570)
        self._build_ui()
        self._calculate()

    def _build_ui(self):
        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")
        ttk.Label(top, text="f(x) = (1 + e^(2x)) / 5     Интервал: [0; 3]", font=("TkDefaultFont", 12, "bold")).pack(side="left")
        ttk.Label(top, text="Число разбиений n:").pack(side="left", padx=(24, 6))
        self.n_var = tk.StringVar(value="12")
        ttk.Spinbox(top, from_=1, to=10000, textvariable=self.n_var, width=8).pack(side="left")
        ttk.Button(top, text="Вычислить", command=self._calculate).pack(side="left", padx=10)

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.reports = []
        for title, _method in METHODS:
            tab = ttk.Frame(self.tabs, padding=8)
            self.tabs.add(tab, text=title)
            report = tk.Text(tab, wrap="word", font=("TkFixedFont", 10), height=18)
            scroll = ttk.Scrollbar(tab, orient="vertical", command=report.yview)
            report.configure(yscrollcommand=scroll.set, state="disabled")
            report.pack(side="left", fill="both", expand=True)
            scroll.pack(side="right", fill="y")
            self.reports.append(report)

        compare_tab = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(compare_tab, text="Сравнение и анализ")
        self.comparison = tk.Text(compare_tab, wrap="word", font=("TkFixedFont", 10), state="disabled")
        self.comparison.pack(fill="both", expand=True)

        graph_tab = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(graph_tab, text="Криволинейная трапеция")
        self.graph = tk.Canvas(graph_tab, background="white", highlightthickness=0)
        self.graph.pack(fill="both", expand=True)
        self.graph.bind("<Configure>", lambda _event: self._draw_integral())

        surface_tab = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(surface_tab, text="Поверхность вращения")
        self.surface = tk.Canvas(surface_tab, background="white", highlightthickness=0)
        self.surface.pack(fill="both", expand=True)
        self.surface.bind("<Configure>", lambda _event: self._draw_surface())
        ttk.Label(surface_tab, text="Вращение графика y = f(x) вокруг оси Ox; показана проволочная модель.").pack(anchor="w", pady=(6, 0))

    def _set_text(self, widget, content):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)
        widget.configure(state="disabled")

    def _calculate(self):
        try:
            n = int(self.n_var.get())
            if n < 1:
                raise ValueError("n должно быть положительным целым числом")
            reference, reference_name = mm.reference_integral(mm.integrand, A, B)
            results = []
            for index, (title, method) in enumerate(METHODS):
                try:
                    value = method(n)
                except ValueError as exc:
                    self._set_text(self.reports[index], f"{title}\n\nРасчёт невозможен: {exc}\n\nИзмените n с учётом требования метода.")
                    continue
                absolute, relative = mm.errors(value, reference)
                h = (B - A) / n
                kind = ("left", "right", "midpoint", "trapezoid", "simpson_one", "simpson_two")[index]
                terms = []
                weighted_sum = 0.0
                if kind in ("left", "right", "midpoint"):
                    offset = {"left": 0.0, "right": 1.0, "midpoint": 0.5}[kind]
                    entries = []
                    for i in range(n):
                        x = A + (i + offset) * h
                        entries.append((mm.integrand(x), 1.0))
                    formula = "I ≈ h · Σ f(xᵢ)"
                elif kind == "trapezoid":
                    entries = []
                    for i in range(n + 1):
                        x = A + i * h
                        weight = 0.5 if i in (0, n) else 1.0
                        entries.append((mm.integrand(x), weight))
                    formula = "I ≈ h · (f₀/2 + f₁ + … + fₙ₋₁ + fₙ/2)"
                elif kind == "simpson_one":
                    entries = []
                    for i in range(n + 1):
                        x = A + i * h
                        if i in (0, n):
                            weight = 1.0
                        elif i % 2:
                            weight = 4.0
                        else:
                            weight = 2.0
                        entries.append((mm.integrand(x), weight))
                    formula = "I ≈ h/3 · (f₀ + fₙ + 4Σf нечётных + 2Σf чётных)"
                else:
                    entries = []
                    for i in range(n + 1):
                        x = A + i * h
                        if i in (0, n):
                            weight = 1.0
                        elif i % 3 == 0:
                            weight = 2.0
                        else:
                            weight = 3.0
                        entries.append((mm.integrand(x), weight))
                    formula = "I ≈ 3h/8 · (f₀ + fₙ + 3Σfᵢ + 2Σf кратных 3)"
                for y, weight in entries:
                    weighted_sum += y * weight
                shown = entries[:8]
                formatted_terms = []
                for y, weight in shown:
                    formatted_terms.append(f"{y:.5g}×{weight:g}")
                terms_text = "; ".join(formatted_terms)
                if len(entries) > len(shown):
                    terms_text += f"; … (всего слагаемых: {len(entries)})"
                body = (
                    f"Метод: {title}\nФункция: f(x) = (1 + e^(2x)) / 5\nИнтервал: [{A:g}; {B:g}]\n"
                    f"Число разбиений: n = {n}\nШаг: h = {h:.10g}\n\n"
                    f"Результат численного интегрирования: {value:.12g}\n"
                    f"Эталон ({reference_name}): {reference:.12g}\n"
                    f"Абсолютная погрешность: {absolute:.6g}\n"
                    f"Относительная погрешность: {relative:.6g} ({relative * 100:.6g}%)\n\n"
                    f"Ход вычисления:\n1. h = (b-a)/n = {h:.8g}.\n2. Формула: {formula}.\n"
                    f"3. Слагаемые (f(xᵢ)×вес): {terms_text}.\n"
                    f"4. Взвешенная сумма = {weighted_sum:.10g}; подстановка в формулу даёт I ≈ {value:.12g}.\n"
                )
                self._set_text(self.reports[index], body)
                results.append((title, value, absolute, relative))

            lines = [f"Эталон: {reference:.12g} ({reference_name})", f"Интервал [0; 3], n = {n}", "", "Метод                         Результат             Абс. ошибка       Отн. ошибка"]
            lines.append("-" * 88)
            for title, value, absolute, relative in results:
                lines.append(f"{title:<30} {value:>18.10g} {absolute:>16.5g} {relative:>15.5g}")
            if results:
                best = min(results, key=lambda row: row[2])
                lines.extend(["", f"Наименьшую абсолютную погрешность при n = {n} показал метод «{best[0]}» ({best[2]:.5g})."])
                lines.append("Для гладкой функции составные формулы Симпсона обычно сходятся быстрее прямоугольников и трапеций; итог зависит также от выбранного n.")
            lines.extend(["", "Относительная погрешность = абсолютная погрешность / |эталон|. Сравнение корректно для методов, удовлетворяющих ограничениям на n."])
            self._set_text(self.comparison, "\n".join(lines))
        except (ValueError, OverflowError) as exc:
            messagebox.showerror("Ошибка ввода", str(exc))
        self._draw_integral()
        self._draw_surface()

    def _draw_integral(self):
        if not hasattr(self, "graph"):
            return
        c = self.graph
        c.delete("all")
        w, h = max(c.winfo_width(), 200), max(c.winfo_height(), 200)
        left, right, top, bottom = 65, w - 25, 30, h - 55
        ymax = mm.integrand(B)
        sx = lambda x: left + (x - A) / (B - A) * (right - left)
        sy = lambda y: bottom - y / ymax * (bottom - top)
        c.create_line(left, top, left, bottom, fill="#333")
        c.create_line(left, bottom, right, bottom, fill="#333")
        points = []
        for j in range(301):
            x = A + (B - A) * j / 300
            points.extend((sx(x), sy(mm.integrand(x))))
        c.create_polygon([sx(A), bottom, *points, sx(B), bottom], fill="#d9ecff", outline="")
        c.create_line(*points, fill="#1769aa", width=2)
        c.create_text((left + right) / 2, h - 20, text="x")
        c.create_text(18, (top + bottom) / 2, text="f(x)", angle=90)
        c.create_text(left, bottom + 16, text="0")
        c.create_text(right, bottom + 16, text="3")
        c.create_text((left + right) / 2, top + 8, text="Криволинейная трапеция: площадь под графиком равна определённому интегралу", fill="#333")

    def _draw_surface(self):
        if not hasattr(self, "surface"):
            return
        c = self.surface
        c.delete("all")
        w, h = max(c.winfo_width(), 200), max(c.winfo_height(), 200)
        cx, cy = w * 0.5, h * 0.55
        scale = min(w / 9, h / 200)
        def project(x, radius, angle):
            y, z = radius * math.cos(angle), radius * math.sin(angle)
            return cx + scale * (x * 1.15 - y * 0.55), cy + scale * (y * 0.3 - z * 0.9 - x * 0.15)

        # Оси модели: Ox (ось вращения), Oy и Oz.
        origin = project(A, 0.0, 0.0)
        x_end = project(B + 0.25, 0.0, 0.0)
        max_radius = mm.integrand(B) * 1.2
        y_end = (cx - scale * 0.55 * max_radius, cy + scale * 0.3 * max_radius)
        z_end = (cx, cy - scale * 0.9 * max_radius)
        c.create_line(*origin, *x_end, fill="#222", width=2, arrow=tk.LAST)
        c.create_line(*origin, *y_end, fill="#222", width=2, arrow=tk.LAST)
        c.create_line(*origin, *z_end, fill="#222", width=2, arrow=tk.LAST)
        c.create_text(x_end[0] + 10, x_end[1], text="x", fill="#222")
        c.create_text(y_end[0] + 10, y_end[1], text="y", fill="#222")
        c.create_text(z_end[0], z_end[1] - 10, text="z", fill="#222")

        for k in range(12):
            angle = 2 * math.pi * k / 12
            pts = []
            for j in range(81):
                x = A + (B - A) * j / 80
                pts.extend(project(x, mm.integrand(x), angle))
            c.create_line(*pts, fill="#2878b5", width=1)
        for j in range(0, 81, 8):
            x = A + (B - A) * j / 80
            radius = mm.integrand(x)
            pts = []
            for k in range(49):
                pts.extend(project(x, radius, 2 * math.pi * k / 48))
            c.create_line(*pts, fill="#8ab6d6", width=1)
        # Повторно выводим оси поверх сетки поверхности для читаемости.
        c.create_line(*origin, *x_end, fill="#222", width=2, arrow=tk.LAST)
        c.create_line(*origin, *y_end, fill="#222", width=2, arrow=tk.LAST)
        c.create_line(*origin, *z_end, fill="#222", width=2, arrow=tk.LAST)
        c.create_text(x_end[0] + 10, x_end[1], text="x", fill="#222")
        c.create_text(y_end[0] + 10, y_end[1], text="y", fill="#222")
        c.create_text(z_end[0], z_end[1] - 10, text="z", fill="#222")
        c.create_text(w / 2, 20, text="Поверхность вращения y = f(x) вокруг оси Ox", fill="#222", font=("TkDefaultFont", 11, "bold"))


if __name__ == "__main__":
    IntegrationApp().mainloop()
