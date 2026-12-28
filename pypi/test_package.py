"""Run after installing the wheel: python test_package.py. Installs and removes the fonts for the current user."""
import subprocess
import sys

import dora_code
from dora_code.__main__ import WIN_KEY, main, reg_name, target


def files():
    return {p.name for p in target().glob("DoraCode-*.otf")} if target().is_dir() else set()


def families():
    """Families the operating system knows (Windows: GDI, Linux: fontconfig)."""
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class LOGFONT(ctypes.Structure):
            _fields_ = [("n", wintypes.LONG * 5), ("b", wintypes.BYTE * 8), ("face", wintypes.WCHAR * 32)]

        found = set()
        proto = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.POINTER(LOGFONT), ctypes.c_void_p, wintypes.DWORD, wintypes.LPARAM)

        def each(lf, *_):
            found.add(lf.contents.face)
            return 1

        gdi, user = ctypes.WinDLL("gdi32"), ctypes.WinDLL("user32")
        user.GetDC.restype = wintypes.HDC
        gdi.EnumFontFamiliesExW.argtypes = [wintypes.HDC, ctypes.POINTER(LOGFONT), proto, wintypes.LPARAM, wintypes.DWORD]
        lf = LOGFONT()
        lf.b[5] = 1  # DEFAULT_CHARSET
        gdi.EnumFontFamiliesExW(user.GetDC(None), ctypes.byref(lf), proto(each), 0, 0)
        return found
    if sys.platform.startswith("linux"):
        out = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True, check=True).stdout
        return {n.strip() for line in out.splitlines() for n in line.split(",")}
    return None


def registry():
    if sys.platform != "win32":
        return None
    import winreg

    n = 0
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, WIN_KEY) as k:
        pass
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, WIN_KEY) as k:
        for p in dora_code.paths():
            try:
                n += winreg.QueryValueEx(k, reg_name(p))[0].endswith(p.name)
            except FileNotFoundError:
                pass
    return n


assert len(dora_code.paths()) == 8
for w in (400, 450, 500, 700, "Regular", "Retina", "Medium", "Bold"):
    for i in (False, True):
        assert dora_code.path(w, i).is_file(), (w, i)
assert not files(), "fonts already installed; not touching them"

assert main(["install"]) == 0
assert len(files()) == 8 and registry() in (None, 8), registry()
f = families()
assert f is None or "Dora Code" in f, "system does not list Dora Code"
assert main(["install"]) == 0  # again: no change, no error
code = main(["uninstall"])
assert registry() in (None, 0), registry()
f = families()
assert f is None or "Dora Code" not in f, "still listed after uninstall"
assert code == 0 and not files(), files()
print("OK", sys.platform)
