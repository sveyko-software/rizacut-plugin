"""Built-in test shapes, in mm from the mat's top-left corner."""

from __future__ import annotations

from typing import List, Sequence, Tuple

from .gpgl import Path


def calibration_squares(forces: Sequence[int], size_mm: float = 7.0, gap_mm: float = 3.0,
                        offset_mm: float = 10.0, x_mm: float = 0.0,
                        y_mm: float = 0.0) -> List[Tuple[List[Path], int]]:
    """One small square per force, left to right, each with a smaller square inside
    (cut first), for testing which force cuts the material cleanly."""
    groups = []
    for i, force in enumerate(forces):
        x = offset_mm + x_mm + i * (size_mm + gap_mm)
        y = offset_mm + y_mm
        m = size_mm * 0.3
        inner = [(x + m, y + m), (x + size_mm - m, y + m), (x + size_mm - m, y + size_mm - m),
                 (x + m, y + size_mm - m), (x + m, y + m)]
        outer = [(x, y), (x + size_mm, y), (x + size_mm, y + size_mm), (x, y + size_mm), (x, y)]
        groups.append(([inner, outer], force))
    return groups


def calibration_forces(base: int, count: int = 5, step: int = 2) -> List[int]:
    """Forces around ``base``, always including it: base 10 -> 6, 8, 10, 12, 14.

    Near the limits the row shifts but keeps ``base``: 2 -> 2, 4, 6, 8, 10.
    """
    base = max(1, min(33, base))
    row = [base + step * k for k in range(-count + 1, count) if 1 <= base + step * k <= 33]
    i = row.index(base)
    start = max(0, min(i - count // 2, len(row) - count))
    return row[start:start + count]


def test_square(size_mm: float = 20.0, offset_mm: float = 10.0) -> List[Path]:
    """A triangle inside a square. The triangle is cut first so the piece stays put."""
    s, o = size_mm, offset_mm
    m = s * 0.2
    triangle = [(o + m, o + s - m), (o + s / 2, o + m), (o + s - m, o + s - m), (o + m, o + s - m)]
    square = [(o, o), (o + s, o), (o + s, o + s), (o, o + s), (o, o)]
    return [triangle, square]
