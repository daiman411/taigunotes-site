#!/usr/bin/env python3
"""Fetch official closing prices for the 45 tracked stocks (TWSE + TPEx).

Runs in GitHub Actions (.github/workflows/daily-prices.yml), because the cloud
sandbox that writes the daily report cannot reach twse.com.tw / tpex.org.tw.

Usage:
    python3 tools/fetch_prices.py [YYYY-MM-DD]     # default: today (Asia/Taipei)

Writes drafts/daily/prices/YYYY-MM-DD.json:
    {"date": ..., "fetched_at": ..., "sources": [...],
     "stocks": {"2330": {"name": "台積電", "close": 2090.0, "change": 70.0}, ...},
     "missing": [...]}
`change` is in 元 (signed). tools/daily_report.py fills report.json "stocks" from this
file automatically (matched on inputs.taiex_date).

Exit codes: 0 = written, or nothing to do (non-trading day / file already complete);
1 = exchange data not published yet or fetch failed (the workflow retries later).
Standard library only.
"""
import datetime as dt, json, pathlib, re, sys, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "drafts/daily/prices"
UA = {"User-Agent": "Mozilla/5.0 (taigunotes daily-prices; +https://taigunotes.com)",
      "Accept": "application/json,text/plain,*/*"}


def get_json(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                raw = r.read().decode("utf-8-sig", "replace")
            return json.loads(raw)
        except Exception as e:  # network / JSON errors -> retry
            last = e
            time.sleep(3 * (i + 1))
    raise RuntimeError(f"{url}: {last}")


def num(s):
    s = re.sub(r"<[^>]+>", "", str(s)).replace(",", "").strip()
    if s in ("", "--", "---", "X", "除權", "除息", "除權息"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def sign_of(s):
    s = re.sub(r"<[^>]+>", "", str(s)).strip()
    return -1 if s.startswith("-") else 1


def twse(day, codes):
    """TWSE MI_INDEX for a given date (all listed stocks)."""
    url = f"https://www.twse.com.tw/rwd/zh/afterTrading/MI_INDEX?date={day:%Y%m%d}&type=ALLBUT0999&response=json"
    j = get_json(url)
    if j.get("stat") != "OK":
        return None, url, j.get("stat")
    found = {}
    for t in j.get("tables", []):
        f = t.get("fields") or []
        if "證券代號" not in f or "收盤價" not in f:
            continue
        ic, inm, icl = f.index("證券代號"), f.index("證券名稱"), f.index("收盤價")
        isg = f.index("漲跌(+/-)") if "漲跌(+/-)" in f else None
        idf = f.index("漲跌價差") if "漲跌價差" in f else None
        for row in t.get("data", []):
            c = str(row[ic]).strip()
            if c not in codes:
                continue
            close = num(row[icl])
            chg = num(row[idf]) if idf is not None else None
            if chg is not None and isg is not None:
                chg = abs(chg) * sign_of(row[isg])
            found[c] = {"name": str(row[inm]).strip(), "close": close, "change": chg}
    return found, url, "OK"


def tpex(day, codes):
    """TPEx daily close quotes for a given date (OTC stocks). Tries the new and old endpoints."""
    roc = f"{day.year - 1911}/{day:%m/%d}"
    urls = [f"https://www.tpex.org.tw/www/zh-tw/afterTrading/dailyQ?date={day:%Y/%m/%d}&response=json",
            f"https://www.tpex.org.tw/web/stock/aftertrading/daily_close_quotes/stk_quote_result.php?l=zh-tw&d={roc}&o=json"]
    errs = []
    for url in urls:
        try:
            j = get_json(url)
        except Exception as e:
            errs.append(str(e))
            continue
        tables = j.get("tables") or ([{"fields": None, "data": j.get("aaData", [])}] if "aaData" in j else [])
        found = {}
        for t in tables:
            f = t.get("fields")
            # old endpoint: [代號, 名稱, 收盤, 漲跌, ...]; new endpoint has the same leading columns
            ic, inm = 0, 1
            icl = f.index("收盤") if f and "收盤" in f else 2
            idf = f.index("漲跌") if f and "漲跌" in f else 3
            for row in t.get("data", []):
                c = str(row[ic]).strip()
                if c in codes:
                    found[c] = {"name": str(row[inm]).strip(), "close": num(row[icl]),
                                "change": num(str(row[idf]).replace("+", ""))}
        if found:
            return found, url
    return {}, " | ".join(urls) + (" :: " + "; ".join(errs) if errs else "")


def main():
    tz = dt.timezone(dt.timedelta(hours=8))
    day = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.datetime.now(tz).date()
    if day.weekday() >= 5:
        print(f"{day} is a weekend; nothing to do")
        return 0
    uni = json.loads((ROOT / "tools/daily_universe.json").read_text(encoding="utf-8"))
    stocks = [s for i in uni["industries"] for s in i["stocks"]]
    listed = {s["code"] for s in stocks if s["market"] == "TWSE"}
    otc = {s["code"] for s in stocks if s["market"] == "TPEx"}
    out = OUT / f"{day.isoformat()}.json"
    prev = json.loads(out.read_text(encoding="utf-8")) if out.exists() else None
    if prev and not prev.get("missing"):
        print(f"{out.relative_to(ROOT)} already complete")
        return 0

    tw, tw_url, stat = twse(day, listed)
    if tw is None:
        # "很抱歉，沒有符合條件的資料!" = holiday or not published yet
        print(f"TWSE {day}: {stat}")
        return 0 if dt.datetime.now(tz).date() > day else 1
    ot, ot_url = tpex(day, otc)
    got = {**tw, **ot}
    if prev:  # keep anything an earlier run already found
        for c, v in prev.get("stocks", {}).items():
            got.setdefault(c, v)
    order = [s["code"] for s in stocks]
    data = {
        "date": day.isoformat(),
        "fetched_at": dt.datetime.now(tz).isoformat(timespec="seconds"),
        "sources": [tw_url, ot_url],
        "stocks": {c: got[c] for c in order if c in got},
        "missing": [c for c in order if c not in got or got[c]["close"] is None],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}: {len(data['stocks'])} stocks, missing {data['missing']}")
    return 0 if len(tw) else 1


if __name__ == "__main__":
    sys.exit(main())
