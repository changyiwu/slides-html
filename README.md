# 🎨 slides-html — 跨 Agent 通用 Skill（html-slides）

> 給定任何主題或資料（Word、Excel、PDF、照片），自動生成 **1920×1080 的 Reveal.js HTML 簡報**——一頁一個重點，數字做成可互動圖表，文字濃縮成大數字或一句話——預設交付本機檔案，可打包成單一離線 HTML 檔，需要時再部署至 GitHub Pages。
> 支援 **Claude Code / Codex / OpenCode / Antigravity** 四個 Agent，一次安裝到本機已有的每一個。

[![Agent Skill](https://img.shields.io/badge/Agent-Skill-orange)](https://AGENTS.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## ✨ 功能

| 功能 | 說明 |
|------|------|
| 📊 **互動資訊圖表** | 長條（群組／堆疊、目標線、未達標標記、條件篩選）、甘特圖、流程圖、可展開清單與卡片；可篩選、滑過看數值、點選看明細、切換表格、逐步播放 |
| 🔢 **重點頁動畫** | 一個關鍵數字從 0 跳到實際值、越過目標變色；產品照模糊滑入對焦配主標；多個面向可用按鈕切換大數字 |
| 🖱 **換頁** | 空白鍵、右方向鍵或滑鼠點空白處下一頁；點圖表與按鈕只互動、不換頁 |
| ❓ **課堂出題（選用）** | 講者主持的選擇題，點選項揭曉答案與解說 |
| 🧭 **一頁一個重點** | 每頁「一個詞的標題＋一句核心重點」，大綱先替每頁分類成資訊圖表頁或重點頁 |
| 🖼 **照片與 AI 生圖（選用）** | 使用者照片優先當主視覺；沒照片且需要時才用 draw 技能生圖 |
| ✨ **展示模式（選用）** | WebGL 粒子連續轉場，像一支發表會影片；明確要求才做 |
| 💬 **聽眾即時互動** | 交給 `audience-wordcloud`／`audience-poll` 技能產生獨立互動頁，簡報只放一頁 QR Code 連過去 |
| 🔀 **視覺化演示** | clip-path 滑桿揭露效果；需明確指定才加入 |
| 📦 **單檔離線版（選用）** | `scripts/bundle.py` 把 Reveal.js 與圖片全部內嵌成一個 HTML 檔，沒網路也能開、方便寄送 |
| 🚀 **部署（選用）** | 明確要求才做：git init → GitHub repo → GitHub Pages；內部資料會先提醒公開風險 |

## 📺 效果展示

- **範例簡報**：[https://mathruffian-dot.github.io/html-vs-markdown/](https://mathruffian-dot.github.io/html-vs-markdown/)
- 包含：Markdown→HTML 滑桿演示、AI 生成底圖與圖標

---

## 🔧 安裝

把 `skills/html-slides/` 整個資料夾複製到你的 Agent 的全域技能目錄（有裝哪個就複製哪個；四家裝的是同一份，安裝名都是 `html-slides`）：

| Agent | 全域技能目錄 |
|-------|-------------|
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` |
| Antigravity | `~/.gemini/config/skills/` |

```bash
git clone https://github.com/changyiwu/slides-html.git
cp -r slides-html/skills/html-slides ~/.claude/skills/    # 其他 Agent 換成上表的目錄
```

更新時重新複製一次蓋過去即可，不需要任何設定或替換。

### 需要的元件

| 元件 | 用途 | 必要？ |
|------|------|--------|
| Python 3 | 單檔離線打包、圖標去背、讀 Excel | ✅ 必要 |
| [Pillow](https://pillow.readthedocs.io/) | 圖標裁切與去背 | ⚠️ 要求生圖圖標時才需要 |
| openpyxl 或 pandas | 讀 Excel 資料 | ⚠️ 輸入是 Excel 時才需要 |
| `draw` 技能（基本 repo [agent-setup-guide](https://github.com/changyiwu/agent-setup-guide) 的 #05 生圖）與它用的 OpenAI API Key | AI 生圖 | ⚠️ 選用：需要 AI 主視覺或客製圖標時才用 |
| git 與 [GitHub CLI (gh)](https://cli.github.com/) | 部署 GitHub Pages | ⚠️ 要求部署時才需要 |

生圖技能的位置是 `SKILL.md` 執行時自己找的（在同一個全域技能目錄裡找名稱含 `draw` 的資料夾），沒裝也不影響圖表與照片頁。

---

## 🚀 使用方式

安裝後，在任一已安裝的 Agent（Claude Code／Codex／OpenCode／Antigravity）對話中說：

```
幫我做一份產品提案的 HTML 互動簡報

# 或

把以下活動企劃轉成 Reveal.js 互動簡報：
[貼上你的內容]

# 也支援教材、會議內容、報告或任意主題
```

Agent 會自動：
1. 讀取內容與資料（Excel 用程式讀、衍生指標用程式算），列出大綱：每頁一個詞標題、一句核心重點，並標明是資訊圖表頁還是重點頁
2. **等你確認大綱後**才開始生成
3. 組裝互動圖表與重點頁動畫；有照片就用照片當主視覺，需要時才生圖
4. 在瀏覽器逐頁檢查版面、動畫、互動與數字
5. 交付本機的簡報資料夾；你要求時再打包成單檔離線版，或部署至 GitHub Pages 並回傳網址

---

## 📁 Skill 結構

```
slides-html/
├── SKILL.md                    # 主要指令（Agent 讀取）
├── scripts/
│   ├── bundle.py               # 打包成單一離線 HTML 檔
│   └── remove_bg.py            # PIL 圖標去背腳本
└── references/
    ├── reveal-template.md      # 1920×1080 Reveal.js 骨架與頁面框架
    └── chart-patterns.md       # 互動圖表與重點頁元件（長條、甘特、流程、大數字、照片主視覺、切換大數字、清單卡片、測驗）
```

---

## 💬 聽眾即時互動（文字雲／投票）

**本 Skill 不產生互動元件。**需要聽眾用手機即時參與時，改用另外兩個技能產生**獨立的互動頁**，簡報只放一頁 QR Code 連過去：

| 需求 | 技能 | 產出 |
|------|------|------|
| 輸入字詞 → 即時文字雲 | `audience-wordcloud` | 一份可獨立部署的 `.html` |
| 選選項 → 即時圓餅／長條／折線圖 | `audience-poll` | 一份可獨立部署的 `.html` |

這兩個技能在 [slides-audience](https://github.com/changyiwu/slides-audience)（**選用**，要做聽眾互動時再裝）。互動頁與簡報放同一個資料夾、一起部署即可。Firebase 的設定、安全規則與 App Check 全部由那兩個技能負責，本 Skill 不再需要任何 Firebase 設定。

---

## 🛠 功能詳細說明

### 資訊圖表頁 [DATA]
- 元件在 `references/chart-patterns.md`：`SV.barChart`（群組／堆疊長條、目標線、檢視切換、表格）、`SV.gantt`（部門篩選、前置工作、扣假日的工作天數、今天線）、`SV.flow`（分流、情境切換、逐步播放）、`SV.heroSwitch`（可切換大數字）、`SV.picker`（可展開清單／卡片）、`SV.quiz`（點選項揭曉答案）
- 原生 HTML／CSS／JS 繪製，不依賴圖表函式庫；做新簡報只改資料物件
- 每張圖底部標註資料來源與計算方式

### 重點頁 [HERO]
- 大數字：從 0 跳到實際值，長條同步填滿，越過目標變色並爆出光點
- 照片主視覺：照片模糊滑入、對焦，主標數字跳到定位；4 秒內跑完，每次進入該頁重播

### 照片與 AI 生圖 [IMG]
- **選用**：使用者照片優先；需要主視覺卻沒有照片時，才用 `draw.py`（gpt-image-2）生成 1536×1024 圖片
- 圖片當主視覺使用，不做低透明度壁紙；資訊圖表頁不放背景圖

### emoji 與圖標系統 [ICON]
- **預設不放 emoji**；使用者要求或輕鬆場合才在短標籤用。
- **明確要求才生成圖標**：一次生成「圖標總表」→ PIL 等分裁切 → 亮度閾值去背 → 嵌入 HTML 並搭配 `drop-shadow` 發光效果。

### 互動頁 QR Code [QR]
- **非預設功能**：只有明確要求文字雲、投票或聽眾即時參與時才加入。
- 先用 `audience-wordcloud`／`audience-poll` 技能產生互動頁並部署，再加一頁把網址畫成 QR Code。

### 滑桿視覺化 [VIZ]
- **非預設功能**：只有明確要求滑桿或可拖曳的前後對比時才加入。
- CSS `clip-path: inset(0 X% 0 0)` 控制揭露
- 青色霓虹發光分隔線隨滑桿移動

---

## 📋 系統需求

| 環境 | 版本 |
|------|------|
| Agent | Claude Code／Codex／OpenCode／Antigravity（任一，最新版） |
| Python | 3.8+ |
| OS | Windows / macOS / Linux |

---

## 🤝 貢獻

歡迎 PR 改進 SKILL.md 的指令品質、擴充版型與視覺元件，或分享你用此 Skill 做出的簡報！

---

## 📄 授權

MIT License — 自由使用、修改、分享。

---

*由 [mathruffian-dot](https://github.com/mathruffian-dot) 製作*
*展示簡報：[html-vs-markdown](https://mathruffian-dot.github.io/html-vs-markdown/)*
