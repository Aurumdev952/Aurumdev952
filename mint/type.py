"""Text as outlines. An SVG shown through <img> cannot load a font, so every glyph is drawn."""
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb

_FACE = hb.Face(hb.Blob.from_file_path(str(Path(__file__).with_name("Archivo.ttf"))))


@lru_cache
def _font(weight, width):
    font = hb.Font(_FACE)
    font.set_variations({"wght": weight, "wdth": width})
    return font


def _shape(text, weight, width):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    font = _font(weight, width)
    hb.shape(font, buf, {"kern": True, "tnum": True})
    return font, list(zip(buf.glyph_infos, buf.glyph_positions))


def measure(text, size, weight=500, width=100):
    _, glyphs = _shape(text, weight, width)
    return sum(p.x_advance for _, p in glyphs) * size / _FACE.upem


def text(s, x, y, size, fill, weight=500, width=100, anchor="start", extra=""):
    font, glyphs = _shape(s, weight, width)
    k = size / _FACE.upem
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * measure(s, size, weight, width)
    out = []
    pen = [x]

    def pt(*xy):
        return " ".join(f"{pen[0] + a * k:.1f} {y - b * k:.1f}" for a, b in zip(xy[::2], xy[1::2]))

    funcs = hb.DrawFuncs()
    funcs.set_move_to_func(lambda a, b, _: out.append("M" + pt(a, b)))
    funcs.set_line_to_func(lambda a, b, _: out.append("L" + pt(a, b)))
    funcs.set_quadratic_to_func(lambda a, b, c, d, _: out.append("Q" + pt(a, b, c, d)))
    funcs.set_cubic_to_func(lambda a, b, c, d, e, f, _: out.append("C" + pt(a, b, c, d, e, f)))
    funcs.set_close_path_func(lambda _: out.append("Z"))
    for info, pos in glyphs:
        font.draw_glyph(info.codepoint, funcs, None)
        pen[0] += pos.x_advance * k
    return f'<path fill="{fill}" {extra} d="{"".join(out)}"/>'
