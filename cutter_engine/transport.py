"""Byte transport to the cutter.

On Windows the cutter appears as a USB printer handled by usbprint.sys, the
driver Windows installs by itself. We find it through SetupAPI and open it
with CreateFile, the method proven by SangalaStudio (CC0). This needs no admin
rights and no driver change, and Silhouette Studio keeps working (only one
program can hold the device at a time).

Everything here uses only the Python standard library (ctypes), so it runs in
the Python that ships with Inkscape.
"""

from __future__ import annotations

import re
import sys
import uuid
from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple

from .profiles import VENDOR_ID_GRAPHTEC


class TransportError(IOError):
    pass


class DeviceBusyError(TransportError):
    pass


class AccessDeniedError(TransportError):
    pass


@dataclass(frozen=True)
class DeviceInfo:
    path: str
    vendor_id: Optional[int]
    product_id: Optional[int]


_VID_PID = re.compile(r"vid_([0-9a-f]{4})&pid_([0-9a-f]{4})", re.I)


def parse_device_path(path: str) -> DeviceInfo:
    m = _VID_PID.search(path)
    if not m:
        return DeviceInfo(path, None, None)
    return DeviceInfo(path, int(m.group(1), 16), int(m.group(2), 16))


class Transport:
    """Interface: raw bytes in and out, with timeouts."""

    def write(self, data: bytes, timeout_s: float = 8.0) -> None:
        raise NotImplementedError

    def read(self, size: int = 64, timeout_s: float = 2.0) -> bytes:
        """Return what arrived, or b'' on timeout."""
        raise NotImplementedError

    def close(self) -> None:
        pass


class FakeTransport(Transport):
    """Records writes and answers reads from a responder. Used by tests and --dry-run."""

    def __init__(self, responder: Optional[Callable[[bytes], bytes]] = None):
        self.written: List[bytes] = []
        self._pending = b""
        self._responder = responder or default_responder

    def write(self, data: bytes, timeout_s: float = 8.0) -> None:
        self.written.append(bytes(data))
        self._pending += self._responder(bytes(data))

    def read(self, size: int = 64, timeout_s: float = 2.0) -> bytes:
        out, self._pending = self._pending[:size], self._pending[size:]
        return out

    @property
    def all_bytes(self) -> bytes:
        return b"".join(self.written)


def default_responder(data: bytes) -> bytes:
    """A cutter that is always ready and reports itself as a Portrait 3."""
    if data == b"\x1b\x05":
        return b"0\x03"
    if data == b"FG\x03":
        return b"Portrait 3 V1.00\x03"
    return b""


# --------------------------------------------------------------- Windows

GUID_DEVINTERFACE_USBPRINT = uuid.UUID("28d78fad-5a12-11d1-ae5b-0000f803a8c2")


def find_devices(vendor_id: int = VENDOR_ID_GRAPHTEC) -> List[DeviceInfo]:
    """List USB printer-class devices from the given vendor (Windows only)."""
    if sys.platform != "win32":
        return []
    return [d for d in (parse_device_path(p) for p in _win().list_usbprint_paths())
            if d.vendor_id == vendor_id]


TROUBLESHOOTING_URL = "https://github.com/sveyko-software/rizacut-plugin/blob/main/docs/troubleshooting.md"


def foreign_drivers(vendor_id: int = VENDOR_ID_GRAPHTEC) -> List[Tuple[str, str]]:
    """Silhouette devices Windows knows that use another driver than usbprint
    (e.g. libusb0 or WinUSB from Zadig). Returns (device id, driver) pairs."""
    if sys.platform != "win32":
        return []
    found = []
    try:
        import winreg
        base = r"SYSTEM\CurrentControlSet\Enum\USB"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base) as usb:
            i = 0
            while True:
                try:
                    name = winreg.EnumKey(usb, i)
                except OSError:
                    break
                i += 1
                if not name.upper().startswith("VID_%04X&" % vendor_id):
                    continue
                with winreg.OpenKey(usb, name) as dev:
                    j = 0
                    while True:
                        try:
                            inst = winreg.EnumKey(dev, j)
                        except OSError:
                            break
                        j += 1
                        try:
                            with winreg.OpenKey(dev, inst) as k:
                                service = winreg.QueryValueEx(k, "Service")[0]
                        except OSError:
                            continue
                        if service and service.lower() != "usbprint":
                            found.append((name, service))
    except OSError:
        pass
    return found


def open_device(path: str) -> Transport:
    if sys.platform != "win32":
        raise TransportError("Direct USB access is only implemented for Windows.")
    return _win().UsbPrintTransport(path)


_WIN = None


def _win():
    global _WIN
    if _WIN is None:
        from . import _win32usb
        _WIN = _win32usb
    return _WIN
