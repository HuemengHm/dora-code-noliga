"""Dora Code: rounded Fira Code with CJK and Nerd Fonts icons.

path(weight, italic)   path of one font file
paths()                all eight font files
use_in_matplotlib()    make Dora Code the default Matplotlib font
"""
from importlib.metadata import PackageNotFoundError, version as _version
from pathlib import Path

try:
    __version__ = _version("dora-code")
except PackageNotFoundError:
    __version__ = "0"
__all__ = ["path", "paths", "use_in_matplotlib"]

FONT_DIR = Path(__file__).resolve().parent / "fonts"
WEIGHTS = {400: "Regular", 450: "Retina", 500: "Medium", 700: "Bold"}


def path(weight="Regular", italic=False):
    """Return the path of a font file. `weight` is a name or 400, 450, 500, 700."""
    name = WEIGHTS.get(weight, weight)
    if name not in WEIGHTS.values():
        raise ValueError(f"unknown weight {weight!r}; use one of {', '.join(WEIGHTS.values())} or {', '.join(map(str, WEIGHTS))}")
    style = name if not italic else "Italic" if name == "Regular" else name + "Italic"
    return FONT_DIR / f"DoraCode-{style}.otf"


def paths():
    """Return the paths of all font files."""
    return sorted(FONT_DIR.glob("DoraCode-*.otf"))


def use_in_matplotlib():
    """Register the fonts and make Dora Code the default font, so Chinese and Japanese text is shown."""
    from matplotlib import font_manager, rcParams

    known = {f.fname for f in font_manager.fontManager.ttflist}
    for p in paths():
        if str(p) not in known:
            font_manager.fontManager.addfont(str(p))
    rcParams["font.family"] = ["Dora Code"]
