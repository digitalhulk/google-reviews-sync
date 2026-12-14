# Contributing

Thanks for helping! Small, focused pull requests are easiest to review.

- **Bug?** Open an issue with what you ran, what you expected and the error (remove keys and tokens first).
- **New cache plugin / host?** Add its purge call to `gbprs_purge_caches()` in the WordPress plugin.
- **Code:** `pip install -e . pytest && pytest`. Keep functions small, keep `build()` pure.
- **Never commit** `token.json`, `client_secret*.json` or `.env`.
