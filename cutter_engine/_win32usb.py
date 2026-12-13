"""Windows-only: usbprint.sys access through SetupAPI and overlapped file I/O.

Ported from SangalaStudio's DieCutter.cs (CC0) to Python ctypes.
Imported only on Windows (see transport._win).
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from typing import List

from .i18n import _
from .transport import (GUID_DEVINTERFACE_USBPRINT, AccessDeniedError,
                        DeviceBusyError, Transport, TransportError)

setupapi = ctypes.WinDLL("setupapi", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

ULONG_PTR = ctypes.c_size_t
HANDLE = wintypes.HANDLE
INVALID_HANDLE_VALUE = HANDLE(-1).value

DIGCF_PRESENT = 0x02
DIGCF_DEVICEINTERFACE = 0x10
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x1
FILE_SHARE_WRITE = 0x2
OPEN_EXISTING = 3
FILE_FLAG_OVERLAPPED = 0x40000000
ERROR_ACCESS_DENIED = 5
ERROR_SHARING_VIOLATION = 32
ERROR_NO_MORE_ITEMS = 259
ERROR_INSUFFICIENT_BUFFER = 122
ERROR_IO_PENDING = 997
ERROR_OPERATION_ABORTED = 995
WAIT_OBJECT_0 = 0
WAIT_TIMEOUT = 0x102


class GUID(ctypes.Structure):
    _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD),
                ("Data3", wintypes.WORD), ("Data4", ctypes.c_ubyte * 8)]

    @classmethod
    def from_uuid(cls, u):
        g = cls()
        g.Data1, g.Data2, g.Data3 = u.fields[0], u.fields[1], u.fields[2]
        for i, b in enumerate(u.bytes[8:]):
            g.Data4[i] = b
        return g


class SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("InterfaceClassGuid", GUID),
                ("Flags", wintypes.DWORD), ("Reserved", ULONG_PTR)]


class OVERLAPPED(ctypes.Structure):
    _fields_ = [("Internal", ULONG_PTR), ("InternalHigh", ULONG_PTR),
                ("Offset", wintypes.DWORD), ("OffsetHigh", wintypes.DWORD),
                ("hEvent", HANDLE)]


setupapi.SetupDiGetClassDevsW.argtypes = [ctypes.POINTER(GUID), wintypes.LPCWSTR, wintypes.HWND, wintypes.DWORD]
setupapi.SetupDiGetClassDevsW.restype = HANDLE
setupapi.SetupDiEnumDeviceInterfaces.argtypes = [HANDLE, ctypes.c_void_p, ctypes.POINTER(GUID), wintypes.DWORD, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA)]
setupapi.SetupDiEnumDeviceInterfaces.restype = wintypes.BOOL
setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [HANDLE, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA), ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
setupapi.SetupDiGetDeviceInterfaceDetailW.restype = wintypes.BOOL
setupapi.SetupDiDestroyDeviceInfoList.argtypes = [HANDLE]
setupapi.SetupDiDestroyDeviceInfoList.restype = wintypes.BOOL

kernel32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, HANDLE]
kernel32.CreateFileW.restype = HANDLE
kernel32.CreateEventW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
kernel32.CreateEventW.restype = HANDLE
kernel32.ResetEvent.argtypes = [HANDLE]
kernel32.ResetEvent.restype = wintypes.BOOL
kernel32.WriteFile.argtypes = [HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(OVERLAPPED)]
kernel32.WriteFile.restype = wintypes.BOOL
kernel32.ReadFile.argtypes = [HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(OVERLAPPED)]
kernel32.ReadFile.restype = wintypes.BOOL
kernel32.WaitForSingleObject.argtypes = [HANDLE, wintypes.DWORD]
kernel32.WaitForSingleObject.restype = wintypes.DWORD
kernel32.GetOverlappedResult.argtypes = [HANDLE, ctypes.POINTER(OVERLAPPED), ctypes.POINTER(wintypes.DWORD), wintypes.BOOL]
kernel32.GetOverlappedResult.restype = wintypes.BOOL
kernel32.CancelIoEx.argtypes = [HANDLE, ctypes.POINTER(OVERLAPPED)]
kernel32.CancelIoEx.restype = wintypes.BOOL
kernel32.CloseHandle.argtypes = [HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL


def list_usbprint_paths() -> List[str]:
    guid = GUID.from_uuid(GUID_DEVINTERFACE_USBPRINT)
    hdev = setupapi.SetupDiGetClassDevsW(ctypes.byref(guid), None, None,
                                         DIGCF_PRESENT | DIGCF_DEVICEINTERFACE)
    if hdev == INVALID_HANDLE_VALUE or hdev is None:
        return []
    paths = []
    try:
        index = 0
        while True:
            did = SP_DEVICE_INTERFACE_DATA()
            did.cbSize = ctypes.sizeof(SP_DEVICE_INTERFACE_DATA)
            if not setupapi.SetupDiEnumDeviceInterfaces(hdev, None, ctypes.byref(guid), index, ctypes.byref(did)):
                break
            index += 1
            required = wintypes.DWORD(0)
            setupapi.SetupDiGetDeviceInterfaceDetailW(hdev, ctypes.byref(did), None, 0, ctypes.byref(required), None)
            if required.value == 0:
                continue
            buf = ctypes.create_string_buffer(required.value)
            # SP_DEVICE_INTERFACE_DETAIL_DATA_W.cbSize: 8 on 64-bit, 6 on 32-bit Python.
            ctypes.c_uint32.from_buffer(buf).value = 8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6
            if setupapi.SetupDiGetDeviceInterfaceDetailW(hdev, ctypes.byref(did), buf, required, None, None):
                paths.append(ctypes.wstring_at(ctypes.addressof(buf) + 4))
    finally:
        setupapi.SetupDiDestroyDeviceInfoList(hdev)
    return paths


class UsbPrintTransport(Transport):
    def __init__(self, path: str):
        h = kernel32.CreateFileW(path, GENERIC_READ | GENERIC_WRITE,
                                 FILE_SHARE_READ | FILE_SHARE_WRITE, None,
                                 OPEN_EXISTING, FILE_FLAG_OVERLAPPED, None)
        if h == INVALID_HANDLE_VALUE or h is None:
            err = ctypes.get_last_error()
            if err == ERROR_SHARING_VIOLATION:
                raise DeviceBusyError(_("The cutter is busy. Close Silhouette Studio "
                                        "(and any other cutting program), then try again."))
            if err == ERROR_ACCESS_DENIED:
                raise AccessDeniedError(_("Windows denied access to the cutter. This PC's "
                                          "policy may block direct USB access."))
            raise TransportError(_("Could not open the cutter (Windows error %d).") % err)
        self._h = h
        self._event = kernel32.CreateEventW(None, True, False, None)
        if not self._event:
            err = ctypes.get_last_error()
            self.close()
            raise TransportError(_("Could not open the cutter (Windows error %d).") % err)

    def _io(self, func, buf, size: int, timeout_s: float) -> int:
        ov = OVERLAPPED()
        kernel32.ResetEvent(self._event)
        ov.hEvent = self._event
        done = wintypes.DWORD(0)
        ok = func(self._h, buf, size, ctypes.byref(done), ctypes.byref(ov))
        if not ok:
            err = ctypes.get_last_error()
            if err != ERROR_IO_PENDING:
                raise TransportError(_("USB I/O failed (Windows error %d).") % err)
            if kernel32.WaitForSingleObject(self._event, int(timeout_s * 1000)) != WAIT_OBJECT_0:
                kernel32.CancelIoEx(self._h, ctypes.byref(ov))
                # The I/O may have finished just before the cancel: keep its result
                # (otherwise a reply would be lost, or a sent chunk reported as not sent).
                if kernel32.GetOverlappedResult(self._h, ctypes.byref(ov), ctypes.byref(done), True):
                    return done.value
                return -1
        if not kernel32.GetOverlappedResult(self._h, ctypes.byref(ov), ctypes.byref(done), True):
            err = ctypes.get_last_error()
            if err == ERROR_OPERATION_ABORTED:
                return -1
            raise TransportError(_("USB I/O failed (Windows error %d).") % err)
        return done.value

    def write(self, data: bytes, timeout_s: float = 8.0) -> None:
        buf = ctypes.create_string_buffer(bytes(data), len(data))
        n = self._io(kernel32.WriteFile, buf, len(data), timeout_s)
        if n < 0:
            raise TransportError(_("Writing to the cutter timed out."))
        if n != len(data):
            raise TransportError(_("Short write to the cutter (%d of %d bytes).") % (n, len(data)))

    def read(self, size: int = 64, timeout_s: float = 2.0) -> bytes:
        buf = ctypes.create_string_buffer(size)
        n = self._io(kernel32.ReadFile, buf, size, timeout_s)
        return b"" if n <= 0 else buf.raw[:n]

    def close(self) -> None:
        if getattr(self, "_h", None):
            kernel32.CloseHandle(self._h)
            self._h = None
        if getattr(self, "_event", None):
            kernel32.CloseHandle(self._event)
            self._event = None
