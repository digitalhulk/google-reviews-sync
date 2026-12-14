# 6. Use it on WordPress or any other website

The sync tool gives you the data in two ways. Pick the one that fits your site.

| Your site | Use | How the data arrives |
|---|---|---|
| WordPress (any theme, Elementor, Gutenberg, Divi...) | the **WordPress plugin** | `gbp-reviews-sync run` POSTs to your site |
| Anything else: HTML, PHP, Webflow, Wix, Squarespace, Shopify, React, Next.js, Vue, Astro, Hugo... | **reviews.json** + the **JS widget** (or your own code) | `gbp-reviews-sync run --out reviews.json`, then host the file |

---

## WordPress

1. Download `gbp-reviews-sync-wordpress.zip` from the [latest release](https://github.com/digitalhulk/google-reviews-sync/releases/latest).
2. **Plugins > Add New > Upload Plugin** > choose the zip > **Activate**.
3. **Settings > Google Reviews Sync > Create key**. Copy the key (shown once).
4. In your `.env`: `GBP_SITE_URL=https://your-site.com` and `GBP_SITE_KEY=<key>`. Run `gbp-reviews-sync run`.
5. Put the shortcode where you want the reviews:

| Builder | Where |
|---|---|
| Gutenberg (block editor) | add a **Shortcode** block, type `[google_reviews]` |
| Elementor | drag the **Shortcode** widget, paste `[google_reviews]` |
| Divi / WPBakery / Beaver Builder | use their **Shortcode** or **Text** module |
| Theme file (developers) | `<?php echo do_shortcode('[google_reviews count="3"]'); ?>` |
| Sidebar / footer | **Appearance > Widgets** > Shortcode widget |

Shortcode options: `count="6"`, `title="Happy customers"`, `review_url="https://g.page/r/YOUR_ID/review"`.

Style it: every element has a `gbprs-` class, and colours are CSS variables, e.g.
```css
.gbprs { --gbprs-gold: #ffb400; --gbprs-card: #fafafa; }
```

---

## Any website: reviews.json + widget

### Step 1: make reviews.json every day
```bash
gbp-reviews-sync run --out reviews.json
```
Then put the file where your site can load it:
- **Your own server / cPanel / Hostinger**: write it straight into the site folder, e.g.
  `gbp-reviews-sync run --out /var/www/html/reviews.json` (cron or Task Scheduler, see [step 3](03-run-it-daily.md)).
- **Netlify / Vercel / GitHub Pages / Cloudflare Pages**: let the daily GitHub Action write `public/reviews.json`
  and commit it; your host redeploys by itself.
- **Wix / Squarespace / Webflow / Shopify** (no file hosting): host `reviews.json` on GitHub Pages or any free
  static host and point the widget at its full URL. The host must allow cross-origin requests (GitHub Pages does).

### Step 2: show it with the widget (2 lines)
```html
<div data-google-reviews="/reviews.json" data-count="6"
     data-review-url="https://g.page/r/YOUR_ID/review"></div>
<script src="https://cdn.jsdelivr.net/gh/digitalhulk/google-reviews-sync@v1.0.0/widget/google-reviews.js" defer></script>
```

| Platform | Where to paste the 2 lines |
|---|---|
| Plain HTML / PHP | anywhere in the page body |
| Webflow | **Embed** element (needs a paid site plan for custom code) |
| Wix | **Add > Embed code > Embed HTML** |
| Squarespace | **Code block** |
| Shopify | **Online Store > Themes > Customize > Add section > Custom Liquid** |
| Blogger / Ghost | HTML block / HTML card |

Options on the `div`: `data-count`, `data-title`, `data-review-url`. Several widgets on one page are fine.

### React / Next.js
```jsx
// app/components/GoogleReviews.jsx  (reviews.json lives in /public)
import data from "../../public/reviews.json";

export default function GoogleReviews({ count = 6 }) {
  return (
    <section>
      <p><strong>{data.rating.toFixed(1)}</strong> ★ from {data.count} Google reviews</p>
      {data.reviews.slice(0, count).map((r) => (
        <blockquote key={r.name + r.date}>
          <p>{r.text}</p>
          <footer>{r.name}, {r.date} · {"★".repeat(r.stars)}</footer>
        </blockquote>
      ))}
    </section>
  );
}
```
Importing the JSON at build time renders the reviews into the HTML, which is better for SEO than loading them in the browser.

### Vue / Astro / Hugo / Jekyll / 11ty
Same idea: read `reviews.json` at build time (Astro `import data from`, Hugo `site.Data` after copying it to
`data/reviews.json`, Jekyll `_data/reviews.json`, 11ty `_data/reviews.json`) and loop over `reviews`.

---

## Good practice
- Show the real rating and count, and link to your Google profile. Do not edit or invent reviews: that breaks
  Google's terms and, in many countries (e.g. the UK's DMCC Act 2024, the US FTC rule), consumer law.
- Filtering to 5-star cards is your choice (`GBP_MIN_STARS`). The rating and count always come straight from Google.
- Google does not show review stars in search results for reviews a business puts on its own site
  ("self-serving reviews"), so adding review schema for that is not worth it.
