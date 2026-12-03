#!/usr/bin/env python3
"""Real logos, licensed photos and trending searches for CA Deep Dalal LinkedIn carousels.
Run from linkedin-autopost/: python3 tools/fetch_media.py <cmd> ...

  trends [IN|US ...]              Google Trends daily searches (default IN and US), money/market ones marked *
  logo  "<query>" <name>          best Wikimedia Commons logo for <query> -> assets/media/<name>.png (transparent)
  photo "<query>" <name>          freely licensed Commons photo (CC0 / PD / CC BY / CC BY-SA) -> assets/media/<name>.jpg
  file  "File:<title>" <name>     a specific Commons file (use when search picks the wrong one)
  search "<query>" [logo|photo]   list candidates (title, licence, size) without downloading

Every download is recorded in assets/media/credits.json ({name: {title, licence, artist, url}}). Photo slides
must show the credit line (put it in the slide "source"); CC BY / BY-SA need the author + licence on screen.
Rules: logos only to identify the company or index being discussed, never to suggest it endorses the page.
No news-agency or Getty photos, no screenshots of other creators' videos, no AI images.
"""
import json, os, re, sys, urllib.error, urllib.parse, urllib.request, xml.etree.ElementTree as ET

API = "https://commons.wikimedia.org/w/api.php"
UA = "FinDeependenceReelKit/1.0 (educational finance reels; Wikimedia API client)"
OUT = "assets/media"
FREE = re.compile(r"^(cc0|public domain|pd|cc by(-sa)? ?[0-9.]*|cc-by(-sa)?-[0-9.]+)", re.I)
MONEY = re.compile(r"sensex|nifty|stock|share|ipo|market|bank|rbi|sebi|gold|silver|crude|oil|rupee|dollar|fed|inflation|"
                   r"gdp|tax|budget|fund|sip|bitcoin|crypto|nasdaq|dow|s&p|earnings|results|price|rate|epfo|ltd|limited|"
                   r"tata|reliance|adani|infosys|hdfc|icici|sbi|lic|nvidia|apple|tesla|microsoft|google|amazon|meta", re.I)


def get(url, params=None, raw=False):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    import time
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(5):           # Wikimedia asks clients to back off on 429; honour Retry-After
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 4:
                raise
            time.sleep(min(60, int(e.headers.get("Retry-After") or 0) or 5 * (attempt + 1)))
    time.sleep(1)                      # stay well under the API's rate limits
    return data if raw else json.loads(data)


def info(titles, width):
    q = get(API, {"action": "query", "format": "json", "prop": "imageinfo", "titles": "|".join(titles),
                  "iiprop": "url|size|mime|extmetadata", "iiurlwidth": width})
    out = []
    for p in q.get("query", {}).get("pages", {}).values():
        if "imageinfo" not in p:
            continue
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
        val = lambda k: re.sub("<[^>]+>", "", md.get(k, {}).get("value", "")).strip()
        out.append({"title": p["title"], "mime": ii.get("mime", ""), "w": ii.get("width", 0), "h": ii.get("height", 0),
                    "thumb": ii.get("thumburl") or ii["url"], "page": ii.get("descriptionurl", ""),
                    "licence": val("LicenseShortName"), "artist": val("Artist")[:80], "desc": val("ImageDescription")[:120]})
    return out


def search(query, kind):
    q = query + (" logo" if kind == "logo" and "logo" not in query.lower() else "")
    s = get(API, {"action": "query", "format": "json", "list": "search", "srnamespace": 6, "srlimit": 15,
                  "srsearch": q + (" filetype:bitmap" if kind == "photo" else "")})
    titles = [h["title"] for h in s.get("query", {}).get("search", [])]
    if not titles:
        return []
    c = [x for x in info(titles, 640 if kind == "logo" else 1600) if x["mime"].startswith("image/")]
    words = [w.lower() for w in re.findall(r"\w+", query) if len(w) > 2 and w.lower() != "logo"]
    def score(x):
        t = x["title"].lower(); sc = sum(3 for w in words if w in t)
        if kind == "logo":
            sc += 4 if "logo" in t else 0
            sc += 3 if x["mime"] == "image/svg+xml" else (1 if x["mime"] == "image/png" else -3)
            sc -= 4 if re.search(r"old|former|historic|\b(19|200)\d", t) else 0
        else:
            sc += 3 if FREE.match(x["licence"] or "") else -100
            sc += 2 if x["w"] >= 1600 else 0
            sc -= 5 if x["mime"] not in ("image/jpeg", "image/png") else 0
        return sc
    return sorted(c, key=score, reverse=True)


def save(x, name, kind):
    os.makedirs(OUT, exist_ok=True)
    data = get(x["thumb"], raw=True)
    path = os.path.join(OUT, name + (".png" if kind == "logo" else ".jpg"))
    tmp = path + ".dl"
    open(tmp, "wb").write(data)
    from PIL import Image
    im = Image.open(tmp)
    if kind == "logo":
        im = im.convert("RGBA"); bb = im.getbbox()
        if bb: im = im.crop(bb)
        im.save(path)
    else:
        im.convert("RGB").save(path, quality=92)
    os.remove(tmp)
    cf = os.path.join(OUT, "credits.json")
    cr = json.load(open(cf)) if os.path.exists(cf) else {}
    cr[name] = {"file": path, "title": x["title"], "licence": x["licence"], "artist": x["artist"], "url": x["page"]}
    json.dump(cr, open(cf, "w"), indent=1, ensure_ascii=False)
    credit = f'{x["artist"] or "Wikimedia Commons"} / {x["licence"] or "see page"} via Wikimedia Commons'
    print(json.dumps({"saved": path, "size": im.size, "credit": credit, "source": x["page"]}, ensure_ascii=False))


def trends(geos):
    for g in geos or ["IN", "US"]:
        root = ET.fromstring(get("https://trends.google.com/trending/rss", {"geo": g}, raw=True))
        ns = {"ht": "https://trends.google.com/trending/rss"}
        print(f"== {g} ==")
        for it in root.iter("item"):
            title = it.findtext("title"); traffic = it.findtext("ht:approx_traffic", namespaces=ns)
            news = [n.findtext("ht:news_item_title", namespaces=ns) for n in it.findall("ht:news_item", ns)][:2]
            mark = "*" if MONEY.search(title + " " + " ".join(n or "" for n in news)) else " "
            print(f"{mark} {traffic:>8}  {title}  | " + " / ".join(n or "" for n in news))


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == "trends":
        return trends(a[1:])
    if cmd == "search":
        for x in search(a[1], a[2] if len(a) > 2 else "logo")[:8]:
            print(f'{x["title"][:70]:70} {x["licence"][:18]:18} {x["w"]}x{x["h"]} {x["mime"]}')
        return
    if cmd in ("logo", "photo"):
        c = search(a[1], cmd)
        if cmd == "photo":
            c = [x for x in c if FREE.match(x["licence"] or "")]
        if not c:
            sys.exit(f"no {cmd} found for {a[1]!r}: try `search`, another query, or skip the image")
        return save(c[0], a[2], cmd)
    if cmd == "file":
        c = info([a[1]], 640 if a[1].lower().endswith(".svg") else 1600)
        if not c:
            sys.exit("file not found")
        kind = "logo" if (c[0]["mime"] == "image/svg+xml" or "logo" in a[1].lower()) else "photo"
        if kind == "photo" and not FREE.match(c[0]["licence"] or ""):
            sys.exit(f'licence {c[0]["licence"]!r} is not free enough for a photo; pick another file')
        return save(c[0], a[2], kind)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
