#!/usr/bin/env python3
"""Rolling category tally of recent briefings, so selection can stay balanced over weeks.
Usage: python3 balance.py [days=30]   (reads briefings/*/items.json)"""
import json, sys, datetime, pathlib
CATS = ["news", "research", "policy", "business"]
days = int(sys.argv[1]) if len(sys.argv) > 1 else 30
root = pathlib.Path(__file__).parent / "briefings"
cut = datetime.date.today() - datetime.timedelta(days=days)
tally = {c: 0 for c in CATS}
for d in sorted(root.glob("*/items.json")):
    try:
        if datetime.date.fromisoformat(d.parent.name) < cut: continue
        for it in json.loads(d.read_text()):
            if it.get("in_daily") and it.get("category") in tally: tally[it["category"]] += 1
    except Exception: pass
total = sum(tally.values()) or 1
print(f"Daily-briefing items by category, last {days} days (target ~25% each over time):")
for c in CATS:
    print(f"  {c:9s} {tally[c]:4d}  {100*tally[c]/total:4.0f}%")
under = [c for c in CATS if tally[c]/total < 0.18] if sum(tally.values()) else []
print("Underrepresented (lean toward on ties):", ", ".join(under) or "none")
