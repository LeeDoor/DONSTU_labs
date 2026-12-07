"""Графический интерфейс для демонстрации численного интегрирования."""

import math
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox, ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import math_methods as mm


A, B = 0.0, 3.0
METHODS = [
    ("Левые прямоугольники", lambda n: mm.rectangle_rule(mm.integrand, A, B, n, "left")),
    ("Правые прямоугольники", lambda n: mm.rectangle_rule(mm.integrand, A, B, n, "right")),
    ("Средние прямоугольники", lambda n: mm.rectangle_rule(mm.integrand, A, B, n, "midpoint")),
    ("Метод трапеций", lambda n: mm.trapezoid_rule(mm.integrand, A, B, n)),
    ("Симпсон (1 формула)", lambda n: mm.simpson_one(mm.integrand, A, B, n)),
    ("Симпсон (2 формула)", lambda n: mm.simpson_two(mm.integrand, A, B, n)),
]


class IntegrationApp(tk.Tk):
    def __init__(self):
        super().__init__()
        tkfont.nametofont("TkDefaultFont").configure(size=13)
        tkfont.nametofont("TkTextFont").configure(size=13)
        tkfont.nametofont("TkFixedFont").configure(size=12)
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
        self.demo_canvases = []
        for index, (title, _method) in enumerate(METHODS):
            tab = ttk.Frame(self.tabs, padding=8)
            self.tabs.add(tab, text=title)
            content = ttk.Panedwindow(tab, orient="horizontal")
            content.pack(fill="both", expand=True)
            report_frame = ttk.Frame(content)
            graph_frame = ttk.Frame(content)
            content.add(report_frame, weight=3)
            content.add(graph_frame, weight=2)
            report = tk.Text(report_frame, wrap="word", font=("TkFixedFont", 12), height=18)
            scroll = ttk.Scrollbar(report_frame, orient="vertical", command=report.yview)
            report.configure(yscrollcommand=scroll.set, state="disabled")
            report.pack(side="left", fill="both", expand=True)
            scroll.pack(side="right", fill="y")
            self.reports.append(report)
            ttk.Label(graph_frame, text="Графический вывод").pack(anchor="w")
            demo_canvas = tk.Canvas(graph_frame, background="white", highlightthickness=0)
            demo_canvas.pack(fill="both", expand=True)
            demo_canvas.bind(
                "<Configure>",
                lambda _event, method_index=index: self._draw_method_demo(method_index),
            )
            self.demo_canvases.append(demo_canvas)

        compare_tab = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(compare_tab, text="Сравнение и анализ")
        self.comparison = tk.Text(compare_tab, wrap="word", font=("TkFixedFont", 12), state="disabled")
        self.comparison.pack(fill="both", expand=True)

        graph_tab = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(graph_tab, text="Криволинейная трапеция")
        self.graph = tk.Canvas(graph_tab, background="white", highlightthickness=0)
        self.graph.pack(fill="both", expand=True)
        self.graph.bind("<Configure>", lambda _event: self._draw_integral())

        surface_tab = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(surface_tab, text="Поверхность вращения")
        surface_controls = ttk.Frame(surface_tab)
        surface_controls.pack(fill="x", pady=(0, 4))
        self.zoom_var = tk.DoubleVar(value=5.0)
        self.zoom_label = ttk.Label(surface_controls, text="Масштаб: 5.0×")
        self.zoom_label.pack(side="left", padx=(0, 8))
        self.zoom_control = ttk.Scale(
            surface_controls,
            from_=1.0,
            to=100.0,
            variable=self.zoom_var,
            command=self._on_zoom_change,
        )
        self.zoom_control.pack(side="left", fill="x", expand=True)
        ttk.Label(surface_controls, text="Колесо мыши — приблизить/отдалить").pack(side="left", padx=8)
        self.surface_figure = Figure(figsize=(7, 5), dpi=100)
        self.surface_axes = self.surface_figure.add_subplot(111, projection="3d")
        self.surface_canvas = FigureCanvasTkAgg(self.surface_figure, master=surface_tab)
        self.surface_canvas.get_tk_widget().pack(fill="both", expand=True)
        self.surface_canvas.get_tk_widget().bind("<MouseWheel>", self._on_surface_wheel)
        self.surface_canvas.get_tk_widget().bind("<Button-4>", self._on_surface_wheel)
        self.surface_canvas.get_tk_widget().bind("<Button-5>", self._on_surface_wheel)
        ttk.Label(surface_tab, text="Тело вращения графика y = f(x) вокруг оси Ox.").pack(anchor="w", pady=(6, 0))

    def _on_zoom_change(self, value):
        zoom = float(value)
        self.zoom_label.configure(text=f"Масштаб: {zoom:.1f}×")
        self._draw_surface()

    def _on_surface_wheel(self, event):
        current_zoom = self.zoom_var.get()
        if getattr(event, "num", None) == 4 or getattr(event, "delta", 0) > 0:
            new_zoom = current_zoom * 1.25
        else:
            new_zoom = current_zoom / 1.25
        new_zoom = min(100.0, max(1.0, new_zoom))
        self.zoom_var.set(new_zoom)
        self._on_zoom_change(new_zoom)
        return "break"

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
            if n % 2:
                n += 1
            reference, reference_name = mm.reference_integral(mm.integrand, A, B)
            results = []
            for index, (title, method) in enumerate(METHODS):
                try:
                    value = method(n)
                except ValueError as exc:
                    self._set_text(self.reports[index], f"{title}\n\nРасчёт невозможен: {exc}\n\nИзмените n с учётом требования метода.")
                    continue
                absolute, relative = mm.errors(value, reference)
                kind = ("left", "right", "midpoint", "trapezoid", "simpson_one", "simpson_two")[index]
                effective_n = n
                if kind == "simpson_two" and effective_n % 2:
                    effective_n += 1
                h = (B - A) / effective_n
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
                    entries = [(mm.integrand(A), 0.5), (mm.integrand(B), 0.5)]
                    for i in range(1, n):
                        entries.append((mm.integrand(A + i * h), 1.0))
                    for i in range(n):
                        midpoint = A + i * h + h / 2.0
                        entries.append((mm.integrand(midpoint), 2.0))
                    formula = "I ≈ h/3 · ((f₀ + fₙ)/2 + Σ fᵢ + 2Σ f(середин) )"
                else:
                    entries = []
                    entries.append((mm.integrand(A), 1.0))
                    entries.append((mm.integrand(B), 1.0))
                    half_count = effective_n // 2
                    for i in range(1, half_count + 1):
                        x = A + (2 * i - 1) * h
                        entries.append((mm.integrand(x), 4.0))
                    for i in range(1, half_count):
                        x = A + 2 * i * h
                        entries.append((mm.integrand(x), 2.0))
                    formula = "I ≈ h/3 · (f₀ + fₙ + 4Σf нечётных + 2Σf чётных)"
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
                    f"Число разбиений: n = {effective_n}\nШаг: h = {h:.10g}\n\n"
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

            derivative = lambda x: mm.numerical_derivative(mm.integrand, x)
            arc_length, library_name = mm.library_integral(
                lambda x: math.sqrt(1.0 + derivative(x) ** 2), A, B
            )
            volume, _ = mm.library_integral(
                lambda x: math.pi * mm.integrand(x) ** 2, A, B
            )
            surface_area, _ = mm.library_integral(
                lambda x: 2.0 * math.pi * mm.integrand(x) * math.sqrt(1.0 + derivative(x) ** 2), A, B
            )
            lines = [
                f"Эталонный интеграл: {reference:.12f} ({reference_name})",
                f"Длина дуги графика: {arc_length:.12f}",
                f"Объём тела вращения вокруг Ox: {volume:.12f}",
                f"Площадь поверхности вращения: {surface_area:.12f}",
                f"Геометрические интегралы вычислены методом: {library_name}",
                f"Интервал [0; 3], n = {n} (нечётное введённое n округляется вверх до чётного)",
                "",
                "Метод                         Результат             Абс. ошибка       Отн. ошибка (%)",
            ]
            lines.append("-" * 88)
            for title, value, absolute, relative in results:
                lines.append(f"{title:<30} {value:>18.10g} {absolute:>16.5g} {relative * 100:>15.5g}")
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
        for method_index in range(len(METHODS)):
            self._draw_method_demo(method_index)

    def _draw_method_demo(self, method_index):
        if not hasattr(self, "demo_canvases"):
            return
        canvas = self.demo_canvases[method_index]
        canvas.delete("all")
        width = max(canvas.winfo_width(), 240)
        height = max(canvas.winfo_height(), 200)
        left, right, top, bottom = 55, width - 25, 35, height - 45
        n = max(1, int(self.n_var.get()))
        n = min(n, 12)
        if method_index == 5 and n % 2:
            n += 1
        step = (B - A) / n
        max_y = mm.integrand(B)
        sx = lambda x: left + (x - A) / (B - A) * (right - left)
        sy = lambda y: bottom - y / max_y * (bottom - top)
        canvas.create_line(left, top, left, bottom, fill="#333")
        canvas.create_line(left, bottom, right, bottom, fill="#333")

        curve_points = []
        for sample in range(301):
            x = A + (B - A) * sample / 300
            curve_points.extend((sx(x), sy(mm.integrand(x))))
        canvas.create_line(*curve_points, fill="#222", width=2)

        if method_index <= 2:
            offset = (0.0, 1.0, 0.5)[method_index]
            for i in range(n):
                x0 = A + i * step
                x1 = x0 + step
                sample_x = x0 + offset * step
                y = mm.integrand(sample_x)
                canvas.create_polygon(
                    sx(x0), sy(0), sx(x0), sy(y), sx(x1), sy(y), sx(x1), sy(0),
                    fill="#d9ecff", outline="#333",
                )
                canvas.create_oval(sx(sample_x) - 3, sy(y) - 3, sx(sample_x) + 3, sy(y) + 3, fill="red")
        elif method_index == 3:
            for i in range(n):
                x0 = A + i * step
                x1 = x0 + step
                y0 = mm.integrand(x0)
                y1 = mm.integrand(x1)
                canvas.create_polygon(
                    sx(x0), sy(0), sx(x0), sy(y0), sx(x1), sy(y1), sx(x1), sy(0),
                    fill="#d9ecff", outline="#333",
                )
        else:
            panel_step = step if method_index == 4 else 2 * step
            panel_count = n if method_index == 4 else n // 2
            for panel in range(panel_count):
                x0 = A + panel * panel_step
                x1 = x0 + panel_step
                xm = (x0 + x1) / 2.0
                y0 = mm.integrand(x0)
                ym = mm.integrand(xm)
                y1 = mm.integrand(x1)
                panel_points = []
                for sample in range(31):
                    x = x0 + panel_step * sample / 30
                    t = (x - x0) / panel_step
                    y = y0 * (2 * t - 1) * (t - 1) + ym * 4 * t * (1 - t) + y1 * t * (2 * t - 1)
                    panel_points.extend((sx(x), sy(y)))
                fill_points = [sx(x0), sy(0), *panel_points, sx(x1), sy(0)]
                canvas.create_polygon(fill_points, fill="#d9ecff", outline="#555")
                canvas.create_line(*panel_points, fill="#1769aa", width=2)

        canvas.create_line(*curve_points, fill="#222", width=2)
        canvas.create_text((left + right) / 2, height - 15, text="x")
        canvas.create_text(18, (top + bottom) / 2, text="f(x)", angle=90)
        canvas.create_text((left + right) / 2, 15, text=f"{METHODS[method_index][0]} (n = {n})")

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
        if not hasattr(self, "surface_axes"):
            return
        x_values = np.linspace(A, B, 500)
        theta_values = np.linspace(0.0, 2.0 * math.pi, 500)
        x_grid, theta_grid = np.meshgrid(x_values, theta_values)
        function_values = np.array([mm.integrand(float(x)) for x in x_values])
        radius_grid = np.tile(function_values, (len(theta_values), 1))
        y_grid = radius_grid * np.cos(theta_grid)
        z_grid = radius_grid * np.sin(theta_grid)

        axes = self.surface_axes
        axes.clear()
        axes.plot_surface(
            x_grid,
            y_grid,
            z_grid,
            rstride=5,
            cstride=5,
            cmap="viridis",
            alpha=0.8,
            edgecolor="none",
        )
        axes.set_title("Тело вращения вокруг оси Ox", fontsize=15)
        axes.tick_params(axis="both", which="major", labelsize=12)
        axes.tick_params(axis="z", which="major", labelsize=12)

        zoom = self.zoom_var.get()
        if zoom > 1.0:
            x_center = B
            x_half_range = (B - A) / (2.0 * zoom)
            radial_center = mm.integrand(B)
            radial_half_range = radial_center / zoom
            axes.set_xlim(x_center - x_half_range, x_center + x_half_range)
            axes.set_ylim(radial_center - radial_half_range, radial_center + radial_half_range)
            axes.set_zlim(-radial_half_range, radial_half_range)

        self.surface_canvas.draw_idle()


if __name__ == "__main__":
    IntegrationApp().mainloop()
