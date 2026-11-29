"""Rendering: draw the Caption on one frame."""

from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from meme_generator.fitting import (
    Layout,
    fit_caption,
    initial_font_size,
    stroke_width,
)

FONT_PATH = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Anton-Regular.ttf"
FILL = "white"
OUTLINE = "black"


class CaptionTooLong(Exception):
    """A caption does not fit on the image, even at the minimum font size."""


@cache
def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


def load_font() -> None:
    """Fail at startup, not on the first request, if the font is missing."""
    _font(initial_font_size(1000))


def render_caption(
    frame: Image.Image, top_text: str | None, bottom_text: str | None
) -> Image.Image:
    """Return a copy of `frame` with the Caption drawn in Meme style.

    Top and bottom text are fitted independently. Raises `CaptionTooLong`
    when either text cannot be made to fit.
    """
    meme = frame.copy()
    width, height = meme.size
    margin = max(4, height // 40)
    draw = ImageDraw.Draw(meme)

    def measure(text: str, size: int) -> tuple[float, float]:
        bbox = draw.multiline_textbbox(
            (0, 0), text, font=_font(size), stroke_width=stroke_width(size)
        )
        return (bbox[2] - bbox[0], bbox[3] - bbox[1])

    def write(y: float, text: str, anchor: str) -> None:
        layout = fit_caption(text.upper(), width, height, measure)
        if layout is None:
            raise CaptionTooLong
        _draw_lines(draw, (width / 2, y), layout, anchor)

    if top_text:
        write(margin, top_text, "ma")
    if bottom_text:
        write(height - margin, bottom_text, "md")
    return meme


def _draw_lines(
    draw: ImageDraw.ImageDraw, xy: tuple[float, float], layout: Layout, anchor: str
) -> None:
    draw.multiline_text(
        xy,
        "\n".join(layout.lines),
        anchor=anchor,
        align="center",
        font=_font(layout.font_size),
        fill=FILL,
        stroke_width=stroke_width(layout.font_size),
        stroke_fill=OUTLINE,
    )
