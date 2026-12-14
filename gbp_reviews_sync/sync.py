"""Fetch your real Google reviews from the Google Business Profile API and send them to your website.

Settings come from environment variables or a .env file in the current folder (see .env.example).
Your Google token stays on your machine (or in your CI secrets). The website only receives
display data: rating, review count and the latest review texts.
"""
import datetime as dt
import json
import os
import pathlib
import sys

import requests
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

SCOPES = ["https://www.googleapis.com/auth/business.manage"]
STARS = {"ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5}


def load_env():
    """Read KEY=value lines from ./.env without overriding real environment variables."""
    f = pathlib.Path(".env")
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def config_dir():
    return pathlib.Path(os.environ.get("GBP_CONFIG_DIR", "~/.config/gbp-reviews-sync")).expanduser()


def creds():
    """Token from GBP_TOKEN_JSON (CI) or token.json in the config folder (your computer)."""
    raw = os.environ.get("GBP_TOKEN_JSON")
    tok = config_dir() / "token.json"
    if raw:
        c = Credentials.from_authorized_user_info(json.loads(raw), SCOPES)
    elif tok.exists():
        c = Credentials.from_authorized_user_file(str(tok), SCOPES)
    else:
        sys.exit(f"No Google token. Run `gbp-reviews-sync signin` first (it saves {tok}).")
    if not c.valid:
        if not c.refresh_token:
            sys.exit("Token expired and has no refresh token: run `gbp-reviews-sync signin` again.")
        c.refresh(Request())
        if not raw:
            tok.write_text(c.to_json(), encoding="utf-8")
    return c


def get(url, token, **params):
    r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, params=params, timeout=30)
    if r.status_code == 403:
        sys.exit("Google said 403. Is the Business Profile API access approved for your Cloud project, "
                 "and is this login an owner/manager of the profile? See docs/02-google-api-access.md")
    r.raise_for_status()
    return r.json()


def find_location(token, wanted):
    """Return (account, location) names. `wanted` is part of the business name or 'locations/123'."""
    seen = []
    accounts = get("https://mybusinessaccountmanagement.googleapis.com/v1/accounts", token).get("accounts", [])
    for a in accounts:
        locs = get(f"https://mybusinessbusinessinformation.googleapis.com/v1/{a['name']}/locations", token,
                   readMask="name,title", pageSize=100).get("locations", [])
        for loc in locs:
            seen.append(f"{loc.get('title')}  ({loc['name']})")
            if not wanted or wanted == loc["name"] or wanted.lower() in (loc.get("title") or "").lower():
                return a["name"], loc["name"]
    sys.exit("Business not found. Set GBP_LOCATION to one of:\n  " + ("\n  ".join(seen) or "(this login sees no profiles)"))


def fetch(token, account, location, want):
    """Newest-first reviews, paging until we have enough good ones."""
    url = f"https://mybusiness.googleapis.com/v4/{account}/{location}/reviews"
    page, reviews, top = None, [], {}
    while True:
        j = get(url, token, pageSize=50, pageToken=page, orderBy="updateTime desc")
        top = top or {"rating": j.get("averageRating"), "count": j.get("totalReviewCount")}
        reviews += j.get("reviews", [])
        page = j.get("nextPageToken")
        if not page or len(want(reviews)) >= int(os.environ.get("GBP_MAX_REVIEWS", 10)):
            return top, reviews


def clean(text):
    # Google adds "(Translated by Google) ..." blocks; keep the reviewer's own words.
    return " ".join((text or "").split("(Translated by Google)")[0].split())


def build(top, reviews, max_reviews=10, min_stars=5, min_chars=20, today=None):
    """Turn the API answer into the small payload the website stores. Pure function: easy to test."""
    if not top.get("rating") or not top.get("count"):
        raise ValueError("Google returned no rating/count for this profile")
    keep = [r for r in reviews
            if STARS.get(r.get("starRating"), 0) >= min_stars and len(clean(r.get("comment"))) >= min_chars]
    keep.sort(key=lambda r: r["createTime"], reverse=True)
    today = today or dt.date.today()

    def day(iso):
        d = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return f"{d.day} {d:%b %Y}"

    return {
        "rating": round(float(top["rating"]), 1),
        "count": int(top["count"]),
        "updated": f"{today.day} {today:%b %Y}",
        "reviews": [{
            "name": r.get("reviewer", {}).get("displayName") or "Google user",
            "stars": STARS[r["starRating"]],
            "date": day(r["createTime"]),
            "text": clean(r["comment"]),
        } for r in keep[:max_reviews]],
    }


def options():
    return dict(max_reviews=int(os.environ.get("GBP_MAX_REVIEWS", 10)),
                min_stars=int(os.environ.get("GBP_MIN_STARS", 5)),
                min_chars=int(os.environ.get("GBP_MIN_CHARS", 20)))


def collect():
    """Sign in with the saved token, find the business and return the payload."""
    opts = options()
    want = lambda rs: [r for r in rs if STARS.get(r.get("starRating"), 0) >= opts["min_stars"]
                       and len(clean(r.get("comment"))) >= opts["min_chars"]]
    token = creds().token
    account, location = find_location(token, os.environ.get("GBP_LOCATION", ""))
    return build(*fetch(token, account, location, want), **opts)


def push(data, site=None, key=None):
    """POST the payload to the WordPress plugin. Returns the site's JSON answer."""
    site, key = site or os.environ.get("GBP_SITE_URL"), key or os.environ.get("GBP_SITE_KEY")
    if not site or not key:
        sys.exit("Set GBP_SITE_URL and GBP_SITE_KEY (or use --dry-run / --out).")
    endpoint = site.rstrip("/") + "/wp-json/gbp-reviews/v1/reviews"
    r = requests.post(endpoint, json=data, headers={"X-GBP-Key": key}, timeout=30)
    print(r.status_code, r.text[:300])
    r.raise_for_status()
    return r.json()
