"""Material presets: starting values, to be calibrated on real hardware.

Initial numbers are SangalaStudio's material table (CC0):
force (1..33), speed (1..30), AutoBlade depth (0..10), passes.
"""

from __future__ import annotations

from collections import OrderedDict

from .gpgl import CutSettings
from .i18n import N_

PRESETS = OrderedDict([
    # Calibrated on a Portrait 3 (Dec 13, 2026): depth 3, force 6 cuts office paper cleanly.
    ("paper", (N_("Copy paper, 80 g/m²"), CutSettings(force=6, speed=8, depth=3))),
    # Not calibrated yet: Portrait 3 chart value for plain cardstock (blade 3, speed 4, force 20).
    ("cardstock", (N_("Cardstock, 200-250 g/m²"), CutSettings(force=20, speed=4, depth=3))),
    ("sticker-paper", (N_("Sticker paper (kiss cut)"), CutSettings(force=6, speed=3, depth=2))),
    # 651/641 are similar films to 810: start from the calibrated 810 values.
    ("oracal-651", (N_("Oracal 651 vinyl (kiss cut)"), CutSettings(force=6, speed=3, depth=3))),
    ("oracal-641", (N_("Oracal 641 vinyl (kiss cut)"), CutSettings(force=6, speed=3, depth=3))),
    # ORAMASK 810 stencil film (~80 um). Calibrated on a Portrait 3 (Dec 13, 2026):
    # depth 3 (or 4), force 6, speed 3 cuts the film cleanly without marking the backing.
    # Depth 1 does not cut through at any force; depth matters more than force.
    ("oramask-810", (N_("Oracal/Oramask 810 stencil film (kiss cut)"), CutSettings(force=6, speed=3, depth=3))),
    ("pen", (N_("Pen (draw)"), CutSettings(force=12, speed=8, depth=None, pen=True))),
])


def get_preset(name: str) -> CutSettings:
    try:
        return PRESETS[name][1]
    except KeyError:
        raise KeyError("Unknown material %r. Choose one of: %s"
                       % (name, ", ".join(PRESETS))) from None
