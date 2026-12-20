"""Build body html files from *.src.html by inserting charts. Run from repo root."""
import pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import charts
for name in ("wrap", "industry", "earnings", "concept"):
    src = (HERE / f"{name}.src.html").read_text(encoding="utf-8")
    out = re.sub(r"<!--CHART:(\w+)-->", lambda m: charts.ALL[m.group(1)](), src)
    assert "<!--CHART" not in out
    (HERE / f"{name}.html").write_text(out, encoding="utf-8")
    text = re.sub(r"<svg.*?</svg>|<details.*?</details>|<[^>]+>", "", out, flags=re.S)
    print(name, "chars", len(re.sub(r"\s", "", text)), "figs", out.count("<figure"))
