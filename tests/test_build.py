"""Run: pytest  (or: python tests/test_build.py)"""
import datetime as dt
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from gbp_reviews_sync.sync import build, clean  # noqa: E402

TOP = {"rating": 4.83, "count": 120}


def rv(stars, text, when, name="Sam"):
    return {"starRating": stars, "comment": text, "createTime": when, "reviewer": {"displayName": name}}


def test_filters_sorts_and_limits():
    reviews = [
        rv("FIVE", "Great driver, on time and friendly", "2026-12-01T10:00:00Z", "Old"),
        rv("FOUR", "Good service overall, would use again", "2026-12-05T10:00:00Z", "Four"),
        rv("FIVE", "ok", "2026-12-06T10:00:00Z", "Short"),
        rv("FIVE", "Brilliant service, clean car and polite", "2026-12-07T10:00:00Z", "New"),
    ]
    out = build(TOP, reviews, max_reviews=10, min_stars=5, min_chars=20, today=dt.date(2026, 12, 8))
    assert out["rating"] == 4.8 and out["count"] == 120 and out["updated"] == "8 Dec 2026"
    assert [r["name"] for r in out["reviews"]] == ["New", "Old"]
    assert out["reviews"][0]["date"] == "7 Dec 2026"
    assert len(build(TOP, reviews, max_reviews=1, today=dt.date(2026, 12, 8))["reviews"]) == 1
    assert len(build(TOP, reviews, min_stars=4, today=dt.date(2026, 12, 8))["reviews"]) == 3


def test_translation_block_removed():
    assert clean("Muy bien  (Translated by Google) Very good") == "Muy bien"


def test_missing_rating_raises():
    try:
        build({"rating": None, "count": 0}, [])
    except ValueError:
        return
    raise AssertionError("expected ValueError")


if __name__ == "__main__":
    for f in [test_filters_sorts_and_limits, test_translation_block_removed, test_missing_rating_raises]:
        f()
    print("all tests passed")
