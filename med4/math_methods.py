"""Численные методы интегрирования для учебного приложения."""

from __future__ import annotations

import math
from typing import Callable


Function = Callable[[float], float]


def integrand(x: float) -> float:
    """f(x) = (1 + e^(2x)) / 5."""
    return (1.0 + math.exp(2.0 * x)) / 5.0


def exact_integral(a: float, b: float) -> float:
    """Точное значение для выбранной в задании функции."""
    return ((b - a) / 5.0) + (math.exp(2.0 * b) - math.exp(2.0 * a)) / 10.0


def rectangle_rule(f: Function, a: float, b: float, n: int, kind: str) -> float:
    if n < 1:
        raise ValueError("Число разбиений должно быть положительным")
    if kind not in {"left", "right", "midpoint"}:
        raise ValueError("Неизвестный вариант метода прямоугольников")
    h = (b - a) / n
    offset = {"left": 0.0, "right": 1.0, "midpoint": 0.5}[kind]
    total = 0.0
    for i in range(n):
        x = a + (i + offset) * h
        total += f(x)
    return h * total


def trapezoid_rule(f: Function, a: float, b: float, n: int) -> float:
    if n < 1:
        raise ValueError("Число разбиений должно быть положительным")
    h = (b - a) / n
    total = 0.5 * f(a) + 0.5 * f(b)
    for i in range(1, n):
        x = a + i * h
        total += f(x)
    return h * total


def simpson_one(f: Function, a: float, b: float, n: int) -> float:
    """Первая формула Симпсона из решения: узлы и середины n отрезков."""
    if n < 1:
        raise ValueError("Число разбиений должно быть положительным")
    h = (b - a) / n
    total = (f(a) + f(b)) / 2.0
    for i in range(1, n):
        total += f(a + i * h)
    for i in range(n):
        midpoint = a + i * h + h / 2.0
        total += 2.0 * f(midpoint)
    return total * h / 3.0


def simpson_two(f: Function, a: float, b: float, n: int) -> float:
    """Вторая формула Симпсона из решения; нечётное n увеличивается на 1."""
    if n < 1:
        raise ValueError("Число разбиений должно быть положительным")
    if n % 2:
        n += 1
    h = (b - a) / n
    half_count = n // 2
    total = f(a) + f(b)
    for i in range(1, half_count + 1):
        total += 4.0 * f(a + (2 * i - 1) * h)
    for i in range(1, half_count):
        total += 2.0 * f(a + 2 * i * h)
    return total * h / 3.0


def numerical_derivative(f: Function, x: float, h: float = 1e-6) -> float:
    """Центральная разность, как в исходном решении."""
    return (f(x + h) - f(x - h)) / (2.0 * h)


def library_integral(f: Function, a: float, b: float) -> tuple[float, str]:
    """Интеграл SciPy quad; если SciPy нет — составное правило Симпсона."""
    try:
        from scipy.integrate import quad

        value, _error = quad(f, a, b)
        return value, "SciPy scipy.integrate.quad"
    except ImportError:
        n = 10000
        h = (b - a) / n
        total = f(a) + f(b)
        for i in range(1, n):
            weight = 4.0 if i % 2 else 2.0
            total += weight * f(a + i * h)
        return total * h / 3.0, "составная формула Симпсона (10000 шагов; SciPy не установлен)"


def reference_integral(f: Function, a: float, b: float) -> tuple[float, str]:
    """Возвращает эталон SciPy quad или точный интеграл данной функции."""
    try:
        from scipy.integrate import quad

        value, _error = quad(f, a, b)
        return value, "SciPy scipy.integrate.quad"
    except ImportError:
        return exact_integral(a, b), "точная первообразная (SciPy не установлен)"


def errors(approximation: float, reference: float) -> tuple[float, float]:
    absolute = abs(approximation - reference)
    relative = absolute / abs(reference) if reference else 0.0
    return absolute, relative
