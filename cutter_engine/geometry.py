"""Path helpers that do not depend on Inkscape: bounds, placement, cut order."""

from __future__ import annotations

import math
from typing import List, Optional, Sequence, Tuple

from .gpgl import Path, Point

BBox = Tuple[float, float, float, float]   # min_x, min_y, max_x, max_y


def bbox(path: Path) -> BBox:
    xs = [p[0] for p in path]
    ys = [p[1] for p in path]
    return min(xs), min(ys), max(xs), max(ys)


def bbox_all(paths: Sequence[Path]) -> Optional[BBox]:
    boxes = [bbox(p) for p in paths if p]
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def translate(paths: Sequence[Path], dx: float, dy: float) -> List[List[Point]]:
    return [[(x + dx, y + dy) for x, y in p] for p in paths]


def is_closed(path: Path, eps: float = 0.01) -> bool:
    return len(path) > 2 and math.hypot(path[0][0] - path[-1][0], path[0][1] - path[-1][1]) <= eps


def _inside(inner: BBox, outer: BBox) -> bool:
    return (inner[0] >= outer[0] and inner[1] >= outer[1] and
            inner[2] <= outer[2] and inner[3] <= outer[3] and inner != outer)


def order_for_cutting(paths: Sequence[Path], start: Point = (0.0, 0.0)) -> List[List[Point]]:
    """Cut inner shapes before the shapes around them, then keep travel short.

    A path whose bounding box lies inside another closed path's box counts as
    "inside" it. Deeper paths go first; within the same depth, the next path
    is the one whose start (or end, for open paths, which may be reversed) is
    nearest to the current tool position.
    """
    items = [list(p) for p in paths if len(p) >= 2]
    boxes = [bbox(p) for p in items]
    closed = [is_closed(p) for p in items]
    depth = [sum(1 for j, b in enumerate(boxes) if j != i and closed[j] and _inside(boxes[i], b))
             for i in range(len(items))]

    result: List[List[Point]] = []
    pos = start
    for level in sorted(set(depth), reverse=True):
        todo = [i for i in range(len(items)) if depth[i] == level]
        while todo:
            best_i, best_rev, best_d = todo[0], False, float("inf")
            for i in todo:
                p = items[i]
                d = math.hypot(p[0][0] - pos[0], p[0][1] - pos[1])
                if d < best_d:
                    best_i, best_rev, best_d = i, False, d
                if not closed[i]:
                    d = math.hypot(p[-1][0] - pos[0], p[-1][1] - pos[1])
                    if d < best_d:
                        best_i, best_rev, best_d = i, True, d
            todo.remove(best_i)
            p = items[best_i][::-1] if best_rev else items[best_i]
            result.append(p)
            pos = p[-1]
    return result


def add_overcut(paths: Sequence[Path], overcut_mm: float) -> List[List[Point]]:
    """Extend every closed path past its start by ``overcut_mm`` along its first
    segments, so the blade closes the shape cleanly. Open paths are unchanged."""
    out: List[List[Point]] = []
    for p in paths:
        p = list(p)
        if overcut_mm <= 0 or len(p) < 3 or not is_closed(p):
            out.append(p)
            continue
        extra: List[Point] = []
        left = overcut_mm
        for a, b in zip(p, p[1:]):
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            if seg <= 0:
                continue
            if seg >= left:
                t = left / seg
                extra.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                break
            extra.append(b)
            left -= seg
        out.append(p + extra)
    return out
