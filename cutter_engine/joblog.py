"""Log of everything sent to and received from the cutter.

Used for experimental models, which we cannot test ourselves: the tester sends
us the file. It holds the commands (so also the drawing's coordinates), the
replies and the Windows version. It is written to the temp folder and sent nowhere.
"""

from __future__ import annotations

import os
import sys
import tempfile
import time
from typing import Optional, Tuple

from . import gpgl
from .transport import Transport

LOG_NAME = "rizacut-log.txt"
MAX_BYTES = 2_000_000        # a longer log is started again


def _text(data: bytes) -> str:
    text = data.replace(gpgl.CMD_INIT, b"<INIT>").replace(gpgl.CMD_STATUS, b"<STATUS>")
    return text.replace(gpgl.ETX, b" | ").decode("ascii", "backslashreplace").strip()


def _system() -> str:
    """The Windows version. Not platform.platform(), which may start another program."""
    if sys.platform == "win32":
        return "Windows %d.%d.%d" % sys.getwindowsversion()[:3]
    return sys.platform


class LoggingTransport(Transport):
    """Passes everything through and writes it to the log. A failing log never
    stops the job. Repeated identical status replies are logged once."""

    def __init__(self, inner: Transport, file):
        self._inner = inner
        self._file = file
        self._start = time.monotonic()
        self._status_asked = False
        self._last_status: Optional[bytes] = None

    def _log(self, mark: str, text: str) -> None:
        try:
            self._file.write("%8.2f %s %s\n" % (time.monotonic() - self._start, mark, text))
            self._file.flush()
        except (OSError, ValueError):
            pass

    def write(self, data: bytes, timeout_s: float = 8.0) -> None:
        self._status_asked = data == gpgl.CMD_STATUS
        if not self._status_asked:
            self._last_status = None
            self._log(">", _text(data))
        try:
            self._inner.write(data, timeout_s)
        except Exception as e:
            self._log("!", "write failed: %s" % e)
            raise

    def read(self, size: int = 64, timeout_s: float = 2.0) -> bytes:
        try:
            reply = self._inner.read(size, timeout_s)
        except Exception as e:
            self._log("!", "read failed: %s" % e)
            raise
        if self._status_asked:
            if reply != self._last_status:
                self._log("<", "status %s" % (_text(reply) or "(no reply)"))
            self._last_status = reply
        else:
            self._log("<", _text(reply) or "(no reply)")
        return reply

    def close(self) -> None:
        self._log("-", "closed")
        try:
            self._file.close()
        except OSError:
            pass
        finally:
            self._inner.close()


def start(transport: Transport, model: str,
          folder: Optional[str] = None) -> Tuple[Transport, Optional[str]]:
    """Wrap ``transport`` with a log. Returns it unchanged, and None, if no file can be written."""
    from . import __version__
    try:
        path = os.path.join(folder or tempfile.gettempdir(), LOG_NAME)
        fresh = not os.path.exists(path) or os.path.getsize(path) > MAX_BYTES
        f = open(path, "w" if fresh else "a", encoding="utf-8")
        f.write("\n=== RizaCut %s, %s, %s, %s\n" % (
            __version__, model, _system(), time.strftime("%Y-%m-%d %H:%M:%S")))
    except OSError:
        return transport, None
    return LoggingTransport(transport, f), path
