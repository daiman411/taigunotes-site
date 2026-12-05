"""Charts for the 2026-12-04 week. Run from repo root: python3 drafts/2026-12-04/gen.py"""
import sys, pathlib, io, contextlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(pathlib.Path(__file__).parent))
from tools.svg import *

with contextlib.redirect_stdout(io.StringIO()):
    import calc  # daily series + returns

LIGHT_BLUE = "#9dbbd9"


def line(x1, y1, x2, y2, color, w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{color}" stroke-width="{w}"{d}/>'


def sgn(v, d=0):
    return ("+" if v > 0 else "−" if v < 0 else "") + fmt(abs(v), d)


# ───────────────────────── 盤後整理 ─────────────────────────
WEEK = calc.WEEK  # (date, open, high, low, close)
DAYS = ["11/30（一）", "12/1（二）", "12/2（三）", "12/3（四）", "12/4（五）"]


def wrap_gap_session():
    prev = 39308.08
    gaps, sess = [], []
    for d, o, h, l, c in WEEK:
        gaps.append(o - prev); sess.append(c - o); prev = c
    cx = [128, 222, 316, 410, 504, 616]
    s = 0.042
    b = ""
    b += t(20, 18, "① 開盤前：前一天收盤 → 今天開盤", 13, INK, "start", 700)
    b += t(20, 168, "② 盤中：今天開盤 → 今天收盤", 13, INK, "start", 700)
    b += line(562, 30, 562, 330, GRID, 1, "3 3")
    for (y0, vals, tot) in ((100, gaps, sum(gaps)), (250, sess, sum(sess))):
        b += hline(70, 664, y0, ZERO)
        for i, v in enumerate(vals + [tot]):
            x = cx[i]
            y1 = y0 - v * s
            b += bar_v(x - 13, y0, y1, 26, UP if v > 0 else DN)
            lab = sgn(v)
            ty = y1 - 7 if v >= 0 else y1 + 16
            b += t(x, ty, lab, 12.5 if i == 5 else 12, INK, "middle", 700 if i == 5 else None)
    for i, dname in enumerate(DAYS):
        b += t(cx[i], 140, dname, 12, MUTED, "middle")
        b += t(cx[i], 345, dname, 12, MUTED, "middle")
    b += t(616, 140, "一週合計", 12.5, INK, "middle", 700)
    b += t(616, 345, "一週合計", 12.5, INK, "middle", 700)
    rows = [[DAYS[i], sgn(gaps[i], 2), sgn(sess[i], 2), sgn(gaps[i] + sess[i], 2)] for i in range(5)]
    rows.append(["一週合計", sgn(sum(gaps), 2), sgn(sum(sess), 2), sgn(sum(gaps) + sum(sess), 2)])
    tbl = table(["日期", "開盤前（點）", "盤中（點）", "當日漲跌（點）"], rows, (1, 2, 3))
    return fig("開盤前漲了 1,583 點，盤中五天合計只漲 72 點",
               "每天拆兩段：上＝前一天收盤到今天開盤；下＝今天開盤到收盤。單位：點",
               svg(360, b, "11/30 到 12/4 加權指數每天開盤前跳空與盤中漲跌的長條圖，開盤前合計上漲 1583 點，盤中合計上漲 72 點"),
               "前一週收盤 39,308.08 點。資料來源：臺灣證券交易所加權指數開高低收（取自中央社、經濟日報等盤後報導），作者計算。",
               tbl)


def wrap_range():
    lo, hi = 39200, 43000
    def y(v):
        return 250 - (v - lo) * 220 / (hi - lo)
    cx = [140, 245, 350, 455, 560]
    b = ""
    for g in (40000, 41000, 42000):
        b += hline(70, 664, y(g)) + t(62, y(g) + 4, f"{g//1000}K", 12, MUTED, "end")
    b += line(70, y(39308.08), 664, y(39308.08), ORG, 1.5, "5 4")
    b += t(662, y(39308.08) - 6, "上週五收盤 39,308", 12, MUTED, "end")
    b += t(70, 16, "灰柱＝當天最高到最低　左短線＝開盤　右短線＝收盤", 12, MUTED)
    prev = 39308.08
    for i, (d, o, h, l, c) in enumerate(WEEK):
        x = cx[i]
        b += f'<rect x="{x-6}" y="{y(h):.0f}" width="12" height="{y(l)-y(h):.0f}" rx="4" fill="{GRAY}"/>'
        b += line(x - 20, y(o), x - 6, y(o), INK, 2)
        b += line(x + 6, y(c), x + 20, y(c), UP if c > o else DN, 3)
        b += t(x, y(h) - 8, f"高低差 {fmt(h-l)}", 12, MUTED, "middle")
        b += t(x, y(l) + 17, f"收 {fmt(c)}", 12.5, INK, "middle", 700)
        b += t(x, y(l) + 32, f"{sgn(c-prev, 2)}", 12, INK, "middle")
        b += t(x, 274, DAYS[i], 12, MUTED, "middle")
        prev = c
    rows = [[DAYS[i], fmt(o, 2), fmt(h, 2), fmt(l, 2), fmt(c, 2), fmt(h - l, 2)] for i, (d, o, h, l, c) in enumerate(WEEK)]
    tbl = table(["日期", "開盤", "最高", "最低", "收盤", "高低差"], rows, (1, 2, 3, 4, 5))
    return fig("每天高低差平均 1,391 點，五天走了 4,391 點的路",
               "加權指數 11/30–12/4 每日開盤、最高、最低、收盤",
               svg(284, b, "11/30 到 12/4 加權指數每日高低區間，12/2 高低差 1771 點最大"),
               "「走了 4,391 點的路」＝五天漲跌點數取絕對值相加；淨前進 1,655 點。資料來源：同上。",
               tbl)


# ───────────────────────── 產業研究 ─────────────────────────
def power_gw():
    rows = [
        ("需求", None, None),
        ("2026 年夜尖峰負載，比 2025 年多出", 1.952, ORG),
        ("已提出申請的 AI 資料中心用電", 1.2, ORG),
        ("2026–2030 半導體與 AI 新增用電（台電估）", 5.0, ORG),
        ("供給", None, None),
        ("核三兩部機組", 1.902, BLUE),
        ("核二兩部機組", 1.970, BLUE),
        ("2026 年新增燃氣機組", 5.2, BLUE),
        ("緩衝", None, None),
        ("2029 年夜尖峰備用容量（十年最低）", 3.0, GRAY),
    ]
    x0, k = 300, 60
    b = ""
    y = 22
    for g in (1, 2, 3, 4, 5):
        b += line(x0 + g * k, 30, x0 + g * k, 318, GRID, 1)
        b += t(x0 + g * k, 334, f"{g} GW", 12, MUTED, "middle")
    b += line(x0, 30, x0, 318, ZERO, 1)
    for lab, v, c in rows:
        if v is None:
            b += t(20, y + 12, lab, 12.5, INK, "start", 700)
            y += 26
            continue
        b += t(20, y + 13, lab, 12, INK)
        b += bar_h(x0, x0 + v * k, y, 18, c)
        vl = "5 以上" if lab.startswith("2026–2030") else fmt(v, 2 if v < 2 and lab[:1] != "已" else 1)
        b += t(x0 + v * k + 6, y + 14, f"{vl} GW", 12.5, INK, "start", 700)
        y += 30
    tbl = table(["項目", "GW", "說明"], [
        ["2026 年夜尖峰負載增加", "1.95", "38,840 MW − 36,888 MW（能源署估）"],
        ["AI 資料中心已申請用電", "約 1.2", "另預備 2–3 GW 給新增需求"],
        ["2026–2030 半導體與 AI 新增用電", "5 以上", "台電估，平均每年約 1 GW"],
        ["核三兩部機組", "1.90", "每部 951 MW"],
        ["核二兩部機組", "1.97", "每部 985 MW"],
        ["2026 年新增燃氣機組", "約 5.2", "台中新一、二號機，興達新二、三號機"],
        ["2029 年夜尖峰備用容量", "約 3.0", "備用容量率 7.1%"],
    ], (1,))
    return fig("核三兩部機 1.9 GW，大約等於夜尖峰一年的成長",
               "單位：GW（百萬瓩），1 GW＝1,000 MW",
               svg(344, b, "需求與供給的發電容量比較：核三 1.9 GW 與 2026 年夜尖峰負載增加 1.95 GW 相近"),
               "資料來源：經濟部能源署《114 年度全國電力資源供需報告》（2026/6）、台電說明（經濟日報、iThome、聯合報報導）、台電核能機組裝置容量。",
               tbl)


def power_timeline():
    def x(yr):
        return 170 + (yr - 2026) * 98
    b = ""
    for i, yr in enumerate(range(2026, 2031)):
        b += line(x(yr), 26, x(yr), 300, GRID, 1)
        b += t(x(yr) + 49, 18, str(yr), 12.5, INK, "middle", 700)
    b += line(x(2031), 26, x(2031), 300, GRID, 1)
    # tight band 2028-2029 night reserve
    b += f'<rect x="{x(2028):.0f}" y="252" width="{x(2030)-x(2028):.0f}" height="34" rx="4" fill="{ACC}" fill-opacity="0.14"/>'
    rows = [
        (56, "核三 自主安檢"), (100, "核三 核安會審查"), (144, "核二 燃料退出＋安檢"),
        (188, "新燃氣機組"), (226, "重電廠新產能"), (269, "夜尖峰備用容量"),
    ]
    for yy, lab in rows:
        b += t(14, yy + 4, lab, 12, INK)
    # 核三 self check: 2026/2 → 2027/8 (18m) solid, → 2028/2 (24m) light
    b += f'<rect x="{x(2026.12):.0f}" y="48" width="{x(2027.62)-x(2026.12):.0f}" height="16" rx="4" fill="{BLUE}"/>'
    b += f'<rect x="{x(2027.62)+2:.0f}" y="48" width="{x(2028.12)-x(2027.62)-2:.0f}" height="16" rx="4" fill="{LIGHT_BLUE}"/>'
    b += t(x(2026.12) + 6, 44, "2026/2 與西屋簽約，估 18–24 個月", 12, MUTED)
    # review
    b += line(x(2027.62), 100, x(2029.6), 100, GRAY, 3, "6 5")
    b += dot(x(2028.5), 100, ACC)
    b += t(x(2028.5), 88, "經濟部長：最快 2028", 12, INK, "middle", 700)
    b += dot(x(2029.4), 100, GRAY)
    b += t(x(2029.4), 120, "台電先前估兩段約 3.5 年", 12, MUTED, "middle")
    # 核二
    b += f'<rect x="{x(2026.25):.0f}" y="136" width="{x(2027.5)-x(2026.25):.0f}" height="16" rx="4" fill="{BLUE}"/>'
    b += f'<rect x="{x(2027.5)+2:.0f}" y="136" width="{x(2028.9)-x(2027.5)-2:.0f}" height="16" rx="4" fill="{LIGHT_BLUE}"/>'
    b += t(x(2028.9) + 8, 149, "→ 結束時間未定", 12, MUTED)
    b += t(x(2027.5) + 8, 167, "2027 年中起安檢，時程比核三長", 12, MUTED)
    # gas
    b += dot(x(2026.5), 188, BLUE)
    b += t(x(2026.5) + 10, 192, "2026 年新增 5.2 GW；十年累計約 26 GW", 12, INK)
    # heavy electric capacity
    b += dot(x(2027.67), 226, BLUE)
    b += t(x(2027.67) + 10, 230, "士電 T4、華城台中廠 2027 下半年投產", 12, INK)
    # reserve
    b += t(x(2028) + 49, 266, "3.3 GW", 12.5, INK, "middle", 700)
    b += t(x(2029) + 49, 266, "3.0 GW（7.1%）", 12.5, INK, "middle", 700)
    b += t(x(2028) + 98, 281, "未來十年最低的兩年", 12, MUTED, "middle")
    return fig("核三的最快時程，正好撞上夜間備用最薄的 2028–2029 年",
               "2026–2030 年主要電力事件；深色＝已知時程，淺色＝估計範圍，虛線＝審查時間未定",
               svg(300, b, "2026 到 2030 年時間軸：核三自主安檢、核安會審查、核二燃料退出、新燃氣機組、重電新產能，以及 2028 與 2029 年夜尖峰備用容量最低"),
               "資料來源：經濟部、台電、核安會公開說明（公視、聯合報、自由時報、經濟日報報導）；能源署電力供需報告；士電、華城法說與新聞報導。",
               None)


def power_backlog():
    data = [("士電", 600, 331.62 * 1.2, "600 億 ÷ 年化 398 億"),
            ("中興電", 431, 239.75 * 1.2, "431 億 ÷ 年化 288 億"),
            ("亞力", 130, 112.73, "130 億 ÷ 法人估全年 113 億")]
    x0, k = 110, 260
    b = ""
    for g, lab in ((0.5, "半年"), (1, "1 年"), (1.5, "1.5 年")):
        b += line(x0 + g * k, 22, x0 + g * k, 150, GRID, 1)
        b += t(x0 + g * k, 166, lab, 12, MUTED, "middle")
    b += line(x0, 22, x0, 150, ZERO, 1)
    y = 30
    for name, bl, rev, note in data:
        yrs = bl / rev
        b += t(98, y + 15, name, 12.5, INK, "end", 700)
        b += bar_h(x0, x0 + yrs * k, y, 22, BLUE)
        b += t(x0 + yrs * k + 8, y + 12, f"約 {yrs:.1f} 年", 12.5, INK, "start", 700)
        b += t(x0 + yrs * k + 8, y + 27, note, 12, MUTED)
        y += 40
    tbl = table(["公司", "在手訂單", "今年營收", "年化營收", "訂單 ÷ 年營收", "今年營收年增"], [
        ["士電", "600 億以上", "331.6 億（1–10 月）", "約 398 億", "約 1.5 年", "+9.4%（1–9 月）"],
        ["中興電", "431 億", "239.8 億（1–10 月）", "約 288 億", "約 1.5 年", "+6.3%（1–10 月）"],
        ["亞力", "130 億以上", "—", "112.7 億（法人估）", "約 1.2 年", "+6.7%（法人估）"],
        ["華城", "AI 資料中心訂單約 200 億", "162.1 億（1–9 月）", "約 216 億", "—", "−0.7%（1–9 月）"],
    ], (2, 3, 4, 5))
    return fig("「能見度到 2030 年」，換算起來手上的單大約夠做 1.2 到 1.5 年",
               "在手訂單 ÷ 一年營收（年）",
               svg(176, b, "士電、中興電在手訂單約等於 1.5 年營收，亞力約 1.2 年"),
               "士電、中興電以 2026 年 1–10 月營收乘 1.2 年化；亞力用永豐投顧預估的 2026 年營收。在手訂單為公司或法人 2026 年 10–11 月的說法。資料來源：公開資訊觀測站月營收（經 Win 投資、經濟日報轉載）、旺得富、優分析。",
               tbl)


# ───────────────────────── 財報解讀 ─────────────────────────
Q = [("2025 Q3", 187.79), ("2025 Q4", 300.94), ("2026 Q1", 490.81), ("2026 Q2", 825.50), ("2026 Q3", 1336.49)]
OCT_NOV = 464.76 + 473.28
Q4E = OCT_NOV + 473.28


def nanya_quarters():
    base, k = 262, 0.13
    cx = [110, 210, 310, 410, 510, 610]
    b = ""
    for g in (500, 1000, 1500):
        b += hline(60, 664, base - g * k) + t(52, base - g * k + 4, fmt(g), 12, MUTED, "end")
    b += hline(60, 664, base, ZERO)
    vals = [v for _, v in Q]
    for i, (q, v) in enumerate(Q):
        x = cx[i]
        b += bar_v(x - 12, base, base - v * k, 24, BLUE)
        b += t(x, base - v * k - 8, fmt(v), 12, INK, "middle")
        if i > 0:
            g = v / vals[i - 1] - 1
            b += t(x, base - v * k - 24, f"季增 +{g*100:.0f}%", 12.5, INK, "middle", 700)
        b += t(x, base + 18, q, 12, MUTED, "middle")
    # Q4 estimate: Oct+Nov solid, Dec assumed light
    x = cx[5]
    y1 = base - OCT_NOV * k
    b += f'<rect x="{x-12}" y="{y1:.0f}" width="24" height="{base-y1:.0f}" fill="{BLUE}"/>'
    y2 = base - Q4E * k
    b += bar_v(x - 12, y1 - 2, y2, 24, LIGHT_BLUE)
    g = Q4E / vals[-1] - 1
    b += t(x, y2 - 8, f"約 {fmt(Q4E)}", 12, INK, "middle")
    b += t(x, y2 - 24, f"季增約 +{g*100:.0f}%", 12.5, INK, "middle", 700)
    b += t(x - 18, y1 + 30, "10＋11 月", 12, MUTED, "end")
    b += t(x - 18, y1 + 45, "實際 938", 12, MUTED, "end")
    b += t(x - 18, y2 + 22, "12 月假設", 12, MUTED, "end")
    b += t(x - 18, y2 + 37, "＝11 月", 12, MUTED, "end")
    b += t(x, base + 18, "2026 Q4（估）", 12, MUTED, "middle")
    rows = [[q, fmt(v, 2), ("+%.1f%%" % ((v / vals[i - 1] - 1) * 100)) if i else "—"] for i, (q, v) in enumerate(Q)]
    rows.append(["2026 Q4（估）", fmt(Q4E, 2), "+%.1f%%" % (g * 100)])
    tbl = table(["季度", "營收（億元）", "季增率"], rows, (1, 2))
    return fig("連續四季每季成長六成，第四季急踩煞車",
               "南亞科單季營收（億元）；第四季的 12 月以 11 月數字代入",
               svg(290, b, "南亞科 2025 第三季到 2026 第四季的單季營收長條圖，前四季季增約六成，第四季估計季增約 6%"),
               "2026 Q1、Q2 由公司公布的前三季累計營收（2,652.8 億元）與 Q3 季增率 61.9% 推算。資料來源：南亞科法說會與月營收公告（經自由時報、時報資訊、TechNews 報導），作者計算。",
               tbl)


def nanya_yoy_slide():
    qs = ["26Q1", "26Q2", "26Q3", "26Q4估", "27Q1", "27Q2", "27Q3", "27Q4"]
    rev = [490.81, 825.50, 1336.49, Q4E, Q4E, Q4E, Q4E, Q4E]
    prev_year = {"26Q3": 187.79, "26Q4估": 300.94, "27Q1": 490.81, "27Q2": 825.50, "27Q3": 1336.49, "27Q4": Q4E}
    cx = [100 + i * 76 for i in range(8)]
    b = ""
    b += t(20, 18, "① 單季營收（億元）", 13, INK, "start", 700)
    base1, k1 = 140, 0.068
    b += hline(60, 664, base1, ZERO)
    for i, q in enumerate(qs):
        c = BLUE if i < 3 else (LIGHT_BLUE if i == 3 else GRAY)
        b += bar_v(cx[i] - 12, base1, base1 - rev[i] * k1, 24, c)
        b += t(cx[i], base1 - rev[i] * k1 - 7, fmt(rev[i]), 12, INK, "middle")
        b += t(cx[i], base1 + 17, q, 12, MUTED, "middle")
    b += t(cx[4] - 12, 18, "2027 年：假設每季都和 2026 Q4 一樣", 12, MUTED)
    b += t(20, 190, "② 跟去年同一季比（年增率）", 13, INK, "start", 700)
    base2, k2 = 340, 0.19
    b += hline(60, 664, base2, ZERO)
    yoys = []
    for i, q in enumerate(qs):
        if q not in prev_year:
            b += t(cx[i], base2 - 6, "—", 12, MUTED, "middle")
            continue
        yy = rev[i] / prev_year[q] - 1
        yoys.append((q, yy))
        b += bar_v(cx[i] - 12, base2, base2 - yy * 100 * k2, 24, UP if i < 4 else "#e6918f")
        b += t(cx[i], base2 - yy * 100 * k2 - 7, f"+{yy*100:.0f}%" if yy > 0.004 else "0%", 12.5, INK, "middle", 700)
    for i, q in enumerate(qs):
        b += t(cx[i], base2 + 17, q, 12, MUTED, "middle")
    rows = [[q, fmt(rev[i], 2), fmt(prev_year[q], 2) if q in prev_year else "—",
             ("+%.1f%%" % ((rev[i] / prev_year[q] - 1) * 100)) if q in prev_year else "—"] for i, q in enumerate(qs)]
    tbl = table(["季度", "營收（億元）", "去年同季", "年增率"], rows, (1, 2, 3))
    return fig("就算營收一毛不少，年增率也會從 612% 一路滑到 0%",
               "南亞科：上＝單季營收，2027 年為假設持平；下＝年增率",
               svg(364, b, "假設 2027 年南亞科每季營收持平，年增率會從 2026 第三季的 612% 降到 2027 第四季的 0%"),
               "假設情境，不是預測：2026 Q4 以 12 月等於 11 月估算，2027 年每季營收都等於這個數字，只為了示範基期效應。26Q1、26Q2 的年增率未列，因為 2025 年上半年的單季營收沒有分開取得。資料來源：南亞科財報與月營收，作者計算。",
               tbl)


# ───────────────────────── 投資觀念 ─────────────────────────
def daily_returns():
    r = calc.r
    n = len(r)
    x0, step = 64, 600 / n
    zero, k = 150, 11.0
    b = ""
    for g in (-5, 5):
        b += hline(56, 664, zero - g * k) + t(52, zero - g * k + 4, f"{'+' if g>0 else '−'}{abs(g)}%", 12, MUTED, "end")
    b += hline(56, 664, zero, ZERO)
    top = {"11/09", "11/24", "11/30"}
    bot = {"11/06", "11/16", "11/20"}
    months = {}
    for i, (d, x, p) in enumerate(r):
        cx = x0 + i * step + step / 2
        months.setdefault(d[:2], cx)
        b += bar_v(cx - 4, zero, zero - x * 100 * k, 8, UP if x > 0 else DN)
        if d in top:
            yy = zero - x * 100 * k
            b += t(cx, yy - 22, d, 12.5, INK, "middle", 700)
            b += t(cx, yy - 8, f"+{x*100:.2f}%", 12, INK, "middle")
        if d in bot:
            yy = zero - x * 100 * k
            b += t(cx, yy + 16, d, 12.5, INK, "middle", 700)
            b += t(cx, yy + 30, f"−{abs(x)*100:.2f}%", 12, INK, "middle")
    for m, lab in (("10", "10 月"), ("11", "11 月"), ("12", "12 月")):
        xm = months[m] - step / 2
        b += line(xm, 262, xm, 272, ZERO, 1)
        b += t(xm + 4, 284, lab, 12, MUTED)
    # 11/30 is in "11" bucket; 12 starts 12/01
    rows = [[d, ("+" if x > 0 else "−") + f"{abs(x)*100:.2f}%", sgn(p, 2)] for d, x, p in r]
    tbl = table(["日期", "漲跌幅", "漲跌點數"], rows, (1, 2))
    return fig("最大的漲和最大的跌，都擠在 11 月",
               "加權指數每日漲跌幅，2026/10/2–12/4（43 個交易日）",
               svg(292, b, "加權指數 43 個交易日的每日漲跌幅，最大漲幅 11/24 +8.99%，最大跌幅 11/20 −6.23%，都集中在 11 月"),
               "資料來源：臺灣證券交易所每日收盤（11/27 取自中央社，11/30–12/4 取自盤後報導），作者計算。",
               tbl)


def miss_days():
    rows = [("全程抱著不動", 84.72, BLUE),
            ("錯過最好的 1 天", 77.73, GRAY),
            ("錯過最好的 3 天", 70.81, GRAY),
            ("錯過最好的 5 天", 66.64, GRAY),
            ("躲過最壞的 5 天", 110.63, GRAY),
            ("最好、最壞各錯過 5 天", 87.01, BLUE)]
    x0, k = 190, 3.9
    b = ""
    for g in (25, 50, 75):
        b += line(x0 + g * k, 14, x0 + g * k, 236, GRID, 1)
        b += t(x0 + g * k, 252, f"{g}", 12, MUTED, "middle")
    b += line(x0 + 100 * k, 14, x0 + 100 * k, 236, ORG, 1.5, "5 4")
    b += t(x0 + 100 * k, 252, "100（本金）", 12, MUTED, "middle")
    b += line(x0, 14, x0, 236, ZERO, 1)
    y = 20
    for lab, v, c in rows:
        b += t(178, y + 15, lab, 12, INK, "end")
        b += bar_h(x0, x0 + v * k, y, 22, c)
        b += t(x0 + v * k + 6, y + 16, f"{v:.2f}", 12.5, INK, "start", 700)
        y += 36
    return fig("錯過最好的 1 天少 7 元；兩邊都錯過，結果跟抱著差不多",
               "2026/10/1 收盤投入 100 元，到 12/4 收盤的價值（元）",
               svg(262, b, "10/1 投入 100 元到 12/4：抱著不動 84.7 元，錯過最好 5 天 66.6 元，躲過最壞 5 天 110.6 元，兩邊各錯過 5 天 87.0 元"),
               "以加權指數收盤價計算，未含股利與交易成本；「錯過」指那一天收盤前剛好沒有持股。最好的 5 天：11/24、11/09、11/30、11/11、10/05；最壞的 5 天：11/20、11/16、11/25、11/06、11/19。資料來源：作者計算。",
               None)


ALL = {
    "wrap_gap": wrap_gap_session, "wrap_range": wrap_range,
    "power_gw": power_gw, "power_timeline": power_timeline, "power_backlog": power_backlog,
    "nanya_q": nanya_quarters, "nanya_yoy": nanya_yoy_slide,
    "daily_ret": daily_returns, "miss_days": miss_days,
}
