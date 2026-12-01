---
name: daily-briefing
description: Research and write today's AI briefing (balanced 10-15 minute read plus news, research, policy & safety, and business & careers briefings), save it to briefings/YYYY-MM-DD/, and rebuild the website. Use when the user asks for the daily AI briefing, or when run on a schedule.
---

# Daily AI briefing

Run from the project root (the folder containing `sources.json`, `balance.py`, `build_site.py`). Use today's date as `DATE` (YYYY-MM-DD). Cover roughly the last 24-48 hours (up to 72 on Mondays), plus anything older that is only now surfacing.

## 0. Safe to run more than once

This skill may be triggered several times a morning as a retry (the machine may have been asleep or offline). Before doing anything:
- If `briefings/DATE/.emailed` exists, reply "Already done today" and stop.
- If `briefings/DATE/.running` exists and is less than 75 minutes old (check its mtime), another run is working: reply "Another run in progress" and stop.
- Otherwise `touch briefings/DATE/.running` (create the folder first). If `briefings/DATE/daily.md` and `items.json` already exist from an earlier partial run, skip to step 5 (verify, build, email) instead of re-researching.
- If a web search or the network fails, wait a minute and retry a few times; if it still fails, stop with a short message (a later retry will pick it up) and remove `.running`.
- Step 6 creates `.emailed` itself (before sending); after it finishes, remove `.running`.

## 1. Gather candidates (wide, primary-first)

- Read `sources.json`. It is a **seed list, not a limit**. Check a good spread of it (policy orgs, lab blogs, arXiv, government sites, newsletters, startup/funding sources), AND run many open-web searches (e.g. "AI" news today, new arXiv papers, "AI bill", "AI startup raises", "AI layoffs hiring", model releases, lawsuits, safety incidents, lab announcements).
- **Prefer primary sources.** If a story comes from a paper, filing, bill text, court document, lab blog post or press release, find it and link *that*, not only the outlets covering it. Actively look for important things not yet covered by big outlets (new arXiv/lab papers, agency notices, small-startup launches). Mention secondary coverage only for added context.
- Aim for 40+ candidate items across the four categories before selecting. Record for each: title, url (primary if possible), category, whether the url is primary, one-line summary, importance 1-5.

Categories (use these exact keys):
- `news`: general AI news: models, products, industry events, public impact
- `research`: academic and lab research, papers, benchmarks, technical findings
- `policy`: policy, regulation, law, courts, geopolitics, and AI safety/governance
- `business`: companies, funding, markets, labor and careers, and **promising startups with interesting ideas**

## 2. Balance

- Run `python3 balance.py`. It shows the last 30 days' mix in daily briefings.
- **Importance leads.** Select for the daily briefing by how much each item matters. If one category has the day's biggest stories, let it dominate (even 60%+). Do not pad a quiet category with weak items.
- **Balance is over weeks.** On close calls prefer underrepresented categories. Always include at least one item per category if anything non-trivial exists. Always include something from a primary source that the mainstream press has not yet covered, if you found one.

## 3. Write the briefings

Write these files into `briefings/DATE/`:

| file | length | content |
|---|---|---|
| `daily.md` | ~2,500-3,500 words (10-15 min read) | balanced overall briefing |
| `news.md`, `research.md`, `policy.md`, `business.md` | ~1,500-2,500 words each | deeper single-area briefing, using the full candidate pool for that category (more items, more detail, more primary sources) |

Format for every file (markdown):
- `# Title` first line, then one italic line with the date.
- Start with **"The short version"**: 3-5 bullets.
- Then sections. In `daily.md`, order sections by the day's importance, with short headings by category. In category files, organize by theme.
- For each item: what happened, why it matters, one line on uncertainty or what to watch. No hype; flag when claims are only from a press release or a preprint (not peer-reviewed).
- **Write for a smart reader who does not follow AI closely** (think: a curious college student in another major). Readability is as important as accuracy:
  - **Define jargon on first use**, in a few plain words, in the same sentence or right after (e.g. "pretraining loss, a score of how well a model predicts text; lower is better"). This covers technical terms (loss, RLHF, inference, agents, benchmarks, open-weight, compute, alignment, red-teaming), policy terms (entity list, preemption, export controls, rulemaking), and business terms (key-man risk, down round, ARR). If unsure whether a term is common, define it. Never assume the reader knows a company, lab, bill, agency or person: give a short descriptor on first mention ("METR, a nonprofit that tests AI models for dangerous abilities").
  - **Plain, concrete language.** Short sentences (aim for ~20 words), one idea each. Prefer everyday words and active voice. Avoid stacked numbers and acronyms; use at most 2-3 figures per paragraph and say what each means ("about 7x faster" -> "about seven times faster than before").
  - **Lead each item with the takeaway in one plain sentence**, then the details and why it matters. Explain the "so what" for an ordinary person, not just insiders.
  - Use bold sparingly, short paragraphs (2-4 sentences), and no more than one idea per bullet in "The short version".
  - Before saving, reread each briefing as that outsider: if a sentence needs prior knowledge, rewrite or define it.
- **Every factual claim gets an inline markdown link** to the source `[like this](https://...)`. Link primary sources where possible. Never invent URLs or details: only link pages you actually opened or saw in search results, and only state what those sources say. If you could not verify something, say so or leave it out.
- End `daily.md` with **"Also worth a look"**: 3-6 one-line links to items that did not make the cut, and **"Missed something?"** note of which categories were quiet today.
- Don't pad to hit a word count; shorter on slow days is fine, but keep `daily.md` at least ~2,000 words unless news truly is thin.

## 4. Save the record

Write `briefings/DATE/items.json`: a list of every item used in any briefing:

```json
[{"title": "...", "url": "...", "category": "policy", "primary": true, "in_daily": true}]
```

`in_daily` is true only for items that appear in `daily.md` (this drives balance tracking).

## 5. Verify and publish

1. Extract all URLs from the new files and check them (e.g. `curl -sIL -o /dev/null -w "%{http_code}" URL`, retrying with GET if HEAD is blocked). Fix or remove any link that 404s or that you can't justify. Sites that block bots (403/429) are okay if you saw them in search results.
2. Run `python3 build_site.py`, which rebuilds `site/` (home page, archive, one page per day with tabs).
3. Reply with a 3-line summary: date, the top story, and any categories that were thin. Do not paste the briefing.

## 6. Email it

`build_site.py` also writes `briefings/DATE/email.html` (the daily briefing, inline-styled). To send it, follow this exact order so a briefing is never emailed twice, even if several runs overlap:

1. **Claim the send first.** Run: `cd /Users/charlieprice/ai-briefing && (set -o noclobber; echo "$(date -u +%FT%TZ)" > briefings/DATE/.emailed) 2>/dev/null && echo CLAIMED || echo ALREADY`. If it prints `ALREADY`, someone else already sent (or is sending) it: **do not send**; just report "Already emailed" and stop. Never delete `.emailed` to get around this.
2. Only if `CLAIMED`: send with the Gmail connector's `send_message` tool: `to` = the address(es) in `email_to.txt` (one per line; if the file or Gmail tool is missing, `rm briefings/DATE/.emailed` and skip silently), `subject` = "AI Daily Briefing: " plus the date (e.g. "Friday, November 27"), `htmlBody` = the full contents of `email.html`, `includeSignature` false. Send exactly one email, only to addresses in `email_to.txt`.
3. If `send_message` returns an error (not success), `rm briefings/DATE/.emailed` so a later run can retry, and say so in your summary. If it succeeds, leave `.emailed` in place and remove `.running`.
