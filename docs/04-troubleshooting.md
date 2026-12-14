# 4. Troubleshooting

| What you see | Why | Fix |
|---|---|---|
| `403` or `429`, quota 0 | API access not approved yet | [Step 2](02-google-api-access.md); wait for Google's email |
| "Google My Business API" not in the Library | Same: only appears after approval | Same |
| `Business not found` + a list | `GBP_LOCATION` does not match | Copy a name or `locations/...` id from the list it prints |
| `invalid_grant` after a week | OAuth app still in **Testing** | Publish the app to **In production**, then `gbp-reviews-sync signin` again |
| `invalid_grant` later | Password changed, access removed, or token unused for 6 months | `gbp-reviews-sync signin` again |
| WordPress answers `401`/`403` | Wrong or old key | Create a new key in *Settings > Google Reviews Sync*, update `GBP_SITE_KEY` |
| WordPress answers `404 rest_no_route` | Plugin not active, or REST API blocked by a security plugin | Activate the plugin; allow `/wp-json/gbp-reviews/` |
| Sync says `200` but the page shows old reviews | A page cache serves an old copy | See below |
| Windows task log shows only `^C` | Windows Terminal killed the task | Start it with `conhost.exe --headless` ([step 3](03-run-it-daily.md)) |
| Task did not run at all | Laptop asleep / on battery | Tick "run as soon as possible after a missed start" and allow battery; or use GitHub Actions |

## Old reviews on the page (cache)
The plugin clears LiteSpeed Cache, WP Rocket, WP Super Cache, W3 Total Cache, SiteGround, Breeze and
Airlift after every sync. Some hosts or plugins cache elsewhere. To find the real cache:

```bash
curl -sI https://example.com/ | grep -i -E "last-modified|x-cache|x-litespeed|cf-cache"
```
- `last-modified` stays old after a sync: a plugin serves a saved HTML file. Look in `wp-content/cache/`
  and at `wp-content/advanced-cache.php` (it names the plugin).
- `cf-cache-status: HIT`: Cloudflare caches HTML. Purge it there, or exclude the page.
- The host panel has its own cache (e.g. hPanel *Clear cache*): clear it once to confirm.

Then add that cache's purge call to `gbprs_purge_caches()` in the plugin. Pull requests welcome!
