# 台股筆記 每日盤前報告手冊（DAILY PLAYBOOK）

每個台股交易日早上（台北時間 07:45 開始），產出一份盤前報告：
- **公開合規版** → 推上 https://taigunotes.com/daily/YYYY-MM-DD/
- **私人完整版**（含個股模型訊號與盤中紀律）→ 只用 SendUserFile 傳給站長，**絕不放上網站、絕不 commit**

本 repo 是公開的。`drafts/daily/*/private*` 與 `drafts/daily/*/report.py` 已列在 `.gitignore`，任何含個股方向或操作建議的內容都只能放在 `private.json`。

發布只靠 `git push`（Cloudflare Workers Builds 自動部署）。**不可以登入任何網站，不可以輸入任何密碼或 token。**

---

## 0. 開工前檢查（任一條成立就停止，只回報原因）

1. 今天不是台股交易日（週末或國定假日）。可查 `https://openapi.twse.com.tw/v1/holidaySchedule/holidaySchedule`。
2. `site/daily/<今天>/index.html` 已經存在。
3. 確認 T-1：今天之前最近一個台股交易日，下面所有「T-1」都指這一天。
4. `git pull`，確認 `drafts/daily/prices/<T-1>.json` 存在（見 §1 個股那一列）。

## 1. 資料清單（每一項都要有，查不到就寫「未取得」，絕不編造）

| 項目 | 建議來源（已驗證可用的放前面） |
|---|---|
| 美股四大指數、NVDA、TSM ADR 收盤與漲跌幅、VIX | 自由財經、鉅亨網、中時、VOCO 等收盤報導；VIX 前一日收盤也要（算 ΔVIX） |
| 美 10 年債、美元指數、Brent、WTI | Trading Economics、鉅亨網、路透轉載報導 |
| 加權指數 T-1 收盤、漲跌點與幅度、成交金額、漲跌家數 | 中央社盤後新聞；`https://openapi.twse.com.tw/v1/exchangeReport/FMTQIK`（可試） |
| 三大法人現貨買賣超（億元） | 中央社、鉅亨網；`https://openapi.twse.com.tw/v1/fund/BFI82U`（可試） |
| 外資台指期未平倉淨空單（口）與增減 | 新頭殼、風傳媒、鉅亨網盤後報導 |
| 台指期夜盤收盤與漲跌點、台積電期 | 聯合新聞網「期交所夜盤行情」、民視等 |
| 台積電 T-1 漲跌幅 | STOCK_DAY_ALL（下列） |
| 45 檔個股（上市＋上櫃） | **自動**：GitHub Actions `daily-prices` 每個交易日 15:20／18:40／22:10（台北）從證交所 MI_INDEX 與櫃買中心抓收盤，存成 `drafts/daily/prices/<T-1>.json`；`daily_report.py` 會自動填入 `stocks` 的 `close`／`change` 並重寫 `stock_footnote`。開工前 `git pull` 確認檔案存在；不存在時用 `gh api -X POST repos/daiman411/taigunotes-site/actions/workflows/daily-prices.yml/dispatches -f ref=main -f inputs[date]=<T-1>` 觸發，約 1 分鐘後再 `git pull`。仍拿不到才寫「未取得」 |
| 過去 72 小時美國對半導體／輝達／台灣出口合規的調查、聽證、禁令 | WebSearch 新聞（規則 3） |
| 本週行事曆 | 財報日（美股盤後換算台北時間）、Fed／台灣央行／日銀、重要經濟數據 |

數字用 Python 算（漲跌幅、ΔP_ADR、ΔVIX、均線），不要心算。每個關鍵數字盡量兩個來源核對。

## 2. 產出檔案

```
drafts/daily/YYYY-MM-DD/
  report.json   公開資料（commit）
  private.json  私人欄位（不 commit；.gitignore 已排除）
```
個股清單與順序固定在 `tools/daily_universe.json`（九大產業、45 檔，不得刪減）。
加權指數收盤歷史在 `drafts/daily/taiex_closes.json`，`daily_report.py` 會自動把 T-1 收盤補進去，並算 5/10/20 日均線。

可以複製前一天的 `report.json` 改數字，最快也最不會漏欄位。

## 3. 產生與發布

```bash
python3 tools/daily_report.py drafts/daily/YYYY-MM-DD      # 產 body.html / meta.json / sources.json，私人版寫到 repo 外
python3 tools/publish_daily.py drafts/daily/YYYY-MM-DD     # 產頁面、更新 /daily/ 與首頁、build、測試
git add -A && git commit -m "Daily pre-market report YYYY-MM-DD" && git push origin main
```
- `daily_report.py` 會用 `inputs` 的數字檢查規則 1、2、4、6、7 的 `hit`，對不上就停止，請修正而不是硬改。
- `publish_daily.py` 發現公開內文出現禁用詞（個股預測、操作紀律、曝險比例等）會停止。
- push 被拒（遠端有新 commit）：`git pull --rebase`；若 `worker.js` 衝突，直接 `python3 build.py` 重產再 `git add worker.js && git rebase --continue`，然後再 push。
- 不要手動改 `worker.js`、`handler.js.txt`、`wrangler.jsonc`。

## 4. report.json 欄位

| 欄位 | 內容 |
|---|---|
| `date` | 報告日（今天）`YYYY-MM-DD` |
| `asof` | 資料截至時間與各市場收盤日（週一要寫明美股是週五收盤） |
| `tone` | 一句話定調（數字帶出結論，不給買賣建議） |
| `meta` | `title`、`desc`（SEO 描述）、`sub`（頁首副標）、`card`（首頁與列表卡片的一句話） |
| `inputs` | `taiex_date`(T-1)、`taiex_close`、`net_short`、`tsm_adr_pct`、`tsm_tw_pct`、`vix`、`vix_prev`、`trust_net`（投信億元）、`regulatory_clear` |
| `kpi` | 5 張卡片 `[標題, 數值, 變動, "up"/"dn", 小字]`：台股加權、外資期貨淨空單、費半／TSM ADR、VIX／10Y、Brent／WTI。`up`=紅、`dn`=綠，依數字實際漲跌 |
| `us_label`、`us` | 美股表 `[名稱, 收盤, 漲跌, 幅度]`，幅度以 + 或 − 開頭 |
| `macro` | `[名稱, 最新, 變動]` |
| `tw_label`、`tw` | 台股微結構 `[項目, 數據]` |
| `rules` | 7 條 `{name, data, threshold, kind, status, effect, hit}`；`kind` 為 red/yellow/green；`effect` 只寫模式狀態，不寫曝險比例或買賣指令 |
| `model_box` | `{title, html}` 公開版的模型狀態說明 |
| `news`、`expert_title`、`expert` | 3 則新聞 `[標題, 內文]`（自己的話改寫）＋深度解析條列 |
| `industries` | 9 個 `{key, score, light, driver}`，key 見 universe |
| `outlook` | 4 列 `[標的, 方向, 燈號, 信心, 依據]`：美股科技、台股大盤、美國 10 年期公債殖利率、布蘭特原油 |
| `calendar` | `[時間, 事件]` |
| `fx_note` | 第五章匯率那一行的括號內容（可省略） |
| `price_date` | 個股股價日期，例 `12/11` |
| `stocks` | 45 檔 `{代號: {close, change, note}}`；`change` 是元（不是 %）；查不到 `close: null` |
| `stock_footnote` | 個股資料來源與未取得說明（可含 `<sup>櫃</sup>`） |
| `sources` | 資料來源清單（媒體名＋主題，不貼網址也可以） |

`private.json`：`rule_effects`（7 條私人判定補充）、`exposure_box`（`{title, html}` 今日曝險鎖定）、`sectors`（9 個產業各 `{signal, open, discipline}`）、可選 `stocks`（個別股票覆寫 `discipline`）。

## 5. 公開版的界線（台灣投顧法）

- 不寫任何個股的漲跌預測、買賣、加減碼、停損價、目標價或持股比例。
- 第一章「判定結果」只寫模式（例：「防禦模式」「趨勢燈號降一階」），不寫「嚴禁追高」「曝險 20%」這類指令。
- 第三章評分是產業的資料面風向；第六章只放股價、漲跌與近期事實。
- 第五章是一般性的風控方法，不能點名個股。

## 6. 上線驗證

等 2–3 分鐘，用瀏覽器（不需登入）開：
- `https://taigunotes.com/__hash?p=/daily/<日期>/index.html`、`?p=/daily/index.html`、`?p=/index.html`，和 build.py 印出的 page hash 比對。
- 10 分鐘後還是舊內容 → 回報請站長到 Cloudflare → Workers & Pages → taigunotes → Deployments 查看，不要自己登入。

## 7. 回報（繁體中文，簡短）

1. SendUserFile 傳私人完整版 HTML。
2. SendUserMessage：公開頁網址、一句話定調、觸發的規則、未取得的資料。

repo 拿不到或 push 失敗：照樣產出，把私人版和 `site/daily/<日期>/index.html` 都用 SendUserFile 傳給站長，說明卡在哪一步。
