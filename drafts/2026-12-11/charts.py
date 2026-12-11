"""Charts for the 2026-12-11 week. Run from repo root: python3 drafts/2026-12-11/gen.py"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(pathlib.Path(__file__).parent))
from tools.svg import *
from data import *

LIGHT_BLUE = "#9dbbd9"


def line(x1, y1, x2, y2, color, w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{color}" stroke-width="{w}"{d}/>'


def poly(pts, color, w=2.5):
    p = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    return f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'


def box(x, y, w, h, fill, stroke):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'


def arrow(x1, y1, x2, y2, color=MUTED):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    hx, hy = x2 - 8 * math.cos(a), y2 - 8 * math.sin(a)
    l = (hx - 4 * math.sin(a), hy + 4 * math.cos(a)); r = (hx + 4 * math.sin(a), hy - 4 * math.cos(a))
    return (line(x1, y1, hx, hy, color, 1.5) +
            f'<polygon points="{x2:.0f},{y2:.0f} {l[0]:.0f},{l[1]:.0f} {r[0]:.0f},{r[1]:.0f}" fill="{color}"/>')


def sgn(v, d=0):
    return ("+" if v > 0 else "−" if v < 0 else "") + fmt(abs(v), d)


DAYS2 = ["12/7（一）", "12/8（二）", "12/9（三）", "12/10（四）", "12/11（五）"]


def split(week, prev):
    out = []
    for d, o, h, l, c in week:
        out.append((d, o - prev, c - o)); prev = c
    return out


# ───────────────────────── 盤後整理 ─────────────────────────
def wrap_gap_session():
    rows = split(W2, W1[-1][4])
    gaps = [g for _, g, _ in rows]; sess = [s for _, _, s in rows]
    cx = [128, 222, 316, 410, 504, 616]
    s = 0.028
    b = t(20, 18, "① 開盤前：前一天收盤 → 今天開盤", 13, INK, "start", 700)
    b += t(20, 186, "② 盤中：今天開盤 → 今天收盤", 13, INK, "start", 700)
    b += line(562, 30, 562, 330, GRID, 1, "3 3")
    for (y0, vals, tot) in ((70, gaps, sum(gaps)), (230, sess, sum(sess))):
        b += hline(70, 664, y0, ZERO)
        for i, v in enumerate(vals + [tot]):
            x = cx[i]; y1 = y0 - v * s
            b += bar_v(x - 13, y0, y1, 26, UP if v > 0 else DN)
            ty = y1 - 7 if v >= 0 else y1 + 16
            b += t(x, ty, sgn(v), 12.5 if i == 5 else 12, INK, "middle", 700 if i == 5 else None)
    for i, dn in enumerate(DAYS2):
        b += t(cx[i], 344, dn, 12, MUTED, "middle")
    b += t(616, 344, "一週合計", 12.5, INK, "middle", 700)
    tbl = table(["日期", "開盤前（點）", "盤中（點）", "當日漲跌（點）"],
                [[DAYS2[i], sgn(gaps[i], 2), sgn(sess[i], 2), sgn(gaps[i] + sess[i], 2)] for i in range(5)] +
                [["一週合計", sgn(sum(gaps), 2), sgn(sum(sess), 2), sgn(sum(gaps) + sum(sess), 2)]], (1, 2, 3))
    return fig("這週盤中跌了 2,553 點，比開盤前的跳空還多",
               "每天拆兩段：上＝前一天收盤到今天開盤；下＝今天開盤到收盤。單位：點",
               svg(354, b, "12/7 到 12/11 加權指數每天開盤前跳空與盤中漲跌，開盤前合計下跌 1596 點，盤中合計下跌 2553 點"),
               "前一週收盤 40,963.46 點。資料來源：臺灣證券交易所加權指數開高低收（取自中央社、Win 投資、經濟日報等盤後報導），作者計算。",
               tbl)


def wrap_cumulative():
    rows = split(W1, PREV_W1) + split(W2, W1[-1][4])
    cg, cs = [0], [0]
    for _, g, s in rows:
        cg.append(cg[-1] + g); cs.append(cs[-1] + s)
    labels = ["11/27"] + [d for d, _, _ in rows]
    x0, step = 80, 52
    def y(v):
        return 30 + (1600 - v) * 0.0634
    b = ""
    for g in (1000, 0, -1000, -2000):
        b += hline(64, 664, y(g), ZERO if g == 0 else GRID) + t(58, y(g) + 4, sgn(g) if g else "0", 12, MUTED, "end")
    b += line(x0 + 5.5 * step, 26, x0 + 5.5 * step, 300, GRID, 1, "3 3")
    b += t(x0 + 2.5 * step, 18, "上週（11/30–12/4）", 12, MUTED, "middle")
    b += t(x0 + 8 * step, 18, "這週（12/7–12/11）", 12, MUTED, "middle")
    pg = [(x0 + i * step, y(v)) for i, v in enumerate(cg)]
    ps = [(x0 + i * step, y(v)) for i, v in enumerate(cs)]
    b += poly(pg, BLUE) + poly(ps, ORG)
    for (x, yy) in pg: b += dot(x, yy, BLUE, 3.5)
    for (x, yy) in ps: b += dot(x, yy, ORG, 3.5)
    b += t(pg[-1][0] + 8, pg[-1][1] + 4, f"開盤前 {sgn(cg[-1])}", 12.5, INK, "start", 700) if False else ""
    b += t(pg[-1][0] + 10, pg[-1][1] - 2, "開盤前", 12, MUTED) + t(pg[-1][0] + 10, pg[-1][1] + 13, sgn(cg[-1]), 12.5, INK, "start", 700)
    b += t(ps[-1][0] + 10, ps[-1][1] - 2, "盤中", 12, MUTED) + t(ps[-1][0] + 10, ps[-1][1] + 13, sgn(cs[-1]), 12.5, INK, "start", 700)
    b += t(pg[5][0], pg[5][1] - 12, f"{sgn(cg[5])}", 12, INK, "middle")
    b += t(ps[5][0], ps[5][1] + 18, f"{sgn(cs[5])}", 12, INK, "middle")
    for i, lab in enumerate(labels):
        b += t(x0 + i * step, 318, lab, 11.5, MUTED, "middle")
    tbl = table(["日期", "開盤前累計（點）", "盤中累計（點）"],
                [[labels[i], sgn(cg[i], 2), sgn(cs[i], 2)] for i in range(1, len(labels))], (1, 2))
    return fig("兩週加起來，開盤前的漲跌幾乎抵銷，跌幅全在白天",
               "11/27 收盤起算，「開盤前跳空」與「盤中漲跌」各自累計（點）",
               svg(328, b, "兩週累計：開盤前跳空累計負 13 點，盤中漲跌累計負 2481 點"),
               "藍線：每天開盤價減前一天收盤價的累計；橘線：每天收盤價減開盤價的累計。兩條線相加就是指數的實際漲跌。資料來源：同上。",
               tbl)


# ───────────────────────── 產業研究 ─────────────────────────
def server_yoy():
    data = [("緯創", 5608.67, 99.86), ("廣達", 3702.44, 91.89), ("緯穎", 1715.66, 77.08), ("鴻海", 12607.97, 49.33)]
    x0, k = 110, 4.2
    b = ""
    for g in (25, 50, 75, 100):
        b += line(x0 + g * k, 14, x0 + g * k, 176, GRID, 1) + t(x0 + g * k, 192, f"+{g}%", 12, MUTED, "middle")
    b += line(x0, 14, x0, 176, ZERO, 1)
    y = 22
    for name, rev, yoy in data:
        b += t(98, y + 15, name, 12.5, INK, "end", 700)
        b += bar_h(x0, x0 + yoy * k, y, 22, BLUE)
        b += t(x0 + yoy * k + 8, y + 12, f"+{yoy:.1f}%", 12.5, INK, "start", 700)
        b += t(x0 + yoy * k + 8, y + 27, f"11 月 {fmt(rev, 0)} 億元", 12, MUTED)
        y += 40
    tbl = table(["公司", "11 月營收（億元）", "月增", "年增", "1–11 月累計年增"], [
        ["緯創", "5,608.67", "+39.31%", "+99.86%", "+99.57%"],
        ["廣達", "3,702.44", "+4.81%", "+91.89%", "+99.05%"],
        ["緯穎", "1,715.66", "+3.90%", "+77.08%", "+56.67%"],
        ["鴻海", "12,607.97", "−3.40%", "+49.33%", "+41.44%"],
    ], (1, 2, 3, 4))
    return fig("11 月營收：AI 伺服器組裝廠年增五成到一倍",
               "2026 年 11 月營收年增率",
               svg(200, b, "緯創、廣達 11 月營收年增約九成到一倍，緯穎 77%，鴻海 49%"),
               "資料來源：各公司 11 月營收公告（經中央社、新頭殼、非凡新聞報導）。",
               tbl)


def server_chain():
    b = ""
    # columns
    cols = [(20, "晶片製造", ["台積電"]), (160, "晶片設計", ["輝達 GPU", "聯發科、博通 ASIC"]),
            (320, "伺服器組裝", ["鴻海、廣達", "緯創、緯穎", "技嘉、華碩等"])]
    for x, head, items in cols:
        b += t(x + 60, 22, head, 12.5, MUTED, "middle")
        b += box(x, 34, 120, 110, "#f6f3ec", ZERO)
        for i, it in enumerate(items):
            b += t(x + 60, 70 + i * 24 - (len(items) - 1) * 6, it, 12.5, INK, "middle", 700)
    b += arrow(142, 89, 158, 89) + arrow(282, 89, 318, 89)
    # buyers
    b += t(560, 22, "最後是誰出錢", 12.5, MUTED, "middle")
    buyers = [(34, BLUE, "① 大型雲端", "Google、亞馬遜、微軟、Meta", "用自己的現金流買"),
              (124, ORG, "② 新雲端／區域雲端", "CoreWeave、Nebius 等", "常靠借錢買 GPU 再出租"),
              (214, GRAY, "③ 企業、主權 AI", "各國政府、大型企業", "規模較小、案子分散")]
    for y, c, h1, h2, h3 in buyers:
        b += box(470, y, 200, 76, SURF, c)
        b += f'<rect x="470" y="{y}" width="6" height="76" rx="3" fill="{c}"/>'
        b += t(486, y + 22, h1, 12.5, INK, "start", 700)
        b += t(486, y + 42, h2, 12, MUTED)
        b += t(486, y + 60, h3, 12, MUTED)
        b += arrow(442, 89, 466, y + 38)
    b += t(20, 184, "這週的三個衝擊，都打在 ② 這一層：", 12.5, INK, "start", 700)
    b += t(20, 208, "・Fed 升息、借錢變貴，分析師下修新雲端 2027–2030 年資本支出約 40%", 12, INK)
    b += t(20, 230, "・輝達重查台灣出貨，供應鏈業者說只查出貨給二線客戶的廠商", 12, INK)
    b += t(20, 252, "・輝達對區域雲端改「只租不賣」，大型雲端不受影響", 12, INK)
    return fig("AI 伺服器的錢從哪裡來：同一台機器，三種買家",
               "簡化的產業鏈結構；右邊三種買家的付款能力差很多",
               svg(300, b, "AI 伺服器產業鏈：台積電製造晶片，輝達與 ASIC 廠設計，台灣組裝廠組裝，最後由大型雲端、新雲端、企業與主權 AI 三種買家付錢"),
               "公司名稱為舉例，不代表各家的客戶比重。資料來源：Bloomberg Intelligence（經 Seeking Alpha、Yahoo Finance 轉述）、世界日報、新頭殼、經濟日報。",
               None)


def server_exposure():
    b = t(20, 18, "① 新雲端業者 2027–2030 年資本支出預估（億美元）", 13, INK, "start", 700)
    x0, k = 150, 0.033
    rows = [("原本預估", 12700, GRAY), ("最新預估", 7548, ORG)]
    y = 34
    for lab, v, c in rows:
        b += t(138, y + 15, lab, 12.5, INK, "end")
        b += bar_h(x0, x0 + v * k, y, 22, c)
        b += t(x0 + v * k + 8, y + 16, f"{fmt(v)}", 12.5, INK, "start", 700)
        y += 36
    b += t(x0 + 7548 * k + 70, 104 - 2, "少了約 40%", 12, MUTED) if False else ""
    b += t(20, 132, "② 輝達單季營收和台灣的關係（億美元，截至 2026/10/25 的一季）", 13, INK, "start", 700)
    k2 = 0.36
    rows2 = [("輝達單季營收", 1158, GRAY), ("總部在台灣的客戶", 303, BLUE), ("可能受出貨延誤影響", 35, ACC)]
    y = 148
    for lab, v, c in rows2:
        b += t(138, y + 15, lab, 12.5, INK, "end")
        b += bar_h(x0, x0 + v * k2, y, 22, c)
        lab2 = "30–40" if v == 35 else fmt(v)
        b += t(x0 + v * k2 + 8, y + 16, lab2, 12.5, INK, "start", 700)
        y += 36
    tbl = table(["項目", "數字", "說明"], [
        ["新雲端 2027–2030 資本支出（原預估）", "1.27 兆美元", "Bloomberg Intelligence"],
        ["新雲端 2027–2030 資本支出（新預估）", "7,548 億美元", "下修約 40%"],
        ["輝達單季營收", "1,158 億美元", "截至 2026/10/25 的一季，年增 103%"],
        ["其中總部在台灣的客戶", "303 億美元", "占四分之一以上"],
        ["台灣供應鏈每季可能受影響營收", "30–40 億美元", "若出貨延誤（世界日報引述）"],
    ], (1,))
    return fig("借錢的買家縮手：新雲端支出預估砍掉四成",
               "上：分析師對新雲端業者四年資本支出的預估；下：輝達營收裡跟台灣有關的部分",
               svg(268, b, "新雲端 2027 到 2030 年資本支出預估從 1.27 兆美元下修到 7548 億美元；輝達單季營收 1158 億美元，其中總部在台灣的客戶 303 億美元，可能受影響 30 到 40 億美元"),
               "資料來源：Bloomberg Intelligence（12/7，經 Seeking Alpha、Tokenpost 轉述）；輝達向 SEC 提交的文件（經世界日報、人民報報導）。",
               tbl)


# ───────────────────────── 財報解讀 ─────────────────────────
TS = dict(name="台積電", m1=5868.90, m2=5619.07, lo=16631.4, hi=17267.4)
MT = dict(name="聯發科", m1=550.26, m2=715.05, lo=2101.0, hi=2218.0)
for d in (TS, MT):
    d["mid"] = (d["lo"] + d["hi"]) / 2


def guide_progress():
    x0, k = 120, 4.6  # 100% -> 460px
    b = ""
    for g in (25, 50, 75, 100):
        b += line(x0 + g * k, 26, x0 + g * k, 170, GRID if g != 100 else ZERO, 1, None if g != 100 else "5 4")
        b += t(x0 + g * k, 186, f"{g}%", 12, MUTED, "middle")
    b += t(x0 + 100 * k, 18, "財測中位數", 12, MUTED, "middle")
    y = 40
    for d in (TS, MT):
        p1 = d["m1"] / d["mid"] * 100; p2 = d["m2"] / d["mid"] * 100; p3 = 100 - p1 - p2
        b += t(108, y + 22, d["name"], 12.5, INK, "end", 700)
        xa = x0; xb = x0 + p1 * k; xc = xb + p2 * k; xd = x0 + 100 * k
        b += f'<rect x="{xa:.0f}" y="{y}" width="{xb-xa-1:.0f}" height="34" fill="#7fa8d1"/>'
        b += f'<rect x="{xb+1:.0f}" y="{y}" width="{xc-xb-2:.0f}" height="34" fill="#c3d6ea"/>'
        b += f'<rect x="{xc+1:.0f}" y="{y}" width="{xd-xc-1:.0f}" height="34" fill="none" stroke="{ORG}" stroke-width="2" stroke-dasharray="4 3"/>'
        b += t((xa + xb) / 2, y + 22, f"10 月 {p1:.0f}%", 12, INK, "middle", 700)
        b += t((xb + xc) / 2, y + 22, f"11 月 {p2:.0f}%", 12, INK, "middle", 700)
        b += t((xc + xd) / 2, y + 22, f"12 月要 {p3:.0f}%", 12, INK, "middle", 700)
        lo = d["lo"] / d["mid"] * 100; hi = d["hi"] / d["mid"] * 100
        b += line(x0 + lo * k, y + 40, x0 + hi * k, y + 40, INK, 2)
        b += line(x0 + lo * k, y + 36, x0 + lo * k, y + 44, INK, 2) + line(x0 + hi * k, y + 36, x0 + hi * k, y + 44, INK, 2)
        b += t(x0 + hi * k + 6, y + 44, "財測區間", 12, MUTED)
        y += 70
    rows = []
    for d in (TS, MT):
        s = d["m1"] + d["m2"]
        rows.append([d["name"], fmt(d["m1"], 2), fmt(d["m2"], 2), fmt(s, 2),
                     f"{fmt(d['lo'],1)}–{fmt(d['hi'],1)}", f"{s/d['hi']*100:.1f}%–{s/d['lo']*100:.1f}%"])
    tbl = table(["公司", "10 月", "11 月", "兩個月合計", "第四季財測", "達成率"], rows, (1, 2, 3, 4, 5))
    return fig("兩個月走完的進度：台積電快七成，聯發科不到六成",
               "以第四季財測中位數為 100%，10、11 月各占多少、12 月還要多少（億元）",
               svg(196, b, "台積電 10 月與 11 月合計約達財測中位數 68%，聯發科約 59%，12 月分別還要約 32% 與 41%"),
               "台積電財測為 523–543 億美元、以 1 美元兌 31.8 元換算；聯發科財測以 31.7 元換算。資料來源：兩家公司月營收公告與法說會（經中央社、經濟日報、自由時報、時報資訊報導），作者計算。",
               tbl)


def dec_needed():
    b = ""
    zero = 300; k = 7.5
    b += line(zero, 20, zero, 240, ZERO, 1.5)
    for g in (-10, 10, 20, 30):
        b += line(zero + g * k, 20, zero + g * k, 240, GRID, 1)
        b += t(zero + g * k, 256, f"{'+' if g > 0 else '−'}{abs(g)}%", 12, MUTED, "middle")
    b += t(zero, 256, "0", 12, MUTED, "middle")
    y = 26
    for d in (TS, MT):
        b += t(20, y + 12, d["name"], 13, INK, "start", 700)
        y += 20
        for lab, g in (("達財測下限", d["lo"]), ("達中位數", d["mid"]), ("達上限", d["hi"])):
            need = g - d["m1"] - d["m2"]
            pct = (need / d["m2"] - 1) * 100
            b += t(zero - 130, y + 13, lab, 12, INK, "end") if False else ""
            b += t(150, y + 13, lab, 12, INK, "end")
            x1 = zero + pct * k
            if pct >= 0:
                b += bar_h(zero, x1, y, 18, UP)
                b += t(x1 + 6, y + 13, f"+{pct:.1f}%（{fmt(need)} 億）", 12, INK, "start", 700)
            else:
                b += bar_h(x1, zero, y, 18, DN)
                b += t(zero + 6, y + 13, f"−{abs(pct):.1f}%（{fmt(need)} 億）", 12, INK, "start", 700)
            y += 26
        y += 8
    return fig("台積電 12 月少 8% 也達標；聯發科要再多 17% 才碰到下限",
               "12 月營收需要比 11 月多（+）或可以少（−）多少",
               svg(266, b, "台積電 12 月營收比 11 月少 8.5% 仍可達財測下限；聯發科 12 月需比 11 月多 16.9% 才達下限，多 33.2% 才達上限"),
               "計算方式：（財測 − 10 月 − 11 月）÷ 11 月營收 − 1。資料來源：同上，作者計算。",
               None)


# ───────────────────────── 投資觀念 ─────────────────────────
def nsf_ammo():
    rows = [("2000 年成立時", "5,000 億元，占當時市值", 5.43, GRAY),
            ("現在：法定規模", "5,000 億元，占市值 143 兆元", 0.35, BLUE),
            ("現在：實際常用的銀行額度", "2,000 億元，占市值", 0.14, ACC)]
    x0, k = 250, 60
    b = ""
    for g in (1, 2, 3, 4, 5):
        b += line(x0 + g * k, 14, x0 + g * k, 150, GRID, 1) + t(x0 + g * k, 166, f"{g}%", 12, MUTED, "middle")
    b += line(x0, 14, x0, 150, ZERO, 1)
    y = 20
    for lab, note, v, c in rows:
        b += t(238, y + 12, lab, 12.5, INK, "end", 700)
        b += t(238, y + 28, note, 12, MUTED, "end")
        b += bar_h(x0, x0 + v * k, y + 4, 22, c)
        b += t(x0 + v * k + 8, y + 20, f"{v:.2f}%", 12.5, INK, "start", 700)
        y += 44
    return fig("國安基金的子彈，從市值的 5% 縮到 0.35%",
               "國安基金可運用資金占台股市值的比例",
               svg(176, b, "國安基金 5000 億元在 2000 年占市值 5.43%，現在只占 0.35%，實際常用的 2000 億元只占 0.14%"),
               "國安基金法定規模 5,000 億元＝向金融機構借款上限 2,000 億元＋向四大基金借用上限 3,000 億元，歷次護盤幾乎只用銀行額度。市值為上市櫃合計。資料來源：國家金融安定基金設置及管理條例、財政部說明（聯合報）、旺得富（12/8），作者計算。",
               None)


def nsf_path():
    data = [(d, c) for d, c in CLOSES]
    n = len(data)
    x0, x1 = 64, 600
    step = (x1 - x0) / (n - 1)
    lo, hi = 35000, 51000
    def y(v):
        return 220 - (v - lo) * 200 / (hi - lo)
    b = ""
    for g in (36000, 40000, 44000, 48000):
        b += hline(56, 664, y(g)) + t(52, y(g) + 4, f"{g//1000}K", 12, MUTED, "end")
    pts = [(x0 + i * step, y(c)) for i, (d, c) in enumerate(data)]
    b += poly(pts, BLUE, 2)
    i6 = [d for d, _ in data].index(NSF_DATE)
    b += line(pts[i6][0], y(NSF_CLOSE), 664, y(NSF_CLOSE), ORG, 1.5, "5 4")
    b += dot(pts[i6][0], pts[i6][1], ORG, 5)
    b += t(pts[i6][0] - 8, pts[i6][1] + 20, "11/6 國安基金決議進場", 12, INK, "end", 700)
    b += t(pts[i6][0] - 8, pts[i6][1] + 35, f"收 {fmt(NSF_CLOSE, 2)} 點", 12, MUTED, "end")
    b += dot(pts[-1][0], pts[-1][1], ACC, 5)
    b += t(pts[-1][0] + 8, pts[-1][1] + 4, "12/11", 12, INK, "start", 700)
    b += t(pts[-1][0] + 8, pts[-1][1] + 19, f"{fmt(data[-1][1])}", 12, MUTED)
    b += t(pts[-1][0] + 8, pts[-1][1] + 34, "−7.3%", 12, INK, "start", 700)
    imax = max(range(n), key=lambda i: data[i][1])
    b += t(pts[imax][0], pts[imax][1] - 10, f"{data[imax][0]} 收盤高點 {fmt(data[imax][1])}", 12, MUTED, "start")
    for i, (d, c) in enumerate(data):
        if d in ("10/01", "11/02", "12/01"):
            b += t(pts[i][0], 244, {"10/01": "10 月", "11/02": "11 月", "12/01": "12 月"}[d], 12, MUTED, "start")
    return fig("國安基金進場一個多月，指數還比進場那天低 7%",
               "加權指數每日收盤，2026/10/1–12/11",
               svg(254, b, "加權指數從 10 月初近 5 萬點跌到 12 月 11 日 36814 點，11 月 6 日國安基金決議進場時為 39701 點"),
               "資料來源：臺灣證券交易所每日收盤（部分日期取自中央社、經濟日報盤後報導）；國安基金 11/6 決議進場（中央社）。",
               None)


def recovery_curve():
    x0, kx = 70, 10.6   # 0..50% loss
    y0, ky = 230, 2.0   # 0..100% gain
    b = ""
    for g in (25, 50, 75, 100):
        b += hline(64, 664, y0 - g * ky) + t(58, y0 - g * ky + 4, f"+{g}%", 12, MUTED, "end")
    b += hline(64, 664, y0, ZERO)
    for L in (10, 20, 30, 40, 50):
        b += t(x0 + L * kx, y0 + 18, f"−{L}%", 12, MUTED, "middle")
    pts = [(x0 + L / 2 * kx, y0 - (1 / (1 - L / 200) - 1) * 100 * ky) for L in range(0, 101)]
    b += poly(pts, BLUE)
    diag = [(x0, y0), (x0 + 50 * kx, y0 - 50 * ky)]
    b += line(*diag[0], *diag[1], GRAY, 1.5, "5 4")
    b += t(x0 + 50 * kx - 4, y0 - 50 * ky + 45, "虛線：如果漲跌對稱（實際上不是）", 12, MUTED, "end")
    for L, lab in ((7.3, "從 11/6 算：−7.3% → 要 +7.8%"), (26.3, "從今年高點算：−26.3% → 要 +35.7%"), (50, "−50% → 要 +100%")):
        g = (1 / (1 - L / 100) - 1) * 100
        x, yy = x0 + L * kx, y0 - g * ky
        b += dot(x, yy, ACC if L == 26.3 else ORG, 5)
        if L == 7.3:
            b += line(x, yy - 6, 150, 112, MUTED, 1) + t(80, 104, lab, 12, INK, "start", 700)
        elif L == 26.3:
            b += t(x - 12, yy - 16, lab, 12, INK, "end", 700)
        else:
            b += t(x - 10, yy - 8, lab, 12, INK, "end", 700)
    return fig("跌 26% 要漲 36% 才回得去：回本的不對稱",
               "橫軸：從高點跌了多少；縱軸：要漲多少才能回到原點",
               svg(256, b, "虧損與回本所需漲幅的曲線：跌 26.3% 需要漲 35.7%，跌 50% 需要漲 100%"),
               "公式：回本所需漲幅＝1 ÷（1 − 跌幅）− 1。今年高點 49,968 點為盤中高點（中央社）。資料來源：作者計算。",
               None)


ALL = {
    "wrap_gap": wrap_gap_session, "wrap_cum": wrap_cumulative,
    "server_yoy": server_yoy, "server_chain": server_chain, "server_exposure": server_exposure,
    "guide_progress": guide_progress, "dec_needed": dec_needed,
    "nsf_ammo": nsf_ammo, "nsf_path": nsf_path, "recovery": recovery_curve,
}
