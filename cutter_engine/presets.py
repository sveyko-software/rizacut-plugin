"""Material presets: starting values, to be calibrated on real hardware.

Initial numbers are SangalaStudio's material table (CC0):
force (1..33), speed (1..30), AutoBlade depth (0..10), passes.
"""

from __future__ import annotations

from collections import OrderedDict

from .gpgl import CutSettings

PRESETS = OrderedDict([
    ("paper", ("Copy paper, 80 g/m2", CutSettings(force=14, speed=8, depth=3))),
    ("cardstock", ("Cardstock, 200-250 g/m2", CutSettings(force=30, speed=5, depth=6))),
    ("sticker-paper", ("Sticker paper (kiss cut)", CutSettings(force=6, speed=3, depth=2))),
    ("oracal-651", ("Oracal 651 vinyl (kiss cut)", CutSettings(force=10, speed=8, depth=1))),
    ("oracal-641", ("Oracal 641 vinyl (kiss cut)", CutSettings(force=10, speed=8, depth=1))),
    ("pen", ("Pen (draw, no blade)", CutSettings(force=12, speed=8, depth=None, pen=True))),
])


def get_preset(name: str) -> CutSettings:
    try:
        return PRESETS[name][1]
    except KeyError:
        raise KeyError("Unknown material %r. Choose one of: %s"
                       % (name, ", ".join(PRESETS))) from None
