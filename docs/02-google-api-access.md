# 2. Get Business Profile API access approved

The Business Profile APIs start with a quota of **0 requests**. Google has to approve your project first.
This is the step most people miss: until approval every call fails with `403` or `429 quota exceeded`.

## How to apply
1. Make sure your Business Profile is **verified** and has been active for a while (Google checks this).
2. Open Google's access request form: search "Business Profile API access request" or go via
   <https://developers.google.com/my-business/content/prereqs>.
3. Use the same Google account that owns the profile and give:
   - your Cloud **project number** (Cloud console > Dashboard);
   - your business website, with the same domain as the profile;
   - a plain reason, e.g. *"Show our own Google rating and latest reviews on our website, read-only, once a day."*
4. Wait for the email. It usually takes a few days. If Google asks questions, answer them in the support case.

## How to check you are approved
- **APIs & Services > My Business Account Management API > Quotas** shows a number above 0 (e.g. 300 per minute).
- "Google My Business API" now shows up in the API Library. Enable it.

## Sign in once
```bash
pip install git+https://github.com/digitalhulk/google-reviews-sync
gbp-reviews-sync signin you@example.com
```
A browser opens. Pick the profile owner's account and allow access. The script saves `token.json` and lists
the business accounts it can see. Then:

```bash
gbp-reviews-sync run --dry-run
```
You should see your rating, review count and newest reviews as JSON. If you do, the Google part is done.

Next: [3. Run it every day](03-run-it-daily.md)
