"""Минимальное исправление supplied_model.py; исходный файл не изменён.

Модель из source.json, M: t в ч, k в ч^-1, C в мг/л.
Область данного рисунка: 0 <= t <= 4, 0 <= k <= 1.
Исправлено только использование k вместо фиксированного значения 0.5.
"""
import math


def concentration(t, k):
    """C(t) = 80 exp(-k t), C in mg/L, t in h, k in h^-1."""
    return 80 * math.exp(-k * t)
