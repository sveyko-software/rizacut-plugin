"""Translations: the catalogs are complete and load through gettext."""

import os
import subprocess
import sys
import unittest

from cutter_engine import i18n
from cutter_engine.i18n import _

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOCALE = os.path.join(ROOT, "extension", "locale")

sys.path.insert(0, os.path.join(ROOT, "tools"))
import i18n as i18n_tool  # noqa: E402


class TranslationTests(unittest.TestCase):
    def tearDown(self):
        i18n.reset()

    def test_catalogs_complete_and_compiled(self):
        result = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "i18n.py"), "check"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_english_by_default(self):
        self.assertEqual(_("Nothing to cut."), "Nothing to cut.")

    def test_ukrainian(self):
        i18n.setup(LOCALE, ["uk"])
        self.assertEqual(_("Nothing to cut."), "Нема чого різати.")
        self.assertTrue(_("Model: %s\nFirmware: %s\nStatus: %s\nCutting width: %.0f mm, mat %g x %g in")
                        .startswith("Модель: %s\n"))

    def test_unknown_language_falls_back_to_english(self):
        i18n.setup(LOCALE, ["de"])
        self.assertEqual(_("Nothing to cut."), "Nothing to cut.")

    def test_language_from_environment(self):
        old = os.environ.get("LANGUAGE")
        os.environ["LANGUAGE"] = "uk"
        try:
            i18n.setup(LOCALE)
            self.assertEqual(_("Cancel"), "Скасувати")
        finally:
            if old is None:
                del os.environ["LANGUAGE"]
            else:
                os.environ["LANGUAGE"] = old

    def test_po_round_trip(self):
        path = os.path.join(ROOT, "po", "uk.po")
        header, cat = i18n_tool.read_po(i18n_tool.Path(path))
        self.assertIn("Language: uk", header)
        self.assertEqual(cat["Cut now"][0], "Різати")


if __name__ == "__main__":
    unittest.main()
