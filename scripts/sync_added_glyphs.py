#!/usr/bin/env python3
"""将指定汉字从源字体同步到目标字体（不存在则新增，存在则覆盖）。

用法：
    python3 scripts/sync_added_glyphs.py              # 同步默认的新增字符
    python3 scripts/sync_added_glyphs.py 字一 字二    # 同步指定字符
    python3 scripts/sync_added_glyphs.py --source assets/SGkai-Regular.ttf --target SGkai.ttf

未来新增字符时，可直接修改 DEFAULT_CHARS，或在命令行传入字符。
"""
from __future__ import annotations

import argparse
import copy
import os
import sys
from pathlib import Path

# 使用环境中原有的 fontTools；直接运行时自动回退到临时 pylib。
try:
    from fontTools.ttLib import TTFont
except ModuleNotFoundError:
    _fallback = "/private/var/folders/xf/35fwbjks2qs4gkljy2lg73qm0000gn/T/opencode/pylib"
    if os.path.isdir(_fallback) and _fallback not in sys.path:
        sys.path.append(_fallback)
    from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = ROOT / "assets" / "SGkai-Regular.ttf"
DEFAULT_TARGET = ROOT / "SGkai.ttf"

# 每次新增/修订的汉字，可在此处维护。
DEFAULT_CHARS = "䅟㭎䥽䁖䲢㘎𠳐㧟㧐䲟䲠䴓䴔䴖䴗䴘䴙䴕䶮䓖慭嵚扅㳇㕮鄌㟃坥坬埫狝㳘洓㳚"


def sync_chars(source_path: Path, target_path: Path, chars: list[str]) -> tuple[list[str], list[str]]:
    src = TTFont(str(source_path))
    dst = TTFont(str(target_path))
    src_cmap = src.getBestCmap()
    dst_cmap = dst.getBestCmap()

    order = dst.getGlyphOrder()
    order_set = set(order)
    added: list[str] = []
    overwritten: list[str] = []

    for ch in chars:
        cp = ord(ch)
        if cp not in src_cmap:
            raise SystemExit(f"源字体缺少字符：{ch} (U+{cp:04X})")
        sname = src_cmap[cp]
        dname = dst_cmap.get(cp)

        sg = src["glyf"][sname]
        if sg.isComposite():
            missing = [c.glyphName for c in sg.components if c.glyphName not in order_set]
            if missing:
                raise SystemExit(f"{ch} 的复合字形依赖缺失：{missing}")

        sh = src["hmtx"][sname]
        sv = src["vmtx"][sname]

        if dname is None:
            dname = sname
            if dname not in order_set:
                order.append(dname)
                order_set.add(dname)
            added.append(ch)
            for table in dst["cmap"].tables:
                if not table.isUnicode():
                    continue
                if table.format == 4 and cp > 0xFFFF:
                    continue
                if table.format in (4, 6, 10, 12, 13):
                    table.cmap[cp] = dname
        else:
            overwritten.append(ch)

        dst["glyf"].glyphs[dname] = copy.deepcopy(sg)
        dst["hmtx"].metrics[dname] = sh
        dst["vmtx"].metrics[dname] = sv

    dst.setGlyphOrder(order)
    dst["maxp"].numGlyphs = len(order)

    tmp_path = target_path.with_suffix(target_path.suffix + ".tmp")
    dst.save(str(tmp_path))

    # 校验保存后的字体
    chk = TTFont(str(tmp_path))
    chk_cmap = chk.getBestCmap()
    for ch in chars:
        cp = ord(ch)
        if cp not in chk_cmap:
            raise SystemExit(f"校验失败：{ch} 未写入 cmap")
        sn, dn = src_cmap[cp], chk_cmap[cp]
        if src["glyf"][sn].compile(src["glyf"]) != chk["glyf"][dn].compile(chk["glyf"]):
            raise SystemExit(f"校验失败：{ch} 字形不一致")
        if src["hmtx"][sn] != chk["hmtx"][dn] or src["vmtx"][sn] != chk["vmtx"][dn]:
            raise SystemExit(f"校验失败：{ch} 度量不一致")

    os.replace(tmp_path, target_path)
    return added, overwritten


def main() -> None:
    parser = argparse.ArgumentParser(description="同步新增汉字字形到 SGkai 字体")
    parser.add_argument("chars", nargs="*", help="要同步的字符；省略则使用 DEFAULT_CHARS")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE, help="源字体路径")
    parser.add_argument("--target", type=Path, default=DEFAULT_TARGET, help="目标字体路径")
    args = parser.parse_args()

    text = "".join(args.chars) if args.chars else DEFAULT_CHARS
    chars = list(dict.fromkeys(ch for ch in text if not ch.isspace()))
    if not chars:
        raise SystemExit("没有要同步的字符")

    added, overwritten = sync_chars(args.source, args.target, chars)
    print(f"已同步 {len(chars)} 个字符：新增 {len(added)} 个，覆盖 {len(overwritten)} 个")
    if added:
        print("新增：" + "".join(added))
    if overwritten:
        print("覆盖：" + "".join(overwritten))


if __name__ == "__main__":
    main()
