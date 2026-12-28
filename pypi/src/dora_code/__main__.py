"""Command line: dora-code install | uninstall | path"""
import argparse
import filecmp
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import FONT_DIR, __version__, paths

WIN_KEY = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"


def target():
    """Per-user font folder; no administrator rights needed."""
    if sys.platform == "win32":
        return Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Fonts"
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "fonts" / "dora-code"


def reg_name(p):
    """DoraCode-RetinaItalic.otf -> Dora Code Retina Italic (OpenType)"""
    style = p.stem.split("-", 1)[1]
    if style != "Italic" and style.endswith("Italic"):
        style = style[: -len("Italic")] + " Italic"
    return f"Dora Code {style} (OpenType)"


def win_gdi():
    import ctypes
    from ctypes import wintypes

    gdi, user = ctypes.WinDLL("gdi32"), ctypes.WinDLL("user32")
    for f in (gdi.AddFontResourceW, gdi.RemoveFontResourceW):
        f.argtypes, f.restype = [wintypes.LPCWSTR], ctypes.c_int
    user.SendMessageTimeoutW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM, wintypes.UINT, wintypes.UINT, ctypes.c_void_p]
    # HWND_BROADCAST, WM_FONTCHANGE, SMTO_ABORTIFHUNG
    return gdi, lambda: user.SendMessageTimeoutW(0xFFFF, 0x001D, 0, 0, 0x0002, 1000, None)


def refresh(folder):
    if sys.platform.startswith("linux") and shutil.which("fc-cache"):
        subprocess.run(["fc-cache", "-f", str(folder)], check=False)


def install(force=False):
    dst = target()
    if sys.platform == "win32" and not force:
        system = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        if any((system / p.name).exists() for p in paths()):
            print(f"Dora Code is already installed for all users in {system}.")
            print("Nothing was changed. To install this copy for the current user as well, run: dora-code install --force")
            return 0
    dst.mkdir(parents=True, exist_ok=True)
    busy = []
    for src in paths():
        out = dst / src.name
        if out.exists() and filecmp.cmp(src, out, shallow=False):
            continue
        try:
            if sys.platform == "win32" and out.exists():
                win_gdi()[0].RemoveFontResourceW(str(out))
            shutil.copyfile(src, out)
        except PermissionError:
            busy.append(out.name)
    if sys.platform == "win32":
        import winreg

        gdi, notify = win_gdi()
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, WIN_KEY) as key:
            for src in paths():
                out = dst / src.name
                if out.exists():
                    winreg.SetValueEx(key, reg_name(src), 0, winreg.REG_SZ, str(out))
                    gdi.AddFontResourceW(str(out))
        notify()
    refresh(dst)
    if busy:
        print("These files are in use and were not updated: " + ", ".join(busy))
        print("Close programs that use Dora Code and run the command again.")
        return 1
    print(f"Installed {len(paths())} fonts in {dst}")
    print('Restart your terminal or editor, then choose the font "Dora Code".')
    return 0


def uninstall():
    """Remove only the files (and registry values) that `install` creates."""
    dst, removed, busy = target(), 0, []
    files = [dst / p.name for p in paths()]
    if sys.platform == "win32":
        import winreg

        gdi, notify = win_gdi()
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, WIN_KEY) as key:
            for f in files:
                try:
                    value = winreg.QueryValueEx(key, reg_name(f))[0]
                except FileNotFoundError:
                    continue
                if os.path.normcase(str(value)) == os.path.normcase(str(f)):
                    winreg.DeleteValue(key, reg_name(f))
                gdi.RemoveFontResourceW(str(f))
        notify()
    for f in files:
        try:
            f.unlink()
            removed += 1
        except FileNotFoundError:
            pass
        except PermissionError:
            busy.append(f.name)
    if sys.platform.startswith("linux") and dst.is_dir() and not any(dst.iterdir()):
        dst.rmdir()
    refresh(dst.parent)
    print(f"Removed {removed} fonts from {dst}")
    if busy:
        print("Still in use, delete after a restart: " + ", ".join(busy))
        return 1
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="dora-code", description="Install the Dora Code font for the current user.")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("install", help="install the fonts for the current user")
    p.add_argument("--force", action="store_true", help="install even if the fonts are installed for all users (Windows)")
    sub.add_parser("uninstall", help="remove the fonts installed by this command")
    sub.add_parser("path", help="print the folder that holds the font files")
    a = ap.parse_args(argv)
    if a.cmd == "install":
        return install(a.force)
    if a.cmd == "uninstall":
        return uninstall()
    print(FONT_DIR)
    return 0


if __name__ == "__main__":
    sys.exit(main())
