#!/usr/bin/env python3
"""Turn one week's drafts into site pages, then rebuild and test the worker.

Usage:
    python3 tools/publish_week.py drafts/2026-12-11/week.json

week.json:
{
  "date": "2026-12-11",
  "posts": [                      # exactly 4, in this category order
    {"cat": "盤後整理", "slug": "2026-12-11-market-wrap",
     "title": "...", "desc": "...(meta description, <=80 字)",
     "sub": "...(副標，一句話)", "card": "...(首頁卡片摘要，一兩句)",
     "read": 7, "body_file": "wrap.html",
     "sources": ["臺灣證券交易所：...", "..."]},
    {"cat": "產業研究", ...}, {"cat": "財報解讀", ...}, {"cat": "投資觀念", ...}
  ]
}
body_file is relative to week.json and holds the article body HTML only
(the part inside <article class="doc">, without sources / disclaimer /
其他筆記 — the template adds those).

What it does:
  1. renders site/posts/<slug>/index.html from templates/article.html
  2. adds the 4 posts to the top of each category on /posts/ (archive)
  3. replaces the homepage 最新筆記 block with the 4 new cards
  4. runs build.py and node test.mjs
"""
import datetime
import html
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
CATS = {"盤後整理": "wrap", "產業研究": "industry", "財報解讀": "earnings", "投資觀念": "concept"}
REQUIRED = ["cat", "slug", "title", "desc", "sub", "card", "read", "body_file", "sources"]
BANNED = ["總而言之", "綜上所述", "值得注意的是", "讓我們一起", "在這個瞬息萬變", "不僅如此", "首先，", "其次，", "最後，"]


def fail(msg):
    sys.exit(f"ERROR: {msg}")


def main():
    if len(sys.argv) != 2:
        fail(__doc__)
    spec_path = pathlib.Path(sys.argv[1]).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    d = datetime.date.fromisoformat(spec["date"])
    date_iso, date_zh, date_dot = d.isoformat(), f"{d.year} 年 {d.month} 月 {d.day} 日", d.strftime("%Y.%m.%d")
    posts = spec["posts"]
    if [p.get("cat") for p in posts] != list(CATS):
        fail(f"posts must be exactly these 4 categories in order: {list(CATS)}")

    tpl = (ROOT / "templates" / "article.html").read_text(encoding="utf-8")
    warnings = []
    for p in posts:
        for k in REQUIRED:
            if not p.get(k):
                fail(f"{p.get('slug', '?')}: missing field {k}")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", p["slug"]):
            fail(f"bad slug {p['slug']!r} (lowercase letters, digits, hyphens)")
        out = SITE / "posts" / p["slug"] / "index.html"
        if out.exists() and not spec.get("overwrite"):
            fail(f"{out} already exists (set \"overwrite\": true to replace)")
        body = (spec_path.parent / p["body_file"]).read_text(encoding="utf-8").strip()
        if "<figure" not in body:
            fail(f"{p['slug']}: body has no chart (<figure class=\"fig\">)")
        if body.count("<figure") < 2:
            warnings.append(f"{p['slug']}: only one chart")
        for w in BANNED:
            if w in body:
                warnings.append(f"{p['slug']}: contains stock phrase 「{w}」 — rewrite it")
        others = "".join(
            f'<a href="/posts/{q["slug"]}/"><small>{q["cat"]}</small>{html.escape(q["title"])}</a>'
            for q in posts if q is not p)
        page = tpl
        for k, v in {
            "TITLE": html.escape(p["title"]), "DESC": html.escape(p["desc"]), "SLUG": p["slug"],
            "DATE_ZH": date_zh, "DATE": date_iso, "CAT": p["cat"], "SUB": p["sub"], "READ": str(p["read"]),
            "SOURCES": "".join(f"<li>{s}</li>" for s in p["sources"]), "OTHERS": others, "BODY": body,
        }.items():
            page = page.replace("{{" + k + "}}", v)
        if "{{" in page:
            fail(f"{p['slug']}: unfilled placeholder left in page")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)}")

    # archive: newest first under each category marker
    arc_path = SITE / "posts" / "index.html"
    arc = arc_path.read_text(encoding="utf-8")
    for p in posts:
        marker = f"<!--NEW-{CATS[p['cat']]}-->\n"
        if marker not in arc:
            fail(f"archive marker {marker!r} missing")
        if f'href="/posts/{p["slug"]}/"' in arc:
            continue
        li = f'<li><a href="/posts/{p["slug"]}/">{html.escape(p["title"])}</a> <span class="post-meta">{date_dot}</span></li>\n'
        arc = arc.replace(marker, marker + li, 1)
    arc_path.write_text(arc, encoding="utf-8")

    # homepage: replace the latest-posts block
    home_path = SITE / "index.html"
    home = home_path.read_text(encoding="utf-8")
    cards = "".join(
        f'<a class="post" href="/posts/{p["slug"]}/">\n'
        f'<div class="meta"><span class="chip">{p["cat"]}</span><span class="mono">{date_dot}</span></div>\n'
        f'<h3>{html.escape(p["title"])}</h3>\n<p>{p["card"]}</p>\n'
        f'<span class="read">閱讀筆記 →</span>\n</a>\n'
        for p in posts)
    new_home, n = re.subn(r"<!--LATEST-->.*?<!--/LATEST-->", lambda m: "<!--LATEST-->" + cards + "<!--/LATEST-->",
                          home, count=1, flags=re.S)
    if n != 1:
        fail("homepage <!--LATEST--> markers not found")
    home_path.write_text(new_home, encoding="utf-8")
    print("updated site/posts/index.html and site/index.html")

    subprocess.run([sys.executable, str(ROOT / "build.py")], check=True)
    subprocess.run(["node", str(ROOT / "test.mjs")], check=True)
    for w in warnings:
        print("WARNING:", w)
    print("\nNext: git add -A && git commit && git push, then check the live hashes:")
    for p in posts:
        print(f"  https://taigunotes.com/__hash?p=/posts/{p['slug']}/index.html")


if __name__ == "__main__":
    main()
