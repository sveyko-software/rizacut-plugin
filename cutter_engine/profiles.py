"""Machine profiles: the per-model numbers the engine needs.

Values come from SangalaStudio (CC0) and match the model table in
fablabnbg/inkscape-silhouette. They are confirmed on real hardware only where
``tested`` is True.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional, Tuple

VENDOR_ID_GRAPHTEC = 0x0B4D


@dataclass(frozen=True)
class MachineProfile:
    name: str
    product_id: int
    width_mm: float          # usable cutting width across the carriage
    mat_code: str            # value sent with the TG command
    mat_size_in: Tuple[float, float]  # (width, length) of the standard mat
    eye_offset_mm: float     # optical sensor sits this far right of the blade
    max_speed: int = 30
    max_force: int = 33
    autoblade: bool = True   # AutoBlade depth can be set with TF
    tested: bool = False     # verified on real hardware by this project

    @property
    def mat_length_mm(self) -> float:
        return self.mat_size_in[1] * 25.4


PORTRAIT_3 = MachineProfile(
    name="Silhouette Portrait 3",
    product_id=0x113A,
    width_mm=203.0,
    mat_code="3",
    mat_size_in=(8.0, 12.0),
    eye_offset_mm=30.0,
    tested=True,   # Dec 13, 2026: test square cut on Valeriy's Portrait 3, firmware V5.02
)

PORTRAIT_4 = MachineProfile(
    name="Silhouette Portrait 4",
    product_id=0x113F,
    width_mm=216.0,
    mat_code="11",
    mat_size_in=(8.5, 12.0),
    eye_offset_mm=30.0,
)

PROFILES = {p.product_id: p for p in (PORTRAIT_3, PORTRAIT_4)}

# Firmware reply to "FG", e.g. "Portrait 3 V1.00".
_FIRMWARE_PATTERNS = [
    (re.compile(r"PORTRAIT ?3", re.I), PORTRAIT_3),
    (re.compile(r"PORTRAIT ?4", re.I), PORTRAIT_4),
]


def profile_for_product_id(product_id: Optional[int]) -> Optional[MachineProfile]:
    if product_id is None:
        return None
    return PROFILES.get(product_id)


def profile_from_firmware(firmware: str) -> Optional[MachineProfile]:
    for pattern, profile in _FIRMWARE_PATTERNS:
        if pattern.search(firmware or ""):
            return profile
    return None
