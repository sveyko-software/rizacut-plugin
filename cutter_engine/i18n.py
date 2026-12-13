"""Translations for messages the user sees (gettext domain "rizacut").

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

DOMAIN = "rizacut"
_translation: gettext.NullTranslations = gettext.NullTranslations()
_languages_used: Optional[List[str]] = None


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
    global _translation, _languages_used
    if languages is None and not any(os.environ.get(v) for v in
                                     ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG")):
        languages = _windows_languages()
    _languages_used = languages
    _translation = gettext.translation(DOMAIN, localedir, languages, fallback=True)


def describe() -> str:
    """Which language was asked for and whether a catalog was loaded (diagnostics)."""
    asked = ",".join(_languages_used) if _languages_used else os.environ.get("LANGUAGE") or "-"
    loaded = type(_translation) is not gettext.NullTranslations
    return "%s (%s)" % (asked, "translation loaded" if loaded else "English")


def reset() -> None:
    global _translation, _languages_used
    _translation = gettext.NullTranslations()
    _languages_used = None


def _(message: str) -> str:
    return _translation.gettext(message)


def N_(message: str) -> str:
    """Mark a string for translation without translating it yet."""
    return message
