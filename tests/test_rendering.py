import pytest
from PIL import Image, ImageChops

from meme_generator.rendering import CaptionTooLong, render_caption


def changed_rows(before: Image.Image, after: Image.Image) -> tuple[int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox[1], bbox[3]


def test_top_text_only_changes_top_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, "hello", None))
    assert top < 20
    assert bottom < source.height // 4 + 10


def test_bottom_text_only_changes_bottom_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, None, "hello"))
    assert top > source.height * 3 // 4 - 10
    assert bottom > source.height - 20


def test_render_does_not_modify_source() -> None:
    source = Image.new("RGB", (200, 100), "black")
    render_caption(source, "x", None)
    assert source.getbbox() is None or source.getextrema() == ((0, 0), (0, 0), (0, 0))


def test_top_and_bottom_are_fitted_independently() -> None:
    # Adding a long bottom caption must not change how the top caption is laid
    # out: the two are fitted on their own, so the top band stays identical.
    source = Image.new("RGB", (400, 400), (60, 120, 160))
    top_only = render_caption(source, "HI", None)
    with_bottom = render_caption(source, "HI", "MANY SMALL WORDS DOWN HERE AT THE BOTTOM")
    diff = ImageChops.difference(top_only, with_bottom).getbbox()
    # The only differences are in the bottom half; the top is untouched.
    assert diff is not None
    assert diff[1] > source.height // 2


def test_caption_too_long_raises() -> None:
    source = Image.new("RGB", (200, 100), (60, 120, 160))
    # A single very long word cannot fit even at the minimum font size.
    with pytest.raises(CaptionTooLong):
        render_caption(source, "X" * 300, None)
