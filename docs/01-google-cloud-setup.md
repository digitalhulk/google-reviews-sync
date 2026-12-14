# 1. Google Cloud setup (about 10 minutes)

You need a free Google Cloud project that is allowed to read your Business Profile.
Use the Google account that **owns or manages** the Business Profile.

## 1.1 Create a project
1. Open <https://console.cloud.google.com/> and accept the terms if asked.
2. Top bar > project picker > **New project**. Any name, e.g. `reviews-sync`. Create.

## 1.2 Turn on the APIs
In **APIs & Services > Library**, search and **Enable** each of these:

| API | Why |
|---|---|
| My Business Account Management API | lists your business accounts |
| My Business Business Information API | finds your business (location) |
| Google My Business API | the reviews endpoint (v4) |

> Can't find "Google My Business API"? It only shows after Google approves your access request.
> Do step 2 ([API access](02-google-api-access.md)) first, then come back.

## 1.3 OAuth consent screen
**APIs & Services > OAuth consent screen** (in newer consoles: **Google Auth Platform**).
1. User type: **External**. App name: anything. Support email: yours.
2. Branding: add your website as home page and privacy policy link, and your domain as authorised domain.
   Skip the logo: a logo forces Google's app review.
3. Scopes: add `https://www.googleapis.com/auth/business.manage`.
4. **Audience > Publish app** (move it to **In production**).
   While the app is in *Testing*, Google kills your refresh token every 7 days and the daily sync stops.
   An unverified app is fine for your own use: at sign-in click *Advanced > Go to (app name)*.

## 1.4 Create the OAuth client
**APIs & Services > Credentials > Create credentials > OAuth client ID**
1. Application type: **Desktop app**. Create.
2. **Download JSON**. Save it as:
   - macOS / Linux: `~/.config/gbp-reviews-sync/client_secret.json`
   - Windows: `C:\Users\<you>\.config\gbp-reviews-sync\client_secret.json`

This file is a secret. Never put it in a repo (the `.gitignore` here already blocks it).

Next: [2. Get API access approved](02-google-api-access.md)
