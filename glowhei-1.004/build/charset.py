"""Charset definitions.

The character lists are enumerated from Python's own codecs rather than
maintained by hand. A hand-written table leaks characters and cannot be checked
against anything; the codec *is* the reference implementation of CP936.
"""
from functools import lru_cache

EXT_A = range(0x3400, 0x4DB6)            # CJK Ext A, 6582 characters
BOX_DRAWING = range(0x2500, 0x2580)      # box drawing, 128
BLOCK_ELEMENTS = range(0x2580, 0x25A0)   # block elements, 32


def _decode_table(codec: str, hi_range, lo_range) -> set[int]:
    """Every valid two-byte sequence, decoded to the codepoints it covers."""
    # Single-byte range contributes printable ASCII only: 0x00-0x1F are control
    # codes and 0x7F is DEL, none of which need a glyph.
    cps = set(range(0x20, 0x7F))
    for hi in hi_range:
        for lo in lo_range:
            try:
                s = bytes((hi, lo)).decode(codec)
            except UnicodeDecodeError:
                continue
            if len(s) == 1:
                cps.add(ord(s))
    return cps


@lru_cache(maxsize=None)
def gb2312_codepoints() -> frozenset[int]:
    """GB2312-80's byte ranges, decoded through the CP936 mapping.

    Python's own gb2312 codec is deliberately not used. It follows the Unicode
    Consortium's table and maps 0xA1A4 to U+30FB, the katakana middle dot, where
    Microsoft's CP936 maps it to U+00B7. The target is Windows, and the slim
    charset must stay a strict subset of the full one, so both go through
    CP936.
    """
    return frozenset(_decode_table("cp936", range(0xA1, 0xFF), range(0xA1, 0xFF)))


@lru_cache(maxsize=None)
def cp936_codepoints() -> frozenset[int]:
    """Codepoints CP936 (GBK) covers. Low byte spans 0x40-0xFE, skipping 0x7F."""
    lo = [b for b in range(0x40, 0xFF) if b != 0x7F]
    return frozenset(_decode_table("cp936", range(0x81, 0xFF), lo))


_TABULAR = frozenset(BOX_DRAWING) | frozenset(BLOCK_ELEMENTS)

# Characters the two enumerations above do not both reach, named by hand.
#
# Every constant below is here because a byte range cannot reach the character,
# and each says which range.
#
# The euro is the first. CP936 carries it in a single byte, 0x80, but
# Python's cp936 codec rejects that byte instead of decoding it, so enumerating
# the codec never reaches the character and nothing about it is implied by the
# tables above. It has to be added to both builds explicitly.
#
# It is half width: it belongs to the western half-width set, and Sarasa Fixed
# draws it at the same 500 units it gives ASCII, against the Han 1000. It is
# half width here before this charset names it.
EURO = 0x20AC

# Windows-1252's non-ASCII letters and punctuation. CP936 has no code point
# for any of them: the code page spent its one non-ASCII single byte on the
# euro and carried nothing else there, and the twenty Latin-1 characters it does
# carry - U+00A4, U+00A7, U+00A8, U+00B0, U+00B1, U+00B7, U+00D7, U+00F7 and the
# twelve accented pinyin vowels - arrive through the tables above already. So
# this is neither a slim-only gap nor a full-only one: the enumeration misses
# all 92, and both builds need the whole list.
#
# Half width, and the source agrees: Sarasa Fixed draws all 92 at its ASCII 500
# units, against the Han 1000.
NON_ASCII_LATIN = frozenset({
    0x00A0, 0x00A1, 0x00A2, 0x00A3, 0x00A5, 0x00A6,
    0x00A9, 0x00AA, 0x00AB, 0x00AC, 0x00AD, 0x00AE,
    0x00AF, 0x00B2, 0x00B3, 0x00B4, 0x00B5, 0x00B6,
    0x00B8, 0x00B9, 0x00BA, 0x00BB, 0x00BC, 0x00BD,
    0x00BE, 0x00BF, 0x00C0, 0x00C1, 0x00C2, 0x00C3,
    0x00C4, 0x00C5, 0x00C6, 0x00C7, 0x00C8, 0x00C9,
    0x00CA, 0x00CB, 0x00CC, 0x00CD, 0x00CE, 0x00CF,
    0x00D0, 0x00D1, 0x00D2, 0x00D3, 0x00D4, 0x00D5,
    0x00D6, 0x00D8, 0x00D9, 0x00DA, 0x00DB, 0x00DC,
    0x00DD, 0x00DE, 0x00DF, 0x00E2, 0x00E3, 0x00E4,
    0x00E5, 0x00E6, 0x00E7, 0x00EB, 0x00EE, 0x00EF,
    0x00F0, 0x00F1, 0x00F4, 0x00F5, 0x00F6, 0x00F8,
    0x00FB, 0x00FD, 0x00FE, 0x00FF, 0x0152, 0x0153,
    0x0160, 0x0161, 0x0178, 0x0192, 0x02C6, 0x02DC,
    0x201A, 0x201E, 0x2020, 0x2021, 0x2022, 0x2039,
    0x203A, 0x2122,
})

# CP936's double-byte accented Latin letters that 新宋体 (NSimSun) still draws at
# the half-width 128 units. They are pinyin vowels and two IPA letters used in
# pinyin notation. Although the code page spends two bytes on each, they belong
# to running Latin text, not to the full-width alphabet, and making them full
# cells would break pinyin typography. Every other CP936 double-byte character
# is full width in NSimSun and in GlowHei.
HALF_WIDTH_PINYIN = frozenset({
    0x00E0, 0x00E1, 0x00E8, 0x00E9, 0x00EA, 0x00EC, 0x00ED, 0x00F2, 0x00F3,
    0x00F9, 0x00FA, 0x00FC, 0x0101, 0x0113, 0x011B, 0x012B, 0x0144, 0x0148,
    0x014D, 0x016B, 0x01CE, 0x01D0, 0x01D2, 0x01D4, 0x01D6, 0x01D8, 0x01DA,
    0x01DC, 0x0251, 0x0261,
})

# CP936's double-byte symbols that GB2312-80 does not have. Every one of them
# *is* in CP936, so `full()` reaches all thirty through the codec and this list
# changes nothing there; naming them is what puts them into `slim()`, which
# walks GB2312's byte ranges and so misses the lot. The slim build is the one
# installed by default, so without this list the symbols would be absent from
# exactly the build most users have.
#
# They are full width by this project's design, and the source does not draw
# them that way. Sarasa Fixed draws all thirty at the 500 units it gives its
# latin, the same half cell as ASCII; beside the ideographic comma, which the
# same source draws at 1000, they read as a run of stray small marks. They are
# named as full-width members of `is_full_width`. A character list never
# carries a width; `hansans.py` replaces both the outlines and the advance, and
# `hansans.adopt` is handed this constant.
CP936_SYMBOLS = frozenset({
    0x02CA, 0x02CB, 0x02D9, 0x2010, 0x2013, 0x2015,
    0x2025, 0x2035, 0x2105, 0x2109, 0x2121, 0x2196,
    0x2197, 0x2198, 0x2199, 0x2215, 0x221F, 0x2223,
    0x2252, 0x2266, 0x2267, 0x2295, 0x22BF, 0x25BC,
    0x25BD, 0x25E2, 0x25E3, 0x25E4, 0x25E5, 0x2609,
})

# The same GB2312 gap, one block over: the ideographic zero and the squared
# metric, company and abbreviation signs. Two CP936 bytes each and none of them
# inside GB2312's ranges, so again `full()` has them and `slim()` lacks them.
# These twelve the source does draw full width, at the Han 1000. `U+3007` is the
# one that shows up in ordinary text - a date written 二〇二六 needs it.
CJK_SYMBOLS = frozenset({
    0x3007, 0x338E, 0x338F, 0x339C, 0x339D, 0x339E,
    0x33A1, 0x33C4, 0x33CE, 0x33D1, 0x33D2, 0x33D5,
})

CP936_EXTRA = frozenset({EURO}) | NON_ASCII_LATIN | CP936_SYMBOLS | CJK_SYMBOLS

# Box drawing, block elements, and the geometric shapes CP936 carries after
# them. They are in both builds already - `_TABULAR` names the first two and
# the codec reaches the rest - so this constant changes no coverage. It names
# the set `hansans.adopt` is handed, and the source draws most of it half width
# too: 169 of the 175 the two builds carry, measured on the product.
#
# The range is the honest shape of this one. The project distrusts hand
# written block lists for the *width* rule, because the characters that have to
# line up with CJK are scattered; but tiling is the opposite case, a contiguous
# block whose members are defined by their neighbours, and a list would leak
# where a range cannot.
TABULAR_SYMBOLS = frozenset(range(0x2500, 0x2600))

# The part of that block that *tiles*: box drawing and block elements, the
# characters that have to meet the one beside them and the one on the line
# above. The geometric shapes after them do not tile and are banded with the
# other symbols. This is the same set the sibling project calls CONNECTING.
TILING_SYMBOLS = frozenset(range(0x2500, 0x25A0))


# Case by case, `is_full_width` follows the CP936 encoded byte count: two bytes
# mean one full 256-unit cell, one byte half a cell. The rule is kept for
# compatibility with KDE3, TDE, Qt3 and TQt3 in a Chinese locale: those stacks
# lay out CP936 double-byte characters as full cells, so a half-width outline
# there breaks alignment. It is also the GB convention that Greek, Cyrillic,
# accented Latin, Roman numerals and western symbols beside the Han occupy whole
# cells. Enumerating Unicode East Asian Width properties would make the
# Ambiguous ones half width and is not this font's rule.
#
# Three exceptions sit outside or refine the byte count:
#
#   HALF_WIDTH_PINYIN  thirty two-byte CP936 accented pinyin vowels and IPA
#                      letters that NSimSun keeps at half width. They remain
#                      Latin running text here as well.
#   TABULAR_SYMBOLS    U+2500..U+25FF, box drawing, block elements and the
#                      geometric shapes beside them. A frame that is half a cell
#                      wide comes apart at the seam; the whole block is redrawn
#                      from Source Han Sans at full width, including parts CP936
#                      does not encode.
#   CP936_SYMBOLS      the thirty CP936 symbols missed by GB2312, adopted from
#                      Source Han Sans for the slim build and set at full width.
#
# The euro is single-byte in CP936 and stays half width. Ext A is Han and full
# width without a special case here.
def is_full_width(cp: int) -> bool:
    """True when the codepoint occupies a full 256-unit cell in GlowHei."""
    if cp in TABULAR_SYMBOLS or cp in CP936_SYMBOLS:
        return True
    if cp in HALF_WIDTH_PINYIN:
        return False
    if 0x3400 <= cp <= 0x4DBF:
        return True
    try:
        return len(chr(cp).encode("cp936")) == 2
    except (UnicodeEncodeError, ValueError):
        return False


@lru_cache(maxsize=None)
def slim() -> frozenset[int]:
    """Slim build, GB2312 level, aimed at low-memory Linux use.

    It holds only GB2312's 6763 characters, so the CP936 codepage bit it sets in
    OS/2 does overstate it. It sets the bit anyway, and `metrics.py` records
    why: a font without it is not merely passed over when an application asks
    for GB2312_CHARSET, it is silently replaced. Tofu on the GBK extensions
    costs less than being unselectable.

    GB2312-80 predates the euro and this build is a strict subset of the full
    one, so `CP936_EXTRA` is added here too and the relation still holds.
    """
    return gb2312_codepoints() | _TABULAR | CP936_EXTRA


@lru_cache(maxsize=None)
def full() -> frozenset[int]:
    """Full build, GBK/CP936 level. The default product."""
    return cp936_codepoints() | _TABULAR | CP936_EXTRA


@lru_cache(maxsize=None)
def ext_a() -> frozenset[int]:
    """Ext A supplement, shipped as a separate fallback, disjoint from full()."""
    return frozenset(EXT_A) - full()


def _is_hanzi(cp: int) -> bool:
    return 0x4E00 <= cp <= 0x9FA5 or 0x3400 <= cp <= 0x4DB5


def summary() -> dict[str, dict[str, int]]:
    """Glyph composition per build, for verification and size accounting."""
    out = {}
    for name, cps in (("slim", slim()), ("full", full()), ("ext_a", ext_a())):
        han = sum(1 for c in cps if _is_hanzi(c))
        out[name] = {"total": len(cps), "hanzi": han, "non_hanzi": len(cps) - han}
    return out
