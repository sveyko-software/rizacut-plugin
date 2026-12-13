"""Material presets: starting values, to be calibrated on real hardware.

Initial numbers are SangalaStudio's material table (CC0):
force (1..33), speed (1..30), AutoBlade depth (0..10), passes.
"""

from __future__ import annotations

from collections import OrderedDict

from .gpgl import CutSettings
from .i18n import N_

# "depth" is the blade number (1-10, about 0.1 mm per step). An AutoBlade is set to
# it automatically; a manual (ratchet) blade must be turned to it by hand.
#
# Calibrated on Valeriy's Portrait 3 (Dec 13, 2026) with a manual blade at 5. The
# AutoBlade commands had no effect there, so every test ran at blade 5 and only
# force and speed changed. To keep it simple, all presets use blade 5.
PRESETS = OrderedDict([
    # Calibrated: blade 5, force 6 cuts office paper cleanly.
    ("paper", (N_("Copy paper, 80 g/m²"), CutSettings(force=6, speed=8, depth=5))),
    # Not calibrated: Portrait 3 chart says blade 3, force 20, speed 4.
    ("cardstock", (N_("Cardstock, 200-250 g/m²"), CutSettings(force=20, speed=4, depth=5))),
    # Not calibrated: start like the films below.
    ("sticker-paper", (N_("Sticker paper (kiss cut)"), CutSettings(force=6, speed=3, depth=5))),
    # 651/641 are films like 810: start from the calibrated 810 values.
    ("oracal-651", (N_("Oracal 651 vinyl (kiss cut)"), CutSettings(force=6, speed=3, depth=5))),
    ("oracal-641", (N_("Oracal 641 vinyl (kiss cut)"), CutSettings(force=6, speed=3, depth=5))),
    # Calibrated: ORAMASK 810 stencil film, blade 5, force 6, speed 3 cuts the film
    # cleanly without marking the backing (speed 5 needed far more force).
    ("oramask-810", (N_("Oracal/Oramask 810 stencil film (kiss cut)"), CutSettings(force=6, speed=3, depth=5))),
    ("pen", (N_("Pen (draw)"), CutSettings(force=12, speed=8, depth=None, pen=True))),
])


def get_preset(name: str) -> CutSettings:
    try:
        return PRESETS[name][1]
    except KeyError:
        raise KeyError("Unknown material %r. Choose one of: %s"
                       % (name, ", ".join(PRESETS))) from None
