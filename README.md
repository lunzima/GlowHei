# 星霞黑体 GlowHei

![](preview.png)

面向屏幕显示的中文黑体，与星霞宋体配套。字符集覆盖 GBK（CP936），另附 CJK 扩展 A
作为缺字回退。GBK 与 GB2312 各有比例与等宽两款，同组两款的字形与度量相同，仅族名、
`isFixedPitch` 与 PANOSE 不同；Ext A 为单款。

宽度按 CP936 编码的字节数确定：双字节字符占整格 1 em，单字节字符占半角 0.5 em。
这是 KDE3、TDE、Qt3、TQt3 的兼容要求，不按 Unicode East Asian Width 把其中的
Ambiguous 字符归为半角。因此除三十个拼音用带重音拉丁字母外，希腊字母、西里尔字母、带重音的
拉丁字母、罗马数字、数学符号与西文标点凡由 CP936 双字节编码者均为整格；ASCII、
欧元符号与 CP936 未编码的西文扩展字符为半角。`U+2500–U+25FF` 全段固定为整格。
新宋体（NSimSun）仍将三十个拼音用带重音拉丁字母及两个 IPA 字母排在半角，本字体与它
一致，名单见 `charset.HALF_WIDTH_PINYIN`。字体只有半角与整格两种宽度。

行距 1.141 em，与星霞宋体一致；黑体与宋体可按同一行距混排，各自的比例与等宽款也可
互换使用。按 win 与 hhea 度量排版时，黑体的 ascent/descent 为 232/60，宋体为
236/56，总行高同为 292/256 em；typo 度量两款均为 220/-36/36。

## 内容

字体以单一许可发布，可直接安装，无需像星霞宋体那样在本地拼合。

| 目录 / 文件 | 内容 | 许可 |
|---|---|---|
| `glowhei-1.004/` | 三个字体文件与全部构建源码 | SIL OFL 1.1 |
| `sbitgraft-1.004/` | 去除 hinting 的工具，单个 C 文件 | MIT |
| `65-glowhei.conf`、`check-fontconfig.sh` | fontconfig 配置与自查脚本 | CC0 1.0 |
| `APPENDIX-toolkits.md` | 各桌面工具包行为的实测记录（英文） | CC0 1.0 |

各子目录的 `README.md` 说明对应部分的用法。

## 安装

Linux：

```sh
FONT=glowhei-1.004

mkdir -p ~/.local/share/fonts ~/.config/fontconfig/conf.d
cp "$FONT"/GlowHei-GBK.ttc "$FONT"/GlowHei-ExtA.ttf ~/.local/share/fonts/
cp 65-glowhei.conf ~/.config/fontconfig/conf.d/
fc-cache -f
```

`fc-cache -f` 必须执行。配置通过扫描期规则修正等宽分类，而字体列表取自扫描缓存，
不重建缓存会保留旧判定。

Windows：右键安装 `glowhei-1.004/` 中的 TTC。

## fontconfig 配置的作用

其一，修正等宽分类。fontconfig 按 advance 的种数推断 `spacing`：半宽 ASCII 与全宽
汉字并存，必然判为 `FC_DUAL`（90）而不是 `FC_MONO`（100），因此 Qt 与 TDE 的等宽
字体列表不会出现本字体。fontconfig 不读 `post.isFixedPitch` 与 PANOSE，这一项无法在
字体内部修正。配套配置用一条扫描期规则改写该值。

其二，修正 `hintstyle`。本字体带有自己的 TrueType 指令，而 `hintslight` 会改用
FreeType 的自动 hinter，丢弃这些指令，因此须使用 `hintfull`。

其三，映射旧族名。把 `SimHei` 与「黑体」指向本字体，并设置 Ext A 的缺字回退。

配置不接管 `sans-serif` 等泛型族。桌面默认字体由环境设置决定，装一款字体不应改变
它。安装后可运行 `sh check-fontconfig.sh` 自查。

取舍与源码出处见 `APPENDIX-toolkits.md`，供打包者与反馈问题者参考。

## 项目

源码与问题跟踪：<https://github.com/lunzima/GlowHei>

联系：lunzima@lunzima.net

## 许可

字体与构建源码为 SIL OFL 1.1，全文见 `LICENSE`，上游声明也在其中。fontconfig 的
两个文件与技术附录为 CC0，全文见 `LICENSE-CC0`，可任意使用，无需署名。
`sbitgraft-1.004/` 为 MIT，全文见该目录下的 `LICENSE`。

字体的 `fpgm` 表包含 Chlorophytum 的运行时函数库，该工具为 MIT，全文见 `LICENSE-MIT`。
