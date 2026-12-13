"""Translations for messages the user sees (gettext domain "kroy").

The engine stays English until ``setup()`` is called; the Inkscape extension
calls it with its own ``locale`` folder. The language comes from the usual
gettext variables (Inkscape sets LANGUAGE to its UI language). On Windows
without any of them, the Windows display language is used.
"""

from __future__ import annotations

import gettext
import locale
import os
import sys
from typing import List, Optional

DOMAIN = "kroy"
_translation: gettext.NullTranslations = gettext.NullTranslations()


def _windows_languages() -> Optional[List[str]]:
    if sys.platform != "win32":
        return None
    try:
        import ctypes
        lcid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        name = locale.windows_locale.get(lcid)
        return [name, name.split("_")[0]] if name else None
    except Exception:
        return None


def setup(localedir: str, languages: Optional[List[str]] = None) -> None:
    """Load the translation for the current UI language from ``localedir``."""
    global _translation
    if languages is None and not any(os.environ.get(v) for v in
                                     ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG")):
        languages = _windows_languages()
    _translation = gettext.translation(DOMAIN, localedir, languages, fallback=True)


def reset() -> None:
    global _translation
    _translation = gettext.NullTranslations()


def _(message: str) -> str:
    return _translation.gettext(message)


def N_(message: str) -> str:
    """Mark a string for translation without translating it yet."""
    return message
