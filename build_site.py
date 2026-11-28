#!/usr/bin/env python3
"""Build the static site in site/ from briefings/*/*.md. No dependencies (Python 3.8+).
Open site/index.html in a browser, or run: python3 -m http.server -d site 8000"""
import html, re, pathlib, shutil, datetime

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "site"
TABS = [("daily", "Daily briefing"), ("news", "News"), ("research", "Research"),
        ("policy", "Policy & Safety"), ("business", "Business & Careers")]

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
               lambda m: f'<a href="{html.escape(m.group(2), quote=True)}" target="_blank" rel="noopener">{m.group(1)}</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*([^*]+)\*(?!\w)", r"<em>\1</em>", s)
    return s

def md(text):
    out, para, lst = [], [], None
    def flush():
        nonlocal para, lst
        if para: out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
        if lst: out.append(f"</{lst}>"); lst = None
    for line in text.splitlines():
        t = line.strip()
        m = re.match(r"(#{1,4})\s+(.*)", t)
        li = re.match(r"([-*]|\d+\.)\s+(.*)", t)
        if not t: flush()
        elif m:
            flush(); n = len(m.group(1)); out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
        elif t in ("---", "***"): flush(); out.append("<hr>")
        elif li:
            kind = "ol" if li.group(1)[0].isdigit() else "ul"
            if lst != kind:
                if lst: out.append(f"</{lst}>")
                if para: out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
                out.append(f"<{kind}>"); lst = kind
            out.append(f"<li>{inline(li.group(2))}</li>")
        else:
            if lst: out.append(f"</{lst}>"); lst = None
            para.append(t)
    flush()
    return "\n".join(out)

CSS = """
:root{--bg:#faf8f4;--fg:#1d1d1f;--mut:#6b6b70;--acc:#1f4e79;--card:#fff;--line:#e4e0d8}
@media(prefers-color-scheme:dark){:root{--bg:#161618;--fg:#ececee;--mut:#9a9aa2;--acc:#8ab4e8;--card:#1f1f23;--line:#333338}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.65 Georgia,'Source Serif 4',serif}
header,main{max-width:720px;margin:0 auto;padding:0 16px}header{padding-top:28px}
.brand{font:600 14px/1 system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--mut)}
.brand a{color:inherit;text-decoration:none}.nav{float:right;font:14px system-ui}.nav a{color:var(--acc);margin-left:14px}
.tabs{display:flex;flex-wrap:wrap;gap:6px;margin:18px 0;font:500 14px system-ui,sans-serif}
.tabs button{background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:999px;padding:7px 14px;cursor:pointer}
.tabs button[aria-selected=true]{background:var(--acc);color:var(--bg);border-color:var(--acc)}
article{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 24px 24px;margin-bottom:48px}
article[hidden]{display:none}h1{font-size:30px;line-height:1.2;margin:.8em 0 .2em}h2{font-size:22px;margin:1.6em 0 .3em}h3{font-size:18px}
a{color:var(--acc)}em{color:var(--mut)}.rt{font:13px system-ui;color:var(--mut)}hr{border:0;border-top:1px solid var(--line)}
ul.days{list-style:none;padding:0;font-family:system-ui}ul.days li{padding:12px 0;border-bottom:1px solid var(--line)}
@media(max-width:600px){article{padding:4px 16px 16px}body{font-size:16px}}
"""

def page(title, body, js=""):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{CSS}</style></head><body><header><div class="nav"><a href="index.html">Today</a><a href="archive.html">Archive</a></div>
<div class="brand"><a href="index.html">AI Daily Briefing</a></div></header><main>{body}</main>{js}</body></html>"""

JS = """<script>
const tabs=[...document.querySelectorAll('.tabs button')],arts=[...document.querySelectorAll('article')];
function show(k){tabs.forEach(b=>b.setAttribute('aria-selected',b.dataset.k===k));arts.forEach(a=>a.hidden=a.id!==k);
try{history.replaceState(null,'','#'+k)}catch(e){}}
tabs.forEach(b=>b.onclick=()=>show(b.dataset.k));
const h=location.hash.slice(1);show(tabs.some(b=>b.dataset.k===h)?h:tabs[0].dataset.k);
</script>"""

def day_page(d):
    present = [(k, l) for k, l in TABS if (d / f"{k}.md").exists()]
    if not present: return None
    btn = "".join(f'<button data-k="{k}" aria-selected="false">{l}</button>' for k, l in present)
    arts = ""
    for k, _ in present:
        text = (d / f"{k}.md").read_text()
        mins = max(1, round(len(text.split()) / 230))
        body = md(text)
        body = body.replace("</h1>", f'</h1>', 1)
        arts += f'<article id="{k}" hidden>{body}<p class="rt">{mins} min read</p></article>'
    return page(f"AI Briefing {d.name}", f'<div class="tabs" role="tablist">{btn}</div>{arts}', JS)

def email_html(d):
    """Self-contained, inline-styled HTML of the daily briefing for emailing."""
    f = d / "daily.md"
    if not f.exists(): return None
    body = md(f.read_text())
    for tag, st in [("h1", "font-size:26px;margin:0 0 4px"), ("h2", "font-size:20px;margin:28px 0 6px;color:#1f4e79"),
                    ("h3", "font-size:17px"), ("p", "margin:0 0 14px"), ("li", "margin-bottom:8px"), ("a", "color:#1f4e79")]:
        body = re.sub(rf"<{tag}(?=[ >])", f'<{tag} style="{st}"', body)
    return ('<div style="max-width:680px;margin:0 auto;font:16px/1.6 Georgia,serif;color:#1d1d1f">' + body +
            '<p style="font:13px system-ui;color:#6b6b70">Category briefings (News, Research, Policy &amp; Safety, Business &amp; Careers) are on your local briefing site.</p></div>')

def main():
    (OUT / "day").mkdir(parents=True, exist_ok=True)
    days = sorted([p for p in (ROOT / "briefings").iterdir() if p.is_dir()], reverse=True)
    built = []
    for d in days:
        h = day_page(d)
        if h:
            h = h.replace('href="index.html"', 'href="../index.html"').replace('href="archive.html"', 'href="../archive.html"')
            (OUT / "day" / f"{d.name}.html").write_text(h); built.append(d)
            e = email_html(d)
            if e: (d / "email.html").write_text(e)
    if built:
        (OUT / "index.html").write_text(day_page(built[0]))
    rows = ""
    for d in built:
        try: label = datetime.date.fromisoformat(d.name).strftime("%A, %B %-d, %Y")
        except ValueError: label = d.name
        first = (d / "daily.md").read_text().splitlines()[0].lstrip("# ") if (d / "daily.md").exists() else ""
        rows += f'<li><a href="day/{d.name}.html">{label}</a><br><span class="rt">{html.escape(first)}</span></li>'
    (OUT / "archive.html").write_text(page("Archive", f"<h1>Archive</h1><ul class='days'>{rows or '<li>No briefings yet.</li>'}</ul>"))
    if not built:
        (OUT / "index.html").write_text(page("AI Daily Briefing", "<h1>No briefings yet</h1><p>Run the daily-briefing skill to generate the first one.</p>"))
    print(f"Built {len(built)} day(s) -> {OUT}/index.html")

main()
