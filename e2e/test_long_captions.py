"""Ticket F3 "Lange Captions" (Issue #1): long-but-fitting captions render; unfittable
text yields a readable error instead of truncated text.

Tests are written against the expected behaviour from the acceptance criteria, not against
the current implementation.
"""

import io

import httpx
from PIL import Image
from playwright.sync_api import Page, expect
from pathlib import Path

# A ~150-character caption made of ordinary words. It does not fit on one line, so the meme
# must wrap it over several lines and still show every word, legibly and uncut.
LONG_CAPTION = (
    "when everything compiles on the very first try you should be afraid "
    "because that never happens to anyone and something is clearly broken somewhere"
)

# A single 60-character word. It cannot be wrapped (no spaces) and does not fit even at the
# smallest font size, so it must be rejected rather than silently truncated.
UNFITTABLE_WORD = "A" * 60


def test_long_caption_is_in_the_expected_range() -> None:
    # Guards the fixture itself: the acceptance criterion calls for a ~150-character caption.
    assert 140 <= len(LONG_CAPTION) <= 160


# --- Browser (the page the user actually sees) ---------------------------------------------


def test_long_caption_shows_meme(page: Page, jpeg_path: Path) -> None:
    page.goto("/")
    page.get_by_label("Image").set_input_files(jpeg_path)
    page.get_by_label("Top text").fill(LONG_CAPTION)
    page.get_by_role("button", name="Create meme").click()

    meme = page.get_by_role("img", name="Meme")
    expect(meme).to_be_visible()
    expect(meme).to_have_js_property("naturalWidth", 800)
    expect(page.get_by_role("alert")).to_be_hidden()


def test_unfittable_word_shows_readable_error(page: Page, jpeg_path: Path) -> None:
    page.goto("/")
    page.get_by_label("Image").set_input_files(jpeg_path)
    page.get_by_label("Top text").fill(UNFITTABLE_WORD)
    page.get_by_role("button", name="Create meme").click()

    alert = page.get_by_role("alert")
    expect(alert).to_be_visible()
    expect(alert).to_contain_text("Error 422")
    expect(alert).to_contain_text("too long")
    # No truncated meme is shown instead.
    expect(page.get_by_role("img", name="Meme")).to_be_hidden()


# --- HTTP contract -------------------------------------------------------------------------


def test_long_caption_returns_meme(client: httpx.Client, jpeg: bytes) -> None:
    response = client.post(
        "/memes",
        files={"image": ("a.jpg", jpeg, "image/jpeg")},
        data={"top_text": LONG_CAPTION},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
    meme = Image.open(io.BytesIO(response.content))
    assert meme.format == "JPEG"
    assert meme.size == Image.open(io.BytesIO(jpeg)).size


def test_long_caption_in_bottom_text_returns_meme(client: httpx.Client, jpeg: bytes) -> None:
    # Top and bottom text are independent: a long caption in bottom_text alone must also work.
    response = client.post(
        "/memes",
        files={"image": ("a.jpg", jpeg, "image/jpeg")},
        data={"bottom_text": LONG_CAPTION},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"


def test_unfittable_word_returns_422_caption_too_long(client: httpx.Client, jpeg: bytes) -> None:
    response = client.post(
        "/memes",
        files={"image": ("a.jpg", jpeg, "image/jpeg")},
        data={"top_text": UNFITTABLE_WORD},
    )
    assert response.status_code == 422
    assert response.json()["error"] == "caption_too_long"
