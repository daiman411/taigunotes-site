#!/usr/bin/env python3
"""Render the daily pre-market report (public body + private full HTML).

Usage (from repo root):
    python3 tools/daily_report.py drafts/daily/YYYY-MM-DD [--private-out PATH]

Reads, in that folder:
    report.json   public data (committed). Format: see DAILY_PLAYBOOK.md §4.
    private.json  private-only columns (gitignored; never committed, never on the site)
Writes:
    body.html, meta.json, sources.json  -> input for tools/publish_daily.py
    PATH (default: ../alpha-stream-YYYY-MM-DD-private.html, outside the repo)

Also:
  * appends report.json "inputs.taiex_date/taiex_close" to drafts/daily/taiex_closes.json
  * computes MA5/10/20 from that history and checks rules 1, 2, 4, 6, 7 against the
    numbers in "inputs"; any mismatch stops the run.
"""
import argparse, datetime as dt, html, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
E = html.escape
WEEK = "一二三四五六日"
LIGHT_TXT = {"green": "偏多", "yellow": "中性", "red": "偏弱"}
HIST = ROOT / "drafts/daily/taiex_closes.json"


def badge(kind, text):
    assert kind in ("red", "green", "yellow"), kind
    return f'<span class="badge badge-{kind}">{E(text)}</span>'


def fmtp(v, d=2):
    return ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):,.{d}f}"


def chg_cell(close, change):
    if close is None or change is None:
        return '<td class="n">未取得</td>'
    p = change / (close - change) * 100
    cls = "up" if p > 0 else "dn" if p < 0 else ""
    return f'<td class="n {cls}">{fmtp(change, 2)}（{fmtp(p)}%）</td>'


def close_cell(close):
    return '<td class="n">—</td>' if close is None else f'<td class="n">{close:,.2f}</td>'


# ───────────────────────── history & rule checks ─────────────────────────
def update_history(date, close):
    h = json.loads(HIST.read_text(encoding="utf-8"))
    rows = [r for r in h["closes"] if r[0] != date] + [[date, close]]
    rows.sort()
    h["closes"] = rows
    HIST.write_text(json.dumps(h, ensure_ascii=False, indent=0), encoding="utf-8")
    return rows


def moving_avgs(rows, upto):
    c = [x for d, x in rows if d <= upto]
    return {n: round(sum(c[-n:]) / n, 2) for n in (5, 10, 20) if len(c) >= n}


def check_rules(rep, ma):
    inp, rules = rep["inputs"], rep["rules"]
    assert len(rules) == 7, "rules must have 7 entries"
    dp = inp["tsm_adr_pct"] - inp["tsm_tw_pct"]
    dvix = (inp["vix"] / inp["vix_prev"] - 1) * 100
    expect = {
        0: inp["taiex_close"] < ma[20],
        1: inp["net_short"] > 85000,
        3: dp < -3.0,
        5: inp["vix"] > 25,
        6: (dvix <= -15 and inp["tsm_adr_pct"] >= 5.0) or (inp.get("regulatory_clear", False) and inp["trust_net"] >= 300),
    }
    bad = [f"規則 {i+1}: report.json hit={rules[i]['hit']} 但計算結果={v}" for i, v in expect.items() if bool(rules[i]["hit"]) != v]
    print(f"MA20 {ma[20]:,.2f}  close {inp['taiex_close']:,.2f} ({(inp['taiex_close']/ma[20]-1)*100:+.2f}%)  "
          f"ΔP_ADR {dp:+.2f}%  ΔVIX {dvix:+.2f}%  net_short {inp['net_short']:,}")
    if bad:
        sys.exit("ERROR rule check:\n  " + "\n  ".join(bad))


# ───────────────────────── official prices ─────────────────────────
PRICES = ROOT / "drafts/daily/prices"


def fill_prices(rep, folder):
    """Overwrite report.json stocks close/change with the exchange file for inputs.taiex_date.

    drafts/daily/prices/<T-1>.json is written by the daily-prices GitHub Action (TWSE/TPEx
    official closes). Exchange data wins over anything typed by hand; notes are kept.
    report.json is rewritten so the committed file matches what was published.
    """
    pf = PRICES / f"{rep['inputs']['taiex_date']}.json"
    if not pf.exists():
        print(f"WARN {pf.relative_to(ROOT)} not found: stock prices come from report.json only "
              "(run the daily-prices workflow for that date, then git pull)")
        return
    px = json.loads(pf.read_text(encoding="utf-8"))
    n, diff = 0, []
    for code, q in rep["stocks"].items():
        p = px["stocks"].get(code)
        if not p or p.get("close") is None:
            continue
        old = (q.get("close"), q.get("change"))
        if old[0] is not None and (abs(old[0] - p["close"]) > 1e-6 or (old[1] is not None and p["change"] is not None and abs(old[1] - p["change"]) > 1e-6)):
            diff.append(f"{code} {old} -> ({p['close']}, {p['change']})")
        q["close"], q["change"] = p["close"], p["change"]
        if "未取得" in (q.get("note") or ""):  # drop the stale "price not obtained" clause, keep the facts
            q["note"] = "；".join(x for x in q["note"].split("；") if "未取得" not in x) or "—"
        n += 1
    d = dt.date.fromisoformat(px["date"])
    rep["price_date"] = f"{d.month}/{d.day}"
    miss = [c for c in rep["stocks"] if rep["stocks"][c].get("close") is None]
    rep["stock_footnote"] = (f"股價與漲跌為 {d.month}/{d.day} 收盤，取自臺灣證券交易所與證券櫃檯買賣中心每日收盤行情。"
                             + (f"{len(miss)} 檔收盤價未取得（{'、'.join(miss)}）。" if miss else "")
                             + "標<sup>櫃</sup>者為上櫃股票。")
    (folder / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"prices: {n}/{len(rep['stocks'])} stocks from {pf.relative_to(ROOT)}; missing {px.get('missing') or 'none'}")
    for x in diff:
        print("  NOTE report.json value replaced by exchange data:", x)


# ───────────────────────── renderer ─────────────────────────
def build(rep, uni, priv=None):
    private = priv is not None
    d = dt.date.fromisoformat(rep["date"])
    date_zh = f"{d.year}/{d.month}/{d.day}（{WEEK[d.weekday()]}）"
    h = ['<div class="dash">',
         f'<div class="dash-head"><div class="dash-date">{E(date_zh)} 盤前</div>'
         f'<div class="dash-asof">{E(rep["asof"])}</div><p class="dash-tone">{E(rep["tone"])}</p></div>',
         '<div class="kpis">']
    for lab, val, chg, dr, sub in rep["kpi"]:
        h.append(f'<div class="kpi"><div class="k-lab">{E(lab)}</div><div class="k-val">{E(val)}</div>'
                 f'<div class="k-chg {dr}">{E(chg)}</div><div class="k-sub">{E(sub)}</div></div>')
    h.append('</div>')
    h.append('<h2 class="dh">跨市場數據</h2><div class="grid2">')
    h.append(f'<div class="tbl"><table class="zebra"><thead><tr><th>{E(rep["us_label"])}</th><th class="n">收盤</th><th class="n">漲跌</th><th class="n">幅度</th></tr></thead><tbody>'
             + "".join(f'<tr><td>{E(a)}</td><td class="n">{E(b)}</td><td class="n">{E(c)}</td><td class="n {"up" if x.startswith("+") else "dn"}">{E(x)}</td></tr>' for a, b, c, x in rep["us"])
             + '</tbody></table></div>')
    h.append('<div class="tbl"><table class="zebra"><thead><tr><th>宏觀與商品</th><th class="n">最新</th><th>變動</th></tr></thead><tbody>'
             + "".join(f'<tr><td>{E(a)}</td><td class="n">{E(b)}</td><td>{E(c)}</td></tr>' for a, b, c in rep["macro"])
             + '</tbody></table></div></div>')
    h.append(f'<div class="tbl"><table class="zebra"><thead><tr><th>{E(rep["tw_label"])}</th><th>數據</th></tr></thead><tbody>'
             + "".join(f'<tr><td>{E(a)}</td><td>{E(b)}</td></tr>' for a, b in rep["tw"]) + '</tbody></table></div>')
    # Ch1
    h.append('<h2 class="dh">第一章　Alpha-Stream v2.1 七大規則即時掃描</h2>')
    if not private:
        h.append('<p class="dnote">這張表是作者自訂量化規則的運算結果，用來記錄當天的市場狀態，不是給讀者的持股或買賣建議。</p>')
    h.append('<div class="tbl"><table class="zebra rules"><thead><tr><th>規則</th><th>最新數據</th><th>門檻</th><th>狀態</th><th>判定結果</th></tr></thead><tbody>')
    for i, r in enumerate(rep["rules"]):
        res = f'{r["effect"]}；{priv["rule_effects"][i]}' if private else r["effect"]
        h.append(f'<tr><td><strong>{E(r["name"])}</strong></td><td>{E(r["data"])}</td><td>{E(r["threshold"])}</td>'
                 f'<td>{badge(r["kind"], r["status"])}</td><td>{E(res)}</td></tr>')
    h.append('</tbody></table></div>')
    box = priv["exposure_box"] if private else rep["model_box"]
    h.append(f'<div class="expert-box"><div class="eb-title">{E(box["title"])}</div><p>{box["html"]}</p></div>')
    # Ch2
    h.append('<h2 class="dh">第二章　過去 24 小時關鍵財經新聞</h2><div class="news">')
    for i, (t, b) in enumerate(rep["news"], 1):
        h.append(f'<div class="news-item"><div class="n-no">0{i}</div><div><h3>{E(t)}</h3><p>{E(b)}</p></div></div>')
    h.append(f'</div><div class="expert-box"><div class="eb-title">{E(rep["expert_title"])}</div><ul>'
             + "".join(f"<li>{E(x)}</li>" for x in rep["expert"]) + '</ul></div>')
    # Ch3
    h.append('<h2 class="dh">第三章　九大產業風向評分</h2>')
    if not private:
        h.append('<p class="dnote">評分衡量的是產業當下的「資料面風向」（消息、資金與價格表現），0 分最弱、10 分最強，不是對個股的評等。</p>')
    h.append('<div class="tbl"><table class="zebra"><thead><tr><th>產業</th><th class="n">評分</th><th>燈號</th><th>驅動因子</th></tr></thead><tbody>')
    ind = {x["key"]: x for x in rep["industries"]}
    for u in uni["industries"]:
        x = ind[u["key"]]
        h.append(f'<tr><td><strong>{E(u["name"])}</strong></td><td class="n"><span class="score">{x["score"]:.1f}</span></td>'
                 f'<td>{badge(x["light"], LIGHT_TXT[x["light"]])}</td><td>{E(x["driver"])}</td></tr>')
    h.append('</tbody></table></div>')
    # Ch4
    h.append('<h2 class="dh">第四章　未來一週走勢推測</h2><div class="tbl"><table class="zebra"><thead><tr><th>標的</th><th>方向</th><th>信心</th><th>依據</th></tr></thead><tbody>')
    for a, dr, k, c, why in rep["outlook"]:
        h.append(f'<tr><td><strong>{E(a)}</strong></td><td>{badge(k, dr)}</td><td>{E(c)}</td><td>{E(why)}</td></tr>')
    h.append('</tbody></table></div>')
    h.append('<div class="cal"><div class="eb-title">本週行事曆（台北時間）</div><ul>'
             + "".join(f'<li><strong>{E(w)}</strong>　{E(t)}</li>' for w, t in rep["calendar"]) + '</ul></div>')
    # Ch5 (generic method; only the FX line carries the day's number)
    h.append('<h2 class="dh">第五章　盤中交易紀律與硬性風控</h2>')
    if not private:
        h.append('<p class="dnote">以下是一般性的風險控管方法說明，適用於任何部位，不針對特定個股。</p>')
    fx = f'新台幣匯率開盤方向（{rep["fx_note"]}）。' if rep.get("fx_note") else '新台幣匯率開盤方向（貶值代表外資匯出壓力）。'
    h.append('<div class="grid2">'
             '<div class="rule-card"><h3>開盤前 30 分鐘檢核（08:30–09:00）</h3><ol>'
             '<li>夜盤收盤與 08:45 台指期開盤的差距：差距越大，開盤後越容易回補。</li>'
             '<li>台積電 ADR 折台股價與現貨開盤價的落差。</li>'
             f'<li>{E(fx)}</li>'
             '<li>前一晚與週末是否有新的監管、出口管制消息（規則 3）。</li></ol></div>'
             '<div class="rule-card"><h3>VWAP 右側進場標準</h3><ol>'
             '<li>09:30 前不做判斷，先讓開盤的跳空與搶單消化。</li>'
             '<li>價格站上當日 VWAP（成交量加權平均價），且 30 分鐘內沒有跌回。</li>'
             '<li>站上時成交量放大，而不是無量上漲。</li>'
             '<li>大盤同時在 VWAP 之上，個股與大盤方向一致。</li></ol></div>'
             '<div class="rule-card"><h3>−5.0% 硬性停損</h3><p>從進場價下跌 5% 一律出場，不攤平、不等反彈。開盤跳空直接跌破停損價時，以開盤後第一個 5 分鐘收盤價執行。</p></div>'
             '<div class="rule-card"><h3>2.5 倍 ATR 移動停利</h3><p>ATR 是近 14 日平均真實波幅。持股獲利後，停利線設在「進場後最高價 − 2.5 × ATR」，只往上移、不往下移。波動放大時 ATR 變大，停利線自動放寬，避免被正常震盪洗出場。</p></div>'
             '</div>')
    # Ch6
    h.append('<h2 class="dh">第六章　九大產業 45 檔焦點個股總表</h2>')
    if private:
        h.append('<p class="dnote">「今日開盤推估」與「v2.1 盤中操作紀律」由七大規則、夜盤與 ADR 數據機械式推導，是模型輸出，不保證結果。</p>')
        head = '<tr><th>所屬產業</th><th>個股名稱與代號</th><th class="n">最新股價</th><th class="n">前一日漲跌幅</th><th>今日開盤推估（模型）</th><th>v2.1 盤中操作紀律</th></tr>'
    else:
        h.append(f'<p class="dnote">只列客觀資料與近期事實，不提供個股漲跌預測或買賣建議。股價為 {E(rep["price_date"])} 收盤。</p>')
        head = '<tr><th>所屬產業</th><th>個股名稱與代號</th><th class="n">最新股價</th><th class="n">前一日漲跌幅</th><th>產業燈號</th><th>近期事件（事實）</th></tr>'
    h.append(f'<div class="tbl"><table class="zebra stocks"><thead>{head}</thead><tbody>')
    for u in uni["industries"]:
        k, first = u["key"], True
        for s in u["stocks"]:
            q = rep["stocks"][s["code"]]
            close, chg = q.get("close"), q.get("change")
            sec = u["name"] if first else ""
            first = False
            mark = "<sup>櫃</sup>" if s["market"] == "TPEx" and close is not None else ""
            row = (f'<tr class="{"first" if sec else ""}"><td>{E(sec)}</td><td>{E(s["name"])} <span class="mono">{s["code"]}</span>{mark}</td>'
                   f'{close_cell(close)}{chg_cell(close, chg)}')
            if private:
                p = priv["sectors"][k]
                sig = p["signal"]
                kind = "green" if "多" in sig else "red" if "空" in sig else "yellow"
                disc = priv.get("stocks", {}).get(s["code"], {}).get("discipline", p["discipline"])
                if close is None:
                    disc = "前一日報價未取得，今日不操作，先補資料"
                row += f'<td>{badge(kind, sig)}<div class="small">{E(p["open"])}</div></td><td class="small">{E(disc)}</td>'
            else:
                lt = ind[k]["light"]
                row += f'<td>{badge(lt, LIGHT_TXT[lt])}</td><td class="small">{E(q.get("note") or "—")}</td>'
            h.append(row + "</tr>")
    h.append('</tbody></table></div>')
    h.append(f'<p class="dnote">{rep["stock_footnote"]}</p>')
    h.append('</div>')
    return "\n".join(h), date_zh


def private_page(rep, body, date_zh):
    css = (ROOT / "site/assets/daily.css").read_text(encoding="utf-8")
    src = "".join(f"<li>{E(s)}</li>" for s in rep["sources"])
    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Alpha-Stream v2.1 每日盤前高頻共振策略報告｜{date_zh}</title>
<style>
body{{margin:0;background:#0b0f14;font-family:"Noto Sans TC",system-ui,-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif;line-height:1.7}}
.page{{max-width:1180px;margin:0 auto;padding:28px 20px 60px}}
.top{{display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:12px;color:#e6edf3;margin-bottom:12px}}
.top h1{{font-size:24px;margin:0;font-weight:900}}
.top .tag{{font-size:12px;color:#ff8a8f;border:1px solid #5c2a2e;padding:3px 10px;border-radius:999px}}
.foot{{color:#8b96a3;font-size:12.5px;margin-top:24px}}
.foot ul{{padding-left:18px}}
{css}
</style>
</head>
<body><div class="page">
<div class="top"><h1>Alpha-Stream v2.1　每日盤前高頻共振策略報告</h1><span class="tag">私人完整版・不公開</span></div>
{body}
<div class="foot"><p>本報告為依使用者自訂 v2.1 規則產生的私人研究紀錄。撰寫者不是持牌投資顧問，內容不構成投資建議；模型輸出不保證結果，請自行判斷並承擔風險。</p>
<p><strong>資料來源</strong></p><ul>{src}</ul></div>
</div></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--private-out")
    ap.add_argument("--no-history", action="store_true", help="do not touch taiex_closes.json")
    a = ap.parse_args()
    d = (ROOT / a.folder).resolve()
    rep = json.loads((d / "report.json").read_text(encoding="utf-8"))
    uni = json.loads((ROOT / "tools/daily_universe.json").read_text(encoding="utf-8"))
    pj = d / "private.json"
    priv = json.loads(pj.read_text(encoding="utf-8")) if pj.exists() else None

    fill_prices(rep, d)

    # completeness checks
    codes = [s["code"] for i in uni["industries"] for s in i["stocks"]]
    miss = [c for c in codes if c not in rep["stocks"]]
    if miss:
        sys.exit(f"ERROR report.json stocks missing: {miss} (use {{\"close\": null}} if not obtained)")
    keys = {i["key"] for i in uni["industries"]}
    if {x["key"] for x in rep["industries"]} != keys:
        sys.exit("ERROR report.json industries must cover exactly: " + ", ".join(sorted(keys)))
    if priv and set(priv["sectors"]) != keys:
        sys.exit("ERROR private.json sectors must cover exactly: " + ", ".join(sorted(keys)))
    if len(rep["kpi"]) != 5 or len(rep["news"]) != 3 or len(rep["outlook"]) != 4:
        sys.exit("ERROR need 5 kpi cards, 3 news items, 4 outlook rows")

    inp = rep["inputs"]
    rows = json.loads(HIST.read_text(encoding="utf-8"))["closes"] if a.no_history else update_history(inp["taiex_date"], inp["taiex_close"])
    ma = moving_avgs(rows, inp["taiex_date"])
    print("  ".join(f"MA{n} {v:,.2f}" for n, v in ma.items()))
    check_rules(rep, ma)

    body, date_zh = build(rep, uni)
    (d / "body.html").write_text(body, encoding="utf-8")
    (d / "meta.json").write_text(json.dumps({"date": rep["date"], **rep["meta"]}, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "sources.json").write_text(json.dumps(rep["sources"], ensure_ascii=False, indent=1), encoding="utf-8")
    print("public body ->", (d / "body.html").relative_to(ROOT))
    if priv is None:
        print("NOTE no private.json: private report not generated")
        return
    pbody, _ = build(rep, uni, priv)
    out = pathlib.Path(a.private_out) if a.private_out else ROOT.parent / f"alpha-stream-{rep['date']}-private.html"
    out.write_text(private_page(rep, pbody, date_zh), encoding="utf-8")
    print("private ->", out)


if __name__ == "__main__":
    main()
