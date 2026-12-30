"""Cutting engine for Silhouette cutters. No Inkscape dependency."""

__version__ = "1.1.0"

from .cutter import Cutter, CutterError, CutterNotFoundError, UnsupportedMachineError  # noqa: E402,F401
from .gpgl import CutSettings  # noqa: E402,F401
from .profiles import CURIO, PORTRAIT_3, PORTRAIT_4, MachineProfile  # noqa: E402,F401
