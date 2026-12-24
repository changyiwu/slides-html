---
name: html-slides
description: |
  給定任何簡報需求或內容（主題、文字、提案、會議內容、活動資訊、報告、Word、Excel、PDF、教材、照片或口述需求），自動生成 1920×1080 的 Reveal.js HTML 簡報；預設交付本機檔案，可打包成單一離線 HTML 檔，使用者要求時才部署至 GitHub Pages。

  核心原則：一頁只講一個重點，每頁是「一個詞的標題＋一句核心重點」，頁面分兩種：
  1. 資訊圖表頁：有數字、進度、流程的內容做成可互動圖表（長條、甘特、流程圖等；可篩選、滑過看數值、點選看明細、切換表格、逐步播放）
  2. 重點頁：文字內容濃縮成一個關鍵數字、一兩句話或一張主視覺照片，搭配進場動畫（數字跳動、越過目標變色、照片對焦滑入）；多個面向可用按鈕切換，並列項目做成可展開的清單或卡片

  選用強化：課堂出題（點選項揭曉答案）、AI 生圖（主視覺或背景，draw 技能）、扁平化圖標、滑桿前後對比、WebGL 粒子展示模式（皆須使用者要求或內容確實需要）。
  聽眾即時互動（文字雲、投票）不由本 Skill 產生，改用 `audience-wordcloud`／`audience-poll` 技能產生獨立頁面，簡報只放一頁 QR Code 連過去。

  當使用者說「幫我做 HTML 簡報」「把這份內容轉成互動簡報」「做 Reveal.js 簡報」「做成投影片」「做一份提案／活動／課程／報告簡報」「把這份 Excel／Word 做成簡報」，或提供任何內容並要求轉成簡報格式時，務必使用此 Skill。即使使用者未明確說「互動」或「HTML」，只要目的是產出可展示的簡報，也應觸發此 Skill。
---

# HTML 智慧簡報生成器

簡報需求／資料 → 分析與算數 → 確認大綱（每頁分類）→ 生成 1920×1080 Reveal.js 簡報 → 瀏覽器逐頁檢查 → 交付本機檔案（選用：打包單檔離線版、部署 GitHub Pages）

**好簡報的標準**（整個流程都以此為準）：

- **一頁一個重點**。塞滿文字、上台照念的頁面一律重做。
- **一圖勝千言**。有數字就上圖表，沒數字就濃縮成一個大數字、一句話或一張有質感的照片；不要用條列文字頁。
- **能互動才互動**。互動是為了讓講者在台上回答問題（「南區為什麼掉？」→ 點南區），不是裝飾。
- **少一點「很 AI」的痕跡**：不堆 emoji、不放跟內容無關的霓虹壁紙、不做千篇一律的四宮格卡片。

---

## 0. 讀取簡報需求與資料

接受任何形式的輸入：

- **文字 / Markdown / Word / PDF**：讀出全文，找出段落結構（例如「總結、市場變化、問題與原因、策略、待決事項」）
- **Excel / CSV**：**用程式讀**（Python `openpyxl`／`pandas`），不要憑印象轉述；列出每個工作表的欄位與資料範圍
- **照片**（產品照、現場照）：記下檔名與畫面內容，優先當成重點頁的主視覺
- **口述主題**：依主題、受眾與使用情境設計溝通結構

若資訊不足，不要詢問，直接以合適的敘事結構補充：

| 情境 | 敘事順序 |
|------|---------|
| 營運報告、檢討 | 結果 → 原因 → 行動 → 需要的決策 |
| 提案、募資 | 問題 → 方案 → 效益 → 請求 |
| 產品、活動介紹 | 亮點 → 細節 → 時程 → 行動呼籲 |
| 教材 | 引言 → 概念 → 範例 → 練習 → 結論 |

### 數字的來源（硬規則）

- 簡報上的**每一個數字都必須能追溯到使用者的資料**；不可編造、不可四捨五入到改變意思。
- 需要衍生指標（達成率＝實際 ÷ 目標、年增率、占比、工作天數）時，**用程式算**，並在大綱標明「計算值」與公式。
- 指標方向要對：越低越好的指標（離職率、客訴數、成本）達成率改用「目標 ÷ 實際」，或直接標示「低於目標＝達標」。
- 資訊圖表頁底部放一行 `.source`，寫資料來源檔名與計算方式。

---

## 1. 分析大綱，等使用者確認

分析完畢後輸出大綱表格，**等使用者確認後才繼續**：

```
## 📋 簡報大綱草稿（共 N 頁）

| 頁 | 標題（一個詞） | 核心重點（一句話） | 頁型 | 呈現方式 | 資料來源 |
|----|------|------|------|------|------|
| 1 | 封面 | 2026 Q4 營運檢討 | [COVER] | 標題＋產品照 | — |
| 2 | 總結 | 第四季營收達成 99.4% | [HERO:數字] | 99.4% 跳動＋目標線 | Word §1 |
| 3 | 通路 | 北區與網路超標，南區落後最多 | [DATA:長條] | 達成率／年增率切換、點通路看明細 | Excel 業績（達成率為計算值） |
| 4 | 缺口 | 南區只達成 81.6% | [HERO:數字] | 大數字＋三個原因 | Word §3 |
| 5 | 決策 | 三件事需要主管拍板 | [DATA:清單] | 三張卡片，點一張升起說明 | Word §5 |

請確認大綱，或說明要調整的地方。
```

### 每頁怎麼分類

| 頁型 | 什麼內容 | 呈現方式 | 元件 |
|------|---------|---------|------|
| `[DATA:長條]` | 多類別比較、目標達成、組成（堆疊） | 群組／堆疊長條＋目標線 | `SV.barChart` |
| `[DATA:甘特]` | 工作分配、時程、里程碑 | 甘特圖＋今天線＋工作天數 | `SV.gantt` |
| `[DATA:流程]` | 作業規定、審核流程、分流 | 流程圖＋情境切換＋逐步播放 | `SV.flow` |
| `[DATA:清單]` | 多個並列項目各有一段說明（策略、待決事項） | 可展開清單（可配左側大數字）或卡片＋下方說明 | `SV.picker` |
| `[DATA:其他]` | 趨勢、比例、地區 | 折線、百分比長條、區域卡片 | 見 `chart-patterns.md` 第 9 節 |
| `[HERO:數字]` | 一個能代表整段內容的數字 | 數字從 0 跳到實際值，可加目標線 | `chart-patterns.md` 第 1 節 |
| `[HERO:切換]` | 同一主題的兩三個面向（各區缺口與原因、市場的幾個變化） | 按鈕切換，大數字重跳，右側換成該項重點；可配照片背景 | `SV.heroSwitch` |
| `[HERO:照片]` | 產品、場景、人物 | 照片當主視覺＋一個主標＋一段副標 | `chart-patterns.md` 第 2 節 |
| `[HERO:金句]` | 立場、定位、結論 | 一兩句話大字置中 | `reveal-template.md` 金句頁 |
| `[COVER]`／`[END]` | 封面、封底 | 標題、一句話、日期 | `reveal-template.md` |

**標題與重點的寫法**：
- 標題（`.kicker`）是**一個詞**：「總結」「通路」「缺口」「策略」。
- 核心重點（`.headline`）是**一句結論**，建議 20 字內、最多一行半；用 `<em>` 標出最關鍵的詞或數字。寫「南區只達成 81.6%」，不寫「各區達成率分析」。
- 長段文字的頁要**濃縮**：從整段內容挑出最有衝擊力的一個數字當主標（例如規格書裡的「0–100 加速 2.9 秒」），其他重點寫成副標；挑不出數字就寫成一兩句話。

### 選用標記（大綱裡另外列出，沒要求就不加）

| 標記 | 何時加 |
|------|-------|
| `[IMG:<來源>]` | 頁面要用圖：使用者照片優先；沒有照片且這頁需要主視覺時，才用 draw 技能生成（見第 6 節） |
| `[ICON]` | 使用者明確要求生圖圖標、圖示組或不用 emoji 的客製圖示 |
| `[QR:<用途>]` | 使用者明確要求文字雲、投票或其他聽眾即時互動 |
| `[QUIZ]` | 教材、課程，或使用者要求「出題」「點一下揭曉答案」：講者主持的單題選擇題（`SV.quiz`，`chart-patterns.md` 第 8 節）。要收集每位聽眾的作答改用 `[QR]` |
| `[VIZ]` | 使用者明確要求滑桿或可拖曳的前後對比 |
| `[SHOW]` | 使用者明確要求「像發表會影片」「3D」「粒子」「越炫越好」（見第 9 節） |

---

## 2. 建立專案目錄與基礎 HTML

使用者確認後：

1. 建立專案目錄：`<當前工作目錄>/<簡報英文短名>/`（kebab-case，例如 `q4-review`）
2. 建立 `images/` 子目錄，把使用者提供的照片複製進去（檔名改成英文短名）
3. 讀取 `references/reveal-template.md` 生成 `index.html` 骨架，再從 `references/chart-patterns.md` 取用需要的元件

**固定規格**（模板已設定好，不要改掉）：
- 單一 `index.html`（圖片放 `images/`），畫布 **1920×1080**，隨視窗等比縮放、不捲動
- 下一頁：空白鍵、右方向鍵或**滑鼠左鍵點空白處**；上一頁：左方向鍵。點圖表、按鈕時只互動、不換頁
- 右下角頁碼，不顯示 Reveal 的方向箭頭
- **任何可以點的元件都要設 `cursor: pointer`**（元件庫已設好）：模板靠它分辨「點到互動元件」與「點空白換頁」，漏了的話點它會同時跳頁
- 元件尺寸一律以 px（1920×1080 畫布）計

**組裝元件的規則**：
- `chart-patterns.md` 第 0 節共用工具（CSS＋`SV` 工具）有用到元件就要貼，而且 JS 要放在 Reveal 初始化**之後**
- 渲染函式（`SV.barChart`／`SV.gantt`／`SV.flow`／`SV.heroSwitch`／`SV.picker`／`SV.quiz`）用到才貼，每份簡報只貼一次，放在各頁程式**之前**
- 每頁的程式只改資料物件；渲染邏輯不夠用時才改函式，**改了要回寫 `chart-patterns.md`**，讓下一份簡報也受益
- 每個有動畫或圖表的 `<section>` 都要有唯一的 `id`，用 `SV.onEnter(id, fn)` 讓每次進入該頁都重播動畫；有計時器的頁（逐步播放）另外用 `SV.onLeave(id, fn)` 在離開時停掉

**調色盤（所有簡報統一使用）：**
```
--accent:  #e8643a   橘紅（主強調、目標線、要注意的數字）
--accent2: #4fc3f7   青（次強調、選取狀態）
--success: #81c784   綠（達標、正面）
--warn:    #ffb74d   琥珀（未達標、提示）
背景：     #0d1117 ~ #1b2540 深色漸層
```

---

## 3. 資訊圖表頁 `[DATA:*]`

照 `chart-patterns.md` 的元件做。版面固定是「`.kicker` → `.headline` → 圖表（左，佔大部分）＋明細面板（右）」，流程圖改成「流程在上、明細在下」（`.body.col`）。

**允許、而且鼓勵的互動**：
1. **篩選**：點部門／通路／季別，其他變淡或隱藏；「全部／只看增加」這類條件篩選用 `SV.barChart` 的 `filters`
2. **滑過提示**：滑到長條、工作項目上顯示精確數值與補充資訊
3. **點選看明細**：點類別，右側明細面板換成這一項的數字與說明
4. **切換檢視**：達成率 ↔ 年增率、圖表 ↔ 表格、全部 ↔ 只看增加
5. **逐步播放**：流程從第一步依序亮起

**規則**：
- 控制按鈕本身就是提示，**不要**另外寫「請點選」「滑過看更多」之類的操作說明
- 頁面一打開，**不需要任何操作就能讀懂結論**：預設狀態就要選好最有說服力的那一項（例如明細面板預設顯示問題最大的那一區）
- 互動只用上面五種（`[DATA:清單]` 的展開屬於「點選看明細」），不做彈跳視窗、拖曳排序、遊戲化
- 未達標要**不靠滑鼠就看得出來**：`SV.barChart` 會自動把未達標的標籤變色，長條太多、標籤隱藏時改畫倒三角
- 點完按鈕、勾完核取方塊要能繼續用空白鍵換頁（共用工具已處理失焦）

---

## 4. 重點頁 `[HERO:*]`

- **一頁只有一個主角**：一個大數字、一句話或一張照片，旁邊最多一段副標
- 同一主題有兩三個面向要輪流講（南區的缺口、中區的缺口）時用 `[HERO:切換]`（`chart-patterns.md` 第 6 節）：一次仍只顯示一個大數字，預設停在最有說服力的那一項。這是重點頁**唯一**允許的點擊互動
- 數字頁用 `chart-patterns.md` 第 1 節：數字從 0 跳到實際值；有目標時加目標線，越過目標變色並爆出光點
- 照片頁用第 2 節：照片模糊滑入、對焦、背後亮光，主標數字跳到定位
- 動畫控制在 **4 秒內**跑完，之後畫面靜止；每次進入該頁都重播
- 沒有照片、也沒有可用數字的內容，用金句頁（大字一兩句話），不要退回條列文字

---

## 5. CSS 微互動 [HOVER]

卡片、清單項目、流程節點可以加節制的滑過效果（微幅上移、邊框變亮），讓講者指到哪裡、哪裡就亮：

- **不要套用**：整張投影片、正文段落、頁尾或純裝飾元素
- **無障礙**：模板已有 `prefers-reduced-motion`；觸控裝置沒有 hover 時，內容仍須完全可讀
- **點擊互動只用元件庫的元件**（資訊圖表頁、`[HERO:切換]`、`[QUIZ]`）；封面、金句、照片頁、封底不加 `<button>`、`onclick`（使用者明確要求時例外）

```css
.interactive { transition: transform .24s ease, box-shadow .24s ease, border-color .24s ease; }
@media (hover: hover) {
  .interactive:hover {
    transform: translateY(-6px);
    border-color: rgba(79,195,247,.9);
    box-shadow: 0 0 0 1px rgba(79,195,247,.2), 0 0 28px rgba(79,195,247,.3), 0 18px 34px rgba(0,0,0,.32);
  }
}
```

---

## 6. 圖片：照片與 AI 生圖 `[IMG]`（選用）

圖片不再是每頁必備。原則：

- **使用者給的照片優先**：產品照、現場照、街景，直接當重點頁或封面的主視覺（滿版或半版），不要壓成 0.15 透明度的壁紙。
- **AI 生圖只在「這頁需要主視覺、但沒有照片」時用**：例如抽象概念的封面、章節轉場。生成的圖同樣當主視覺用。
- **資訊圖表頁不放背景圖**：圖表本身就是主角，背景用模板的深色漸層。
- 照片上要壓文字時，用漸層遮罩保住可讀性（見 `reveal-template.md`〈選用：AI 底圖或照片當背景〉）。

<a id="resolve-draw"></a>

#### 先解析本機的生圖技能（每次工作階段做一次，結果沿用）

生圖技能（[agent-setup-guide](https://github.com/changyiwu/agent-setup-guide) 的 `draw`）裝在各家 Agent 自己的全域技能目錄，位置與腳本形態不一定相同，所以**不要寫死路徑**，執行時現找：本技能所在資料夾的**上一層**就是這個 Agent 的全域技能目錄，在裡面找名稱含 `draw` 的資料夾。

```powershell
# $skillRoot = 本技能（html-slides）的資料夾路徑
$skillsDir = Split-Path $skillRoot -Parent
$drawDir   = Get-ChildItem $skillsDir -Directory -EA SilentlyContinue |
             Where-Object { $_.Name -match 'draw' } | Select-Object -First 1
$drawName  = if ($drawDir) { $drawDir.Name }
$py        = if ($drawDir) { @(Get-ChildItem $drawDir.FullName -Recurse -Filter '*.py' -File) }
$drawScript = @(
  $py | Where-Object { $_.Name -eq 'draw.py' }        # 優先 draw.py
  $py | Where-Object { $_.Name -match 'draw' }        # 其次檔名含 draw
) | Select-Object -First 1                             # 不退回任意 .py：draw 技能同目錄還有封面用的 cover.py
"生圖技能：$drawName　腳本：$($drawScript.FullName)"
```

```bash
# POSIX 等價寫法
skills_dir="$(dirname "$skill_root")"
draw_dir="$(find "$skills_dir" -maxdepth 1 -type d -name '*draw*' | head -1)"
# find 的 -o 不保證先回哪一個，要分兩次找；不退回任意 .py（同目錄還有封面用的 cover.py）
draw_script="$(find "$draw_dir" -name 'draw.py' 2>/dev/null | head -1)"
[ -n "$draw_script" ] || draw_script="$(find "$draw_dir" -name '*draw*.py' 2>/dev/null | head -1)"
```

三種結果，分別怎麼走：

| 解析結果 | 怎麼做 |
|---------|--------|
| 找到資料夾 ＋ 找到腳本 | 用下面的 CLI 指令，`<生圖腳本路徑>` 填 `$drawScript` |
| 找到資料夾、**沒有腳本** | 該 Agent 的生圖是內建的（例如 Codex 的 Image Gen）。**不要跑 CLI**，改為載入 `$drawName` 技能、以自然語言要求同樣規格 |
| **找不到任何 draw 資料夾** | 停下來告訴使用者：這個 Agent 還沒安裝生圖技能，生圖與圖標功能無法使用（照片與圖表不受影響）；請先安裝基本 repo [agent-setup-guide](https://github.com/changyiwu/agent-setup-guide) 的 #05 生圖 |

確定要生圖的頁，呼叫 draw 技能（多張可平行執行）：

```bash
python "<生圖腳本路徑>"   "<圖片 prompt>"   --size 1536x1024 --quality low   --name <image-slug>   --outdir "<專案目錄>/images"
```

> 走自然語言那條路時，規格是：1536×1024 橫式、無文字；生成後把圖片複製到 `<專案目錄>/images/<image-slug>.png` 再往下走。

**Prompt 設計原則：**
- 要有**具體的主體與場景**（產品、人物、地點、物件），不要只有抽象光線與線條
- 無文字；構圖留出放標題的空白區（例如 "subject on the right, empty dark space on the left"）
- 色調配合深色版面與調色盤，但不必每張都是霓虹風
- 例：電動機車營運報告封面 → `"electric scooter parked on a rainy Taipei street at dusk, cinematic, shallow depth of field, subject on the right, dark negative space on the left, no text"`

## 6-1. emoji 與圖標 [ICON]

### emoji：預設少用

預設**不放** emoji。只有在使用者要求、或受眾是學生等輕鬆場合時，才在短標籤（例如 `✅ 達標`、`⚠️ 風險`）用 1 個語意相符的 emoji；標題、段落與每張卡片都不加。

### 僅在明確要求時：生成圖標總表

只有使用者明確要求圖標、生圖圖示、圖示組，或指定不用 emoji 時，才執行下列生成與去背流程。

`<生圖腳本路徑>` 同樣來自[前面的生圖技能解析](#resolve-draw)：

```bash
python "<生圖腳本路徑>" \
  "A clean icon sheet with exactly N flat neon icons in a single horizontal row on pure dark navy (#0d1117) background. [逐一描述每個圖標，從左到右]. Each icon large, bold, centered in equal column, no text." \
  --size 1536x1024 --quality low \
  --name icon_sheet \
  --outdir "<專案目錄>/images"
```

先用讀檔／看圖工具確認圖標總表品質，再裁切。（沒有 CLI 腳本的 Agent 同上，改用解析到的生圖技能以自然語言生成圖標總表。）

### 裁切 + 去背

執行（複製 `scripts/remove_bg.py` 到專案目錄，或用內聯 Python）：

```python
from PIL import Image
from pathlib import Path

img = Image.open("images/icon_sheet.png").convert("RGBA")
w, h = img.size
n = <圖標數量>
icons = ["icon_a", "icon_b", ...]  # 對應名稱

for i, name in enumerate(icons):
    x0 = i * (w // n)
    x1 = (i + 1) * (w // n) if i < n-1 else w
    col_w = x1 - x0
    sq = min(col_w, h)
    cx, cy = x0 + col_w // 2, h // 2
    crop = img.crop((cx-sq//2, cy-sq//2, cx+sq//2, cy+sq//2))
    crop = crop.resize((256, 256), Image.LANCZOS)
    crop.save(f"images/{name}.png")
```

然後執行去背（`scripts/remove_bg.py`）。

### 嵌入 HTML

- 在使用者明確要求的位置放 `<img src="images/icon_name.png" style="width:96px;height:96px;object-fit:contain">`
- 圖標 img 加 `filter: drop-shadow(0 0 10px rgba(79,195,247,0.6))`

---

## 7. 聽眾即時互動 [QR]（文字雲／投票）

**本 Skill 不再自行嵌入 Firebase 互動元件。**文字雲與投票改由專門的技能產生**獨立的互動頁**，簡報只放一頁 QR Code 連過去：

| 使用者要的 | 用哪個技能 | 產出 |
|-----------|-----------|------|
| 聽眾輸入字詞 → 即時文字雲 | `audience-wordcloud` | 一份可獨立部署的 `.html` |
| 聽眾選選項 → 即時圓餅／長條／折線圖 | `audience-poll` | 一份可獨立部署的 `.html` |

理由：簡報內嵌的版本要在同一份 HTML 裡處理 Firebase 初始化、匿名登入、App Check 與安全規則，維護成本高且容易與投影切換打架；獨立頁讓聽眾在自己手機上操作、講者投影同一個網址看結果，兩邊互不干擾。

**流程：**

1. 先呼叫對應技能產生互動頁，**輸出位置放在這份簡報的資料夾底下**（例如 `<簡報短名>/wordcloud.html`），跟簡報一起 commit、一起部署（見第 11-2 節；互動頁需要公開網址，所以這類簡報一定要部署）
2. 部署完成後取得該頁正式網址
3. 在簡報加一頁 `[QR:<用途>]`，用下面的片段把網址畫成 QR Code

```html
<!-- head 加這行 -->
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>

<section id="slide-qr-wordcloud">
  <div class="frame" style="align-items:center; justify-content:center; text-align:center;">
    <div class="kicker">互動</div>
    <h2 class="headline" style="margin-bottom:16px;">拿出手機，一起寫下關鍵字</h2>
    <div id="qr-wordcloud" style="width:460px; padding:24px; background:#fff; border-radius:24px;"></div>
    <p style="font-size:24px; color:var(--muted); word-break:break-all; margin-top:24px;" id="qr-wordcloud-url"></p>
  </div>
</section>

<script>
  // 白底留白就是 QR 的靜空區，掃描器需要它才認得出邊界
  (function () {
    const URL_ = 'https://<使用者名稱>.github.io/<repo>/<簡報短名>/wordcloud.html';
    document.getElementById('qr-wordcloud-url').textContent = URL_;
    window.addEventListener('DOMContentLoaded', () => {
      const box = document.getElementById('qr-wordcloud');
      if (typeof QRCode === 'undefined' || !box) return;
      new QRCode(box, { text: URL_, width: 412, height: 412, correctLevel: QRCode.CorrectLevel.M });
    });
  })();
</script>
```

同一份簡報要多個互動頁（例如一個文字雲、兩題投票）就重複這個流程，各自一個 id、各自一頁 QR。

---

## 8. 視覺化演示 [VIZ]

滑桿屬於明確選用功能；沒有使用者要求時，不生成滑桿 HTML、CSS 或 JavaScript。

clip-path 滑桿揭露效果，適合「格式轉換」「前後對比」「A→B 演進」。

**核心 CSS/JS 邏輯：**
```html
<div style="position:relative; height:390px; border-radius:12px; overflow:hidden;">
  <div id="viz-before" style="position:absolute;inset:0;..."></div>
  <div id="viz-after" style="position:absolute;inset:0;clip-path:inset(0 100% 0 0);"></div>
  <div id="viz-divider" style="position:absolute;top:0;left:0;width:3px;height:100%;
    background:linear-gradient(to bottom,transparent,#4fc3f7,transparent);
    box-shadow:0 0 12px #4fc3f7;pointer-events:none;"></div>
</div>
<input id="viz-slider" type="range" min="0" max="100" value="0">
<script>
document.getElementById('viz-slider').addEventListener('input', function() {
  const v = +this.value;
  document.getElementById('viz-after').style.clipPath = `inset(0 ${100-v}% 0 0)`;
  document.getElementById('viz-divider').style.left = v + '%';
});
</script>
```

左右各加標籤（`position:absolute; top:8px`），接近邊界時用 JS 淡出。

---

## 9. 展示模式 [SHOW]（選用，明確要求才做）

使用者要「像一支發表會影片」「3D」「粒子」「越炫越好」時才啟用。做法：

- 用 Three.js（CDN）在所有投影片**背後放一個常駐的 WebGL canvas**，同一團粒子貫穿整份簡報
- 監聽 Reveal 的 `slidechanged`，每換一頁就讓粒子補間成下一頁的形狀：達成率 → 光環、月營收 → 長條、區域業績 → 簡化地圖、數字 A 散開重組成數字 B
- 前景的文字與數值仍用一般 HTML（可讀、可選取、數字可核對），粒子只負責形狀與轉場
- 一頁可以拆成多個 Reveal fragment 或子頁，讓同一個畫面分段演進
- 必須提供退路：偵測不到 WebGL 或 `prefers-reduced-motion` 時，隱藏 canvas，簡報照常可用
- 這個模式很耗時，開始前先告訴使用者預計會比一般簡報久很多，以及檔案會變大

---

## 10. 瀏覽器逐頁檢查（部署前必做）

用本機 HTTP 伺服器開簡報（`python -m http.server`；`file://` 開啟時 CDN 與部分瀏覽器工具會失效），在瀏覽器裡逐頁檢查：

1. **主控台沒有錯誤**
2. **每頁都在 1920×1080 內**：標題沒被擠成三行、圖表與明細面板沒有溢出或重疊、數值標籤沒有互相疊在一起
3. **動畫**：進入頁面會播、離開再回來會重播、4 秒內跑完
4. **互動**：每個按鈕點一次；點完按鈕、勾完核取方塊後按空白鍵仍能換頁；滑過提示框會出現也會消失
5. **滑鼠換頁**：點空白處會到下一頁；點按鈕、長條、卡片、流程步驟**不會**換頁
6. **數字核對**：抽查每張圖的數字與原始資料一致，計算值重算一次

發現問題就修正後重新檢查；修正如果是元件本身的問題，一併回寫 `references/chart-patterns.md`。

---

## 11. 交付：本機檔案、單檔離線版、GitHub Pages

**預設交付本機檔案，不主動上傳任何東西。**檢查完成後回報簡報資料夾與 `index.html` 的路徑，並告訴使用者還有下面兩個選項；使用者沒要求就停在這裡。

### 11-1. 單檔離線版（選用；使用者要「一個檔案」「寄給別人」「會場沒網路」時做）

`index.html` 靠 CDN 載入 Reveal.js，圖片也在 `images/`，沒有網路或只傳一個檔案時會打不開。用打包腳本把 CSS、JS 與圖片全部內嵌：

```bash
python "<本技能資料夾>/scripts/bundle.py" "<專案目錄>/index.html"
# 產出 <專案目錄>/<專案資料夾名>-standalone.html，原本的 index.html 不動
```

- 腳本會列出還需要網路的項目；有 ⚠️ 就處理到沒有為止（影片不內嵌，要和 HTML 放在一起）
- 打包後用瀏覽器開這個檔再檢查一次（至少看有照片的頁與第一張圖表）
- 之後改簡報仍然改 `index.html`，改完重新打包；不要直接改打包後的檔案

### 11-2. 部署到 GitHub Pages（選用；**使用者明確要求才做**）

公開 repo 與 GitHub Pages **任何人都看得到**。簡報內容若是營運數字、預算、客戶資料、未公開的產品資訊這類內部資料，先提醒使用者這一點並取得確認；使用者只說「部署」但沒說公開或私有時，先問清楚。有 `[QR]` 互動頁的簡報一定要部署（聽眾要連得到），在大綱階段就先講。

```bash
cd "<專案目錄>"
git init
git config user.email "<你的 GitHub email>"
git config user.name "<你的 GitHub 帳號>"
git add .
git commit -m "初始化：<簡報名稱>"
gh repo create <帳號>/<repo-name> --public --source=. --push \
  --description "<簡報一句話描述>"
# 用實際分支名開 Pages（新版 git 預設 main、舊版 master），避免寫死失敗
BRANCH=$(git rev-parse --abbrev-ref HEAD)
gh api repos/<帳號>/<repo-name>/pages \
  --method POST -f "source[branch]=$BRANCH" -f "source[path]=/"
```

回傳給使用者：
```
✅ 簡報已部署！
🔗 GitHub Pages：https://<帳號>.github.io/<repo-name>/
（首次約 1–3 分鐘生效）
📦 原始碼：https://github.com/<帳號>/<repo-name>
```

---

## 執行順序與平行化建議

```
Phase 0: 讀取需求與資料；Excel 用程式讀、衍生指標用程式算
Phase 1: 輸出大綱（每頁一個詞標題＋一句重點＋頁型）→ 等待確認 ← 必須停在這裡
Phase 2: 生成 HTML 骨架，複製照片到 images/
Phase 3+4: 資訊圖表頁與重點頁（照 chart-patterns.md 組裝）
Phase 6: 僅在需要主視覺且沒有照片時生圖；僅在要求時生成圖標（可與 Phase 3+4 平行）
Phase 7: 僅在明確要求時，用 audience-wordcloud／audience-poll 技能產生互動頁，並加一頁 QR
Phase 8: 僅在明確要求時，寫入 VIZ 滑桿
Phase 9: 僅在明確要求時，做展示模式
Phase 10: 瀏覽器逐頁檢查＋數字核對
Phase 11: 交付本機檔案；僅在要求時打包單檔離線版；僅在明確要求（且確認可公開）時部署 GitHub Pages
```

---

## 參考資源

| 檔案 | 用途 |
|------|------|
| `references/reveal-template.md` | 1920×1080 Reveal.js 骨架、頁面框架（`.frame`／`.kicker`／`.headline`）、封面、封底、金句頁 |
| `references/chart-patterns.md` | 資訊圖表與重點頁元件：共用工具 `SV`、大數字跳動、照片主視覺、長條圖（群組／堆疊／篩選）、甘特圖、流程圖、可切換大數字、可展開清單與卡片、測驗 |
| `audience-wordcloud`／`audience-poll` 技能 | 聽眾即時互動頁（文字雲／投票），本 Skill 只放 QR 連過去 |
| `scripts/bundle.py` | 把簡報打包成單一離線 HTML 檔（內嵌 CDN 的 CSS／JS 與本機圖片） |
| `scripts/remove_bg.py` | PIL 圖標去背腳本（對 images/icon_*.png 執行） |
