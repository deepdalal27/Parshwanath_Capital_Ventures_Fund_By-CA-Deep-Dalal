"""Posts on CA Deep Dalal's personal LinkedIn profile (odd dates; Instagram posts on even dates).

    python run_profile.py --plan                      # is today a posting day, which format, what to avoid
    python run_profile.py --post-file F --dry-run     # render the image and caption only (out/)
    python run_profile.py --post-file F               # upload, wait until post_time, publish, record history
    python run_profile.py --whoami                    # print the member id for LINKEDIN_PERSON_ID (setup)

Environment:
    LINKEDIN_PERSON_ID       member id from --whoami (the "sub" value)
    LINKEDIN_ACCESS_TOKEN    token with w_member_social (or "proxy-injected" when a network secret adds it)

The post JSON is written by the scheduled Claude routine (ROUTINE_PROFILE.md), following PROFILE_RULES.md.
"""
import argparse
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "config_profile.json")
HISTORY = os.path.join(HERE, "data", "history_profile.json")
OUT = os.path.join(HERE, "out")
KEYS = ["format", "label", "headline", "slides", "caption", "hashtags", "alt_text", "sources"]
SLIDE_TYPES = {"cover", "stat", "chart", "compare", "points", "end", "scorecard", "timeline", "lesson", "donut", "visual"}


def load(path, default=None):
    if default is not None and not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def is_post_day(cfg, day):
    rule = cfg.get("post_on", "odd_dates")
    return {"odd_dates": day.day % 2 == 1, "even_dates": day.day % 2 == 0, "daily": True}.get(rule, False)


def next_format(cfg, history):
    ids = [f["id"] for f in cfg["formats"]]
    used = [p["format"] for p in history["posts"] if p.get("format") in ids]
    if not used:
        return cfg["formats"][0]
    i = (ids.index(used[-1]) + 1) % len(ids)
    return cfg["formats"][i]


def next_theme(cfg, history):
    """First theme in the list that was not used by either of the last 2 posts (themes rotate)."""
    recent = [p.get("theme") for p in history["posts"][-2:]]
    used = [p.get("theme") for p in history["posts"]]
    free = [t for t in cfg["themes"] if t not in recent]
    return min(free, key=lambda t: (used.count(t), cfg["themes"].index(t)))


def caption_and_tags(post, cfg):
    tags, seen = [], set()
    for t in post.get("hashtags", []) + cfg["hashtags"].get(post["format"], []):
        k = t.lstrip("#").lower()
        if k and k not in seen:
            seen.add(k)
            tags.append(t.lstrip("#"))
    return f"{post['caption'].strip()}\n\n{cfg['disclaimer']}", tags[:5]


def token():
    t = os.environ.get("LINKEDIN_ACCESS_TOKEN")
    if not t:
        sys.exit("Set LINKEDIN_ACCESS_TOKEN (use 'proxy-injected' when the network proxy adds the token)")
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--post-file")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-wait", action="store_true")
    ap.add_argument("--force", action="store_true", help="post even on a non-posting day or twice in a day")
    ap.add_argument("--whoami", action="store_true")
    args = ap.parse_args()

    cfg = load(CONFIG)
    history = load(HISTORY, {"posts": []})
    tz = ZoneInfo(cfg["timezone"])
    now = dt.datetime.now(tz)
    today = now.date().isoformat()
    posted_today = any(p["date"] == today for p in history["posts"])

    if args.whoami:
        import requests
        r = requests.get("https://api.linkedin.com/v2/userinfo", timeout=30,
                         headers={"Authorization": f"Bearer {token()}"})
        print(r.status_code, r.text[:400])
        return

    if args.plan:
        fmt = next_format(cfg, history)
        cutoff = (now.date() - dt.timedelta(days=cfg["history_days_to_avoid_repeats"])).isoformat()
        print(json.dumps({
            "date": today, "weekday": now.strftime("%A"),
            "post_today": is_post_day(cfg, now.date()), "already_posted_today": posted_today,
            "format": fmt, "theme": next_theme(cfg, history), "post_time": cfg["post_time"],
            "recent_themes": [p.get("theme") for p in history["posts"][-2:]],
            "recent_headlines_do_not_repeat": [p["headline"] for p in history["posts"] if p["date"] >= cutoff][-20:],
        }, indent=2, ensure_ascii=False))
        return

    if not args.post_file:
        sys.exit("Give --post-file (the routine writes it), or use --plan / --whoami")
    if not args.dry_run and not args.force:
        if posted_today:
            sys.exit(f"Already posted on {today}.")
        if not is_post_day(cfg, now.date()):
            sys.exit(f"{today} is not a posting day ({cfg.get('post_on')}).")

    post = load(args.post_file)
    missing = [k for k in KEYS if k not in post]
    if missing:
        sys.exit(f"{args.post_file} is missing keys: {missing}")
    if post["format"] not in [f["id"] for f in cfg["formats"]]:
        sys.exit(f"Unknown format {post['format']!r}")
    bad = [s.get("type") for s in post["slides"] if s.get("type") not in SLIDE_TYPES]
    if not 1 <= len(post["slides"]) <= 9 or bad:
        sys.exit(f"slides must be 1-9 of {sorted(SLIDE_TYPES)}; got {len(post['slides'])} slides, unknown types {bad}")

    from autopost.render_profile import render_post
    os.makedirs(OUT, exist_ok=True)
    post.setdefault("theme", next_theme(cfg, history))
    post.setdefault("date", now.strftime("%-d %b %Y"))
    if post["theme"] not in cfg["themes"]:
        sys.exit(f"Unknown theme {post['theme']!r}; use one of {cfg['themes']}")
    cover, pdf, pngs = render_post(post, cfg, os.path.join(OUT, f"profile-{today}"),
                                   os.path.join(HERE, cfg["presenter"]["photo"]))
    caption, tags = caption_and_tags(post, cfg)
    with open(os.path.join(OUT, f"profile-{today}.json"), "w", encoding="utf-8") as f:
        json.dump({**post, "final_caption": caption, "final_hashtags": tags}, f, indent=2, ensure_ascii=False)
    print("Slides: " + ", ".join(pngs) + (f"\nCarousel PDF: {pdf}" if pdf else "\nSingle image post"))
    print(f"\n{caption}\n\n" + " ".join("#" + t for t in tags))
    if args.dry_run:
        print("\nDry run: not posted.")
        return

    person = os.environ.get("LINKEDIN_PERSON_ID", "").strip()
    if not person:
        sys.exit("Set LINKEDIN_PERSON_ID (run --whoami once to find it)")
    from autopost.linkedin import LinkedIn, to_commentary
    from run import wait_until
    li = LinkedIn(token(), person if person.startswith("urn:li:") else f"urn:li:person:{person}",
                  cfg["linkedin_api_version"])
    media, kind = None, "image"
    if pdf:
        try:
            media, kind = li.upload_document(pdf), "carousel"
        except Exception as e:                        # e.g. documents not allowed: post the cover instead
            print(f"Carousel upload failed ({str(e)[:200]}); posting the cover slide as an image.")
    if media is None:
        media = li.upload_image(cover)
    if not args.no_wait:
        wait_until(cfg["post_time"], tz)
    urn = li.post(to_commentary(caption, tags), media, post["headline"], post["alt_text"])
    print(f"Posted as {kind}.")
    print(f"Posted: {urn}  https://www.linkedin.com/feed/update/{urn}/")

    history["posts"].append({"date": today, "format": post["format"], "urn": urn, "headline": post["headline"],
                             "type": kind, "slides": len(post["slides"]), "theme": post["theme"],
                             "sources": post.get("sources", [])})
    os.makedirs(os.path.dirname(HISTORY), exist_ok=True)
    with open(HISTORY, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
