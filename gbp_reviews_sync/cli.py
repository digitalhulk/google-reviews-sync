"""Command line: gbp-reviews-sync signin | run [--dry-run] [--out FILE]"""
import argparse
import json
import pathlib

from . import __version__
from .sync import collect, load_env, push


def main(argv=None):
    ap = argparse.ArgumentParser(prog="gbp-reviews-sync",
                                 description="Show your real Google reviews on your website (official Business Profile API).")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("signin", help="one-time Google sign-in, saves token.json")
    s.add_argument("email", nargs="?", help="pre-fill the Business Profile owner's Google account")
    r = sub.add_parser("run", help="fetch reviews and send them to WordPress (or a JSON file)")
    r.add_argument("--dry-run", action="store_true", help="print the payload, send nothing")
    r.add_argument("--out", help="write the payload to this JSON file instead (static sites, React, Webflow...)")
    a = ap.parse_args(argv)

    load_env()
    if a.cmd == "signin":
        from .signin import signin
        signin(a.email)
        return
    data = collect()
    if a.dry_run:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif a.out:
        pathlib.Path(a.out).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"wrote {a.out}: {data['rating']} from {data['count']} reviews, {len(data['reviews'])} shown")
    else:
        push(data)


if __name__ == "__main__":
    main()
