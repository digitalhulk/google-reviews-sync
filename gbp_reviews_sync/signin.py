"""One-time Google sign-in. Opens your browser: sign in with the Google account that OWNS or
MANAGES the Business Profile and allow access. Saves token.json in the config folder (outside
any repo) and lists the business accounts this login can see."""
import json
import os
import sys

import requests

from .sync import SCOPES, config_dir


def signin(hint=None):
    from google_auth_oauthlib.flow import InstalledAppFlow

    cfg = config_dir()
    cfg.mkdir(parents=True, exist_ok=True)
    secret = cfg / "client_secret.json"
    if not secret.exists():
        sys.exit(f"Download your OAuth client JSON from Google Cloud and save it as:\n  {secret}\n"
                 "Guide: https://github.com/digitalhulk/google-reviews-sync/blob/main/docs/01-google-cloud-setup.md")
    extra = {"login_hint": hint} if hint else {}
    c = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES).run_local_server(
        port=0, prompt="consent select_account", access_type="offline", **extra)
    tok = cfg / "token.json"
    tok.write_text(c.to_json(), encoding="utf-8")
    try:
        os.chmod(tok, 0o600)
    except OSError:
        pass
    print(f"Saved {tok} (refresh token: {'yes' if c.refresh_token else 'NO - run signin again'})")

    j = requests.get("https://mybusinessaccountmanagement.googleapis.com/v1/accounts",
                     headers={"Authorization": f"Bearer {c.token}"}, timeout=30).json()
    if "error" in j:
        print("Google answered:", json.dumps(j["error"])[:400])
        print("403/429 with quota 0 means API access is not approved yet: see docs/02-google-api-access.md")
        return
    for a in j.get("accounts", []):
        print("account:", a.get("accountName"), a["name"])
    print("Next: gbp-reviews-sync run --dry-run")
