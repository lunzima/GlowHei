# 度量与行框

本文是 GlowHei 五个字面与系统参考字体的度量记录。README 只介绍字体与用法；这里记
具体字段、取值理由和逐项差异。

所有字体 `unitsPerEm` 为 256，表中数值都按这个 em 计。参考字体取自 Windows 的
SimSun、NSimSun（`simsun.ttc` 两个字面）与 SimHei，OS/2 版本均为 3。

## 宽度归类

`build/charset.py` 的 `is_full_width` 决定每个码点的 advance，只有 128 与 256 两种
取值：

- 在 CP936 中编码为双字节的字符占整格，单字节字符占半角。判断依据是
  `len(chr(cp).encode("cp936"))`，不是 Unicode East Asian Width；KDE3、TDE、Qt3、
  TQt3 对该表的分组与 CP936 不同，而后者是本项目的兼容目标。
- `HALF_WIDTH_PINYIN` 是例外：三十个带重音的拼音用拉丁字母与两个 IPA 字母
  `U+0251`、`U+0261` 保持半角，与 NSimSun 的排法一致。
- `TABULAR_SYMBOLS` 覆盖 `U+2500–U+25FF`，整段按整格重建；制表符既要占满格，也要
  能逐行接合。
- `CP936_SYMBOLS` 的三十个 CP936 双字节符号在 GB2312 构建中不在主区段内，仍按整格
  收入；名单见 `charset.py`。
- 扩展 A 的汉字为整格，欧元符号为半角。

`OS/2.xAvgCharWidth` 固定为 128。它供 GDI 按字符单元取平均宽度，不是全字体 advance
的算术平均值。

## 布局度量

五个 GlowHei 字面完全一致：

| 字段 | GlowHei | SimSun / NSimSun | SimHei |
|---|---:|---:|---:|
| `OS/2.sTypoAscender` / `sTypoDescender` / `sTypoLineGap` | 220 / -36 / 36 | 220 / -36 / 36 | 220 / -36 / 36 |
| `OS/2.usWinAscent` / `usWinDescent` | 232 / 60 | 220 / 36 | 220 / 36 |
| `hhea.ascent` / `descent` / `lineGap` | 232 / -60 / 0 | 220 / -36 / 36 | 220 / -36 / 36 |
| `OS/2.xAvgCharWidth` | 128 | 128 | 128 |
| `OS/2.usWeightClass` / `usWidthClass` | 400 / 5 | 400 / 5 | 400 / 5 |
| `OS/2.fsSelection` | 64 | 64 | 64 |
| `OS/2.usDefaultChar` / `usBreakChar` / `usMaxContext` | 0 / 32 / 1 | 0 / 32 / 1 | 0 / 36 / 1 |
| `OS/2.ySubscriptX/YSize`、`X/YOffset` | 128 / 128 / 0 / 16 | 同左 | 同左 |
| `OS/2.ySuperscriptX/YSize`、`X/YOffset` | 128 / 128 / 0 / 128 | 同左 | 同左 |
| `OS/2.yStrikeoutSize` / `yStrikeoutPosition` | 12 / 65 | 12 / 65 | 12 / 65 |
| `post.underlinePosition` / `underlineThickness` | -22 / 12 | -22 / 12 | -22 / 12 |
| `post.formatType` / `italicAngle` | 3.0 / 0 | 3.0 / 0 | 3.0 / 0 |
| `head.flags` / `lowestRecPPEM` / `macStyle` | 0x000B / 12 / 0 | 0x000B / 12 / 0 | 0x000B / 12 / 0 |
| `head.fontDirectionHint` / `indexToLocFormat` / `glyphDataFormat` | 2 / 1 / 0 | 2 / 1 / 0 | 2 / 1 / 0 |
| `hhea.caretSlopeRise` / `caretSlopeRun` / `caretOffset` / `metricDataFormat` | 1 / 0 / 0 / 0 | 1 / 0 / 0 / 0 | 1 / 0 / 0 / 0 |
| `OS/2.sFamilyClass` | 0 | 0 | 0 |

三套行度量合计都是 292 单位，即 1.140625 em。系统参考字体用 typo 220/-36 加 36 的
lineGap，或 Win/hhea 220/36；GlowHei 选择把轮廓和制表符放进 232/-60 的框，让
Win、typo 与 hhea 都明确覆盖同一个 292 单位行高。GDI 取 Win 上下界之和，FreeType
取 hhea，两者因此都得到 292 单位。

实际宋体与黑体的 `usBreakChar` 并不一致：SimSun、NSimSun 为 32，SimHei 为 36。
GlowHei 采用 ASCII 空格的 32，这是三款字体中最常见、也与本字体半角 ASCII 的宽度
安排一致的取值。

## 字面相关字段

以下字段由各字面的字形覆盖和实际墨迹决定，不要求跨字体相同：

| 字段 | GlowHei Ext A | GlowHei GB2312 两款 | GlowHei GBK 两款 |
|---|---|---|---|
| 字形数 / cmap 数 | 6580 / 6582 | 7817 / 7799 | 22027 / 22016 |
| `sxHeight` / `sCapHeight` | 0 / 0 | 133 / 188 | 133 / 188 |
| `head` 边界框 | 1,-28,254,226 | -90,-60,256,232 | -90,-60,258,232 |
| `hhea` advanceWidthMax / minLSB / minRSB / xMaxExtent | 256 / 1 / 2 / 254 | 256 / -90 / 0 / 256 | 256 / -90 / -2 / 258 |
| PANOSE family / serif / weight / proportion | 2 / 11 / 5 / 0 | 2 / 11 / 5 / 0 与 9 | 2 / 11 / 5 / 0 与 9 |

Ext A 不包含 ASCII 的 `x` 与 `H`，两项高度保留 0；基本区的高度取自本字体的 x 与 H，
没有从系统字体照抄。SimSun、NSimSun 的 sx/cap 为 116/175，SimHei 为 117/176；本字体
黑体的字形设计不同，实测为 133/188。

字符覆盖、Unicode ranges、族名、厂商字符串、PANOSE 与 `post.isFixedPitch` 同样由
字面用途决定：比例款 `isFixedPitch` 为 0，等宽款为 1；PANOSE 的 proportion 分别为
0 与 9。厂商字符串为 `LNZM`。GB2312 与 GBK 的覆盖差异只影响这些派生字段，不改变
布局度量。系统字体的 PANOSE 是 SimSun `2/1/6/0`、NSimSun `2/1/6/9`、SimHei `2/1/6/9`；
本字体按自己的字面和粗细另写，没有照抄。

## PANOSE 与 gasp

PANOSE 只向字体匹配器描述字形类别，不参与字宽、行高或度量计算。两套 Glow 字体共用
family 2（Latin text）、weight 5 和 proportion 0/9（比例/等宽）；只有 serif 档按字形
风格分开：GlowHei 是黑体，取 11（Normal Sans）；GlowSong 是宋体，取 2（Cove）。
本字体其余分类项为 0。这是对成品字形的描述，不沿用 SimHei 的 serif 1；Ext A 单款
也只列出比例款的 proportion 0。

`gasp` 描述不同像素尺寸下轮廓的栅格化策略。GlowHei 只有轮廓，没有内嵌点阵，因此
全尺寸只用一条规则：最大 ppem `0xFFFF` 取 `0x03`，即允许 grid-fitting 并启用灰度
抗锯齿。9–16px 也保留灰度抗锯齿，因为小字号正是黑体轮廓最需要平滑的地方；关闭它
会把尚需灰度过渡的细笔画压成一比特黑白。`head.lowestRecPPEM` 仍为 12。GlowSong
在 12–16px 以内嵌点阵直接成像，轮廓的 `gasp` 阶梯因此另设，见其度量文档。

## 制表符与行框

GlowHei 的全高制表符原本在 232/-60 行框中下沿停在 -58，留下两单位。22px 字体、
26px 行距时，这个差会在相邻两行之间形成一条灰度 0 的空像素行；20px、24px 等落在
其它取整位置时不一定出现。

`build/refit.py` 在轮廓缩回行框后检查 `U+2500–U+259F` 一组的 `TABULAR` 字形：若顶边
已到 232、底边仍在 -60 与 0 之间，就把最低点下移到 -60，其余点不动。GBK 与 GB2312
各命中 70 个字形，U+2502 从 -58..232 变为 -60..232。轮廓其余部分不缩放，框线不会
因统一度量而变细或错位。

修复后，同一 FreeType 条件下 22px、26px 行距的竖线在行间接缝仍有墨，不再出现整行
空白；17px、32px 及未改字形的光栅结果与修复前一致。

![22px、26px 行距下的竖线与方块：左为修复前，右为修复后](metrics-line-gap.png)

## 检查

```sh
python -m unittest discover -s ../tests -v
```

测试同时检查五个字面的上表共同字段、全部有墨字形的行框范围，以及 U+2502 的
-60..232 高度。OTS 结构检查与 FreeType/Pillow 光栅对比属于发布前的人工步骤。
