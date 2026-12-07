import os
os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = (
    '/Users/anastasia/VS Code/ВМ/venv/lib/python3.15/site-packages/'
    'PyQt5/Qt5/plugins/platforms'
)
os.environ["QT_MAC_WANTS_LAYER"] = "1"

import sys
import numpy as np
import scipy.integrate as spi
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QFormLayout, QComboBox, QDoubleSpinBox,
                             QSpinBox, QPushButton, QTextEdit, QTableWidget,
                             QTableWidgetItem, QTabWidget, QLabel, QHeaderView)
from PyQt5.QtCore import Qt
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, Polygon
from mpl_toolkits.mplot3d import Axes3D


def numerical_derivative(f, x, h=1e-6):
    return (f(x + h) - f(x - h)) / (2 * h)


def func_var4(x):
    return (1.0 / x) * np.log(x + 2)

def func_var24(x):
    return (x + 1.9) * np.sin(x / 3)


def compute_errors(res, exact):
    abs_err = abs(res - exact)
    rel_err = (abs_err / abs(exact)) * 100 if exact != 0 else 0.0
    return abs_err, rel_err


def rectangles(f, a, b, n, k, exact):
    h = (b - a) / n
    S = 0.0
    for i in range(n):
        S = S + f(a + i * h + k * h)
    res = S * h
    abs_err, rel_err = compute_errors(res, exact)
    return res, abs_err, rel_err

def trapezoid(f, a, b, n, exact):
    h = (b - a) / n
    S = 0.0
    for i in range(n):
        S = S + (f(a + i * h) + f(a + (i + 1) * h)) / 2.0
    res = S * h
    abs_err, rel_err = compute_errors(res, exact)
    return res, abs_err, rel_err

def simpson_formula1(f, a, b, n, exact):
        h = (b - a) / n
    # Первое слагаемое
        S = (f(a) + f(b)) / 2.0
        
        for i in range(1, n):
            S = S + f(a + i * h)
            
        for i in range(0, n):
            S = S + 2.0 * f(a + i * h + h / 2.0)
            
        res = S * (h / 3.0)
        abs_err, rel_err = compute_errors(res, exact)
        return res, abs_err, rel_err

def simpson_formula2(f, a, b, n, exact):
    if n % 2 != 0:
        n += 1
    h = (b - a) / n
    m = n // 2
    
    # f(a) + f(b) + 4*sum(нечет) + 2*sum(чет)
    S = f(a) + f(b)

    for i in range(1, m + 1):
        S = S + 4.0 * f(a + (2 * i - 1) * h)
        
    for i in range(1, m):
        S = S + 2.0 * f(a + 2 * i * h)
        
    res = S * (h / 3.0)
    abs_err, rel_err = compute_errors(res, exact)
    return res, abs_err, rel_err


class IntegrationApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Численное интегрирование")
        self.resize(1650, 850) 

        self.current_func = func_var4
        self.a_val = 2.0
        self.b_val = 3.0

        self.initUI()
        self.update_calculation()

    def initUI(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        # ---- Левая панель управления ----
        control_layout = QVBoxLayout()

        form_layout = QFormLayout()
        self.variant_combo = QComboBox()
        self.variant_combo.addItems([
            "Вариант 4: f(x)=1/x * ln(x+2) [2;3]",
            "Вариант 24: f(x)=(x+1.9)*sin(x/3) [1;2]",
        ])
        self.variant_combo.currentIndexChanged.connect(self.on_variant_change)

        self.spin_a = QDoubleSpinBox()
        self.spin_a.setRange(-10, 10)
        self.spin_a.setValue(2.0)
        self.spin_a.setDecimals(4)

        self.spin_b = QDoubleSpinBox()
        self.spin_b.setRange(-10, 10)
        self.spin_b.setValue(3.0)
        self.spin_b.setDecimals(4)

        self.spin_n = QSpinBox()
        self.spin_n.setRange(2, 1000)
        self.spin_n.setValue(10)
        self.spin_n.setSingleStep(2)

        form_layout.addRow("Функция:", self.variant_combo)
        form_layout.addRow("Начало (a):", self.spin_a)
        form_layout.addRow("Конец (b):", self.spin_b)
        form_layout.addRow("Шагов (n):", self.spin_n)

        # Выбор метода для визуализации
        self.method_combo = QComboBox()
        self.method_combo.addItems([
            "Прямоугольники (левые)",
            "Прямоугольники (правые)",
            "Прямоугольники (средние)",
            "Метод трапеций",
            "Метод Симпсона"
        ])
        self.method_combo.currentIndexChanged.connect(self.update_calculation)
        form_layout.addRow("Метод для графика:", self.method_combo)

        self.btn_calc = QPushButton("Рассчитать")
        self.btn_calc.clicked.connect(self.update_calculation)

        self.library_output = QTextEdit()
        self.library_output.setReadOnly(True)
        self.library_output.setMaximumHeight(220)

        control_layout.addLayout(form_layout)
        control_layout.addWidget(self.btn_calc)
        control_layout.addWidget(QLabel("<b>Расчет через SciPy (эталон):</b>"))
        control_layout.addWidget(self.library_output)

        # ---- Таблица погрешностей ----
        self.table = QTableWidget(6, 4)
        self.table.setHorizontalHeaderLabels([
            "Метод", "Результат", "Абс. погрешность", "Отн. погрешность (%)"
        ])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Interactive)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setMaximumSectionSize(260)
        self.table.setColumnWidth(0, 230)

        self.table.verticalHeader().setVisible(False)
        self.table.setWordWrap(False)
        self.table.setMinimumWidth(620) # Сделали таблицу чуть шире
        self.table.setAlternatingRowColors(True)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        control_layout.addWidget(QLabel("<b>Сравнение методов:</b>"))
        control_layout.addWidget(self.table, 1)

        # ---- Правая панель с графиками ----
        self.tabs = QTabWidget()

        self.fig_demo = Figure(figsize=(5, 4))
        self.canvas_demo = FigureCanvas(self.fig_demo)
        self.tabs.addTab(self.canvas_demo, "Демонстрация метода")

        self.fig_area = Figure(figsize=(5, 4))
        self.canvas_area = FigureCanvas(self.fig_area)
        self.tabs.addTab(self.canvas_area, "Криволинейная трапеция")

        self.fig_volume = Figure(figsize=(5, 4))
        self.canvas_volume = FigureCanvas(self.fig_volume)
        self.tabs.addTab(self.canvas_volume, "Поверхность вращения (3D)")

        main_layout.addLayout(control_layout, 2)
        main_layout.addWidget(self.tabs, 3)

    def on_variant_change(self, index):
        if index == 0:
            self.current_func = func_var4
            self.spin_a.setValue(2.0)
            self.spin_b.setValue(3.0)
        else:
            self.current_func = func_var24
            self.spin_a.setValue(1.0)
            self.spin_b.setValue(2.0)
        self.update_calculation()

    def update_calculation(self):
        self.a_val = self.spin_a.value()
        self.b_val = self.spin_b.value()
        n = self.spin_n.value()
        if n % 2 != 0:
            n += 1

        # ---- Эталон через SciPy ----
        exact_integral, _ = spi.quad(self.current_func, self.a_val, self.b_val)
        
        def deriv(x):
            return numerical_derivative(self.current_func, x)
        # Длина дуги кривой: L = ∫ sqrt(1 + (f'(x))^2) dx
        arc_length, _ = spi.quad(lambda x: np.sqrt(1 + deriv(x) ** 2), self.a_val, self.b_val)
        # Объем тела вращения вокруг оси Ox: V = π * ∫ (f(x))^2 dx
        volume_lib, _ = spi.quad(lambda x: np.pi * (self.current_func(x) ** 2), self.a_val, self.b_val)
        # Площадь поверхности тела вращения вокруг оси Ox: S = 2π * ∫ f(x) * sqrt(1 + (f'(x))^2) dx
        surface_area, _ = spi.quad(lambda x: 2 * np.pi * self.current_func(x) * np.sqrt(1 + deriv(x) ** 2), self.a_val, self.b_val)

        lib_text = (
            f"<b>Точный интеграл (SciPy):</b> {exact_integral:.12f}<br>"
            f"<b>Длина дуги:</b> {arc_length:.12f}<br>"
            f"<b>Объем тела вращения (Ox):</b> {volume_lib:.12f}<br>"
            f"<b>Площадь поверхности вращения:</b> {surface_area:.12f}"
        )
        self.library_output.setHtml(lib_text)

        # ---- Таблица численных методов ----
        methods = [
            ("Прямоугольники, k=0   (левые)",   lambda f, a, b, nn, ex: rectangles(f, a, b, nn, 0.0, ex)),
            ("Прямоугольники, k=1   (правые)",  lambda f, a, b, nn, ex: rectangles(f, a, b, nn, 1.0, ex)),
            ("Прямоугольники, k=1/2 (средние)", lambda f, a, b, nn, ex: rectangles(f, a, b, nn, 0.5, ex)),
            ("Метод трапеций",                  trapezoid),
            ("Симпсон (1 формула)",             simpson_formula1),
            ("Симпсон (2 формула)",             simpson_formula2),
        ]

        self.table.setRowCount(len(methods))
        for row, (name, method) in enumerate(methods):
            res, abs_err, rel_err = method(self.current_func, self.a_val, self.b_val, n, exact_integral)
            self.table.setItem(row, 0, QTableWidgetItem(name))
            self.table.setItem(row, 1, QTableWidgetItem(f"{res:.12f}"))
            self.table.setItem(row, 2, QTableWidgetItem(f"{abs_err:.14f}"))
            self.table.setItem(row, 3, QTableWidgetItem(f"{rel_err:.12f} %"))

        # ---- Отрисовка графиков ----
        self.plot_method_demo()
        self.plot_area()
        self.plot_volume()

    def plot_method_demo(self):
        self.fig_demo.clear()
        ax = self.fig_demo.add_subplot(111)
        
        n_vis = min(self.spin_n.value(), 12)
        if n_vis % 2 != 0:
            n_vis += 1 
        
        a, b = self.a_val, self.b_val
        h = (b - a) / n_vis
        
        x_smooth = np.linspace(a, b, 400)
        ax.plot(x_smooth, self.current_func(x_smooth), 'k-', linewidth=2, label='f(x)')
        
        method_idx = self.method_combo.currentIndex()
        color = 'tab:blue'

        if method_idx in [0, 1, 2]:
            k = [0.0, 1.0, 0.5][method_idx]
            for i in range(n_vis):
                xi = a + i * h
                yi = self.current_func(xi + k * h)
                rect = Rectangle((xi, 0), h, yi, facecolor=color, edgecolor='black', alpha=0.4)
                ax.add_patch(rect)
                ax.plot(xi + k * h, yi, 'ro', markersize=4)
                
        elif method_idx == 3:
            for i in range(n_vis):
                x0, x1 = a + i * h, a + (i + 1) * h
                y0, y1 = self.current_func(x0), self.current_func(x1)
                verts = [(x0, 0), (x0, y0), (x1, y1), (x1, 0)]
                poly = Polygon(verts, facecolor=color, edgecolor='black', alpha=0.4)
                ax.add_patch(poly)
                ax.plot([x0, x1], [y0, y1], 'r.-', markersize=6)

        elif method_idx == 4:
            for i in range(0, n_vis, 2):
                x_pts = np.array([a + i*h, a + (i+1)*h, a + (i+2)*h])
                y_pts = self.current_func(x_pts)
                
                coeffs = np.polyfit(x_pts, y_pts, 2)
                poly_func = np.poly1d(coeffs)
                
                x_fill = np.linspace(x_pts[0], x_pts[2], 50)
                y_fill = poly_func(x_fill)
                ax.fill_between(x_fill, 0, y_fill, color=color, alpha=0.4, edgecolor='black')
                
                ax.plot(x_fill, y_fill, 'b-', linewidth=1)
                ax.plot(x_pts, y_pts, 'ro', markersize=5)

        ax.axhline(0, color='black', linewidth=0.8)
        ax.set_title(f"Геометрический смысл: {self.method_combo.currentText()}")
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.grid(True, linestyle=':')
        ax.legend()
        self.canvas_demo.draw()

    def plot_area(self):
        self.fig_area.clear()
        ax = self.fig_area.add_subplot(111)
        x = np.linspace(self.a_val, self.b_val, 500)
        y = self.current_func(x)
        ax.plot(x, y, 'b-', linewidth=2, label='f(x)')
        ax.fill_between(x, y, color='skyblue', alpha=0.5, label='Площадь (интеграл)')
        ax.axhline(0, color='black', linewidth=0.8)
        ax.axvline(self.a_val, color='r', linestyle='--')
        ax.axvline(self.b_val, color='r', linestyle='--')
        ax.set_title("Криволинейная трапеция")
        ax.grid(True, linestyle=':')
        ax.legend()
        self.canvas_area.draw()

    def plot_volume(self):
        self.fig_volume.clear()
        ax = self.fig_volume.add_subplot(111, projection='3d')
        x = np.linspace(self.a_val, self.b_val, 100)
        theta = np.linspace(0, 2 * np.pi, 100)
        X, Theta = np.meshgrid(x, theta)
        Y_func = self.current_func(x)
        Z = Y_func * np.sin(Theta)
        Y = Y_func * np.cos(Theta)
        ax.plot_surface(X, Y, Z, rstride=5, cstride=5, cmap='viridis', alpha=0.8, edgecolor='none')
        ax.set_title("Тело вращения вокруг оси Ox")
        self.canvas_volume.draw()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = IntegrationApp()
    ex.show()
    sys.exit(app.exec_())
