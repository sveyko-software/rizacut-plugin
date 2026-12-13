"""Material presets: force (1..33), speed (1..30), blade (1..10), passes."""

from __future__ import annotations

from collections import OrderedDict

from .gpgl import CutSettings
from .i18n import N_

# "depth" is the blade number (1-10, about 0.1 mm per step). An AutoBlade is set to
# it automatically; a manual (ratchet) blade must be turned to it by hand.
#
# Two sources:
# - Calibrated on Valeriy's Portrait 3 (Dec 13, 2026) with a manual blade at 5:
#   paper and ORAMASK 810.
# - Not calibrated yet: Silhouette Studio's own material table for the Portrait
#   (SPEC_S/condition*.csv, cutter class "portrait"; blade depth in mm x 10).
#   A deeper blade needs less force, so these differ from the blade-5 values.
PRESETS = OrderedDict([
    # Calibrated: blade 5, force 6 cuts office paper cleanly.
    # (Studio "Print Paper": blade 2, force 15, speed 10.)
    ("paper", (N_("Copy paper, 80 g/m²"), CutSettings(force=6, speed=8, depth=5))),
    # Studio "Cardstock": blade 3, force 20, speed 4.
    ("cardstock", (N_("Cardstock, 200-250 g/m²"), CutSettings(force=20, speed=4, depth=3))),
    # Studio "Printable Sticker Paper": blade 2, force 14, speed 8.
    ("sticker-paper", (N_("Sticker paper (kiss cut)"), CutSettings(force=14, speed=8, depth=2))),
    # Studio "Vinyl": blade 1, force 10, speed 5.
    ("oracal-651", (N_("Oracal 651 vinyl (kiss cut)"), CutSettings(force=10, speed=5, depth=1))),
    ("oracal-641", (N_("Oracal 641 vinyl (kiss cut)"), CutSettings(force=10, speed=5, depth=1))),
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
