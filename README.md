# SGkai

SGkai 是基于 **AR PL UKai CN**（`ukai.ttc` 中的 CN 面）修改的中文楷体字体。

## 修改内容

- 保留 UKai CN 的全部汉字及原有排版特性；
- 将 6763 个汉字字形替换为 **AR PL KaitiM GB**（`gkai00mp.ttf`）中的对应字形；
- 将其 55 个可见的非 ASCII 标点字形替换为 **AR PL KaitiM GB**（`gkai00mp.ttf`）中的对应标点；
- 保留 UKai 原有的 19 个竖排标点形式；
- 西文字形及西文排版特性保留 UKai 原样，不作修改；
- 字体名称为 `SGkai`（PostScript 名：`SGkai-Regular`）；

## 更新日志

- **2026-12-26**：新增 14 个汉字字形（慭、嵚、扅、㳇、㕮、鄌、㟃、坥、坬、埫、狝、㳘、洓、㳚）。
- **2026-12-25**：新增 20 个汉字字形（䅟、㭎、䥽、䁖、䲢、㘎、𠳐、㧟、㧐、䲟、䲠、䴓、䴔、䴖、䴗、䴘、䴙、䴕、䶮、䓖）。
- **2026-12-24**：新增 11 个汉字字形（箓、棁、厾、峣、婳、鞧、潵、牤、圫、㧑、𬉼）。

## 文件

- `SGkai.ttf`：成品字体
- `ukai.ttc`：原始 UKai 字体（来源：Debian `fonts-arphic-ukai` 0.2.20080216.2）
- `gkai00mp.ttf`：标点来源字体（AR PL KaitiM GB）
- `bkai00mp.ttf`：AR PL KaitiM Big5（早期参考字体，未用于当前版本）
- `ARPHICPL.TXT`：Arphic Public License（文鼎公众授权书）

## 更新字形

新增或修改的字形先保存到 `assets/SGkai-Regular.ttf`，将其字符加入 `scripts/sync_added_glyphs.py` 的 `DEFAULT_CHARS`，然后运行：

```bash
python3 scripts/sync_added_glyphs.py
```

脚本会把对应汉字的字形和度量同步到 `SGkai.ttf`（不存在则新增，存在则覆盖）并自动校验。也可临时指定字符：`python3 scripts/sync_added_glyphs.py 字一 字二`。

## 许可

本字体及其衍生作品遵循 **Arphic Public License**，详见 `ARPHICPL.TXT`。
