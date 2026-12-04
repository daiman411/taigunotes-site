"""SVG chart + figure helpers for taigunotes articles (pure Python, no deps).

Conventions (match /assets/site.css):
  * width 680 (W), integer coordinates, text via t() so it picks up the CSS classes
    .h/.k bold ink labels, .i ink text, .m centered, .e right-aligned, .g grid, .z zero line, .d marker ring
  * colors: BLUE main series, ACC accent/highlight, ORG reference line,
            UP red = rise, DN green = fall (Taiwan convention; also show the sign +/−),
            GRAY neutral/cost bars
  * bars <=24px thick with 4px rounded data end (bar_v / bar_h), 2px lines, markers r=4.5
  * one y-axis per chart; two measures with different units -> two stacked panels (small multiples)
  * label the important points directly; keep gridlines light (hline)
  * wrap every chart with fig(title, sub, svg, caption, table_html) — the title states the takeaway,
    caption names the data source; pass table(...) for the "看數據表" toggle when there are many points
Example:
    from tools.svg import *
    body = hline(60, 660, 200, ZERO) + bar_v(100, 200, 120, 24, UP) + t(112, 112, "+3.2%", 12.5, INK, "middle", 700)
    html = fig("標題就是結論", "副標：期間與單位", svg(240, body, "圖說給螢幕閱讀器"), "資料來源：…", None)
"""
import re

BLUE = "#2f6fae"; ACC = "#c8102e"; ORG = "#e08a00"
UP = "#d6322f"; DN = "#1f8a4c"; GRAY = "#b9b4a8"
INK = "#1d1d1b"; MUTED = "#6b6a65"; GRID = "#ece8de"; SURF = "#ffffff"
W = 680
ZERO = "#cfcabe"

def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def fmt(v, d=0):
    return f"{v:,.{d}f}"

def svg(h, body, label):
    body = re.sub(r"(\d+)\.0(?=\D)", r"\1", body)
    return f'<svg viewBox="0 0 {W} {h}" role="img" aria-label="{esc(label)}">{body}</svg>'

def t(x, y, s, size=13, fill=MUTED, anchor="start", weight=None):
    cls = []
    if fill == INK and weight:
        cls.append("h" if size >= 13 else "k")
        extra = f' font-size="{size}"' if size not in (12.5, 13) else ""
    elif fill == INK:
        cls.append("i"); extra = f' font-size="{size}"' if size != 12 else ""
    else:
        extra = f' font-size="{size}"' if size != 12 else ""
    if anchor == "middle": cls.append("m")
    elif anchor == "end": cls.append("e")
    c = f' class="{" ".join(cls)}"' if cls else ""
    return f'<text x="{x:.0f}" y="{y:.0f}"{c}{extra}>{esc(s)}</text>'

def hline(x1, x2, y, color=GRID):
    return f'<line x1="{x1:.0f}" y1="{y:.0f}" x2="{x2:.0f}" y2="{y:.0f}" class="{"g" if color == GRID else "z"}"/>'

def bar_v(x, y0, y1, w, color):
    """vertical bar from baseline y0 to value y1; 4px rounded data-end, square at baseline"""
    r = 4
    top, bot = min(y0, y1), max(y0, y1)
    h = bot - top
    if h < 0.5:
        return ""
    r = min(r, h, w / 2)
    if y1 < y0:  # grows up: round top
        d = (f"M{x:.0f},{bot:.0f}V{top+r:.0f}Q{x:.0f},{top:.0f} {x+r:.0f},{top:.0f}"
             f"H{x+w-r:.0f}Q{x+w:.0f},{top:.0f} {x+w:.0f},{top+r:.0f}V{bot:.0f}Z")
    else:        # grows down: round bottom
        d = (f"M{x:.0f},{top:.0f}V{bot-r:.0f}Q{x:.0f},{bot:.0f} {x+r:.0f},{bot:.0f}"
             f"H{x+w-r:.0f}Q{x+w:.0f},{bot:.0f} {x+w:.0f},{bot-r:.0f}V{top:.0f}Z")
    return f'<path d="{d}" fill="{color}"/>'

def bar_h(x0, x1, y, h, color):
    r = 4
    left, right = min(x0, x1), max(x0, x1)
    w = right - left
    if w < 0.5:
        return ""
    r = min(r, w, h / 2)
    if x1 > x0:  # grows right
        d = (f"M{left:.0f},{y:.0f}H{right-r:.0f}Q{right:.0f},{y:.0f} {right:.0f},{y+r:.0f}"
             f"V{y+h-r:.0f}Q{right:.0f},{y+h:.0f} {right-r:.0f},{y+h:.0f}H{left:.0f}Z")
    else:
        d = (f"M{right:.0f},{y:.0f}H{left+r:.0f}Q{left:.0f},{y:.0f} {left:.0f},{y+r:.0f}"
             f"V{y+h-r:.0f}Q{left:.0f},{y+h:.0f} {left+r:.0f},{y+h:.0f}H{right:.0f}Z")
    return f'<path d="{d}" fill="{color}"/>'

def dot(x, y, color, r=4.5):
    return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{color}" class="d"/>'


def fig(title, sub, svg, caption, table_html):
    return f"""<figure class="fig">
<div class="fig-head"><strong>{title}</strong><span>{sub}</span></div>
<div class="chart">{svg}</div>
<div class="swipe">← 圖表可左右滑動</div>
<figcaption>{caption}</figcaption>
{f'<details class="tbl"><summary>看數據表</summary><div class="tablewrap">{table_html}</div></details>' if table_html else ""}
</figure>"""

def table(head, rows, num_cols=(), cls="data"):
    th = "".join(f'<th class="n">{h}</th>' if i in num_cols else f"<th>{h}</th>" for i, h in enumerate(head))
    trs = ""
    for r in rows:
        trs += "<tr>" + "".join(f'<td class="n">{c}</td>' if i in num_cols else f"<td>{c}</td>" for i, c in enumerate(r)) + "</tr>"
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'

def callout(tag, text, plain=False):
    cls = "callout plain" if plain else "callout"
    return f'<div class="{cls}"><span class="tag">{tag}</span><p>{text}</p></div>'

