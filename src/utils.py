"""Utilidades compartilhadas do simulador."""

from __future__ import annotations


def is_power_of_two(value: int) -> bool:
    return value > 0 and value & (value - 1) == 0


def ensure_power_of_two(value: int, *, name: str) -> None:
    if not is_power_of_two(value):
        raise ValueError(f"{name} deve ser potência de dois")


