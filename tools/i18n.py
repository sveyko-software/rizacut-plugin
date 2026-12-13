#!/usr/bin/env python3
"""Translation helper for the "rizacut" gettext domain. Standard library only.

    python tools/i18n.py extract   # po/rizacut.pot from the .inx and the Python sources
    python tools/i18n.py update    # add new strings to po/*.po (keeps translations)
    python tools/i18n.py compile   # po/*.po -> extension/locale/<lang>/LC_MESSAGES/rizacut.mo
    python tools/i18n.py check     # fail if a .po misses strings or a .mo is stale

Strings in Python are marked with _("...") or N_("..."). In the .inx file every
gui-text, label, option, page and the extension name are picked up, which is
what Inkscape translates.
"""

from __future__ import annotations

import ast
import struct
import sys
import xml.etree.ElementTree as ET
from collections import OrderedDict
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
PO_DIR = ROOT / "po"
POT = PO_DIR / "rizacut.pot"
LOCALE_DIR = ROOT / "extension" / "locale"
DOMAIN = "rizacut"
PY_SOURCES = sorted(list((ROOT / "extension").glob("*.py")) + list((ROOT / "cutter_engine").glob("*.py")))
INX_SOURCES = sorted((ROOT / "extension").glob("*.inx"))

Catalog = "OrderedDict[str, Tuple[str, List[str]]]"  # msgid -> (msgstr, references)


# ------------------------------------------------------------------ extract
def _inx_strings(path: Path) -> List[Tuple[str, str]]:
    out = []
    rel = path.relative_to(ROOT).as_posix()
    for el in ET.parse(path).iter():
        tag = el.tag.rsplit("}", 1)[-1]
        if el.get("translatable") == "no":
            continue
        for attr in ("gui-text", "gui-description"):
            if el.get(attr):
                out.append((el.get(attr), rel))
        if tag in ("name", "label", "option", "item") and el.text and el.text.strip():
            if tag == "name" and el.text.strip() == "RizaCut":
                continue
            out.append((el.text.strip(), rel))
    return out


def _py_strings(path: Path) -> List[Tuple[str, str]]:
    out = []
    rel = path.relative_to(ROOT).as_posix()
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in ("_", "N_") and node.args
                and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
            out.append((node.args[0].value, "%s:%d" % (rel, node.lineno)))
    return out


def extract() -> "Catalog":
    cat: Dict[str, Tuple[str, List[str]]] = OrderedDict()
    for path in INX_SOURCES:
        for msg, ref in _inx_strings(path):
            cat.setdefault(msg, ("", []))[1].append(ref)
    for path in PY_SOURCES:
        for msg, ref in _py_strings(path):
            cat.setdefault(msg, ("", []))[1].append(ref)
    return cat


# ------------------------------------------------------------------ PO files
def _quote(s: str) -> str:
    s = s.replace("\\", "\\\\").replace('"', '\\"').replace("\t", "\\t")
    if "\n" in s.rstrip("\n"):
        parts = s.split("\n")
        lines = [p + "\\n" for p in parts[:-1]] + ([parts[-1]] if parts[-1] else [])
        return '""\n' + "\n".join('"%s"' % line for line in lines)
    return '"%s"' % s.replace("\n", "\\n")


def _unquote(s: str) -> str:
    s = s.strip()[1:-1]
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            i += 1
            out.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(s[i], s[i]))
        else:
            out.append(c)
        i += 1
    return "".join(out)


def read_po(path: Path) -> Tuple[str, "Catalog"]:
    """Return (header msgstr, catalog)."""
    cat: Dict[str, Tuple[str, List[str]]] = OrderedDict()
    header = ""
    msgid = msgstr = None
    refs: List[str] = []
    field = None

    def flush():
        nonlocal header
        if msgid is None:
            return
        if msgid == "":
            header = msgstr or ""
        else:
            cat[msgid] = (msgstr or "", list(refs))

    for line in path.read_text(encoding="utf-8").splitlines() + [""]:
        line = line.rstrip()
        if line.startswith("#:"):
            refs.extend(line[2:].split())
        elif line.startswith("msgid "):
            flush()
            msgid, msgstr, field = _unquote(line[6:]), None, "id"
        elif line.startswith("msgstr "):
            msgstr, field = _unquote(line[7:]), "str"
        elif line.startswith('"'):
            if field == "id":
                msgid += _unquote(line)
            elif field == "str":
                msgstr += _unquote(line)
        elif not line:
            flush()
            msgid = msgstr = field = None
            refs = []
    return header, cat


def write_po(path: Path, header: str, cat: "Catalog", comment: str = "") -> None:
    lines = []
    if comment:
        lines += ["# " + c for c in comment.splitlines()]
    lines += ['msgid ""', "msgstr " + _quote(header), ""]
    for msgid, (msgstr, refs) in cat.items():
        if refs:
            lines.append("#: " + " ".join(refs))
        lines.append("msgid " + _quote(msgid))
        lines.append("msgstr " + _quote(msgstr))
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


POT_HEADER = ("Project-Id-Version: rizacut\n"
              "MIME-Version: 1.0\n"
              "Content-Type: text/plain; charset=UTF-8\n"
              "Content-Transfer-Encoding: 8bit\n")


def cmd_extract() -> int:
    PO_DIR.mkdir(exist_ok=True)
    write_po(POT, POT_HEADER, extract(), "RizaCut: strings to translate. Made by tools/i18n.py extract.")
    print("Wrote", POT.relative_to(ROOT))
    return 0


def cmd_update() -> int:
    cmd_extract()
    _, template = read_po(POT)
    for po in sorted(PO_DIR.glob("*.po")):
        header, old = read_po(po)
        merged = OrderedDict((k, (old.get(k, ("", []))[0], refs)) for k, (_, refs) in template.items())
        dropped = [k for k in old if k not in template]
        comment = "RizaCut: %s translation." % po.stem
        write_po(po, header or POT_HEADER, merged, comment)
        missing = sum(1 for v in merged.values() if not v[0])
        print("%s: %d strings, %d untranslated, %d dropped" % (po.name, len(merged), missing, len(dropped)))
    return 0


# ------------------------------------------------------------------ MO files
def mo_bytes(header: str, cat: "Catalog") -> bytes:
    entries = {"": header}
    entries.update({k: v for k, (v, _) in cat.items() if v})
    keys = sorted(entries)
    ids = b"".join(k.encode("utf-8") + b"\0" for k in keys)
    strs = b"".join(entries[k].encode("utf-8") + b"\0" for k in keys)
    n = len(keys)
    koff = 7 * 4
    voff = koff + n * 8
    data_off = voff + n * 8
    ktable, vtable = [], []
    pos = 0
    for k in keys:
        b = k.encode("utf-8")
        ktable += [len(b), data_off + pos]
        pos += len(b) + 1
    spos = data_off + len(ids)
    pos = 0
    for k in keys:
        b = entries[k].encode("utf-8")
        vtable += [len(b), spos + pos]
        pos += len(b) + 1
    out = struct.pack("<7I", 0x950412DE, 0, n, koff, voff, 0, 0)
    out += struct.pack("<%dI" % len(ktable), *ktable)
    out += struct.pack("<%dI" % len(vtable), *vtable)
    return out + ids + strs


def mo_path(lang: str) -> Path:
    return LOCALE_DIR / lang / "LC_MESSAGES" / (DOMAIN + ".mo")


def cmd_compile() -> int:
    for po in sorted(PO_DIR.glob("*.po")):
        header, cat = read_po(po)
        target = mo_path(po.stem)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(mo_bytes(header, cat))
        print("Wrote", target.relative_to(ROOT))
    return 0


def cmd_check() -> int:
    problems = []
    template = extract()
    for po in sorted(PO_DIR.glob("*.po")):
        header, cat = read_po(po)
        for msgid in template:
            if not cat.get(msgid, ("", []))[0]:
                problems.append("%s: not translated: %r" % (po.name, msgid))
        target = mo_path(po.stem)
        if not target.exists() or target.read_bytes() != mo_bytes(header, cat):
            problems.append("%s is missing or out of date; run: python tools/i18n.py compile"
                            % target.relative_to(ROOT))
    for p in problems:
        print(p)
    return 1 if problems else 0


def main(argv: List[str]) -> int:
    commands = {"extract": cmd_extract, "update": cmd_update, "compile": cmd_compile, "check": cmd_check}
    if len(argv) != 1 or argv[0] not in commands:
        print(__doc__)
        return 2
    return commands[argv[0]]()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
