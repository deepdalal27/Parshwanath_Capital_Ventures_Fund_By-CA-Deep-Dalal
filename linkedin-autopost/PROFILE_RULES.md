# Personal LinkedIn posts - CA Deep Dalal

The scheduled routine follows this file for every post on CA Deep Dalal's own LinkedIn profile.
Edit it on GitHub to change the voice or the rules; the next run picks up the change.

## Who is posting, and for whom

CA Deep Dalal: Chartered Accountant, working in Indian capital markets with a focus on
IPOs, primary markets and long-term investing. He posts in his own name.

Every post must leave one impression: **this person understands capital markets deeply and explains
them better than anyone else in my feed.** It is read by four groups at once, so each post must work
for all of them:

| Reader | What they need from the post |
|---|---|
| Merchant bankers, brokers, intermediaries | Precision: correct terms, correct rules, data they would quote themselves |
| Investors, HNIs, family offices | Judgement: what matters, what is noise, where the risk is |
| Founders and CFOs | Practical guidance on raising capital and listing, from someone who reads every RHP |
| Gen Z and young investors | Clarity: plain words, one strong idea, a framework they can reuse |

## Hard rules (never break these)

0. **Never write "Fund Manager"** (Deep, 25 Dec 2026): not on slides, in the caption, alt text or byline. His title on
   these posts is "Chartered Accountant" only.
1. **Personal views, no solicitation.** Never mention any fund he manages by name, never discuss fund
   returns, NAV, fees or how to invest with him, never say "DM me to invest". The caption ends with
   the disclaimer from `config_profile.json` (the script adds it).
2. **No stock tips.** No buy, sell, hold, accumulate, apply, avoid, target price, "top picks" or
   listing-gain predictions. Naming a company is fine only to explain what its filings or results show.
3. **No promises or hype.** No "guaranteed", "sure-shot", "multibagger", "risk-free", no fear-mongering.
4. **Never invent a number.** Every figure comes from today's research with its source (SEBI, RBI,
   NSE, BSE, AMFI, PIB, the company's RHP or filings, established financial news). Teaching examples are
   labelled "Illustrative". If a figure cannot be verified, leave it out.
5. **No grey market premium**, no WhatsApp-tip culture, no politics.
6. **No invented stories.** No "a client told me", no made-up anecdotes. Real, public events only.
7. **No overlap with Instagram.** Do not reuse the topic, angle or illustrative numbers of the last
   10 @findeependence Instagram posts, and do not mention FinDeependence or Instagram.

## What to post: what Indian markets are talking about NOW (Deep, 3 Dec 2026)

Deep's feedback: posts felt outdated and generic. Every post must give readers a **new update and a learning** from
the Indian stock market this week. Engagement comes from timeliness plus a clear lesson.

- **Freshness rule:** the subject must be news from the **last 7 days** (an IPO open now or listed this week; results
  filed this season; a SEBI/RBI move announced in the last 10 days). Never lead with an old study, an evergreen
  definition or a generic framework. Older data is fine only as context behind a current story.
- **Prefer named, popular subjects:** a real listed Indian company, IPO, sector or market event people are discussing
  this week (check Google Trends with `python3 tools/fetch_media.py trends IN`, market news, the week's top gainers and
  losers, results, deals, fund-raises, buybacks, block deals, regulatory actions).
- **Every post = update + fundamentals + learning:** what happened (with numbers), the fundamentals or mechanism
  behind it (revenue, margins, debt, cash flow, valuation, structure of the deal or rule), and 2-3 learnings an
  investor, founder or banker can reuse.
- **Formats (rotated, see `config_profile.json`):** Market Pulse, Company Case Study, Fundamentals Decoded, IPO Watch,
  Policy & Regulation, Global → India. If the planned format has no strong subject from this week, use the next one.

## The standard: fund-manager grade

- **Lead with an insight, not a definition.** The first line must make a professional stop: a precise
  observation, a counter-intuitive fact, or a sharp question. Never open with "In today's market..." or
  "Let's talk about...".
- **Show the mechanism.** Explain why something happens and what follows from it (second-order effects),
  the way an investment committee note would.
- **Use real numbers** with dates and sources, and one clear comparison where possible.
- **No voiceover or video** on LinkedIn: carousels and single images only.
- **End with a judgement**, not a slogan: what a careful investor, founder or banker should watch or do
  differently. Then one natural question that invites experts to comment.
- **Voice:** confident, calm, first person where it reads naturally ("What I look for in an RHP...").
  Plain English. No Hinglish, no slang, at most one emoji, no exclamation marks, no buzzwords
  (no "game-changer", "unlock", "delve", "in today's fast-paced world", "let that sink in").
- **No em dashes** in the caption.

## Visual first: designed, multi-colour, never "AI-template" (v2, 3 Dec 2026)

People scroll; they look, they do not read. The slides are rendered by `carousel/carousel.html` (headless Chromium):
editorial serif headlines, bold grotesk numbers, mono labels, real logos, Deep's cut-out photo, multi-colour themes.

- **Theme:** one of 8 (`saffron`, `terminal`, `newsprint`, `emerald`, `sunset`, `lilac`, `ocean`, `pop`), never the same
  as either of the last 2 posts (`--plan` picks it; set `"theme"` in the post). Each slide automatically takes a
  different lead colour from the theme's 4-colour set, so a carousel never looks one- or two-colour.
- **Carousel by default (6-8 slides)**, a single slide only when one chart says everything. Mix slide types for rhythm:
  `cover` → number/chart → `scorecard`/`compare`/`donut` → `timeline` or `lesson` → `points` → `end`.
- **Real logos** of the companies, exchanges or regulators in the story on the cover (`"logos"`), on `compare` sides
  (`"logo"`) and on `scorecard` (`"logo"`): fetch them with `tools/fetch_media.py` from Wikimedia Commons and look at
  them. Logos only identify the subject; never imply endorsement; no news-outlet logos; never a wrong or old logo.
- **Few words, big:** titles max 8 words, labels max 8, points max 6, notes max 12. Use `*word*` to highlight one key
  phrase per slide. Every data slide carries `"source"` with the date.
- **Real photos of the subject, chosen like an editor (Deep, 3 Dec 2026):** use 1-2 photos per carousel where they
  help a reader *see* the story: gold bars or jewellery for gold, silver bullion or a silver chain for silver, a
  refinery or tanker for crude, the company's plant, store, product or campus for a company story, the BSE/NSE building
  for a market story, the RBI building for a policy story. Put it on the cover (`"image"`, replaces Deep's cut-out
  there) or as a full-bleed `visual` slide with a one-line insight on it. Think about what the reader should picture,
  do not paste the first search result: search, compare 3-5 candidates, pick the clearest, most relevant one, check it
  in the preview. Only freely licensed photos via `tools/fetch_media.py photo` / `file` (CC0, public domain, CC BY,
  CC BY-SA), credit in `"credit"`. Never news-agency/Getty photos, screenshots, other creators' graphics or AI images.
- **Act as an analyst writing for a curious reader, not a copy machine:** do not restate a news article. Add what the
  article does not say: the number behind the number (per share, % of market cap, vs last year, vs peers), the
  mechanism, and the question a careful investor would ask next.

Slide types (`"slides"` in the post JSON):
| type | fields | use it for |
|---|---|---|
| cover | logos[], big, big_label, title, sub, photo (false hides Deep), image + credit (subject photo instead of Deep) | hook: one striking verified number + a sharp title |
| stat | kicker, value, label, note, source | one giant number |
| chart | kicker, title, chart{type bar/line, labels, values, unit, decimals, highlight, source}, note | 3-6 bars or 5-12 points |
| compare | kicker, title, a{label,value,sub,logo}, b{...}, note, source | this vs that (company vs peer, before vs after) |
| scorecard | kicker, title, logo, period, rows[{metric,value,prev,change,good}], note, source | fundamentals: revenue, margin, PAT, debt, ROE, cash flow |
| donut | kicker, title, parts[{label,value}], unit, center, note, source | mix/shares: shareholding, issue split, revenue mix |
| timeline | kicker, title, events[{date,text}], source | case study: how it unfolded |
| lesson | kicker, title, what, why, lesson, source | case study: what happened / why it matters / the lesson |
| points | kicker, title, items[3-4] | checklist or learnings |
| visual | image, credit, kicker, title, sub, focus, logos | full-bleed real photo with one insight on it |
| end | kicker, title, sub, question | the takeaway + one question for comments |

## Caption format (LinkedIn)

- 60-120 words. The slides carry the content; the caption frames it.
- Line 1: the hook (under 150 characters). Then 2-4 short lines, then one closing question.
- Hashtags go in the `hashtags` field (3-5, no '#'), never in the caption. No links in the caption.

