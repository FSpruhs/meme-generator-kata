"""Caption fitting: font size, outline width and layout (wrapping + shrinking)."""

from collections.abc import Callable
from dataclasses import dataclass

# A measure callback reports the rendered size (width, height) of a piece of
# text at a font size. It is passed in so the fitting logic stays pure and
# testable, free of any direct Pillow dependency.
Measure = Callable[[str, int], tuple[float, float]]

MAX_WIDTH_FRACTION = 0.9  # text wraps at ~90 % of the image width
MAX_HEIGHT_FRACTION = 0.25  # a caption block stays at most ~1/4 of the image


@dataclass(frozen=True)
class Layout:
    """A caption that fits: the chosen font size and its wrapped lines."""

    font_size: int
    lines: list[str]


def initial_font_size(image_height: int) -> int:
    return max(14, image_height // 10)


def min_font_size(image_height: int) -> int:
    return max(14, image_height // 30)


def stroke_width(font_size: int) -> int:
    return max(1, font_size // 15)


def wrap(text: str, font_size: int, max_width: float, measure: Measure) -> list[str]:
    """Greedy word wrap. A word wider than a line still gets its own line."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}" if current else word
        if current and measure(candidate, font_size)[0] > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def fit_caption(text: str, image_width: int, image_height: int, measure: Measure) -> Layout | None:
    """Lay the caption out, shrinking the font until it fits.

    Returns the chosen size and wrapped lines, or ``None`` when the text does
    not fit even at the minimum size (the "does not fit" signal).
    """
    if not text.split():
        return Layout(initial_font_size(image_height), [])
    max_width = image_width * MAX_WIDTH_FRACTION
    max_height = image_height * MAX_HEIGHT_FRACTION
    # An unbreakable single word cannot wrap onto the next line, so it is not
    # enough that it fits the (possibly very wide) image width: it is bounded by
    # the shorter image dimension, so a lone word stays legible regardless of
    # aspect ratio and "too wide to fit at all" stays reachable (-> None, i.e.
    # CaptionTooLong) instead of silently rendering an over-wide word. On a
    # square image this is identical to ``max_width``.
    word_max_width = min(image_width, image_height) * MAX_WIDTH_FRACTION
    floor = min_font_size(image_height)
    size = initial_font_size(image_height)
    while size >= floor:
        lines = wrap(text, size, max_width, measure)
        block_height = measure("\n".join(lines), size)[1]
        widths_fit = _lines_fit(lines, size, max_width, word_max_width, measure)
        if widths_fit and block_height <= max_height:
            return Layout(size, lines)
        size -= 1
    return None


def _lines_fit(
    lines: list[str], size: int, max_width: float, word_max_width: float, measure: Measure
) -> bool:
    """Every line fits its width budget: a lone (unbreakable) word is held to
    the stricter ``word_max_width``, a wrapped multi-word line to ``max_width``."""
    for line in lines:
        budget = word_max_width if len(line.split()) == 1 else max_width
        if measure(line, size)[0] > budget:
            return False
    return True
