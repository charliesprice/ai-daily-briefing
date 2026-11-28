# AI Daily Briefing

A daily AI briefing that runs on your own machine with Claude Code. Each morning it researches the web (a seed list in `sources.json` plus open search, preferring primary sources like papers, filings and bills), then writes:

- a balanced **Daily briefing** (10-15 min read), weighted by what matters that day, with a rolling 30-day balance check across News, Research, Policy & Safety, and Business & Careers
- a deeper briefing for each of those four areas

Every claim has an inline link. Briefings are saved in `briefings/YYYY-MM-DD/` and rendered to a static site in `site/` (today's page plus an archive).

## Use it
1. Install [Claude Code](https://claude.com/claude-code) and open this folder.
2. Run the skill: `/daily-briefing` (or schedule it daily, e.g. with a Claude Code scheduled task).
3. Read it: open `site/index.html`, or `python3 -m http.server -d site 8000`.

Edit `sources.json` to add or remove seed sources. Requires Python 3.8+, no packages. It runs on your own Claude plan; no API key needed.

## Email delivery (optional)
Connect the Gmail connector in Claude, then create `email_to.txt` with one address per line. The last step of each run emails the daily briefing to those addresses. `email_to.txt` is gitignored.

## Scheduling
Create a Claude Code scheduled task whose prompt tells Claude to follow `.claude/skills/daily-briefing/SKILL.md`, with a cron like `0,30 7-8 * * *`. The skill is safe to run repeatedly, so extra firings act as retries if the machine was asleep or offline.
