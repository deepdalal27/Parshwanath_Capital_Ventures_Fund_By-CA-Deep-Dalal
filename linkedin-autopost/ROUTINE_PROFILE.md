# Personal LinkedIn post - routine instructions (v2, 3 Dec 2026)

A scheduled Claude routine reads this file on odd dates at about 08:20 IST and follows it, together with
`PROFILE_RULES.md`. Instagram @findeependence posts on even dates, so the two never share a day.

**Post history lives in a Claude artifact, not in git** (the routine's git pushes are refused):
"LinkedIn Post Log" https://claude.ai/artifact/D9X3kURcHfRGcjeqEuKMLY, file `history_profile.json`.
Do not run `history.sh` and do not commit anything; never open a pull request.

## 0. Setup and plan
```bash
cd linkedin-autopost
pip install -q pillow requests
(cd carousel && npm install --silent)            # fonts for the HTML carousel renderer
```
Artifact `read` the log URL once, then Artifact `read` with path `history_profile.json` and
out_dir `<repo>/linkedin-autopost/data` (it lands as data/history_profile.json). Then:
```bash
python run_profile.py --plan
```
If `post_today` is false or `already_posted_today` is true, stop and report that in one line.
The plan gives today's `format`, the `theme` to use (never the same as the last 2 posts) and recent headlines that
must not be repeated.

## 1. Find today's story (cap: ~10 searches, ~4 page fetches)
Read `PROFILE_RULES.md` first (especially "What to post" and "Visual first"). Then:
- `python3 tools/fetch_media.py trends IN` and web search for the **last 7 days** of Indian stock market news:
  biggest index/sector moves, results, deals, fund-raises, buybacks, IPOs open or listing this week, SEBI/RBI moves,
  global events hitting India. Business Standard and official sources (NSE, BSE, SEBI, RBI, PIB, AMFI, filings) open
  directly; Economic Times, Financial Express, Mint and Moneycontrol block Claude's crawler, so use them from search
  results and confirm numbers on a source you can open.
- Choose the story for the planned format that people are talking about now and that teaches something. If nothing
  strong fits the format this week, take the next format and say so in the report.
- Research it like an analyst: collect the numbers with dates and sources, then work out what the articles do not
  say (per share, % of market cap, vs last year, vs peers, the mechanism, what to watch next). Do the maths in code.
- Check overlap with Instagram: `curl -sS "https://graph.facebook.com/v23.0/17841472800395651/media?fields=caption,timestamp&limit=10"`
  (token added by the proxy; skip if it fails) and pick a different subject or angle.

## 2. Visuals
- Logos: `python3 tools/fetch_media.py search "<company>" logo` -> look at the candidates ->
  `python3 tools/fetch_media.py file "File:<exact title>" <name>` -> `assets/media/<name>.png`.
- 1-2 subject photos: `python3 tools/fetch_media.py search "<what the reader should picture>" photo`, compare the
  candidates, then `file "File:<title>" <name>` (free licences only). Note the credit line it prints.
- Look at every downloaded image once (right logo, current version, clear, relevant). Never a wrong logo.

## 3. Write `out/profile.json`
```json
{
  "format": "<format id from the plan>", "label": "<format label>", "theme": "<theme from the plan>",
  "headline": "max 70 chars, the carousel title on LinkedIn",
  "slides": [ 6-8 slides, mixed types from PROFILE_RULES.md: cover, stat, chart, compare, scorecard, donut,
              timeline, lesson, visual, points, end ],
  "caption": "60-120 words, per PROFILE_RULES.md, no hashtags, no disclaimer",
  "hashtags": ["3-5 words without #"],
  "alt_text": "max 250 chars describing the visuals",
  "sources": ["source names or URLs with dates"]
}
```
Image paths are relative to `linkedin-autopost/` (e.g. `assets/media/zee.png`). Every data slide has `"source"`;
every photo has `"credit"`. Highlight one key phrase per slide with `*...*`.

## 4. Preview and check (cap: 2 preview rounds)
```bash
python run_profile.py --post-file out/profile.json --dry-run
python3 -c "from PIL import Image;import glob;f=sorted(glob.glob('out/profile-*-0*.png'));im=[Image.open(x).resize((360,450)) for x in f];c=Image.new('RGB',(364*4,454*((len(im)+3)//4)),'#222');[c.paste(m,((i%4)*364,(i//4)*454)) for i,m in enumerate(im)];c.save('out/sheet.png')"
```
Look at `out/sheet.png` (one image; open a single slide only if something looks wrong): nothing cut off or
overlapping, every number matches your notes, logos and photos right, each slide understood in 3 seconds.
Re-read the caption against the hard rules. Fix and preview once more if needed.

## 5. Post and record
```bash
LINKEDIN_ACCESS_TOKEN=${LINKEDIN_ACCESS_TOKEN:-proxy-injected} python run_profile.py --post-file out/profile.json
```
It uploads the carousel (PDF document) or a single image, waits until 09:10 IST, publishes and appends the post to
`data/history_profile.json`. Then publish the log: Artifact publish with url = the log URL, file_path = the saved
log page (Artifact `read` of the URL saves it; if not, `read` path "index.html" into data/), and
`files` = {"history_profile.json": "<repo>/linkedin-autopost/data/history_profile.json"}. On a conflict, merge the
newer entries and publish once more. The token is added by the environment's network proxy for api.linkedin.com and
www.linkedin.com; never add or print it.

If `LINKEDIN_PERSON_ID` is missing, or LinkedIn refuses (401/403, "no rule allows host", expired token),
do not retry repeatedly: send the slides (SendUserFile) and the full caption so it can be posted by hand,
and say exactly what is missing.

## 6. Report
End with the format, theme, headline, sources, and a last line that is either
"Posted on LinkedIn (profile): <headline> <link>" or "LinkedIn profile post ready but NOT posted: <reason>".
