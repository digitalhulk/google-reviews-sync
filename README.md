<div align="center">

# ⭐ Google Reviews Sync

**Show your real Google rating and reviews on WordPress or any website, for free, using the official Google Business Profile API.**

No scraping. No paid widget. No Google calls when visitors load your page.

[![CI](https://github.com/digitalhulk/google-reviews-sync/actions/workflows/ci.yml/badge.svg)](https://github.com/digitalhulk/google-reviews-sync/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/digitalhulk/google-reviews-sync)](https://github.com/digitalhulk/google-reviews-sync/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![WordPress](https://img.shields.io/badge/WordPress-5.8%2B-21759b)
[![Stars](https://img.shields.io/github/stars/digitalhulk/google-reviews-sync?style=social)](https://github.com/digitalhulk/google-reviews-sync/stargazers)

[**Live demo**](https://digitalhulk.github.io/google-reviews-sync/) · [Quick start](#-quick-start) · [Any website](docs/06-use-on-any-website.md) · [Docs](#-documentation)

</div>

---

## Why this exists

Most "Google reviews" widgets either cost money every month, scrape Google Maps (breaks often, against Google's
terms), or show a frozen copy of your reviews from months ago. This project does it the official way:

1. A small script reads your reviews from the **Google Business Profile API** once a day.
2. It sends only what visitors need (rating, count, newest reviews) to your website.
3. Your site shows them instantly from its own database or a JSON file.

Built and run in production for a UK taxi company, then cleaned up and open-sourced.

## ✨ Features

- ✅ **Official API**: real rating, real review count, real review text and dates
- ✅ **Works everywhere**: WordPress plugin, drop-in JS widget, or `reviews.json` for React / Next.js / Astro / Hugo
- ✅ **Fast pages**: no third-party scripts, no calls to Google on page load, no cookies
- ✅ **Secure**: your Google token never touches the website; the site stores only a hash of its key
- ✅ **Runs by itself**: GitHub Actions (free), Windows Task Scheduler or cron
- ✅ **Cache aware**: clears LiteSpeed, WP Rocket, WP Super Cache, W3TC, SiteGround, Breeze and Airlift after each sync
- ✅ **Filters**: newest first, minimum stars, skip one-word reviews, strips "(Translated by Google)"
- ✅ **MIT licensed**: use it for yourself or your clients, free

## 🧭 How it works

```mermaid
flowchart LR
    A[Google Business Profile API] -->|once a day| B[gbp-reviews-sync<br/>your PC or GitHub Actions]
    B -->|POST, secret key| C[WordPress plugin<br/>shortcode google_reviews]
    B -->|--out reviews.json| D[Any website<br/>JS widget / React / static]
    C --> E((Visitors))
    D --> E
```

## 🚀 Quick start

> **Before you start:** Google must approve Business Profile API access for your Cloud project.
> It is free but takes a few days, so apply first: [docs/02-google-api-access.md](docs/02-google-api-access.md).

**1. Install** (Python 3.10+)
```bash
pip install git+https://github.com/digitalhulk/google-reviews-sync
```

**2. Google Cloud**: create a project, enable 3 APIs, download an OAuth "Desktop app" JSON to
`~/.config/gbp-reviews-sync/client_secret.json` → [step-by-step guide](docs/01-google-cloud-setup.md)

**3. Sign in once** with the Google account that owns the Business Profile
```bash
gbp-reviews-sync signin you@example.com
gbp-reviews-sync run --dry-run        # prints your rating + newest reviews
```

**4. Show them on your site**

<table>
<tr><th>WordPress</th><th>Any other website</th></tr>
<tr><td>

1. Install the plugin zip from the [latest release](https://github.com/digitalhulk/google-reviews-sync/releases/latest)
2. *Settings → Google Reviews Sync → Create key*
3. Copy [`.env.example`](.env.example) to `.env`, fill in your site URL and key
4. `gbp-reviews-sync run`
5. Add `[google_reviews]` to any page

</td><td>

```bash
gbp-reviews-sync run --out reviews.json
```
Upload `reviews.json`, then paste:
```html
<div data-google-reviews="/reviews.json"></div>
<script defer src="https://cdn.jsdelivr.net/gh/digitalhulk/google-reviews-sync@v1.0.0/widget/google-reviews.js"></script>
```

</td></tr>
</table>

**5. Make it daily** with GitHub Actions, Task Scheduler or cron → [docs/03-run-it-daily.md](docs/03-run-it-daily.md)

## 🌐 Works with

WordPress (Gutenberg, Elementor, Divi, WPBakery, Beaver Builder) · plain HTML/PHP · Webflow · Wix · Squarespace ·
Shopify · React · Next.js · Vue · Astro · Hugo · Jekyll · 11ty · Ghost · Blogger

Copy-paste instructions for each: **[docs/06-use-on-any-website.md](docs/06-use-on-any-website.md)**

## 📚 Documentation

| # | Guide | For |
|---|---|---|
| 1 | [Google Cloud setup](docs/01-google-cloud-setup.md) | everyone |
| 2 | [Get API access approved](docs/02-google-api-access.md) | everyone (do this first) |
| 3 | [Run it every day](docs/03-run-it-daily.md) | everyone |
| 4 | [Troubleshooting](docs/04-troubleshooting.md) | when something is off |
| 5 | [How it works](docs/05-how-it-works.md) | developers |
| 6 | [Use on WordPress or any website](docs/06-use-on-any-website.md) | everyone |

## ⚙️ Settings

Put these in a `.env` file in the folder you run the command from, or set them as environment variables.

| Variable | Default | Meaning |
|---|---|---|
| `GBP_SITE_URL` | | your WordPress site, e.g. `https://example.com` |
| `GBP_SITE_KEY` | | key from *Settings → Google Reviews Sync* |
| `GBP_LOCATION` | first profile | part of your business name, or `locations/123...` |
| `GBP_MAX_REVIEWS` | `10` | number of review cards |
| `GBP_MIN_STARS` | `5` | only show reviews with at least this many stars |
| `GBP_MIN_CHARS` | `20` | skip very short reviews |
| `GBP_TOKEN_JSON` | | the whole token.json as text (for CI) |
| `GBP_CONFIG_DIR` | `~/.config/gbp-reviews-sync` | where `client_secret.json` and `token.json` live |

## ❓ FAQ

<details><summary><b>Is it really free?</b></summary>
Yes. The Google API is free for this use, GitHub Actions has a free tier that covers one run a day, and the code is MIT.
</details>

<details><summary><b>Why not just use the Places API?</b></summary>
The Places API returns at most 5 reviews, chosen by Google, and costs money after the free credit. The Business
Profile API gives the owner all reviews, newest first, with exact dates.
</details>

<details><summary><b>Do I need to own the Business Profile?</b></summary>
Yes, you sign in as an owner or manager. That is what makes it official, and it is why agencies can run it for
clients who add them as a manager.
</details>

<details><summary><b>Can I show only good reviews?</b></summary>
You choose which review cards appear (<code>GBP_MIN_STARS</code>). The rating and total count always come straight
from Google and are never changed. Never edit or invent reviews.
</details>

<details><summary><b>My page still shows old reviews.</b></summary>
A page cache is serving an old copy. See <a href="docs/04-troubleshooting.md#old-reviews-on-the-page-cache">troubleshooting</a>.
</details>

## 🛣️ Roadmap

- [ ] Email / Slack alert for new 1-2 star reviews
- [ ] Auto-reply templates for new reviews
- [ ] Rating history chart
- [ ] Multiple locations in one widget
- [ ] Gutenberg block (in addition to the shortcode)

Ideas and PRs welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

## 🤝 Support the project

If this saved you a monthly widget fee, **please give it a ⭐**. It helps other people find it.

## 👤 Author

Made by **[DigitalHulk](https://github.com/digitalhulk)**: Google Ads, local SEO and automation for service businesses.
Website: [leadhorizon.co.in](https://leadhorizon.co.in/)

## License

[MIT](LICENSE). Not affiliated with or endorsed by Google. "Google" and "Google Business Profile" are trademarks of Google LLC.
