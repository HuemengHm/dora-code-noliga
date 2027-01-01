#!/usr/bin/env python3
"""从 Dora Code 成品 OTF 派生无编程连字的 Dora Code NL。"""
import argparse
from pathlib import Path

from fontTools import subset  # 给 GSUB 注册 subset_feature_tags 和 prune_lookups
from fontTools.ttLib import TTFont


# Fira Code 6.002 还允许通过可选样式单独触发连字。
# aalt 汇集了包括空白占位符和连字片段在内的替代字形，不能直接沿用。
LIGATURE_FEATURES = {
    "liga", "clig", "dlig", "hlig", "aalt",
    "ss02", "ss07", "ss08", "ss09", "ss10",
    "cv19", "cv20", "cv21", "cv22", "cv23", "cv24", "cv25", "cv26", "cv27", "cv32",
}


def nl_name(name):
    return name.replace("Dora Code", "Dora Code NL").replace("DoraCode", "DoraCodeNL")


def is_code_rule(lookups, index):
    # calt 的上下文规则会调用其他 lookup。按输出字形判断，避免依赖编号。
    # 仅检查单字替换，保留长破折号 U+2E3A/B 的多字形展开（也用 .seq）。
    for ref in lookups.closure_lookups([index]):
        lookup = lookups.Lookup[ref]
        if lookup.LookupType == 1:
            for sub in lookup.SubTable:
                for name in sub.mapping.values():
                    if name.endswith((".spacer", ".liga", ".seq", ".center")) or name.startswith("x.multiply"):
                        return True
    return False


def convert(src, out):
    # 只裁剪替换规则。保留原有字形编号、轮廓、hinting 和字宽。
    with TTFont(src, recalcBBoxes=False, recalcTimestamp=False) as font:
        gsub = font["GSUB"]
        tags = {r.FeatureTag for r in gsub.table.FeatureList.FeatureRecord}
        if "calt" not in tags:
            raise ValueError(f"{src} 缺少原版 Dora Code 的 calt 表项")
        for record in gsub.table.FeatureList.FeatureRecord:
            if record.FeatureTag == "calt":
                feature = record.Feature
                feature.LookupListIndex = [
                    i for i in feature.LookupListIndex if not is_code_rule(gsub.table.LookupList, i)
                ]
                feature.LookupCount = len(feature.LookupListIndex)
        gsub.subset_feature_tags(tags - LIGATURE_FEATURES)
        gsub.prune_lookups()

        # 同步更改家族名、唯一标识、全名与 PostScript 名，以便和原版并装。
        for record in font["name"].names:
            if record.nameID in (1, 3, 4, 6, 16):
                record.string = nl_name(record.toUnicode())
        cff = font["CFF "].cff
        cff.fontNames[0] = nl_name(cff.fontNames[0])
        top = cff.topDictIndex[0]
        top.FamilyName = nl_name(top.FamilyName)
        top.FullName = nl_name(top.FullName)
        font.save(out / nl_name(src.name))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src", type=Path, nargs="?", default=Path("fonts"))
    parser.add_argument("out", type=Path, nargs="?", default=Path("fonts-nl"))
    args = parser.parse_args()
    sources = sorted(p for p in args.src.glob("DoraCode*-*.otf") if not p.name.startswith("DoraCodeNL"))
    if not sources:
        parser.error(f"{args.src} 中没有原版 Dora Code OTF")
    args.out.mkdir(parents=True, exist_ok=True)
    for path in sources:
        convert(path, args.out)
    print(f"已生成 {len(sources)} 款字体，保存在 {args.out}")
