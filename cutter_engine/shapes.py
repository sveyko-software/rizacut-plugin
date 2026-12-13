"""Built-in test shapes, in mm from the mat's top-left corner."""

from __future__ import annotations

from typing import List

from .gpgl import Path


def test_square(size_mm: float = 20.0, offset_mm: float = 10.0) -> List[Path]:
    """A triangle inside a square. The triangle is cut first so the piece stays put."""
    s, o = size_mm, offset_mm
    m = s * 0.2
    triangle = [(o + m, o + s - m), (o + s / 2, o + m), (o + s - m, o + s - m), (o + m, o + s - m)]
    square = [(o, o), (o + s, o), (o + s, o + s), (o, o + s), (o, o)]
    return [triangle, square]
