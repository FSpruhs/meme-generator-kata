"""Unit tests for the pure caption-fitting logic.

These tests pin the acceptance criteria for ticket F3 ("lange Captions"):
font starts at ~1/10 of the height, wraps at word boundaries on ~90 % of the
width, shrinks while the block is taller than ~1/4 of the image, has a lower
bound of ~1/30 height (but at least 14 px), and never silently truncates.

The ``measure`` seam is faked so the numeric rules can be checked
deterministically, without any real font rendering:

* a line is ``len(text) * font_size * CHAR_WIDTH`` wide
* a block of N lines is ``N * font_size * LINE_HEIGHT`` tall
"""

from meme_generator.fitting import (
    MAX_HEIGHT_FRACTION,
    MAX_WIDTH_FRACTION,
    fit_caption,
    initial_font_size,
    min_font_size,
    wrap,
)

CHAR_WIDTH = 0.5
LINE_HEIGHT = 1.2


def make_measure(char_width: float = CHAR_WIDTH, line_height: float = LINE_HEIGHT):
    def measure(text: str, size: int) -> tuple[float, float]:
        lines = text.split("\n")
        width = max((len(line) for line in lines), default=0) * size * char_width
        height = len(lines) * size * line_height
        return (float(width), float(height))

    return measure


# --- the numeric rules (font-size bounds) ------------------------------------


def test_initial_font_size_is_about_one_tenth_of_height() -> None:
    assert initial_font_size(400) == 40
    assert initial_font_size(1000) == 100


def test_min_font_size_is_about_one_thirtieth_of_height() -> None:
    assert min_font_size(900) == 30
    assert min_font_size(1500) == 50


def test_min_font_size_never_below_14px() -> None:
    # 400 / 30 == 13, which must be lifted to the 14 px floor.
    assert min_font_size(400) == 14
    assert min_font_size(90) == 14
    # and the initial size respects the same hard floor on tiny images
    assert initial_font_size(100) == 14


# --- fitting behaviour --------------------------------------------------------


def test_short_caption_keeps_the_initial_font_size() -> None:
    measure = make_measure()
    layout = fit_caption("HELLO", 400, 400, measure)
    assert layout is not None
    # It already fits at the starting size, so no shrinking happens.
    assert layout.font_size == initial_font_size(400)
    assert layout.lines == ["HELLO"]


def test_returned_font_size_stays_within_bounds() -> None:
    measure = make_measure()
    layout = fit_caption("SOME WORDS THAT NEED A BIT OF ROOM", 400, 400, measure)
    assert layout is not None
    assert min_font_size(400) <= layout.font_size <= initial_font_size(400)


def test_wraps_on_word_boundaries_within_90_percent_width() -> None:
    measure = make_measure()
    words = ["ALPHA", "BRAVO", "CHARLIE", "DELTA", "ECHO", "FOXTROT"]
    layout = fit_caption(" ".join(words), 400, 400, measure)
    assert layout is not None
    max_width = 400 * MAX_WIDTH_FRACTION
    assert len(layout.lines) > 1
    # No word is split and the original words survive in order.
    assert " ".join(layout.lines).split() == words
    # Every line either fits within the width budget or is a single word
    # (a lone word may be wider than a line but must never be cut).
    for line in layout.lines:
        assert measure(line, layout.font_size)[0] <= max_width or len(line.split()) == 1


def test_shrinks_until_block_fits_a_quarter_of_the_height() -> None:
    measure = make_measure()
    # ~25 words: far too tall at the initial size, so the font must shrink.
    text = " ".join(["LOREM"] * 25)
    layout = fit_caption(text, 400, 400, measure)
    assert layout is not None
    assert layout.font_size < initial_font_size(400)
    assert len(layout.lines) > 1
    block_height = measure("\n".join(layout.lines), layout.font_size)[1]
    assert block_height <= 400 * MAX_HEIGHT_FRACTION
    assert " ".join(layout.lines).split() == ["LOREM"] * 25


def test_150_chars_on_400x400_is_multiline_and_within_a_quarter() -> None:
    measure = make_measure()
    text = " ".join(["LOREM"] * 25)  # 149 chars, ~150
    assert 140 <= len(text) <= 160
    layout = fit_caption(text, 400, 400, measure)
    assert layout is not None
    assert len(layout.lines) > 1
    block_height = measure("\n".join(layout.lines), layout.font_size)[1]
    assert block_height <= 400 * MAX_HEIGHT_FRACTION


def test_long_word_fitting_exactly_at_the_floor_is_accepted() -> None:
    measure = make_measure()
    # 50 chars: too wide at any larger size, but fits exactly at the 14 px floor
    # (50 * 0.5 * 14 = 350 <= 360). Must come back as one untouched line.
    word = "A" * 50
    layout = fit_caption(word, 400, 400, measure)
    assert layout is not None
    assert layout.font_size == min_font_size(400)
    assert layout.lines == [word]


def test_caption_that_cannot_fit_returns_none() -> None:
    measure = make_measure()
    # 60-char single word: 60 * 0.5 * 14 = 420 > 360 even at the floor.
    layout = fit_caption("A" * 60, 400, 400, measure)
    assert layout is None


def test_60_char_single_word_is_never_truncated() -> None:
    measure = make_measure()
    word = "B" * 60
    layout = fit_caption(word, 400, 400, measure)
    # Either it does not fit (None) or it comes back whole on its own line,
    # but it is never silently cut.
    assert layout is None or layout.lines == [word]


# --- landscape images: lone word bounded by the shorter dimension ------------
#
# On a landscape image (wider than tall) an unbreakable single word must be held
# to the *shorter* (height) dimension, not the generous width. Otherwise an
# over-wide word would slip through geometrically on a wide canvas and get
# rendered instead of being reported as "too long" (None / CaptionTooLong).


def test_oversized_lone_word_on_landscape_is_rejected() -> None:
    measure = make_measure()
    # 800x600 landscape. At the 20 px floor the fake makes a 60-char word
    # 60 * 20 * 0.5 = 600 wide. That is <= the width budget (800 * 0.9 = 720),
    # so a width-only check would have let it through -- but it is wider than the
    # shorter-dimension budget (600 * 0.9 = 540), so it must be rejected.
    assert min_font_size(600) == 20
    assert initial_font_size(600) == 60
    layout = fit_caption("A" * 60, 800, 600, measure)
    assert layout is None


def test_fitting_lone_word_on_landscape_gets_a_layout() -> None:
    measure = make_measure()
    # Same landscape canvas, but a shorter word that stays within the
    # shorter-dimension budget. At size 27: 40 * 27 * 0.5 = 540 == budget, so it
    # fits after shrinking and comes back whole on its own line.
    word = "A" * 40
    layout = fit_caption(word, 800, 600, measure)
    assert layout is not None
    assert layout.lines == [word]
    word_budget = min(800, 600) * MAX_WIDTH_FRACTION
    assert measure(layout.lines[0], layout.font_size)[0] <= word_budget


def test_lone_word_bounded_by_height_not_width_on_landscape() -> None:
    measure = make_measure()
    # A word that is small enough for the width budget at the floor but too wide
    # for the shorter dimension is rejected; shrinking the canvas' *width* alone
    # (keeping it landscape) does not rescue it, because the height bound bites.
    text = "A" * 60
    max_width = 800 * MAX_WIDTH_FRACTION
    word_budget = min(800, 600) * MAX_WIDTH_FRACTION
    floor = min_font_size(600)
    # Width-only check would have passed at the floor...
    assert measure(text, floor)[0] <= max_width
    # ...but the shorter-dimension budget is exceeded, so no layout is produced.
    assert measure(text, floor)[0] > word_budget
    assert fit_caption(text, 800, 600, measure) is None


# --- the wrap() helper directly ----------------------------------------------


def test_wrap_breaks_only_between_words() -> None:
    measure = make_measure()
    words = ["ALPHA", "BRAVO", "CHARLIE", "DELTA", "ECHO"]
    lines = wrap(" ".join(words), 40, 400 * MAX_WIDTH_FRACTION, measure)
    assert len(lines) > 1
    assert " ".join(lines).split() == words
    for line in lines:
        assert measure(line, 40)[0] <= 400 * MAX_WIDTH_FRACTION or len(line.split()) == 1


def test_wrap_gives_an_oversized_single_word_its_own_line() -> None:
    measure = make_measure()
    word = "X" * 100  # far wider than the line budget
    lines = wrap(word, 40, 400 * MAX_WIDTH_FRACTION, measure)
    assert lines == [word]  # kept whole, never split or cut
