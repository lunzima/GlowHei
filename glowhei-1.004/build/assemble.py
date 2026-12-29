"""The pipeline, and the collection that carries two faces of it.

The two faces differ in `post.isFixedPitch` and `panose.bProportion` and in
nothing else. Outlines, metrics and hinting are the same bytes, so the
collection shares those tables and stores them once.
"""
import io
from pathlib import Path

from fontTools.ttLib import TTCollection, TTFont
from fontTools.ttLib.scaleUpem import scale_upem

from build import (charset, decompose, ffsimplify, hansans, hint, metrics,
                   refit, sarasa)

UPEM = 256


def _require(requested: bool, available, message: str) -> None:
    if requested and not available():
        raise RuntimeError(message)


def build_outlines(codepoints, *, use_fontforge: bool = True,
                   workdir: Path | None = None) -> TTFont:
    """Steps 1 to 5: from the source font to finished outlines at upem 256."""
    _require(use_fontforge, ffsimplify.available,
             "FontForge simplification requested but the toolchain is unavailable")
    font = sarasa.subset(sarasa.open_source(), codepoints)
    # The subset drops any codepoint the source lacks, without a word, and
    # `hansans.adopt` only ever intersects its input with what survived - so a
    # character the source does not draw would leave the product silently
    # short, and nothing but `build.verify` would notice afterwards.
    missing = sorted(set(codepoints) - set(font.getBestCmap()))
    if missing:
        raise RuntimeError(
            f"source font lacks {len(missing)} codepoints, "
            f"first U+{missing[0]:04X}")
    # Composite glyphs are flattened *before* the transplant, and the order is
    # load bearing. Accented letters are built from these codepoints: `Agrave`
    # is `A` plus U+02CB, `i` is `dotlessi` plus U+02D9, and 222 composites in
    # the source reference one of the thirty. Flattening after the transplant
    # would hand every one of them a full-width accent on a half-width letter -
    # measured, `Egrave` came out 50 units past its advance.
    decompose.decompose(font)
    # Characters this project draws at full width, including the ones Sarasa
    # draws half width. The thirty symbols listed in CP936_SYMBOLS and the whole
    # tabular block are always replaced, as before. Any other character the
    # width rule gives a full cell but whose source advance is still half a cell
    # is replaced too: the CP936 double-byte Greek, Cyrillic, Roman numerals,
    # arrows, signs and other symbols that Sarasa keeps at its latin advance.
    # Their outline, advance and position are set here, before anything is
    # scaled or simplified; `hansans` says how each kind is seated. Ext A has
    # none of them and is unchanged.
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    source_upem = font["head"].unitsPerEm
    full_cell = set(charset.CP936_SYMBOLS | charset.TABULAR_SYMBOLS)
    full_cell.update(
        cp for cp, name in cmap.items()
        if charset.is_full_width(cp) and hmtx[name][0] < source_upem
    )
    hansans.adopt(font, full_cell)
    scale_upem(font, UPEM)
    if use_fontforge:
        ffsimplify.simplify(font, workdir=workdir)
    else:
        # simplify() would have done this on the way past. Without it the flag
        # the source sets on almost every glyph would reach the product, and
        # ots-sanitize rejects the whole table over it.
        ffsimplify.clear_overlap_flags(font)
    refit.refit(font)
    return font


def clone(font: TTFont) -> TTFont:
    """An independent copy, by way of the wire format.

    Two TTFont objects over the same tables would share every edit, and the
    second face's metrics would overwrite the first's.
    """
    buffer = io.BytesIO()
    font.save(buffer)
    buffer.seek(0)
    return TTFont(buffer)


def build_single(codepoints, spec: metrics.FontSpec, *,
                 use_fontforge: bool = True, use_hinting: bool = True,
                 workdir: Path | None = None) -> TTFont:
    _require(use_hinting, hint.available,
             "hinting requested but Chlorophytum is unavailable")
    font = build_outlines(codepoints, use_fontforge=use_fontforge,
                          workdir=workdir)
    if use_hinting:
        font = hint.apply(font, workdir=workdir)
    metrics.apply(font, spec)
    return font


def build_pair(codepoints, prop: metrics.FontSpec, mono: metrics.FontSpec, *,
               use_fontforge: bool = True, use_hinting: bool = True,
               workdir: Path | None = None) -> TTCollection:
    """Both faces of one charset.

    Hinting runs once, on the shared outlines, before the faces diverge: it
    reads only the outlines, and running it twice would cost twice as long for
    byte-identical results.
    """
    _require(use_hinting, hint.available,
             "hinting requested but Chlorophytum is unavailable")
    font = build_outlines(codepoints, use_fontforge=use_fontforge,
                          workdir=workdir)
    if use_hinting:
        font = hint.apply(font, workdir=workdir)

    first, second = font, clone(font)
    metrics.apply(first, prop)
    metrics.apply(second, mono)

    collection = TTCollection()
    collection.fonts = [first, second]
    return collection


def save_ttc(collection: TTCollection, path: Path) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    collection.save(str(path))
    return path.stat().st_size
