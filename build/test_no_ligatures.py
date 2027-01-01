"""用 HarfBuzz 检查已生成的 NL 字体。用法见 README.md。"""
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont


SAMPLES = """
    => -> <- <-> <=> ==> === == !== != <= >= >>= <<= || && ++ -- ** // /* */ ...
    :: := ?? ?. |> <| </ /> ## __ www 0x1F =~ !~ |= =< .- :- [] .= :< >: <=>=
""".split()
FORCE_ON = dict.fromkeys("aalt liga clig dlig hlig calt ss07 ss09 ss10 cv21 cv22 cv25 cv26 cv27 cv32".split(), 1)


def shape(font, text, features=None):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features)
    return [(g.codepoint, p.x_advance) for g, p in zip(buf.glyph_infos, buf.glyph_positions)]


def check(src, dest):
    original = hb.Font(hb.Face(src.read_bytes()))
    nl = hb.Font(hb.Face(dest.read_bytes()))
    assert shape(original, "=>") != shape(original, "=>", {"calt": 0}), src
    for text in SAMPLES:
        separate = [shape(original, char)[0] for char in text]
        for features in (None, FORCE_ON):
            assert shape(nl, text, features) == separate, (dest, text, features)
    for text, features in [("g", {"ss11": 1}), ("0", {"zero": 1}), ("a\u0301", None)]:
        assert shape(nl, text, features) == shape(original, text, features), (dest, text)
    for text in ("⸺", "⸻", "foo-bar", "12:34", "ΜΆΙΟΣ", "fi", "fl", "ft"):
        assert shape(nl, text) == shape(nl, text, FORCE_ON) == shape(original, text), (dest, text)

    with TTFont(src) as old, TTFont(dest) as new:
        tags = {r.FeatureTag for r in new["GSUB"].table.FeatureList.FeatureRecord}
        assert not (tags & (FORCE_ON.keys() - {"calt"})), dest
        for table in ("cmap", "hmtx", "hhea", "OS/2", "GPOS", "GDEF"):
            assert old.getTableData(table) == new.getTableData(table), (dest, table)
        family = old["name"].getBestFamilyName().replace("Dora Code", "Dora Code NL")
        cff = new["CFF "].cff
        assert new["name"].getBestFamilyName() == cff.topDictIndex[0].FamilyName == family
        assert new["name"].getDebugName(6) == cff.fontNames[0] == dest.stem
        assert old["name"].getBestSubFamilyName() == new["name"].getBestSubFamilyName()


if __name__ == "__main__":
    src, out = map(Path, sys.argv[1:] or ["fonts", "fonts-nl"])
    fonts = sorted(p for p in src.glob("DoraCode*-*.otf") if not p.name.startswith("DoraCodeNL"))
    assert fonts, f"{src} 中没有待验证的字体"
    for path in fonts:
        check(path, out / path.name.replace("DoraCode", "DoraCodeNL"))
    print(f"{len(fonts)} 款字体通过，每款验证了 {len(SAMPLES)} 组字符的默认和强制开启连字效果")
