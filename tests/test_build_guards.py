"""The build must fail loudly on a short source and report errors as one line.

`sarasa.subset` drops codepoints the source does not draw without saying so,
and the hinting/transplant steps downstream only ever work with what survived.
That is a silent short product unless the build checks coverage itself.
"""
import io
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from build import assemble, cli, metrics


class SourceCoverageTest(unittest.TestCase):
    def test_a_codepoint_the_source_lacks_stops_the_build(self):
        real = assemble.sarasa.subset

        def subset_without_one(font, codepoints):
            return real(font, sorted(codepoints)[1:])

        with patch.object(assemble.sarasa, "subset", subset_without_one):
            with self.assertRaisesRegex(
                    RuntimeError, r"lacks 1 codepoints, first U\+0041"):
                assemble.build_outlines([0x41, 0x4E00], use_fontforge=False)

    def test_a_source_that_covers_the_charset_builds(self):
        font = assemble.build_outlines([0x41, 0x4E00], use_fontforge=False)
        cmap = font.getBestCmap()
        self.assertEqual(sorted(cmap), [0x41, 0x4E00])
        self.assertEqual(font["head"].unitsPerEm, assemble.UPEM)


class CliErrorTest(unittest.TestCase):
    def test_a_value_error_prints_one_line_and_exits_nonzero(self):
        with patch.object(cli.assemble, "build_single",
                          side_effect=ValueError("ink reaches 300/-61")), \
                redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as raised:
                cli.main(["ext_a", "--no-fontforge", "--no-hinting"])
        self.assertEqual(raised.exception.code, 1)
        self.assertIn("error: ink reaches 300/-61", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())

    def test_a_missing_source_font_is_reported_without_a_traceback(self):
        with patch.object(cli.assemble.sarasa, "open_source",
                          side_effect=FileNotFoundError("SarasaFixedSC-Regular.ttf")), \
                redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as raised:
                cli.main(["ext_a", "--no-fontforge", "--no-hinting"])
        self.assertEqual(raised.exception.code, 1)
        self.assertIn("error:", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())


if __name__ == "__main__":
    unittest.main()
