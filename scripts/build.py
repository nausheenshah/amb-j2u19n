#!/usr/bin/env python3
"""Build the briefing site from briefings/*.md into site/ (standard library only).

Usage:
  python3 scripts/build.py                 # build everything into site/
  python3 scripts/build.py --check         # validate today's briefing, print word count
  python3 scripts/build.py --ensure-today  # if today's briefing is missing, latest.html says so

Briefing file format (briefings/YYYY-MM-DD.md):
  # Title line
  Paragraphs separated by blank lines.
  ## Section heading
  ...
  ## Sources
  - Outlet: headline | https://link
A file whose first line starts with "# FAILED:" is a failure notice.
"""
import datetime as dt
import html
import json
import pathlib
import re
import sys
from email.utils import format_datetime
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "briefings"
OUT = ROOT / "site"
CONFIG = json.loads((ROOT / "config.json").read_text())
TZ = ZoneInfo(CONFIG.get("timezone", "Asia/Dubai"))
BASE = CONFIG["site_url"].rstrip("/")
FEED_ITEMS = 30

CSS = """body{font-family:-apple-system,Georgia,serif;max-width:680px;margin:0 auto;padding:24px 20px 80px;line-height:1.6;color:#1d1d1f;background:#fff;font-size:19px}
h1{font-size:1.6em;line-height:1.25}h2{font-size:1.2em;margin-top:2em}
.meta{color:#6e6e73;font-size:.85em}.sources{font-size:.8em;color:#444}
.sources a{color:#0066cc;word-break:break-word}nav{font-size:.85em;margin-top:3em}
@media (prefers-color-scheme:dark){body{background:#111;color:#eee}.sources{color:#bbb}.sources a{color:#4da3ff}}"""


def today():
    return dt.datetime.now(TZ).date()


def parse(text):
    """Return (title, body_html, sources_html, failed)."""
    lines = text.strip().splitlines()
    if not lines or not lines[0].startswith("# "):
        raise ValueError("briefing must start with '# Title'")
    title = lines[0][2:].strip()
    failed = title.startswith("FAILED:")
    body, sources, para, in_sources = [], [], [], False

    def flush():
        if para:
            body.append("<p>" + html.escape(" ".join(para)) + "</p>")
            para.clear()

    for raw in lines[1:]:
        line = raw.strip()
        if in_sources:
            if line.startswith("- "):
                item = line[2:]
                label, _, url = item.rpartition("|")
                url = url.strip()
                if label and url.startswith("http"):
                    sources.append('<li>%s <a href="%s">%s</a></li>' % (
                        html.escape(label.strip()), html.escape(url, quote=True), html.escape(url)))
                else:
                    sources.append("<li>%s</li>" % html.escape(item))
            continue
        if line.startswith("## "):
            flush()
            heading = line[3:].strip()
            if heading.lower() == "sources":
                in_sources = True
            else:
                body.append("<h2>%s</h2>" % html.escape(heading))
        elif line == "":
            flush()
        else:
            para.append(line)
    flush()
    src_html = ""
    if sources:
        src_html = ('<section class="sources"><h2>Sources</h2><ul>%s</ul></section>' % "".join(sources))
    return title, "\n".join(body), src_html, failed


def page(title, date_str, inner, extra_nav=""):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="apple-mobile-web-app-title" content="AI Briefing">
<title>{html.escape(title)}</title>
<link rel="alternate" type="application/rss+xml" title="AI Morning Briefing" href="{BASE}/feed.xml">
<style>{CSS}</style></head>
<body><article>
{inner}
</article>
<nav><a href="{BASE}/archive.html">Archive of past briefings</a>{extra_nav}</nav></body></html>
"""


def article(title, date_str, body, sources):
    return (f"<header><h1>{html.escape(title)}</h1>"
            f'</header>\n{body}\n{sources}')


def build(ensure_today=False):
    OUT.mkdir(exist_ok=True)
    files = sorted(SRC.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].md"), reverse=True)
    entries = []
    for f in files:
        date_str = f.stem
        title, body, sources, failed = parse(f.read_text(encoding="utf-8"))
        art = article(title, date_str, body, sources)
        (OUT / f"{date_str}.html").write_text(page(title, date_str, art), encoding="utf-8")
        entries.append((date_str, title, body, art, failed))

    t = today().isoformat()
    have_today = any(e[0] == t for e in entries)
    if ensure_today and not have_today:
        title = f"Today's briefing failed: the scheduled run did not publish by 8 AM ({t})"
        msg = ("<p>Today's briefing failed. The scheduled run did not publish a briefing this morning. "
               "It may still arrive later. Yesterday's briefing is in the archive.</p>")
        latest = page(title, t, article(title, t, msg, ""))
    elif entries:
        d, title, _, art, _ = entries[0]
        latest = page(title, d, art)
    else:
        latest = page("No briefing yet", t, "<h1>No briefing yet</h1>")
    (OUT / "latest.html").write_text(latest, encoding="utf-8")
    (OUT / "index.html").write_text(latest, encoding="utf-8")

    links = "".join(f'<li><a href="{BASE}/{d}.html">{html.escape(ti)}</a></li>' for d, ti, *_ in entries)
    (OUT / "archive.html").write_text(
        page("Archive", t, f"<h1>Archive</h1><ul>{links}</ul>"), encoding="utf-8")

    items = []
    for d, title, body, art, failed in [e for e in entries if not e[4]][:FEED_ITEMS]:
        pub = dt.datetime.combine(dt.date.fromisoformat(d), dt.time(7, 15), TZ)
        url = f"{BASE}/{d}.html"
        items.append(f"""<item><title>{html.escape(title)}</title><link>{url}</link>
<guid isPermaLink="true">{url}</guid><pubDate>{format_datetime(pub)}</pubDate>
<description>{html.escape(title)}</description>
<content:encoded><![CDATA[{art.replace("]]>", "]]&gt;")}]]></content:encoded></item>""")
    now = format_datetime(dt.datetime.now(TZ))
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:atom="http://www.w3.org/2005/Atom">
<channel><title>AI Morning Briefing</title><link>{BASE}/latest.html</link>
<atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>
<description>Daily spoken-style AI news briefing</description><language>en</language>
<lastBuildDate>{now}</lastBuildDate>
{chr(10).join(items)}
</channel></rss>
"""
    (OUT / "feed.xml").write_text(feed, encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    (OUT / ".nojekyll").write_text("")
    print(f"built {len(entries)} briefing(s) into {OUT}")


def check():
    f = SRC / f"{today().isoformat()}.md"
    if not f.exists():
        sys.exit(f"missing {f}")
    title, body, sources, failed = parse(f.read_text(encoding="utf-8"))
    plain = html.unescape(re.sub(r"<[^>]+>", " ", body))
    words = len(plain.split())
    problems = []
    if "http" in body or "www." in body:
        problems.append("URL found in spoken body")
    if re.search(r"[|*#•→$%&]|[\U0001F300-\U0001FAFF]", plain):
        problems.append("symbol/emoji/markdown found in spoken body")
    if not failed and not sources:
        problems.append("no Sources section")
    print(f"{f.name}: {words} spoken words, {len(re.findall('<h2>', body))} sections")
    for p in problems:
        print("PROBLEM:", p)
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        build(ensure_today="--ensure-today" in sys.argv)
