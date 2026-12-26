# slides-html

> 跨 Agent 的專案藍圖（AGENTS.md 開放標準），每個 session 都會讀。Claude Code 由 `CLAUDE.md` 的 `@AGENTS.md` 載入本檔。

## 專案簡介

全域技能 `html-slides` 的正本（`skills/html-slides/`）：把任何主題或資料（Word、Excel、PDF、照片）做成 1920×1080 的 Reveal.js HTML 簡報，一頁一個重點，分成可互動的資訊圖表頁與重點頁。四家 Agent（Claude Code／Codex／OpenCode／Antigravity）裝的是同一份。fork 自 `mathruffian-dot/claude-html-slide-builder`。

## 待辦

- [ ] 用真實的 Word＋Excel＋照片完整跑一次流程，元件不夠用就回寫 `references/chart-patterns.md`
- [ ] 在真實簡報上驗證 `[QR]` 頁，以及 `scripts/bundle.py` 遇到大張 JPG 照片的表現
- [ ] `[SHOW]` 的粒子元件（`SV.particles`）在真實簡報上用一次

## 專案專屬規則

**技能**

- 技能只改 `skills/html-slides/`，改完說「同步技能」交給 `skill-sync`；不要直接編輯各家 Agent 的全域副本。源檔不放任何安裝時才替換的占位符，四家副本必須是同一份 bytes。
- 聽眾即時互動（文字雲、投票）不在本技能重做：由 `slides-audience` 的 `audience-wordcloud`／`audience-poll` 產生獨立互動頁，簡報只放一頁 QR Code。要改互動功能去改那兩個技能，不要把 Firebase 程式碼或設定搬回本專案。
- 生圖技能在執行時解析（`SKILL.md`〈先解析本機的生圖技能〉），不寫死路徑。我方四家都是 `draw/draw.py`；解析表格「找到資料夾、沒有腳本」那一列是留給生圖內建的 Agent 用的，不要刪。
- 技能產出的簡報預設不部署：`SKILL.md` 第 11 節預設交付本機檔案，使用者明確要求才部署 GitHub Pages，內部資料先提醒公開風險。不要改回自動部署。
- Windows 與 macOS 都要能跑，四家 Agent 對等。

**元件庫（`references/chart-patterns.md`）**

- 點擊互動只透過元件庫的元件，不手寫：資訊圖表頁（篩選、滑過提示、點選看明細、切換檢視、逐步播放）、`[HERO:切換]`（`SV.heroSwitch`）、`[QUIZ]`（`SV.quiz`）可以點，且不寫操作說明文字；封面、金句、照片頁、結束頁不加。模板的章節導覽（`#chap`）例外，由模板產生。`motion-3d.md` 的 `SV.scene3d`（拖曳、操作列）與影片也算元件庫。不要在元件庫以外的頁面自己加 `<button>`／`onclick`，也不要把點擊整個禁掉。
- 可點的元件一律設 `cursor: pointer`：模板的「滑鼠點空白處＝下一頁」靠它（加上表單元件與 `.no-advance`）判斷要不要換頁，漏了會點元件同時跳頁。點擊後不要把被點的元素改成非 pointer。
- 程式碼區塊要保持「可直接串接」：渲染函式放在使用它的頁面程式之前。
- 改完必須實測：用腳本把 `reveal-template.md` 的骨架與兩份元件庫（`chart-patterns.md`、`motion-3d.md`）所有 css／html／js 區塊依序串接成 `output/pattern-test/index.html`（不手貼，測到的才是 md 裡那一份），用本機 HTTP 伺服器開（`file://` 下 CDN 載不到），在瀏覽器逐頁點過：主控台無錯誤、點元件不換頁、點空白換頁。

- 3D 一定要有靜態圖備援；Three.js 固定用 `0.160.1` 的傳統版（`bundle.py` 不處理 `import`）。改到 3D 要另外測 `?no3d`、斷網單檔、無顯示卡三種情況。

**Git 與產出**

- 簡報產出放 `output/<簡報英文短名>/`。教材、API 金鑰、服務帳戶憑證不進 git。
- 不替這個專案部署 GitHub Pages、不另建 repo，除非使用者明確要求。不用 force push。
- `git worktree prune` 卡在 `Should I try again? (y/n)` 時不要硬跑（雲端硬碟同步或 Agent 自己的 cwd 抓著檔案）：跳出、暫停同步，直接刪 `.git/worktrees/<名稱>`。
- 更新 Obsidian 專案筆記時不寫 `02-知識庫/log.md`。

## 工作約定

- 同步：GitHub `changyiwu/slides-html`（公開）；Obsidian 筆記 `slides-html/專案工作流程.md`。
- 開工先讀 `handoff.md`，收工整份重寫。它不進 git，只放下一個 session 要用的事。
- 本檔只放長期有效的規則。歷史、決策理由、踩坑經過寫 Obsidian 筆記，或看 `git log`。
- 回應與文件用繁體中文。產出放 `output/`，不進 git。
