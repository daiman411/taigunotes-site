"""Charts for the 2027-01-01 week. Run from repo root: python3 drafts/2027-01-01/gen.py"""
import sys, pathlib, json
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

# ── 盤後整理 data（臺灣證券交易所、期交所，經中央社、鉅亨網、經濟日報等；法人單位：億元）──
SD = ["12/24", "12/28", "12/29", "12/30", "12/31"]
DAYS = ["12/28（一）", "12/29（二）", "12/30（三）", "12/31（四）"]
CLOSE = [38040.02, 37870.34, 38774.44, 39075.91, 38835.27]
FOR = [14.66, 224.44, -164.41, -214.71]
TRU = [17.92, 80.55, 14.92, -18.74]
DEA = [-6.27, 73.43, 64.05, 19.31]
NS = [99484, 98632, 101994, 104552, None]

def wrap_path():
    xs = [110 + i * 125 for i in range(5)]
    b = t(20, 18, "① 加權指數收盤（點）", 13, INK, "start", 700)
    def y1(v): return 50 + (39400 - v) * 0.075
    for g in (37500, 38000, 38500, 39000):
        b += hline(80, 660, y1(g)) + t(74, y1(g) + 4, fmt(g), 12, MUTED, "end")
    yf = y1(37263)
    b += line(80, yf, 660, yf, ORG, 1.5, "5 4") + t(656, yf + 16, "上週設的底線 37,263", 12, ORG, "end")
    # 12/28 盤中低點
    yl = y1(37208.29)
    b += line(xs[1], y1(CLOSE[1]), xs[1], yl, MUTED, 1, "2 3") + dot(xs[1], yl, SURF, 3.5)
    b += t(xs[1] + 8, yl + 4, "盤中 37,208", 12, MUTED)
    b += poly([(x, y1(v)) for x, v in zip(xs, CLOSE)], BLUE)
    for i, (x, v) in enumerate(zip(xs, CLOSE)):
        b += dot(x, y1(v), BLUE) + t(x, y1(v) - 12, fmt(v), 12, INK, "middle", 700 if i == 4 else None)
    b += t(20, 236, "② 外資台指期淨空單（口）", 13, INK, "start", 700)
    def y2(v): return 262 + (106000 - v) * 0.011
    for g in (98000, 102000, 106000):
        b += hline(80, 660, y2(g)) + t(74, y2(g) + 4, fmt(g), 12, MUTED, "end")
    pts = [(x, y2(v)) for x, v in zip(xs, NS) if v]
    b += poly(pts, ACC)
    for x, v in zip(xs, NS):
        if v:
            b += dot(x, y2(v), ACC) + t(x, y2(v) - 10, fmt(v), 12, INK, "middle")
        else:
            b += t(x, y2(102000), "未取得", 12, MUTED, "middle")
    for x, l in zip(xs, SD):
        b += t(x, 384, l, 12, MUTED, "middle")
    tbl = table(["日期", "加權指數收盤", "漲跌", "外資台指期淨空單（口）"],
                [[SD[i], fmt(CLOSE[i], 2), "—" if i == 0 else sgn(CLOSE[i] - CLOSE[i - 1], 2), fmt(NS[i]) if NS[i] else "未取得"] for i in range(5)], (1, 2, 3))
    return fig("指數守住上週的底線，外資的空單卻連三天加碼",
               "上：加權指數收盤（虛線為上週文章設的 37,263 點）；下：外資台指期淨空單。12/24 為上週最後交易日",
               svg(394, b, "加權指數 12/24 收 38040，12/28 收 37870、盤中最低 37208，12/29 收 38774，12/30 收 39076，12/31 收 38835；外資台指期淨空單由 98632 口增加到 104552 口"),
               "資料來源：臺灣證券交易所（經中央社、鉅亨網、經濟日報盤後報導）；臺灣期貨交易所（經工商時報、本站每日盤前報告）。12/31 外資淨空單撰文時尚未取得可核對的數字。", tbl)

def wrap_flows():
    names = [("外資", FOR, BLUE), ("投信", TRU, ORG), ("自營商", DEA, GRAY)]
    cx = [190, 310, 430, 550]
    s = 0.2
    b = ""
    y0s = [70, 180, 262]
    for (nm, vals, col), y0 in zip(names, y0s):
        b += t(20, y0 + 4, nm, 13, INK, "start", 700)
        b += t(20, y0 + 20, f"週合計 {sgn(sum(vals), 2)}", 12, MUTED)
        b += hline(130, 610, y0, ZERO)
        for x, v in zip(cx, vals):
            y1 = y0 - v * s
            b += bar_v(x - 14, y0, y1, 28, col)
            ty = y1 - 6 if v >= 0 else y1 + 15
            b += t(x, ty, sgn(v, 1), 12, INK, "middle")
    for x, d in zip(cx, DAYS):
        b += t(x, 318, d, 12, MUTED, "middle")
    tbl = table(["日期", "外資", "投信", "自營商", "合計"],
                [[DAYS[i], sgn(FOR[i], 2), sgn(TRU[i], 2), sgn(DEA[i], 2), sgn(FOR[i] + TRU[i] + DEA[i], 2)] for i in range(4)] +
                [["一週", sgn(sum(FOR), 2), sgn(sum(TRU), 2), sgn(sum(DEA), 2), sgn(sum(FOR) + sum(TRU) + sum(DEA), 2)]], (1, 2, 3, 4))
    return fig("外資最後兩天賣了 379 億，四天裡只有自營商沒賣過",
               "上市三大法人每日買賣超，單位：億元",
               svg(328, b, "12/28 至 12/31 三大法人每日買賣超：外資週賣 140 億、投信週買 95 億、自營商週買 151 億"),
               "資料來源：臺灣證券交易所三大法人買賣金額統計（經中央社、鉅亨網、經濟日報、富富財經報導），作者加總。12/31 投信數字各家報導差 0.01 億，採多數。", tbl)

SECT = [("網路與資訊安全", 16.46), ("太陽能與低軌衛星", 11.99), ("貨櫃與海運", 4.90), ("電腦週邊與 PCB", 2.98),
        ("航空與觀光", 2.47), ("AI 與半導體", 1.85), ("內需電信與公用", 1.42), ("金融與銀行", 0.88), ("石化與塑膠", 0.39)]

def wrap_sectors():
    b = ""
    y = 14
    x0 = 170
    s = 24
    for nm, v in SECT:
        col = UP if v > 2.09 else GRAY
        b += t(x0 - 10, y + 16, nm, 13, INK, "end")
        b += bar_h(x0, x0 + v * s, y + 2, 20, col)
        b += t(x0 + v * s + 8, y + 17, f"+{v:.2f}%", 12, INK, "start", 700 if v > 10 else None)
        y += 34
    xr = x0 + 2.09 * s
    b += line(xr, 8, xr, y, ORG, 1.5, "5 4") + t(xr + 6, y + 14, "加權指數 +2.09%", 12, ORG)
    tbl = table(["族群（各 5 檔）", "週漲跌（等權平均）"], [[n, f"+{v:.2f}%"] for n, v in SECT], (1,))
    return fig("九個族群全部收紅，但只有兩個跑贏大盤超過一倍",
               "本站追蹤 45 檔個股分九大族群，12/24→12/31 週漲跌幅，各族群 5 檔等權平均",
               svg(y + 26, b, "資安族群週漲 16.5%、太陽能與低軌衛星 12.0%，其餘族群 0.4% 到 4.9%，加權指數 2.09%"),
               "資料來源：臺灣證券交易所、證券櫃檯買賣中心每日收盤（本站每日自動抓取），作者計算。族群分類為本站自訂，不等於證交所類股指數。", tbl)

# ── 產業研究 ──
CN = [("東京威力科創：營收來自中國", 36.4, "2027 會計年度第 2 季"),
      ("ASML：系統銷售來自中國", 23.0, "2026 年第 3 季"),
      ("台灣電子零組件出口：運往中港", 46.9, "2026 年 1–11 月"),
      ("台灣外銷訂單：接自中港", 12.0, "2026 年 11 月"),
      ("台積電：營收來自中國客戶", 5.0, "2026 年第 3 季（去年同期 8%）")]

def ind_china():
    b = ""
    y = 18
    x0 = 24
    s = 9
    groups = [(0, "上游：設備"), (2, "中游：台灣出貨與接單"), (4, "晶圓代工")]
    for i, (nm, v, note) in enumerate(CN):
        for gi, gl in groups:
            if gi == i:
                b += t(x0, y + 4, gl, 12, MUTED)
                y += 14
        b += t(x0, y + 14, nm, 13, INK, "start", 700)
        b += t(660, y + 14, note, 12, MUTED, "end")
        col = ACC if i == 2 else (GRAY if i in (3, 4) else BLUE)
        b += bar_h(x0, x0 + v * s, y + 22, 20, col)
        b += t(x0 + v * s + 8, y + 37, f"{v:.1f}%", 13, INK, "start", 700)
        y += 62
    tbl = table(["項目", "中國（含港）占比", "期間"], [[n, f"{v:.1f}%", p] for n, v, p in CN], (1,))
    return fig("晶片有 47% 運去中港，但只有 12% 的訂單從那裡來",
               "同一條供應鏈，不同環節對中國的依賴度",
               svg(y + 6, b, "東京威力科創中國營收占 36.4%，ASML 23%，台灣電子零組件出口運往中港 46.9%，外銷訂單接自中港 12%，台積電中國客戶營收 5%"),
               "資料來源：財政部海關統計（經 TechNews 蔡明芳專欄 2026/12/29 整理）；經濟部外銷訂單統計（經中央社 2026/12/22）；ASML、東京威力科創、台積電財報（經三立新聞 2026/12/23 整理）。占比計算口徑不同：出口看貨運到哪，訂單與營收看客戶是誰。", tbl)

TL = [("12/18", "美商務部實體清單", "新增 47 個實體，台灣 10 家公司＋2 人，多為物流與貿易商"),
      ("12/20", "參議院通過", "一致同意，沒有人反對"),
      ("12/21", "眾議院通過", "331 票對 0 票（台北時間 12/22）"),
      ("12/27", "川普：不簽也不否決", "依報導約 1/1–1/2 自動成為法律"),
      ("+60 天", "雲端算力管制細則", "遠端租用 GPU 也要管"),
      ("+150 天", "盟國設備對齊期限", "荷蘭、日本若不跟進，美方可自行管制"),
      ("+1 年", "晶片安全規則", "位置驗證、防轉運稽核")]

def ind_timeline():
    b = ""
    x = 96
    y = 24
    b += line(x, 18, x, 18 + 48 * (len(TL) - 1), ZERO, 2)
    for i, (d, h, s) in enumerate(TL):
        yy = y + i * 48
        future = d.startswith("+")
        b += dot(x, yy - 4, ORG if future else BLUE)
        b += t(x - 14, yy, d, 13, INK if not future else ORG, "end", 700)
        b += t(x + 18, yy - 2, h, 13, INK, "start", 700)
        b += t(x + 18, yy + 16, s, 12, MUTED)
        if i == 3:
            b += line(40, yy + 28, 660, yy + 28, GRID, 1, "4 4") + t(656, yy + 24, "以下為成法後的時程", 12, ORG, "end")
    return fig("這條法律真正咬人的地方，在 150 天後",
               "《2026 年出口管制現代化法案》時間軸：藍點已發生，橘點為成法後期限",
               svg(y + 48 * (len(TL) - 1) + 30, b, "12/18 實體清單、12/20 參院通過、12/21 眾院 331 比 0 通過、12/27 川普表示不簽不否決；成法後 60 天雲端管制、150 天盟國設備對齊、一年內晶片安全規則"),
               "資料來源：TVBS 2026/12/22、12/28 報導；三立新聞 2026/12/23；美聯社（經 Washington Times 2026/12/27）。成法日期為報導預估，撰文時尚未看到正式公告。", None)

# ── 財報解讀：中華資安 ──
GROW = [("營收", 19), ("營業利益", 7), ("稅後淨利", 12), ("每股盈餘 EPS", 3)]

def earn_ladder():
    b = ""
    y = 20
    x0 = 150
    s = 20
    for i, (nm, v) in enumerate(GROW):
        b += t(x0 - 12, y + 17, nm, 13, INK, "end", 700 if i == 3 else None)
        b += bar_h(x0, x0 + v * s, y + 2, 22, ACC if i == 3 else BLUE)
        b += t(x0 + v * s + 8, y + 18, f"+{v}%", 13, INK, "start", 700)
        y += 40
    b += t(x0, y + 18, "錢從營收走到 EPS，每過一關就少一截：成本、費用，最後是股數變多", 12, MUTED)
    tbl = table(["項目", "2026 年前三季", "年增率"],
                [["營收", "17.44 億元", "+19%"], ["營業利益", "4.14 億元", "+7%"], ["稅後淨利", "3.56 億元", "+12%"], ["EPS", "8.75 元", "+3%"]], (1, 2))
    return fig("營收多 19%，走到 EPS 只剩 3%",
               "中華資安 2026 年 1–9 月，各項目年增率",
               svg(y + 32, b, "中華資安前三季營收年增 19%、營業利益 7%、淨利 12%、每股盈餘 3%"),
               "資料來源：中華資安 2026/11/12 法說會（經富果研究、中時旺得富報導）。", tbl)

def earn_pe():
    eps = 11.69
    rows = [("9/30", 237.0), ("12/24", 688.0), ("12/31", 854.0)]
    b = t(20, 18, "① 股價（元）", 13, INK, "start", 700)
    b += t(360, 18, "② 本益比（倍）＝股價 ÷ 近四季 EPS 11.69 元", 13, INK, "start", 700)
    y0 = 230
    xs = [70, 160, 250]
    for x, (d, p) in zip(xs, rows):
        h = p * 0.2
        b += bar_v(x - 18, y0, y0 - h, 36, BLUE if d != "12/31" else ACC)
        b += t(x, y0 - h - 8, fmt(p), 13, INK, "middle", 700)
        b += t(x, y0 + 18, d, 12, MUTED, "middle")
    b += hline(40, 290, y0, ZERO)
    xs2 = [410, 500, 590]
    for x, (d, p) in zip(xs2, rows):
        pe = p / eps
        h = pe * 2.3
        b += bar_v(x - 18, y0, y0 - h, 36, GRAY if d != "12/31" else ACC)
        b += t(x, y0 - h - 8, f"{pe:.1f}", 13, INK, "middle", 700)
        b += t(x, y0 + 18, d, 12, MUTED, "middle")
    b += hline(380, 630, y0, ZERO)
    tbl = table(["日期", "收盤（元）", "本益比（倍）"], [[d, fmt(p), f"{p / eps:.1f}"] for d, p in rows], (1, 2))
    return fig("同一份 EPS，市場願意付的倍數從 20 倍變 73 倍",
               "中華資安收盤價與本益比；三個時點都用同一個近四季 EPS，看出漲幅幾乎全部來自本益比",
               svg(256, b, "中華資安 9/30 收 237 元、本益比 20.3 倍；12/24 收 688 元、58.9 倍；12/31 收 854 元、73.1 倍"),
               "資料來源：9/30、12/24 收盤經工商時報 2026/12/28；12/31 收盤為臺灣證券交易所（本站每日抓取）；近四季 EPS 11.69 元經風傳媒 2026/12/30，與 2025 年 EPS 11.47 元、前三季 EPS 8.75 元推算相符。本益比為作者計算。", tbl)

# ── 投資觀念 ──
def concept_q4():
    c = json.load(open(ROOT / "drafts/daily/taiex_closes.json"))["closes"] + [["2026-12-31", 38835.27]]
    end = 38835.27
    n = len(c)
    x0, x1 = 80, 650
    def X(i): return x0 + (x1 - x0) * i / (n - 1)
    def Y(v): return 30 + (50500 - v) * 0.016
    b = ""
    for g in (36000, 40000, 44000, 48000):
        b += hline(x0, 660, Y(g)) + t(x0 - 6, Y(g) + 4, fmt(g), 12, MUTED, "end")
    b += poly([(X(i), Y(v)) for i, (_, v) in enumerate(c)], GRAY, 1.5)
    for i, (d, v) in enumerate(c):
        b += f'<circle cx="{X(i):.0f}" cy="{Y(v):.0f}" r="3" fill="{DN if v < end else UP}"/>'
    ye = Y(end)
    b += line(x0, ye, 660, ye, ORG, 1.5, "5 4") + t(x0 + 4, ye + 16, "12/31 收盤 38,835", 12, ORG)
    # annotate peak and low
    ip = max(range(n), key=lambda i: c[i][1]); il = min(range(n), key=lambda i: c[i][1])
    b += t(X(ip) + 12, Y(c[ip][1]) - 8, f"10/6 收盤高點 {fmt(c[ip][1])}", 12, INK, "start", 700)
    b += t(X(il) + 8, Y(c[il][1]) + 4, f"11/20 低點 {fmt(c[il][1])}", 12, INK, "start", 700)
    for lab, d in (("10 月", "2026-10-01"), ("11 月", "2026-11-02"), ("12 月", "2026-12-01")):
        i = [k for k, (dd, _) in enumerate(c) if dd == d][0]
        b += t(X(i), 268, lab, 12, MUTED, "start")
    win = sum(1 for _, v in c if v < end)
    tbl = table(["日期", "收盤", "持有到 12/31 的報酬"], [[d[5:].replace("-", "/"), fmt(v, 2), sgn((end / v - 1) * 100, 2) + "%"] for d, v in c], (1, 2))
    return fig(f"第四季 {n} 個交易日，只有 {win} 天買進的人現在是賺的",
               "2026/10/1–12/31 加權指數每日收盤；紅點＝那天收盤買進、拿到封關日會賺，綠點＝會賠",
               svg(278, b, f"第四季 {n} 個交易日中，只有 {win} 天的收盤低於 12/31 的 38835 點，其他天買進的人到封關日都是虧損"),
               "資料來源：臺灣證券交易所加權指數每日收盤（本站每日報告資料），作者計算；未計股利與交易成本。", tbl)

ASYM = [10, 20, 22.05, 27.68, 50]

def concept_asym():
    b = ""
    y = 16
    x0 = 260
    s = 3.0
    b += t(x0 - 10, y + 4, "跌幅", 12, MUTED, "end") + t(x0 + 6, y + 4, "要漲多少才回本", 12, MUTED)
    y += 14
    for d in ASYM:
        need = (1 / (1 - d / 100) - 1) * 100
        lab = {22.05: "（現在離 10/6 高點）", 27.68: "（10/6→11/20 最深）"}.get(d, "")
        b += t(x0 - 10, y + 16, f"−{d:g}%{lab}", 13, INK, "end", 700 if lab else None)
        b += bar_h(x0, x0 + d * s, y + 2, 10, DN)
        b += bar_h(x0, x0 + need * s, y + 14, 10, UP)
        b += t(x0 + need * s + 8, y + 24, f"+{need:.1f}%", 12, INK, "start", 700)
        y += 38
    tbl = table(["跌幅", "回本所需漲幅"], [[f"−{d:g}%", f"+{(1 / (1 - d / 100) - 1) * 100:.1f}%"] for d in ASYM], (1,))
    return fig("跌 50% 要漲 100% 才回本：虧損和獲利不是同一把尺",
               "綠＝跌幅，紅＝回到原點需要的漲幅",
               svg(y + 10, b, "跌 10% 要漲 11.1%、跌 20% 要漲 25%、跌 22.05% 要漲 28.3%、跌 27.68% 要漲 38.3%、跌 50% 要漲 100%"),
               "公式：回本漲幅＝1 ÷（1－跌幅）－1，作者計算。", tbl)

def concept_split():
    P = [("10/1", 48353.49), ("11/2", 44920.14), ("12/1", 41540.04)]
    end = 38835.27
    avg = 3 / sum(1 / p for _, p in P)
    rows = [("10/1 一次全押", (end / 48353.49 - 1) * 100), ("10/6 最高點全押", (end / 49822.55 - 1) * 100),
            ("10/1、11/2、12/1 各買三分之一", (end / avg - 1) * 100), ("12/1 一次全押", (end / 41540.04 - 1) * 100)]
    b = ""
    x0 = 620
    s = 11
    y = 18
    for nm, v in rows:
        b += t(24, y + 16, nm, 13, INK, "start", 700 if "三分之一" in nm else None)
        b += bar_h(x0, x0 + v * s, y + 2, 22, DN)
        b += t(x0 + v * s - 8, y + 18, f"{v:.1f}%", 13, INK, "end", 700)
        y += 40
    b += line(x0, 8, x0, y, ZERO, 1.5)
    tbl = table(["方式", "平均成本（點）", "到 12/31 報酬"],
                [["10/1 一次全押", "48,353.49", f"{rows[0][1]:.2f}%"], ["10/6 最高點全押", "49,822.55", f"{rows[1][1]:.2f}%"],
                 ["三次等金額分批", fmt(avg, 2), f"{rows[2][1]:.2f}%"], ["12/1 一次全押", "41,540.04", f"{rows[3][1]:.2f}%"]], (1, 2))
    return fig("分三次買沒有讓你賺錢，但讓你少賠了三分之一",
               "假設用同一筆錢買加權指數，持有到 12/31 的報酬（未計股利與成本）",
               svg(y + 12, b, f"10/1 一次買進報酬 −19.7%，10/6 高點買進 −22.1%，分三個月等額買進 −13.2%，12/1 買進 −6.5%"),
               "資料來源：臺灣證券交易所加權指數收盤；等金額分批的平均成本用調和平均計算（每次買的單位數不同），作者計算。", tbl)

ALL = {k: v for k, v in globals().items() if callable(v) and k.split("_")[0] in ("wrap", "ind", "earn", "concept")}
