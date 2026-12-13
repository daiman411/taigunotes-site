#!/usr/bin/env python3
"""Publish one daily pre-market report.

Usage (from repo root):
    python3 tools/publish_daily.py drafts/daily/YYYY-MM-DD

Run tools/daily_report.py first; it writes these into the folder:
    meta.json   {"date": "YYYY-MM-DD", "title": "...", "desc": "...", "sub": "...", "card": "..."}
    body.html   the public report body (a <div class="dash">…</div>)
    sources.json  ["source 1", "source 2", ...]

It renders site/daily/<date>/index.html from templates/daily.html, adds the
report to the top of site/daily/index.html (<!--NEW-DAILY--> marker), replaces
the homepage <!--DAILY-->…<!--/DAILY--> card, then runs build.py and test.mjs.
Public pages must never contain per-stock forecasts or buy/sell instructions.
"""
import html, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
WEEK = "一二三四五六日"
BANNED = ["今日預測", "盤中操作紀律", "曝險上限", "% 現金", "嚴禁", "買進", "賣出建議", "目標價", "加碼", "減碼"]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    d = (ROOT / sys.argv[1]).resolve()
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    body = (d / "body.html").read_text(encoding="utf-8")
    sources = json.loads((d / "sources.json").read_text(encoding="utf-8"))
    date = meta["date"]
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", date), date
    for w in BANNED:
        if w in body:
            sys.exit(f"ERROR: public body contains a forbidden phrase: {w}")

    import datetime as dt
    dd = dt.date.fromisoformat(date)
    date_zh = f"{dd.year}/{dd.month}/{dd.day}（{WEEK[dd.weekday()]}）"
    E = html.escape
    page = (ROOT / "templates/daily.html").read_text(encoding="utf-8")
    rep = {"{{TITLE}}": E(meta["title"]), "{{DESC}}": E(meta["desc"]), "{{SUB}}": E(meta["sub"]),
           "{{DATE}}": date, "{{DATE_ZH}}": date_zh, "{{BODY}}": body,
           "{{SOURCES}}": "".join(f"<li>{E(s)}</li>" for s in sources)}
    for k, v in rep.items():
        page = page.replace(k, v)
    assert "{{" not in page, "unfilled placeholder"
    out = ROOT / "site/daily" / date / "index.html"
    if out.exists() and not meta.get("overwrite"):
        sys.exit(f"ERROR: {out} exists (set \"overwrite\": true to replace)")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")

    # archive list
    idx_p = ROOT / "site/daily/index.html"
    idx = idx_p.read_text(encoding="utf-8")
    href = f"/daily/{date}/"
    if href not in idx:
        item = (f'<a class="daily-item" href="{href}"><div><h3>{E(meta["title"])}</h3>'
                f'<p>{E(meta["card"])}</p></div><span class="go">{date_zh} →</span></a>\n')
        idx = idx.replace("<!--NEW-DAILY-->\n", "<!--NEW-DAILY-->\n" + item, 1)
        idx_p.write_text(idx, encoding="utf-8")

    # homepage card
    home_p = ROOT / "site/index.html"
    home = home_p.read_text(encoding="utf-8")
    card = (f'<!--DAILY--><a class="post" href="{href}" style="min-height:0">\n'
            f'<div class="meta"><span class="chip">每日盤前</span><span class="mono">{dd.year}.{dd.month:02d}.{dd.day:02d}</span></div>\n'
            f'<h3>{E(meta["title"])}</h3>\n<p>{E(meta["card"])}</p>\n<span class="read">看今天的盤前報告 →</span>\n</a><!--/DAILY-->')
    home, n = re.subn(r"<!--DAILY-->.*?<!--/DAILY-->", card, home, flags=re.S)
    assert n == 1, "homepage DAILY marker missing"
    home_p.write_text(home, encoding="utf-8")

    print(f"wrote {out.relative_to(ROOT)}")
    subprocess.run([sys.executable, "build.py"], cwd=ROOT, check=True)
    subprocess.run(["node", "test.mjs"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
