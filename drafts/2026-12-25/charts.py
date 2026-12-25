"""Charts for the 2026-12-25 week. Run from repo root: python3 drafts/2026-12-25/gen.py"""
import sys, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.svg import *

LIGHT = "#9dbbd9"

_svg = svg
def svg(h, body, label):
    """keep labels like 12.0% intact (tools.svg strips trailing .0)"""
    return _svg(h, body.replace(".", "\u00a7"), label).replace("\u00a7", ".")

def line(x1, y1, x2, y2, color, w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{color}" stroke-width="{w}"{d}/>'

def poly(pts, color, w=2.5, dash=None):
    p = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{d}/>'

def sgn(v, d=0):
    return ("+" if v > 0 else "−" if v < 0 else "") + fmt(abs(v), d)

def legend(x, y, color, label, dash=False):
    if dash:
        return line(x, y - 4, x + 18, y - 4, color, 2.5, "5 4") + t(x + 24, y, label, 12, INK)
    return f'<rect x="{x}" y="{y-10}" width="12" height="12" rx="2" fill="{color}"/>' + t(x + 18, y, label, 12, INK)

# ── 盤後整理資料（臺灣證券交易所，經中央社、風傳媒、MoneyDJ、vocus 等報導；法人單位：億元）──
DAYS = ["12/21（一）", "12/22（二）", "12/23（三）", "12/24（四）"]
SD = ["12/21", "12/22", "12/23", "12/24"]
PREV = 38437.38
CLOSE = [39520.69, 38667.49, 37271.13, 38040.02]
FOR = [472.15, -158.10, 103.90, 252.99]
TRU = [32.91, -33.27, -77.19, -27.09]
DEA = [97.82, 0.11, -58.75, 20.69]
NS = [104631, 107488, 105166, 98603, 99484]  # 12/18..12/24 外資台指期淨空單

def wrap_path():
    """daily point changes vs net weekly change"""
    ch = [CLOSE[0] - PREV] + [CLOSE[i] - CLOSE[i - 1] for i in range(1, 4)]
    net = CLOSE[-1] - PREV
    xs = [120, 220, 320, 420, 580]
    y0 = 190; s = 0.1
    b = ""
    for g in (-1500, -1000, -500, 0, 500, 1000):
        b += hline(70, 664, y0 - g * s, ZERO if g == 0 else GRID) + t(64, y0 - g * s + 4, sgn(g) if g else "0", 12, MUTED, "end")
    for x, v in zip(xs[:4], ch):
        col = UP if v > 0 else DN
        b += bar_v(x - 18, y0, y0 - v * s, 36, col)
        ty = y0 - v * s - 8 if v > 0 else y0 - v * s + 18
        b += t(x, ty, sgn(v, 0), 13, INK, "middle", 700)
    b += bar_v(xs[4] - 18, y0, y0 - net * s, 36, ACC)
    b += t(xs[4], y0 - net * s + 18, sgn(net, 0), 13, INK, "middle", 700)
    b += line(500, 40, 500, 350, GRID, 1, "3 3")
    for x, l in zip(xs, SD + ["一週合計"]):
        b += t(x, 368, l, 12, MUTED if l != "一週合計" else INK, "middle", 700 if l == "一週合計" else None)
    tot = sum(abs(v) for v in ch)
    b += t(580, 60, f"四天總路程", 12, MUTED, "middle") + t(580, 78, f"{fmt(tot)} 點", 13, INK, "middle", 700)
    tbl = table(["日期", "收盤", "漲跌（點）", "漲跌幅"],
                [[DAYS[i], fmt(CLOSE[i], 2), sgn(ch[i], 2), sgn((CLOSE[i] / ([PREV] + CLOSE)[i] - 1) * 100, 2) + "%"] for i in range(4)] +
                [["一週（對 12/18 收盤 38,437.38）", fmt(CLOSE[-1], 2), sgn(net, 2), sgn((CLOSE[-1] / PREV - 1) * 100, 2) + "%"]], (1, 2, 3))
    return fig("四天上下走了 4,102 點，週線只退 397 點",
               "加權指數每日漲跌點數，最右為一週淨變化；紅＝漲、綠＝跌",
               svg(380, b, "12/21 漲 1083 點、12/22 跌 853 點、12/23 跌 1396 點、12/24 漲 769 點，一週合計跌 397 點，總路程 4102 點"),
               "資料來源：臺灣證券交易所每日收盤（經中央社、MoneyDJ、風傳媒、vocus 盤後整理報導），作者計算。12/25 行憲紀念日休市。", tbl)

STK = [("中華資安", 516.0, 688.0), ("精誠", 192.0, 235.5), ("安碁資訊", 333.0, 376.0), ("中信金", 52.8, 56.4),
       ("台塑化", 72.3, 76.6), ("萬海", 98.5, 103.0), ("鴻海", 222.5, 225.0), ("台積電", 2125.0, 2120.0),
       ("台達電", 1050.0, 1035.0), ("聯發科", 3630.0, 3515.0), ("兆豐金", 44.75, 42.7), ("南亞科", 289.0, 270.0),
       ("奇鋐", 2505.0, 2325.0), ("金像電", 680.0, 612.0), ("台光電", 3780.0, 3250.0)]

def wrap_rotation():
    rows = [(n, (c / p - 1) * 100, p, c) for n, p, c in STK]
    rows += [("加權指數", (38040.02 / 38437.38 - 1) * 100, 38437.38, 38040.02), ("櫃買指數", (290.22 / 300.16 - 1) * 100, 300.16, 290.22)]
    rows.sort(key=lambda r: -r[1])
    zx = 300; s = 9.0
    b = hline(0, 0, 0)
    y = 14
    for n, v, p, c in rows:
        idx = n in ("加權指數", "櫃買指數")
        col = ORG if idx else (UP if v > 0 else DN)
        b += t(96, y + 14, n, 12.5 if idx else 12, INK, "end", 700 if idx else None)
        b += bar_h(zx, zx + v * s, y + 2, 16, col)
        if v >= 0:
            b += t(zx + v * s + 6, y + 15, sgn(v, 2) + "%", 12, INK)
        else:
            b += t(zx + v * s - 6, y + 15, sgn(v, 2) + "%", 12, INK, "end")
        y += 26
    b += line(zx, 8, zx, y + 2, ZERO, 1)
    tbl = table(["名稱", "12/18 收盤", "12/24 收盤", "週漲跌幅"],
                [[n, fmt(p, 2), fmt(c, 2), sgn(v, 2) + "%"] for n, v, p, c in rows], (1, 2, 3))
    return fig("資安股一週漲三成，PCB 材料股跌一成多，台積電幾乎沒動",
               "12/18 收盤到 12/24 收盤的漲跌幅；橘色為大盤指數",
               svg(y + 10, b, "中華資安週漲 33.3%、精誠 22.7%，台光電週跌 14.0%、金像電 10.0%，台積電 −0.2%，加權指數 −1.0%，櫃買指數 −3.3%"),
               "資料來源：臺灣證券交易所、證券櫃檯買賣中心每日收盤（本站每日盤前報告追蹤的個股），作者計算。櫃買指數 12/18 收盤由 12/21 收盤 304.80 點、漲 4.64 點回推。", tbl)

def wrap_cashfut():
    xs = [110, 250, 390, 530, 640]
    labels = ["12/18", "12/21", "12/22", "12/23", "12/24"]
    b = t(20, 18, "① 外資現貨買賣超（億元）", 13, INK, "start", 700)
    y0 = 140; s = 0.18
    b += hline(70, 664, y0, ZERO)
    for x, v in zip(xs[1:], FOR):
        col = UP if v > 0 else DN
        b += bar_v(x - 16, y0, y0 - v * s, 32, col)
        ty = y0 - v * s - 7 if v > 0 else y0 - v * s + 16
        b += t(x, ty, sgn(v, 2), 12, INK, "middle", 700)
    b += t(20, 210, "② 外資台指期淨空單（口）", 13, INK, "start", 700)
    def y2(v): return 240 + (108000 - v) * 0.012
    for g in (98000, 102000, 106000):
        b += hline(70, 664, y2(g)) + t(64, y2(g) + 4, fmt(g), 12, MUTED, "end")
    b += poly([(x, y2(v)) for x, v in zip(xs, NS)], ACC)
    for x, v in zip(xs, NS):
        b += dot(x, y2(v), ACC) + t(x, y2(v) - 10, fmt(v), 12, INK, "middle")
    for x, l in zip(xs, labels):
        b += t(x, 372, l, 12, MUTED, "middle")
    tbl = table(["日期", "外資現貨（億元）", "外資台指期淨空單（口）"],
                [["12/18（五）", "—", fmt(NS[0])]] + [[DAYS[i], sgn(FOR[i], 2), fmt(NS[i + 1])] for i in range(4)], (1, 2))
    return fig("現貨四天買了 671 億，期貨空單只少了 5,147 口",
               "上：外資每日現貨買賣超；下：外資台指期淨空單（12/18 為上週五）",
               svg(380, b, "外資現貨 12/21 買 472 億、12/22 賣 158 億、12/23 買 104 億、12/24 買 253 億；台指期淨空單從 104631 口到 99484 口"),
               "資料來源：臺灣證券交易所三大法人買賣金額、臺灣期貨交易所三大法人未平倉（經中央社、風傳媒、鉅亨網、vocus 整理）。12/24 淨空單另有報導寫 99,400 口，本文採兩個來源一致的 99,484 口。", tbl)

# ── 產業研究：11 月外銷訂單（經濟部統計處，經中央社、聯合報、鉅亨網、壹蘋報導）──
TOT26 = 1309.8
TOT25 = TOT26 / 1.794
CAT = [("電子產品", 578.4, 104.9), ("資訊通信", 496.2, 85.1), ("機械", 24.3, 35.0), ("基本金屬", 24.3, 25.6),
       ("化學品", 16.5, 35.1), ("塑橡膠製品", 15.0, 15.3), ("光學器材", 16.9, -2.9)]

def ind_contrib():
    rows = [(n, v - v / (1 + y / 100), v, y) for n, v, y in CAT]
    other = (TOT26 - TOT25) - sum(r[1] for r in rows)
    rows.append(("其他（推算）", other, None, None))
    zx = 150; s = 1.0
    b = ""
    y = 14
    for n, inc, v, yy in rows:
        col = ACC if n in ("電子產品", "資訊通信") else GRAY if n.startswith("其他") else (UP if inc > 0 else DN)
        b += t(136, y + 16, n, 12.5, INK, "end", 700 if col == ACC else None)
        b += bar_h(zx, zx + inc * s, y + 3, 20, col)
        share = inc / (TOT26 - TOT25) * 100
        lab = f"{sgn(inc, 1)} 億美元（占增量 {share:.1f}%）"
        if inc >= 0:
            b += t(zx + max(inc * s, 0) + 8, y + 18, lab, 12, INK)
        else:
            b += t(zx + 8, y + 18, lab, 12, INK)
        y += 34
    b += line(zx, 8, zx, y, ZERO, 1)
    tbl = table(["貨品", "2026/11（億美元）", "年增率", "推算 2025/11（億美元）", "增加金額"],
                [[n, fmt(v, 1), sgn(yy, 1) + "%", fmt(v / (1 + yy / 100), 1), sgn(inc, 1)] for n, inc, v, yy in rows if v] +
                [["其他（推算）", "—", "—", "—", sgn(other, 1)], ["合計", fmt(TOT26, 1), "+79.4%", fmt(TOT25, 1), sgn(TOT26 - TOT25, 1)]], (1, 2, 3, 4))
    return fig("一年多出 580 億美元訂單，九成來自電子和資通兩類",
               "2026 年 11 月外銷訂單比去年同月增加的金額，依貨品分",
               svg(y + 8, b, "電子產品增加 296 億美元、資訊通信增加 228 億美元，兩者占增量 90%；機械、基本金屬、化學品、塑橡膠合計增加不到 18 億美元，光學器材減少"),
               "資料來源：經濟部統計處 11 月外銷訂單統計（經中央社、聯合報、鉅亨網、壹蘋新聞網報導）。去年同月金額由今年金額與年增率回推，「其他」為總增量減去列出項目，皆為作者計算。", tbl)

REG = [("美國", 560.1, 96.9), ("東協", 250.4, 83.9), ("中國大陸及香港", 157.5, 26.4), ("歐洲", 143.2, 50.4), ("日本", 43.9, 46.5)]

def ind_region():
    s = 7.5
    b = legend(150, 18, GRAY, "2025 年 11 月") + legend(290, 18, BLUE, "2026 年 11 月")
    y = 36
    rows = []
    for n, v, yy in REG:
        p = v / (1 + yy / 100)
        a, c = p / TOT25 * 100, v / TOT26 * 100
        rows.append((n, a, c, v, yy))
        b += t(140, y + 24, n, 12.5, INK, "end", 700)
        b += bar_h(150, 150 + a * s, y + 4, 14, GRAY) + t(156 + a * s, y + 16, f"{a:.1f}%", 12, MUTED)
        b += bar_h(150, 150 + c * s, y + 22, 14, BLUE if n != "中國大陸及香港" else DN) + t(156 + c * s, y + 34, f"{c:.1f}%", 12, INK, "start", 700)
        y += 50
    tbl = table(["地區", "2026/11（億美元）", "年增率", "2025/11 占比", "2026/11 占比"],
                [[n, fmt(v, 1), sgn(yy, 1) + "%", f"{a:.1f}%", f"{c:.1f}%"] for n, a, c, v, yy in rows], (1, 2, 3, 4))
    return fig("美國吃掉四成三的訂單，中港的比重一年少了 5 個百分點",
               "各地區占外銷訂單總額的比重",
               svg(y + 6, b, "美國占比從 39.0% 升到 42.8%，東協 18.6% 到 19.1%，中國大陸及香港從 17.1% 降到 12.0%，歐洲 13.0% 到 10.9%，日本 4.1% 到 3.4%"),
               "資料來源：經濟部統計處（經中央社、聯合報、鉅亨網報導）。去年占比由今年金額與年增率回推，作者計算；日本數字僅鉅亨網一個來源。", tbl)

# ── 財報解讀：豐泰 3Q26（公司法說會資料，經民視／國泰期貨、富果、BigGo 整理）──
def earn_ladder():
    items = [("營收", -2), ("毛利", -15), ("營業利益", -28), ("稅後淨利", -45), ("EPS", -43)]
    zx = 600; s = 9.0
    b = ""
    y = 20
    for n, v in items:
        b += t(110, y + 18, n, 13, INK, "end", 700)
        b += bar_h(zx, zx + v * s, y + 4, 22, DN)
        b += t(zx + v * s - 8, y + 20, f"{sgn(v)}%", 13, INK, "end", 700)
        y += 44
    b += line(zx, 12, zx, y, ZERO, 1)
    b += t(zx + 8, y - 2, "0", 12, MUTED)
    return fig("營收只少 2%，每股盈餘少了 43%",
               "豐泰 2026 年第三季各項目的年增率（與 2025 年第三季相比）",
               svg(y + 8, b, "豐泰第三季營收年減 2%、毛利年減 15%、營業利益年減 28%、稅後淨利年減 45%、EPS 年減 43%"),
               "資料來源：豐泰 2026/12/17 法說會資料（經民視新聞引述國泰期貨、富果直送、BigGo 財經整理）。", None)

def earn_bridge():
    pre25 = 15.45 / 0.72 + 5.73
    op_drop = 15.45 - 15.45 / 0.72
    nop_drop = -0.28 - 5.73
    pre26 = pre25 + op_drop + nop_drop
    xs = [130, 290, 450, 600]
    y0 = 320; s = 9.0
    b = ""
    for g in (0, 10, 20, 30):
        b += hline(70, 664, y0 - g * s, ZERO if g == 0 else GRID) + t(64, y0 - g * s + 4, f"{g}", 12, MUTED, "end")
    b += bar_v(xs[0] - 28, y0, y0 - pre25 * s, 56, GRAY) + t(xs[0], y0 - pre25 * s - 8, f"約 {pre25:.1f}", 13, INK, "middle", 700)
    top = pre25
    b += bar_v(xs[1] - 28, y0 - top * s, y0 - (top + op_drop) * s, 56, DN)
    b += t(xs[1], y0 - (top + op_drop) * s + 18, f"{sgn(op_drop, 1)}", 13, INK, "middle", 700)
    b += line(xs[0] + 28, y0 - top * s, xs[1] - 28, y0 - top * s, MUTED, 1, "3 3")
    top2 = top + op_drop
    b += bar_v(xs[2] - 28, y0 - top2 * s, y0 - (top2 + nop_drop) * s, 56, DN)
    b += t(xs[2], y0 - (top2 + nop_drop) * s + 18, f"{sgn(nop_drop, 1)}", 13, INK, "middle", 700)
    b += line(xs[1] + 28, y0 - top2 * s, xs[2] - 28, y0 - top2 * s, MUTED, 1, "3 3")
    b += bar_v(xs[3] - 28, y0, y0 - pre26 * s, 56, BLUE) + t(xs[3], y0 - pre26 * s - 8, f"約 {pre26:.1f}", 13, INK, "middle", 700)
    b += line(xs[2] + 28, y0 - pre26 * s, xs[3] - 28, y0 - pre26 * s, MUTED, 1, "3 3")
    for x, l1, l2 in zip(xs, ["2025 Q3", "本業變少", "業外變少", "2026 Q3"], ["稅前淨利", "營業利益", "匯兌等業外", "稅前淨利"]):
        b += t(x, y0 + 20, l1, 12.5, INK, "middle", 700) + t(x, y0 + 36, l2, 12, MUTED, "middle")
    tbl = table(["項目", "2025 Q3（億元）", "2026 Q3（億元）", "差額"],
                [["營業利益", f"約 {15.45/0.72:.2f}", "15.45", sgn(op_drop, 2)],
                 ["業外收支", "5.73", "−0.28", sgn(nop_drop, 2)],
                 ["稅前淨利", f"約 {pre25:.2f}", f"約 {pre26:.2f}", sgn(op_drop + nop_drop, 2)]], (1, 2, 3))
    return fig("稅前少賺的 12 億，本業和業外剛好各占一半",
               "豐泰第三季稅前淨利的變化拆解，單位：億元",
               svg(370, b, "豐泰 2025 年第三季稅前淨利約 27.2 億元，營業利益少 6.0 億、業外少 6.0 億，2026 年第三季約 15.2 億元"),
               "資料來源：豐泰法說會資料（經 BigGo 財經、民視新聞、富果直送整理）。2025 年第三季營業利益由 2026 年第三季 15.45 億元與年減 28% 回推，為作者計算的約數。", tbl)

def earn_nike():
    items = [("儒鴻 11 月營收", 20.66, "成衣、機能布"), ("豐泰 1–11 月營收", -2.0, "鞋"), ("Nike 北美", -8.0, "FQ2"), ("Nike 全公司", -11.0, "FQ2"), ("Nike 大中華", -29.0, "FQ2")]
    zx = 430; s = 7.0
    b = ""
    y = 16
    for n, v, note in items:
        col = UP if v > 0 else DN
        b += t(150, y + 17, n, 12.5, INK, "end", 700)
        b += t(150, y + 32, note, 12, MUTED, "end")
        b += bar_h(zx, zx + v * s, y + 6, 20, col)
        if v > 0:
            b += t(zx + v * s + 8, y + 21, f"{sgn(v, 1)}%", 13, INK, "start", 700)
        else:
            b += t(zx + v * s - 8, y + 21, f"{sgn(v, 1)}%", 13, INK, "end", 700)
        y += 46
    b += line(zx, 10, zx, y, ZERO, 1)
    tbl = table(["項目", "年增率", "說明"],
                [["儒鴻 2026/11 營收", "+20.66%", "34.89 億元；2025/11 為 28.92 億元"],
                 ["豐泰 2026/1–11 營收", "約 −2%", "750.71 億元（自結）"],
                 ["Nike 北美營收", "−8%", "FQ2 FY27（2026/9–11），52.1 億美元"],
                 ["Nike 全公司營收", "−11%", "110.2 億美元"],
                 ["Nike 大中華營收", "−29%", "10.1 億美元"]], (1,))
    return fig("同一個大客戶，有人拿到急單，有人在等訂單",
               "Nike 最新一季營收年增率，與兩家台灣供應商的營收年增率",
               svg(y + 6, b, "儒鴻 11 月營收年增 20.66%，豐泰 1 到 11 月營收年減約 2%，Nike 北美年減 8%、全公司年減 11%、大中華年減 29%"),
               "資料來源：Nike FY27 第二季財報（經 StockAnalysis、FashionUnited 報導）；儒鴻月營收（經口袋學堂、Yahoo 股市公告）；豐泰自結營收（經民視、BigGo 財經）。", tbl)

# ── 投資觀念：正 2 的「2」只保鮮一天（加權指數收盤，作者計算）──
def _closes():
    d = json.loads((ROOT / "drafts/daily/taiex_closes.json").read_text(encoding="utf-8"))["closes"]
    s = [tuple(x) for x in d]
    if s[-1][0] != "2026-12-24":
        s.append(("2026-12-24", 38040.02))
    return s

def _run(s, a, b, L):
    i = [k for k, x in enumerate(s) if x[0] == a][0]
    j = [k for k, x in enumerate(s) if x[0] == b][0]
    v = 1
    for k in range(i + 1, j + 1):
        v *= 1 + L * (s[k][1] / s[k - 1][1] - 1)
    return (v - 1) * 100

def con_path():
    s = _closes()
    i = [k for k, x in enumerate(s) if x[0] == "2026-11-20"][0]
    seg = s[i:]
    idx, lev, dbl = [100.0], [100.0], [100.0]
    v1 = v2 = 1
    for k in range(1, len(seg)):
        r = seg[k][1] / seg[k - 1][1] - 1
        v1 *= 1 + r; v2 *= 1 + 2 * r
        idx.append(v1 * 100); lev.append(v2 * 100); dbl.append(100 + 2 * (v1 * 100 - 100))
    n = len(seg)
    def x(k): return 80 + k * (520 / (n - 1))
    def y(v): return 40 + (136 - v) * 6.4
    b = legend(80, 18, BLUE, "加權指數") + line(176, 14, 194, 14, ORG, 2.5, "5 4") + t(200, 18, "漲幅 × 2（想像）", 12, INK) + legend(330, 18, ACC, "每天 2 倍再複利（理論正 2）")
    for g in (100, 110, 120, 130):
        b += hline(70, 610, y(g), ZERO if g == 100 else GRID) + t(64, y(g) + 4, f"{g}", 12, MUTED, "end")
    b += poly([(x(k), y(v)) for k, v in enumerate(dbl)], ORG, 2, "5 4")
    b += poly([(x(k), y(v)) for k, v in enumerate(idx)], BLUE)
    b += poly([(x(k), y(v)) for k, v in enumerate(lev)], ACC)
    e = n - 1
    b += dot(x(e), y(dbl[e]), ORG) + t(x(e) + 8, y(dbl[e]) + 4, f"漲幅×2 {dbl[e]:.1f}", 12, INK, "start", 700)
    b += dot(x(e), y(lev[e]), ACC) + t(x(e) + 8, y(lev[e]) + 4, f"正 2 {lev[e]:.1f}", 12, INK, "start", 700)
    b += dot(x(e), y(idx[e]), BLUE) + t(x(e) + 8, y(idx[e]) + 8, f"指數 {idx[e]:.1f}", 12, INK, "start", 700)
    k15 = [k for k, x_ in enumerate(seg) if x_[0] == "2026-12-15"][0]
    b += dot(x(k15), y(lev[k15]), ACC) + t(x(k15), y(lev[k15]) + 18, f"12/15：指數 {idx[k15]:.1f}、正 2 {lev[k15]:.1f}", 12, INK, "middle")
    for k in (0, 5, 10, 15, 20, e):
        b += t(x(k), 332, seg[k][0][5:].replace("-", "/"), 12, MUTED, "middle")
    tbl = table(["日期", "加權收盤", "指數（11/20＝100）", "漲幅 × 2", "理論正 2"],
                [[seg[k][0][5:].replace("-", "/"), fmt(seg[k][1], 2), f"{idx[k]:.2f}", f"{dbl[k]:.2f}", f"{lev[k]:.2f}"] for k in range(n)], (1, 2, 3, 4))
    return fig("指數漲 5.6%，正 2 理論上只漲 8.7%，不是 11.1%",
               "以 11/20 收盤為 100；理論正 2＝每天漲跌幅乘 2 後連續複利，未計費用與追蹤誤差",
               svg(342, b, "11/20 到 12/24 加權指數從 100 到 105.6，漲幅乘以 2 是 111.1，每日 2 倍複利的理論正 2 只有 108.7；12/15 指數 100.2 時理論正 2 為 98.4"),
               "資料來源：臺灣證券交易所加權指數每日收盤（本站每日報告資料，12/24 取自中央社等盤後報導），作者計算。", tbl)

def con_windows():
    s = _closes()
    W_ = [("11/20 → 12/24", "2026-11-20", "2026-12-24", "反彈"),
          ("11/05 → 12/01", "2026-11-05", "2026-12-01", "繞一圈回原地")]
    b = legend(150, 18, BLUE, "加權指數") + legend(250, 18, GRAY, "漲跌幅 × 2（想像）") + legend(410, 18, ACC, "理論正 2") + legend(510, 18, ORG, "理論反 1")
    y0 = 190; s_ = 9.0
    for g in (-10, -5, 0, 5, 10):
        b += hline(70, 664, y0 - g * s_, ZERO if g == 0 else GRID) + t(64, y0 - g * s_ + 4, sgn(g) + "%" if g else "0", 12, MUTED, "end")
    cxs = [220, 500]
    rows = []
    for (lab, a, z, note), cx in zip(W_, cxs):
        vi = _run(s, a, z, 1); v2 = _run(s, a, z, 2); vm = _run(s, a, z, -1)
        rows.append((lab, vi, 2 * vi, v2, vm))
        for off, v, col in ((-104, vi, BLUE), (-50, 2 * vi, GRAY), (4, v2, ACC), (58, vm, ORG)):
            b += bar_v(cx + off, y0, y0 - v * s_, 46, col)
            ty = y0 - v * s_ - 7 if v >= 0 else y0 - v * s_ + 16
            b += t(cx + off + 23, ty, f"{sgn(v, 1)}%", 12, INK, "middle", 700 if col in (ACC, ORG) else None)
        b += t(cx, 312, lab, 12.5, INK, "middle", 700) + t(cx, 328, note, 12, MUTED, "middle")
    tbl = table(["期間", "加權指數", "漲跌幅 × 2", "理論正 2", "理論反 1"],
                [[r[0], sgn(r[1], 2) + "%", sgn(r[2], 2) + "%", sgn(r[3], 2) + "%", sgn(r[4], 2) + "%"] for r in rows], (1, 2, 3, 4))
    return fig("指數繞一圈回到原地，做多的正 2 和做空的反 1 都賠了約 3%",
               "兩段期間的累積報酬；理論值＝每日漲跌幅乘倍數後複利，未計費用",
               svg(340, b, "11/20 到 12/24 指數漲 5.57%，理論正 2 漲 8.67%、反 1 跌 7.70%；11/5 到 12/1 指數跌 0.08%，理論正 2 跌 3.20%、反 1 跌 2.98%"),
               "資料來源：臺灣證券交易所加權指數每日收盤（本站每日報告資料），作者計算。11/5 收 41,574.72 點，12/1 收 41,540.04 點。", tbl)

ALL = {k: v for k, v in globals().items() if k.split("_")[0] in ("wrap", "ind", "earn", "con") and callable(v)}
