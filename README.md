# taigunotes-site

台股筆記 https://taigunotes.com 的原始碼。

- `site/`：每個檔案就是一個網頁（`site/posts/x/index.html` → `/posts/x/`）
- `build.py`：把 `site/` 打包成 Cloudflare Worker（`worker.js`）
- `test.mjs`：本機檢查每一頁都正確輸出（`node test.mjs`）
- `tools/publish_week.py`：每週四篇文章 → 頁面、首頁、文章總覽
- `PLAYBOOK.md`：每週五自動更新的完整流程與寫作規格

推到 `main` 後由 Cloudflare Workers Builds 自動部署。
