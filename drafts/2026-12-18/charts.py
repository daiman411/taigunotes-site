"""Charts for the 2026-12-18 week. Run from repo root: python3 drafts/2026-12-18/gen.py"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.svg import *

LIGHT = "#9dbbd9"

def line(x1, y1, x2, y2, color, w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{color}" stroke-width="{w}"{d}/>'

def poly(pts, color, w=2.5):
    p = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    return f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'

def sgn(v, d=0):
    return ("+" if v > 0 else "−" if v < 0 else "") + fmt(abs(v), d)

# ── data（臺灣證券交易所，經中央社等報導；法人單位：億元）──
DAYS = ["12/14（一）", "12/15（二）", "12/16（三）", "12/17（四）", "12/18（五）"]
SD = ["12/14", "12/15", "12/16", "12/17", "12/18"]
PREV = 36814.39
CLOSE = [37028.17, 36102.06, 36866.52, 38267.23, 38437.38]
FOR = [249.07, -89.77, 0.56, -96.22, 207.71]
TRU = [-30.66, -213.99, 9.24, 168.78, -20.51]
DEA = [1.55, 5.33, 33.75, 56.94, 17.81]
NS = [96653, 91932, 93429, 99571, 101935, 104631]   # 外資台指期淨空單，12/11..12/18
TV = [6153.71, 6019.83, 8646.17, 7366.66, 10211.88]  # 成交金額 億元

def chg():
    out, p = [], PREV
    for c in CLOSE:
        out.append((c - p, (c / p - 1) * 100)); p = c
    return out

# ───────── 盤後整理 ─────────
def wrap_flows():
    """3 small panels: who bought each day"""
    names = [("外資", FOR, BLUE), ("投信", TRU, ORG), ("自營商", DEA, GRAY)]
    cx = [150, 250, 350, 450, 550]
    s = 0.16  # px per 億
    b = ""
    y0s = [70, 190, 290]
    for (nm, vals, col), y0 in zip(names, y0s):
        b += t(20, y0 + 4, nm, 13, INK, "start", 700)
        b += t(20, y0 + 20, f"週合計 {sgn(sum(vals), 0)} 億", 12, MUTED)
        b += hline(110, 600, y0, ZERO)
        for x, v in zip(cx, vals):
            y1 = y0 - v * s
            b += bar_v(x - 13, y0, y1, 26, col)
            ty = y1 - 6 if v >= 0 else y1 + 15
            b += t(x, ty, sgn(v), 12, INK, "middle")
    for x, d in zip(cx, SD):
        b += t(x, 352, d, 12, MUTED, "middle")
    # winner of the day
    win = []
    for i in range(5):
        trio = [(FOR[i], "外資"), (TRU[i], "投信"), (DEA[i], "自營")]
        win.append(max(trio)[1])
    for x, w in zip(cx, win):
        b += t(x, 370, f"主角：{w}", 12, INK, "middle", 700)
    tbl = table(["日期", "外資", "投信", "自營商", "合計"],
                [[DAYS[i], sgn(FOR[i], 2), sgn(TRU[i], 2), sgn(DEA[i], 2), sgn(FOR[i] + TRU[i] + DEA[i], 2)] for i in range(5)] +
                [["一週", sgn(sum(FOR), 2), sgn(sum(TRU), 2), sgn(sum(DEA), 2), sgn(sum(FOR) + sum(TRU) + sum(DEA), 2)]], (1, 2, 3, 4))
    return fig("外資五天換了四次方向，投信也沒有連買超過兩天",
               "上市三大法人每日買賣超，單位：億元；藍＝外資、橘＝投信、灰＝自營商",
               svg(380, b, "12/14 到 12/18 三大法人每日買賣超，外資週買 271 億、投信週賣 87 億、自營商週買 115 億"),
               "資料來源：臺灣證券交易所三大法人買賣金額統計（經中央社、華視、vocus 盤後整理報導），作者加總。", tbl)

def wrap_futures():
    labels = ["12/11"] + SD
    xs = [110 + i * 100 for i in range(6)]
    closes = [PREV] + CLOSE
    b = t(20, 18, "① 加權指數收盤（點）", 13, INK, "start", 700)
    def y1(v): return 40 + (39000 - v) * 0.055
    for g in (36000, 37000, 38000, 39000):
        b += hline(80, 660, y1(g)) + t(74, y1(g) + 4, fmt(g), 12, MUTED, "end")
    b += poly([(x, y1(v)) for x, v in zip(xs, closes)], BLUE)
    for x, v in zip(xs, closes):
        b += dot(x, y1(v), BLUE) + t(x, y1(v) - 10, fmt(v), 12, INK, "middle")
    b += t(20, 222, "② 外資台指期淨空單（口）", 13, INK, "start", 700)
    def y2(v): return 250 + (106000 - v) * 0.0085
    for g in (90000, 95000, 100000, 105000):
        b += hline(80, 660, y2(g)) + t(74, y2(g) + 4, fmt(g), 12, MUTED, "end")
    b += poly([(x, y2(v)) for x, v in zip(xs, NS)], ACC)
    for x, v in zip(xs, NS):
        b += dot(x, y2(v), ACC) + t(x, y2(v) - 10 if v > 92000 else y2(v) + 20, fmt(v), 12, INK, "middle")
    for x, l in zip(xs, labels):
        b += t(x, 412, l, 12, MUTED, "middle")
    tbl = table(["日期", "加權指數收盤", "外資台指期淨空單（口）"],
                [[l, fmt(c, 2), fmt(n)] for l, c, n in zip(labels, closes, NS)], (1, 2))
    return fig("指數漲了 1,623 點，外資的空單反而多了 7,978 口",
               "上：加權指數收盤；下：外資台指期淨空單。12/11 為上週五",
               svg(420, b, "加權指數從 36814 點漲到 38437 點，同期外資台指期淨空單從 96653 口增加到 104631 口"),
               "資料來源：臺灣證券交易所、臺灣期貨交易所（經中央社、優分析、vocus 金秘書財經整理等報導）。12/18 淨空單僅取得一個來源，與前一日 101,935 口加上當日增加 2,696 口相符。", tbl)

# ───────── 產業研究 ─────────
MU_Q = ["FQ1-26\n(~25/11)", "FQ2-26\n(~26/2)", "FQ3-26\n(~26/5)", "FQ4-26\n(~26/9)", "FQ1-27\n(~26/12)", "FQ2-27\n財測"]
MU_R = [13643, 23860, 41456, 54229, 63613, 68000]
MU_GM = [56.8, 74.9, 84.9, 87.0, 87.0, 87.0]

def ind_micron():
    xs = [120 + i * 98 for i in range(6)]
    b = t(20, 18, "① 單季營收（億美元）", 13, INK, "start", 700)
    y0 = 200
    for g in (0, 200, 400, 600):
        b += hline(80, 660, y0 - g * 0.26, ZERO if g == 0 else GRID) + t(74, y0 - g * 0.26 + 4, fmt(g), 12, MUTED, "end")
    for i, (x, v) in enumerate(zip(xs, MU_R)):
        col = LIGHT if i == 5 else BLUE
        b += bar_v(x - 14, y0, y0 - v / 100 * 0.26, 28, col)
        b += t(x, y0 - v / 100 * 0.26 - 7, fmt(v / 100), 12, INK, "middle")
    b += t(20, 240, "② 營收季增率（%）", 13, INK, "start", 700)
    y0 = 360
    for g in (0, 25, 50, 75):
        b += hline(80, 660, y0 - g * 1.4, ZERO if g == 0 else GRID) + t(74, y0 - g * 1.4 + 4, f"{g}%", 12, MUTED, "end")
    for i in range(1, 6):
        q = (MU_R[i] / MU_R[i - 1] - 1) * 100
        x = xs[i]
        b += bar_v(x - 14, y0, y0 - q * 1.4, 28, LIGHT if i == 5 else ACC)
        b += t(x, y0 - q * 1.4 - 7, f"+{q:.1f}%", 12, INK, "middle", 700 if i >= 4 else None)
    for x, l in zip(xs, MU_Q):
        a, c = l.split("\n")
        b += t(x, 380, a, 12, MUTED, "middle") + t(x, 396, c, 12, MUTED, "middle")
    tbl = table(["季度", "營收（百萬美元）", "季增", "非GAAP毛利率"],
                [[MU_Q[i].replace("\n", " "), fmt(MU_R[i]), "—" if i == 0 else f"+{(MU_R[i]/MU_R[i-1]-1)*100:.1f}%", f"{MU_GM[i]:.1f}%" + ("（財測約）" if i == 5 else "")] for i in range(6)], (1, 2, 3))
    return fig("美光營收還在創新高，但每季多長的幅度從 75% 掉到 7%",
               "美光單季營收與季增率；最後一根為公司給的下一季財測中值（淺色）",
               svg(404, b, "美光單季營收從 136 億美元成長到 636 億美元，季增率從 74.9% 一路降到財測的 6.9%"),
               "資料來源：美光 FQ2-26、FQ4-26、FQ1-27 財報新聞稿（SEC 8-K），StockAnalysis；季增率為作者計算。美光會計年度約在 8 月底至 9 月初結束。", tbl)

DRAM = [("三星", 728.0), ("SK 海力士", 553.4), ("美光", 397.5), ("南亞科", 41.8), ("華邦電", 14.9), ("其他", 190.4)]

def ind_share():
    tot = 1926.0
    b = ""
    y = 20
    for nm, v in DRAM:
        w = v * 0.45
        col = ACC if nm in ("南亞科", "華邦電") else BLUE if nm != "其他" else GRAY
        b += t(96, y + 16, nm, 13, INK, "end", 700 if nm in ("南亞科", "華邦電") else None)
        b += bar_h(106, 106 + w, y + 2, 22, col)
        b += t(116 + w, y + 18, f"{fmt(v)} 億美元（{v / tot * 100:.1f}%）", 12, INK)
        y += 40
    tbl = table(["廠商", "3Q26 DRAM 營收（億美元）", "占產業"],
                [[n, fmt(v, 1), f"{v / tot * 100:.1f}%"] for n, v in DRAM], (1, 2))
    return fig("台灣兩家 DRAM 廠加起來，市占不到 3%",
               "2026 年第三季全球 DRAM 營收（產業合計約 1,926 億美元）",
               svg(262, b, "三星 728 億美元占 37.8%，SK 海力士 553 億美元，美光 398 億美元，南亞科 42 億美元占 2.2%，華邦電 15 億美元占 0.8%"),
               "資料來源：TrendForce（經 TechNews 2026/12/1 報導）。「其他」為產業合計減去列出廠商，作者計算；南亞科、華邦電數字為約數。", tbl)

# ───────── 財報解讀 ─────────
def earn_bridge():
    items = [("淨利（GAAP）", 49.58, BLUE), ("營業現金流", 64.07, BLUE), ("資本支出", -308.25, DN), ("自由現金流", -244.18, ACC)]
    y0 = 90
    s = 0.85
    b = hline(60, 660, y0, ZERO)
    xs = [140, 290, 440, 590]
    for (nm, v, col), x in zip(items, xs):
        if nm == "資本支出":
            top = y0 - 64.07 * s
            b += bar_v(x - 22, top, top - v * s, 44, col)
            b += t(x, top - v * s + 18, sgn(v, 1), 13, INK, "middle", 700)
            b += line(xs[1] + 22, top, x - 22, top, MUTED, 1, "3 3")
        else:
            b += bar_v(x - 22, y0, y0 - v * s, 44, col)
            ty = y0 - v * s - 8 if v > 0 else y0 - v * s + 18
            b += t(x, ty, sgn(v, 1), 13, INK, "middle", 700)
        b += t(x, 348, nm, 13, INK, "middle")
    b += line(xs[2] + 22, y0 + 244.18 * s, xs[3] - 22, y0 + 244.18 * s, MUTED, 1, "3 3")
    return fig("帳面賺 50 億美元，口袋少了 244 億美元",
               "甲骨文 2027 會計年度第二季（2026/9–11 月），單位：億美元",
               svg(360, b, "甲骨文單季 GAAP 淨利 49.6 億美元，營業現金流 64.1 億美元，資本支出 308.3 億美元，自由現金流負 244.2 億美元"),
               "資料來源：甲骨文 FY27 第二季財報新聞稿（SEC 8-K Exhibit 99.1）、StockAnalysis、Constellation Research。自由現金流＝營業現金流－資本支出。", None)

ORQ = ["FY26 Q3\n(25/12–26/2)", "FY26 Q4\n(26/3–5)", "FY27 Q1\n(26/6–8)", "FY27 Q2\n(26/9–11)", "FY27 下半年\n推算每季"]
OCF = [71.51, 146.20, 231.03, 64.07]
CAP = [186.35, 164.93, 284.99, 308.25]

def earn_capex():
    xs = [120, 240, 360, 480, 610]
    y0 = 300; s = 0.8
    b = ""
    for g in (0, 100, 200, 300):
        b += hline(70, 664, y0 - g * s, ZERO if g == 0 else GRID) + t(64, y0 - g * s + 4, fmt(g), 12, MUTED, "end")
    for i in range(4):
        b += bar_v(xs[i] - 26, y0, y0 - OCF[i] * s, 24, BLUE) + t(xs[i] - 14, y0 - OCF[i] * s - 6, fmt(OCF[i]), 12, INK, "middle")
        b += bar_v(xs[i] + 2, y0, y0 - CAP[i] * s, 24, GRAY) + t(xs[i] + 14, y0 - CAP[i] * s - 6, fmt(CAP[i]), 12, INK, "middle")
    lo, hi = 153.4, 178.4
    b += f'<rect x="{xs[4]+2}" y="{y0 - hi * s:.0f}" width="24" height="{(hi - lo) * s:.0f}" fill="{GRAY}" opacity="0.45"/>'
    b += bar_v(xs[4] + 2, y0, y0 - lo * s, 24, LIGHT)
    b += t(xs[4] + 14, y0 - hi * s - 6, "153–178", 12, INK, "middle", 700)
    for x, l in zip(xs, ORQ):
        a, c = l.split("\n")
        b += t(x, y0 + 18, a, 12, MUTED, "middle") + t(x, y0 + 34, c, 12, MUTED, "middle")
    b += f'<rect x="80" y="10" width="12" height="12" rx="2" fill="{BLUE}"/>' + t(98, 21, "營業現金流", 12, INK)
    b += f'<rect x="190" y="10" width="12" height="12" rx="2" fill="{GRAY}"/>' + t(208, 21, "資本支出", 12, INK)
    tbl = table(["季度", "營業現金流", "資本支出", "自由現金流"],
                [[ORQ[i].replace("\n", " "), fmt(OCF[i], 2), fmt(CAP[i], 2), sgn(OCF[i] - CAP[i], 2)] for i in range(4)] +
                [["FY27 下半年（推算，每季）", "—", "153.4–178.4", "—"]], (1, 2, 3))
    return fig("全年財測若不變，下半年每季資本支出只剩上半年的一半左右",
               "甲骨文每季營業現金流與資本支出，單位：億美元；最右為作者用全年財測推算",
               svg(342, b, "甲骨文過去四季資本支出 186、165、285、308 億美元，以全年 900 到 950 億美元財測推算，下半年每季約 153 到 178 億美元"),
               "資料來源：甲骨文 FY27 第二季財報新聞稿（SEC 8-K）。下半年推算＝（全年資本支出財測 900–950 億美元 − 上半年 593.24 億美元）÷ 2，作者計算。", tbl)

# ───────── 投資觀念 ─────────
def con_volume():
    xs = [130, 240, 350, 460, 570]
    y0 = 250; s = 0.02
    b = ""
    for g in (0, 4000, 8000, 12000):
        b += hline(70, 660, y0 - g * s, ZERO if g == 0 else GRID) + t(64, y0 - g * s + 4, fmt(g), 12, MUTED, "end")
    for i, (x, v) in enumerate(zip(xs, TV)):
        b += bar_v(x - 18, y0, y0 - v * s, 36, ACC if i == 4 else BLUE)
        b += t(x, y0 - v * s - 8, fmt(v), 12, INK, "middle", 700 if i == 4 else None)
    for x, (p, pc), d in zip(xs, chg(), SD):
        b += t(x, y0 + 18, d, 12, MUTED, "middle")
        b += t(x, y0 + 36, f"指數 {sgn(pc, 2)}%", 12, UP if pc > 0 else DN, "middle", 700)
    return fig("成交量最大的一天，指數只漲 0.44%",
               "上市成交金額（億元）與當日加權指數漲跌幅",
               svg(300, b, "12/14 到 12/18 每日成交金額，12/18 達 10,211.88 億元為一週最高，但指數只漲 0.44%"),
               "資料來源：臺灣證券交易所（經中央社、華視等盤後報導）。12/18 為富時台灣指數季度調整生效日。", None)

def con_mirror():
    rows = [("外資", -13.2, BLUE), ("投信", 12.2, ORG)]
    b = line(340, 20, 340, 130, ZERO, 1.5)
    y = 34
    for nm, v, col in rows:
        w = abs(v) * 20
        x1 = 340 + (w if v > 0 else -w)
        b += t(352 if v < 0 else 328, y + 18, nm, 13, INK, "start" if v < 0 else "end", 700)
        b += bar_h(340, x1, y, 26, col)
        b += t(x1 + (10 if v > 0 else -10), y + 18, f"{'+' if v > 0 else '−'}{abs(v):.1f} 萬張", 13, INK, "start" if v > 0 else "end", 700)
        y += 50
    b += t(200, 150, "← 賣超", 12, MUTED, "middle") + t(480, 150, "買超 →", 12, MUTED, "middle")
    return fig("同一天、同一檔台塑：外資賣 13.2 萬張，投信買 12.2 萬張",
               "12/18 外資與投信對台塑的買賣超，單位：萬張",
               svg(164, b, "12/18 外資賣超台塑 13.2 萬張，是外資賣超第一名；投信買超台塑 12.2 萬張，是投信買超第一名"),
               "資料來源：中央社 2026/12/18「外資買超台股逾207億」（華視、PChome 轉載）。", None)

ALL = {k: v for k, v in globals().items() if callable(v) and k.split("_")[0] in ("wrap", "ind", "earn", "con")}
