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
    """Формула Симпсона 1-го рода (составная формула 1/3); n чётное."""
    if n < 2 or n % 2:
        raise ValueError("Для формулы Симпсона 1-го рода n должно быть чётным и не меньше 2")
    h = (b - a) / n
    odd = 0.0
    for i in range(1, n, 2):
        odd += f(a + i * h)
    even = 0.0
    for i in range(2, n, 2):
        even += f(a + i * h)
    return h / 3.0 * (f(a) + f(b) + 4.0 * odd + 2.0 * even)


def simpson_two(f: Function, a: float, b: float, n: int) -> float:
    """Формула Симпсона 2-го рода (составная формула 3/8); n кратно 3."""
    if n < 3 or n % 3:
        raise ValueError("Для формулы Симпсона 2-го рода n должно делиться на 3 и быть не меньше 3")
    h = (b - a) / n
    weighted = 0.0
    for i in range(1, n):
        weight = 2 if i % 3 == 0 else 3
        weighted += weight * f(a + i * h)
    return 3.0 * h / 8.0 * (f(a) + f(b) + weighted)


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
