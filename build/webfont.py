#!/usr/bin/env python3
"""生成 npm 包：WOFF2 分片 + CSS。浏览器按 unicode-range 只下载页面用到的分片。
  base-<字重>[-italic]  常用西文、箭头、制表符、Powerline 与全部连字
  ext-<字重>[-italic]   希腊文、西里尔文、越南文、数学符号、盲文等
  icons-* / nf-*        图标（1 格 / Nerd Fonts 标准尺寸），所有字重共用
  cjk-<字重>-*          汉字、假名，正体与斜体共用
用法: webfont.py <DoraCode-*.otf 目录> <DoraCodeNF-Regular.otf> <@fontsource/noto-sans-sc 的 unicode.json> <npm 目录> <输出目录>"""
import json, os, re, shutil, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools import subset
from fontTools.ttLib import TTFont
from variants import CJK

WEIGHTS = [('Regular', 400), ('Retina', 450), ('Medium', 500), ('Bold', 700)]
POWER = lambda k: 0xE0A0 <= k <= 0xE0D7                                     # Powerline 与文字一起加载，避免提示条先缺后补
CORE = lambda k: k < 0x370 or 0x2000 <= k <= 0x20CF or 0x2190 <= k <= 0x21FF or 0x2500 <= k <= 0x25FF or POWER(k) or k in (0x2026, 0x2122, 0x2260, 0x2264, 0x2265, 0x2713, 0x2717, 0x276F, 0xFEFF)
ICON = lambda k: (0xE000 <= k <= 0xF8FF or k >= 0xF0000) and not POWER(k)

def urange(ks):
    ks = sorted(ks); out = []; a = b = ks[0]
    for k in ks[1:] + [None]:
        if k is not None and k == b + 1: b = k; continue
        out.append(f'U+{a:X}' if a == b else f'U+{a:X}-{b:X}'); a = b = k
    return ','.join(out)

def slices(cs, table):                      # 简体常用字按 Noto Sans SC 的频率分片，其余（繁体、日文等）每 120 字一片
    left, out = set(cs), []
    for v in table.values():
        s = {k for r in v.split(',') for a, _, b in [r.strip()[2:].partition('-')] for k in range(int(a, 16), int(b or a, 16) + 1)} & left
        if s: out.append(sorted(s)); left -= s
    kana = sorted(k for k in left if 0x3000 <= k <= 0x30FF)                 # 假名与中文标点单独一片
    rest = sorted(left - set(kana)); return out + ([kana] if kana else []) + [rest[i:i + 120] for i in range(0, len(rest), 120)]

def cut(a):
    src, ks, dst = a; f = TTFont(src); o = subset.Options()
    o.layout_features = ['*']; o.notdef_outline = True; o.hinting = True; o.glyph_names = False; o.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14, 16, 17]; o.flavor = 'woff2'
    s = subset.Subsetter(o); s.populate(unicodes=ks); s.subset(f); f.flavor = 'woff2'; f.save(dst); return os.path.getsize(dst)

def main(fonts, nf, table, npm, out):
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out + '/files'); F = lambda s: f'{fonts}/DoraCode-{s}.otf'; jobs = []
    allk = set(TTFont(F('Regular'), lazy=True).getBestCmap()); cjk = {k for k in allk if CJK(k)}; icon = {k for k in allk if ICON(k)}; text = allk - cjk - icon; base = {k for k in text if CORE(k)}
    CS = slices(cjk, json.load(open(table))); il = sorted(icon); IS = [il[i:i + 500] for i in range(0, len(il), 500)]
    assert sum(map(len, CS)) == len(cjk) and sum(map(len, IS)) == len(icon)
    power = {k for k in text if POWER(k) or 0x23FB <= k <= 0x23FE or k == 0x2B58}
    for w, c in WEIGHTS:
        for it in ('', 'Italic'):
            for g, ks in (('base', base), ('ext', text - base)): jobs.append((F((w if w != 'Regular' or not it else '') + it), sorted(ks), f'{out}/files/{g}-{c}{"-italic" if it else ""}.woff2'))
        jobs += [(F(w), s, f'{out}/files/cjk-{c}-{i}.woff2') for i, s in enumerate(CS)]
    jobs += [(F('Regular'), s, f'{out}/files/icons-{i}.woff2') for i, s in enumerate(IS)] + [(nf, s, f'{out}/files/nf-{i}.woff2') for i, s in enumerate(IS)]
    jobs.append((nf, sorted(power), f'{out}/files/nf-power.woff2'))
    with ProcessPoolExecutor(int(os.environ.get('SLURM_CPUS_PER_TASK', os.cpu_count()))) as ex: size = sum(ex.map(cut, jobs, chunksize=4))
    def face(fam, c, st, file, ks):
        return f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:{c};font-display:swap;src:url(./files/{file}.woff2) format('woff2');unicode-range:{urange(ks)}}}\n"
    for pre, fam, big, han in (('', 'Dora Code', 0, 1), ('nf-', 'Dora Code NF', 1, 1), ('en-', 'Dora Code EN', 0, 0), ('en-nf-', 'Dora Code EN NF', 1, 0)):
        css = {}
        for _, c in WEIGHTS:
            t = f'/* {fam} {c} | SIL OFL 1.1 | https://github.com/xenoblues/dora-code */\n'
            for st in ('normal', 'italic'):
                for g, ks in (('base', base), ('ext', text - base)): t += face(fam, c, st, f'{g}-{c}' + ('-italic' if st == 'italic' else ''), ks - (power if big else set()))
                if big: t += face(fam, c, st, 'nf-power', power)
                t += ''.join(face(fam, c, st, f'{"nf" if big else "icons"}-{i}', s) for i, s in enumerate(IS))
                if han: t += ''.join(face(fam, c, st, f'cjk-{c}-{i}', s) for i, s in enumerate(CS))
            css[c] = t; open(f'{out}/{pre}{c}.css', 'w').write(t)
        open(f'{out}/{pre or "index"}.css'.replace('-.css', '.css'), 'w').write(css[400] + css[700])
    for p in ('package.json', 'README.md'): shutil.copy(f'{npm}/{p}', out)
    for p in ('OFL.txt', 'NOTICES.md'): shutil.copy(f'{npm}/../{p}', out)
    print(f'{len(jobs)} 个 woff2，{size / 1e6:.1f} MB；汉字 {len(CS)} 片，图标 {len(IS)} 片')

if __name__ == '__main__': main(*sys.argv[1:6])
