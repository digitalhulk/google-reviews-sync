# 5. How it works (for developers)

```mermaid
sequenceDiagram
    participant S as gbp-reviews-sync (your PC / GitHub Actions)
    participant G as Google Business Profile API
    participant W as WordPress plugin
    participant V as Visitor
    S->>G: OAuth token (refreshed automatically)
    S->>G: accounts > locations > reviews (newest first, paged)
    G-->>S: averageRating, totalReviewCount, reviews[]
    S->>S: keep 5-star reviews with real text, newest first, top N
    S->>W: POST /wp-json/gbp-reviews/v1/reviews  (X-GBP-Key)
    W->>W: check key hash, validate, sanitise, save option, purge caches
    V->>W: page with [google_reviews]
    W-->>V: rating, count, review cards (no call to Google)
```

## Design choices
- **Google token never reaches the website.** Only display data travels. If the site is hacked, your
  Google account is not.
- **The site stores a SHA-256 hash of the key**, not the key. Compared with `hash_equals` (timing-safe).
- **Input is validated** (rating 1-5, count > 0, max 50 reviews) and sanitised before saving; output is escaped.
- **No call to Google on page load**, so pages stay fast and you never hit API limits from traffic.
- **Official API, no scraping.** Scraping Google Maps breaks often and goes against Google's terms.

## Payload
```json
{
  "rating": 4.8,
  "count": 120,
  "updated": "14 Dec 2026",
  "reviews": [{"name": "Sam", "stars": 5, "date": "13 Dec 2026", "text": "Great service"}]
}
```

## API endpoints used
| Step | Endpoint |
|---|---|
| Accounts | `GET https://mybusinessaccountmanagement.googleapis.com/v1/accounts` |
| Locations | `GET https://mybusinessbusinessinformation.googleapis.com/v1/{account}/locations?readMask=name,title` |
| Reviews | `GET https://mybusiness.googleapis.com/v4/{account}/{location}/reviews?orderBy=updateTime desc` |

Scope: `https://www.googleapis.com/auth/business.manage`.

## Ideas to extend
- Reply to reviews (`PUT .../reviews/{id}/reply`) from the same script.
- Send yourself an email or Slack alert on every new 1-2 star review.
- Track rating over time in a CSV or Google Sheet.
- Render the widget in React/Next.js from `reviews.json`.
