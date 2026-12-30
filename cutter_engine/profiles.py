"""Machine profiles: the per-model numbers the engine needs.

Values come from SangalaStudio (CC0) and match the model table in
fablabnbg/inkscape-silhouette. They are confirmed on real hardware only where
``tested`` is True.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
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
    # Commands without a tool number, as machines before the Cameo 3 expect.
    classic_commands: bool = False
    # Offered to testers: shown as experimental, and every job is logged to a file.
    experimental: bool = False
    # Mats to choose from, as (key, mat code, (width, length) in inches). Empty: only the standard one.
    mats: Tuple[Tuple[str, str, Tuple[float, float]], ...] = ()

    @property
    def mat_length_mm(self) -> float:
        return self.mat_size_in[1] * 25.4

    def with_mat(self, key: str) -> "MachineProfile":
        """This profile set to one of its ``mats``. Unknown keys change nothing."""
        for name, code, size in self.mats:
            if name == key:
                return replace(self, mat_code=code, mat_size_in=size)
        return self


PORTRAIT_3 = MachineProfile(
    name="Silhouette Portrait 3",
    product_id=0x113A,
    width_mm=203.0,
    mat_code="3",
    mat_size_in=(8.0, 12.0),
    eye_offset_mm=30.0,
    tested=True,   # verified on a Portrait 3 with firmware V5.02
)

PORTRAIT_4 = MachineProfile(
    name="Silhouette Portrait 4",
    product_id=0x113F,
    width_mm=216.0,
    mat_code="11",
    mat_size_in=(8.5, 12.0),
    eye_offset_mm=30.0,
)

# The first Curio (not the Curio 2), left tool holder only. Values from the Curio
# branch of github.com/wvengen/inkscape-silhouette; not verified by this project.
# The smaller mat is the default because it fits inside the larger one.
CURIO = MachineProfile(
    name="Silhouette Curio",
    product_id=0x112C,
    width_mm=215.9,
    mat_code="1",
    mat_size_in=(8.5, 6.0),
    eye_offset_mm=30.0,
    max_speed=10,
    autoblade=False,
    classic_commands=True,
    experimental=True,
    mats=(("8.5x6", "1", (8.5, 6.0)), ("8.5x12", "2", (8.5, 12.0))),
)

PROFILES = {p.product_id: p for p in (PORTRAIT_3, PORTRAIT_4, CURIO)}

# Firmware reply to "FG", e.g. "Portrait 3 V1.00".
_FIRMWARE_PATTERNS = [
    (re.compile(r"PORTRAIT ?3", re.I), PORTRAIT_3),
    (re.compile(r"PORTRAIT ?4", re.I), PORTRAIT_4),
    (re.compile(r"CURIO(?! ?2)", re.I), CURIO),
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
