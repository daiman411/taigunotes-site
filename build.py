#!/usr/bin/env python3
"""Build worker.js from the files in site/.

Every file under site/ becomes one route:
  site/index.html             -> /            (and /index.html)
  site/posts/x/index.html     -> /posts/x/
  site/assets/site.css        -> /assets/site.css

It also adds /sitemap.txt (one URL per line, Google's plain-text sitemap
format), listing every HTML page, so new posts are included automatically.

Usage:  python3 build.py            # writes worker.js, prints hashes
"""
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
SITE = ROOT / "site"

# Request handler (kept byte-identical to what has been running in production,
# plus /__hash?p=<path> which returns the SHA-256 of one page for live checks).
HANDLER = (ROOT / "handler.js.txt").read_text(encoding="utf-8")


def collect():
    pages = {}
    for p in sorted(SITE.rglob("*")):
        if p.is_file():
            pages["/" + p.relative_to(SITE).as_posix()] = p.read_text(encoding="utf-8")
    return pages


def sitemap(pages):
    urls = []
    for k in pages:
        if not k.endswith(".html"):
            continue
        path = k[: -len("index.html")] if k.endswith("/index.html") else k
        urls.append("https://taigunotes.com" + path)
    return "\n".join(sorted(urls)) + "\n"


def main():
    pages = collect()
    pages["/sitemap.txt"] = sitemap(pages)
    body = json.dumps(pages, ensure_ascii=False, separators=(",", ":"))
    (ROOT / "worker.js").write_text("const F=" + body + ";" + HANDLER, encoding="utf-8")
    full = hashlib.sha256(body.encode("utf-8")).hexdigest()
    print(f"worker.js written: {len(pages)} pages, {len(body):,} chars")
    print(f"full hash  {full}")
    for k, v in pages.items():
        print(f"page hash  {hashlib.sha256(v.encode('utf-8')).hexdigest()}  {k}")


if __name__ == "__main__":
    main()
