---
name: html-slides
description: |
  給定任何簡報需求或內容（主題、文字、提案、會議內容、活動資訊、報告、Word、Excel、PDF、教材、照片或口述需求），自動生成 1920×1080 的 Reveal.js HTML 簡報；預設交付本機檔案，可打包成單一離線 HTML 檔，使用者要求時才部署至 GitHub Pages。

  核心原則：一頁只講一個重點，每頁的標題就是一句核心重點，頁面分兩種：
  1. 資訊圖表頁：有數字、進度、流程的內容做成可互動圖表（長條、甘特、流程圖等；可篩選、滑過看數值、點選看明細、切換表格、逐步播放）
  2. 重點頁：文字內容濃縮成一個關鍵數字、一兩句話或一張主視覺照片，搭配進場動畫（數字跳動、越過目標變色、照片對焦滑入）；多個面向可用按鈕切換，並列項目做成可展開的清單或卡片

  選用強化：課堂出題（點選項揭曉答案）、AI 生圖（主視覺或背景，draw 技能）、扁平化圖標、滑桿前後對比、SVG 過程動畫、影片、可拖曳轉動的 3D（Three.js，跑不動自動換靜態圖）、WebGL 粒子展示模式（除了補沒有素材的頁面，皆須使用者要求或內容確實需要）。
  每份都有左下角章節導覽兼進度條、講者備忘（按 S）與「感謝聆聽」結束頁；每頁都配視覺素材，文字分主標題、副標題、內文三層顏色。
  聽眾即時互動（文字雲、投票）不由本 Skill 產生，改用 `audience-wordcloud`／`audience-poll` 技能產生獨立頁面，簡報只放一頁 QR Code 連過去。

  當使用者說「幫我做 HTML 簡報」「把這份內容轉成互動簡報」「做 Reveal.js 簡報」「做成投影片」「做一份提案／活動／課程／報告簡報」「把這份 Excel／Word 做成簡報」，或提供任何內容並要求轉成簡報格式時，務必使用此 Skill。即使使用者未明確說「互動」或「HTML」，只要目的是產出可展示的簡報，也應觸發此 Skill。
---

# HTML 智慧簡報生成器

簡報需求／資料 → 分析與算數 → 確認大綱（每頁分類）→ 生成 1920×1080 Reveal.js 簡報 → 瀏覽器逐頁檢查 → 交付本機檔案（選用：打包單檔離線版、部署 GitHub Pages）

**好簡報的標準**（整個流程都以此為準）：

- **一頁一個重點**。塞滿文字、上台照念的頁面一律重做。
- **一圖勝千言**。有數字就上圖表，沒數字就濃縮成一個大數字、一句話或一張有質感的照片；不要用條列文字頁。
- **能互動才互動**。互動是為了讓講者在台上回答問題（「南區為什麼掉？」→ 點南區），不是裝飾。
- **去掉 AI 味**：看得出是誰講的、講給誰聽。做法見第 1 節〈去掉 AI 味〉。

---

## 0. 讀取簡報需求與資料

接受任何形式的輸入：

- **文字 / Markdown / Word / PDF**：讀出全文，找出段落結構（例如「總結、市場變化、問題與原因、策略、待決事項」）
- **Excel / CSV**：**用程式讀**（Python `openpyxl`／`pandas`），不要憑印象轉述；列出每個工作表的欄位與資料範圍
- **照片**（產品照、現場照）：記下檔名與畫面內容，優先當成重點頁的主視覺
- **口述主題**：依主題、受眾與使用情境設計溝通結構

若資訊不足，不要詢問，直接以合適的敘事結構補充；**唯一要先問的是分享範圍**（使用者已經講過就不用問）：

- **內部分享**（公司、校內）：可以放真實資料與成品；含個資的項目先列出來，使用者同意才放。
- **對外分享**：一律用假資料或遮蔽，不放未授權的教材與圖片。內部版要改給外部看或部署前，先把真實資料換掉。

### 敘事順序與章節

**預設照這六段排**，大綱與章節導覽都依序走。畫面上只寫聽眾會問的問句，術語只給製作時對照：

| 順序 | 作用 | 章節名稱（範例） | 放什麼 |
|---|---|---|---|
| 1 | Hook | 能做到什麼 | 先不解釋，直接看成品或結果 |
| 2 | 痛點 | 為什麼需要它 | 聽眾自己也有的困擾 |
| 3 | 解方 | 它是什麼 | 只講到看得懂案例為止 |
| 4 | 證據 | 案例怎麼用 | 真實案例或數據，篇幅最多 |
| 5 | 注意事項 | 要注意什麼 | 風險、限制與防範做法 |
| 6 | 行動呼籲 | 換你試試 | 請聽眾回去做一件事 |

封面與結束頁不算章節。章節名稱依主題改寫，不用「開場」「案例」這種結構名。要少一段或調順序，在大綱說明理由。

下面兩種情境有更合適的順序，改用它，章節一樣取問句：

| 情境 | 敘事順序 |
|------|---------|
| 營運報告、檢討 | 結果 → 原因 → 行動 → 需要的決策 |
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

分享範圍：內部

| 頁 | 章節 | 頁名（只給大綱用） | 核心重點（一句話） | 頁型 | 視覺素材與呈現方式 | 資料來源 |
|----|------|------|------|------|------|------|
| 1 | — | 封面 | 2026 Q4 營運檢討 | [COVER] | 標題＋產品照 | — |
| 2 | 這季做得如何 | 總結 | 第四季營收達成 99.4% | [HERO:數字] | 99.4% 跳動＋目標線 | Word §1 |
| 3 | 這季做得如何 | 通路 | 北區與網路超標，南區落後最多 | [DATA:長條] | 達成率／年增率切換、點通路看明細 | Excel 業績（達成率為計算值） |
| 4 | 差在哪裡 | 缺口 | 南區只達成 81.6% | [HERO:數字] | 大數字＋三個原因 | Word §3 |
| 5 | 要決定什麼 | 決策 | 三件事需要主管拍板 | [DATA:清單] | 三張卡片，點一張升起說明 | Word §5 |
| 6 | — | 結束 | 感謝聆聽 | [END] | 沿用封面照片 | — |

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
| `[HERO:金句]` | 立場、定位、結論 | 一兩句話大字＋照片或插圖 | `reveal-template.md` 金句頁 |
| `[COVER]` | 封面 | 標題、一句話、日期 | `reveal-template.md` |
| `[END]` | 結束頁，**一定是最後一頁** | 大字「感謝聆聽」並標明簡報結束，讓聽眾知道講完了，停著開放提問 | `reveal-template.md` |

**標題與重點的寫法**：
- 頁標題（`.headline`）是**一句結論**，建議 20 字內、最多一行半；用 `<em>` 標出最關鍵的詞或數字。寫「南區只達成 81.6%」，不寫「各區達成率分析」。
- 長段文字的頁要**濃縮**：從整段內容挑出最有衝擊力的一個數字當主標（例如規格書裡的「0–100 加速 2.9 秒」），其他重點寫成副標；挑不出數字就寫成一兩句話。

- 大綱的「頁名」是方便討論的代號，不放上畫面：標題上方再加「總結」「缺口」這種短標籤，會跟章節導覽重複。

### 去掉 AI 味

AI 味是內容都對，但換個人、換個單位也能照講。出大綱時先防，做完再查一次：

- **真實細節優先**：哪次出錯、哪一步最煩、哪裡還在磨合，這些只有使用者知道，改措辭補不了。痛點、心得、工具評語找不到使用者的說法時，在大綱標「待使用者補」並列出要問的問題，不要拿一般情形當成使用者的經驗。
- **替換測試**：這頁換成別的單位也能照講，就補細節或刪掉。
- **標題句型要有變化**：把全部標題列在一起看，「前半句，後半句」的對句（「模型一直換，資料夾不用換」）不超過三分之一，其餘直說（「這四個月出的新模型」）。引用使用者實際說過的指令不用改。
- **不寫廣告詞**：「最強」「最齊全」「全方位」改成拿它做了什麼；「不是 A，而是 B」、硬湊的三點、每頁收尾金句也拿掉。
- **版面不要每頁同一個模子**：重要的多講幾頁，湊不滿三點就寫兩點；不做千篇一律的四宮格卡片。
- **素材用真的**：截圖、實際檔案、現場照片優先於生成的插圖；不堆 emoji，不放跟內容無關的霓虹壁紙。

### 每頁都要有視覺素材

**不要有只有文字的頁**：每頁配圖表、大數字動畫、照片、截圖、插圖、圖示、影片或動畫其中一種，大綱的「視覺素材」欄逐頁寫明。

- 選能幫聽眾看懂那一頁的素材，不為了裝飾硬塞。有真實成品就優先用截圖或影片。
- 沒有適用的素材時用 draw 技能補（第 6 節），拿這份簡報現有的圖當參考圖，風格才會一致。
- 品牌 LOGO 先查使用規定，要事先許可的就改用產品截圖或文字。
- 截圖放進去前用眼睛看過，遮掉姓名、帳號、本機路徑等個資。
- 影片不會打包進單檔，要和 HTML 放在同一個資料夾，並實測離線能播。

### 選用標記（大綱裡另外列出，沒要求就不加）

| 標記 | 何時加 |
|------|-------|
| `[IMG:<來源>]` | 頁面要用圖：使用者照片優先；沒有適用的照片或截圖時，用 draw 技能補（見第 6 節） |
| `[ICON]` | 使用者明確要求生圖圖標、圖示組或不用 emoji 的客製圖示 |
| `[QR:<用途>]` | 使用者明確要求文字雲、投票或其他聽眾即時互動 |
| `[QUIZ]` | 教材、課程，或使用者要求「出題」「點一下揭曉答案」：講者主持的單題選擇題（`SV.quiz`，`chart-patterns.md` 第 8 節）。要收集每位聽眾的作答改用 `[QR]` |
| `[VIZ]` | 使用者明確要求滑桿或可拖曳的前後對比 |
| `[MOTION]` | 內容是一段過程（一份變多份、資料流向、幾何作圖），用動畫演出比靜態圖清楚：`SV.motion`；同一個東西前後變化用 Reveal Auto-Animate（`motion-3d.md` 第 1、2 節） |
| `[VIDEO]` | 使用者提供錄影，或軟體操作用看的比較快：附封面圖備援（`motion-3d.md` 第 3 節） |
| `[3D]` | **轉動它才看得懂**的東西：立體圖形、展開圖、截面、產品模型；或使用者要求某一頁放 3D。一份 1–2 頁，一定附靜態圖備援（`motion-3d.md` 第 4 節） |
| `[SHOW]` | 使用者明確要求「像發表會影片」「粒子」「整份都要很炫」：`SV.particles`（見第 9 節） |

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
- 左下角**章節導覽兼進度條**：每章第一頁寫 `<section data-chapter="章節名稱">`，結束頁寫 `data-chapter=""`，格數與跳頁由模板自動處理。章節名合計不超過 40 個字，否則會擠到頁碼
- **每頁文字三層顏色**：主標題 `--ink`、副標題 `--sub`、內文 `--text`，不要調近，也不要另外加新顏色
- 每頁寫 `<aside class="notes">` 講者備忘，畫面上只放重點；按 `S` 開講者檢視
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
--ink:     #e6edf3   白（主標題）
--sub:     #5cc6fb   天藍（副標題、區塊標題）
--text:    #b7c0cb   灰（內文）
背景：     #0d1117 ~ #1b2540 深色漸層
```

---

## 3. 資訊圖表頁 `[DATA:*]`

照 `chart-patterns.md` 的元件做。版面固定是「`.headline` → 圖表（左，佔大部分）＋明細面板（右）」，流程圖改成「流程在上、明細在下」（`.body.col`）。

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
- 沒有照片、也沒有可用數字的內容，用金句頁（大字一兩句話，配照片或插圖），不要退回條列文字

---

## 5. CSS 微互動 [HOVER]

卡片、清單項目、流程節點可以加節制的滑過效果（微幅上移、邊框變亮），讓講者指到哪裡、哪裡就亮：

- **不要套用**：整張投影片、正文段落、頁尾或純裝飾元素
- **無障礙**：模板已有 `prefers-reduced-motion`；觸控裝置沒有 hover 時，內容仍須完全可讀
- **點擊互動只用元件庫的元件**（資訊圖表頁、`[HERO:切換]`、`[QUIZ]`）；封面、金句、照片頁、結束頁不加 `<button>`、`onclick`（使用者明確要求時例外）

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

每頁都要有視覺素材，但不一定是圖片：圖表與大數字動畫也算。原則：

- **使用者給的照片優先**：產品照、現場照、街景，直接當重點頁或封面的主視覺（滿版或半版），不要壓成 0.15 透明度的壁紙。
- **AI 生圖只補「沒有照片、截圖或圖表可用」的頁**：例如抽象概念、痛點、金句。生成的圖同樣當主視覺用；第二張起拿已經做好的圖當參考圖，整份風格才一致。
- **資訊圖表頁不放背景圖**：圖表本身就是主角，背景用模板的深色漸層。
- 圖片在 HTML 或 JS 裡都要寫完整的 `<img src="images/檔名">`；用變數組出來的路徑，打包單檔時抓不到。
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

使用者要「像一支發表會影片」「粒子」「整份都要很炫」時才啟用；只要某一頁有 3D，用 `[3D]`（`references/motion-3d.md`）就好。做法：

- 用 `motion-3d.md` 第 5 節的 `SV.particles`：同一團粒子貫穿整份簡報，不需要 Three.js。整份只呼叫一次，用 `<section>` 的 `id` 指定哪一頁排成什麼形狀
- 形狀配合內容：達成率 → 圓環、月營收 → 長條、關鍵數字 → 大字、區域業績 → 用 `draw` 畫簡化地圖
- **只指定封面、章節轉場與一兩個關鍵數字頁**，其他頁不寫，粒子會自己散開消失；要讀數值的頁照樣用第 3 節的圖表
- 前景的文字與數值仍用一般 HTML（可讀、可選取、數字可核對），粒子只負責形狀與轉場
- 同一頁要分段演進時，呼叫 `show(形狀)`
- 備援是元件自動處理的：跑不動時顯示同一個形狀的平面圖。交付前用 `?no3d` 看一次每個有粒子的頁

---

## 10. 瀏覽器逐頁檢查（部署前必做）

用本機 HTTP 伺服器開簡報（`python -m http.server`；`file://` 開啟時 CDN 與部分瀏覽器工具會失效），在瀏覽器裡逐頁檢查：

1. **主控台沒有錯誤**
2. **每頁都在 1920×1080 內**：標題沒被擠成三行、圖表與明細面板沒有溢出或重疊、數值標籤沒有互相疊在一起、內容沒壓到左下角章節導覽（不低於 1003px）
3. **動畫**：進入頁面會播、離開再回來會重播、4 秒內跑完
4. **互動**：每個按鈕點一次；點完按鈕、勾完核取方塊後按空白鍵仍能換頁；滑過提示框會出現也會消失
5. **滑鼠換頁**：點空白處會到下一頁；點按鈕、長條、卡片、流程步驟**不會**換頁
6. **章節導覽**：格數等於頁數、點每個章節名都跳到該章第一頁、走到結束頁整條變青色；最後一頁是「感謝聆聽」
7. **動畫與 3D 的備援**（有用到才檢查）：網址加 `?no3d` 再看一次 3D 頁，要露出靜態圖、操作列消失；拖曳 3D 不會換頁；影片改掉檔名時會露出封面圖
8. **逐頁看素材與文字**：沒有只有文字的頁；列出全部標題，照第 1 節〈去掉 AI 味〉查一次；封面標題改過時，`<title>`（瀏覽器分頁標題）也要一起改；三層顏色分得出來；按 `S` 看得到備忘
9. **數字核對**：抽查每張圖的數字與原始資料一致，計算值重算一次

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

- 腳本會列出還需要網路的項目；有 ⚠️ 就處理到沒有為止（影片不內嵌，要和 HTML 放在一起；JS 的 `import` 與 3D 模型檔也不會內嵌，見 `motion-3d.md` 第 6 節）
- 有 3D 或影片時，交付時一併說明會場的三層備援（`motion-3d.md` 第 6 節）
- 打包後用瀏覽器開這個檔再檢查一次（至少看有照片的頁、第一張圖表、按 `S` 的講者檢視）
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
Phase 1: 確認分享範圍，輸出大綱（章節＋每頁一句重點標題＋頁型＋視覺素材）→ 等待確認 ← 必須停在這裡
Phase 2: 生成 HTML 骨架，複製照片到 images/
Phase 3+4: 資訊圖表頁與重點頁（照 chart-patterns.md 組裝）
Phase 6: 僅在沒有照片、截圖或圖表可用的頁生圖；僅在要求時生成圖標（可與 Phase 3+4 平行）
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
| `references/reveal-template.md` | 1920×1080 Reveal.js 骨架、頁面框架（`.frame`／`.headline`）、章節導覽、講者檢視、封面、結束頁、金句頁 |
| `references/chart-patterns.md` | 資訊圖表與重點頁元件：共用工具 `SV`、大數字跳動、照片主視覺、長條圖（群組／堆疊／篩選）、甘特圖、流程圖、可切換大數字、可展開清單與卡片、測驗 |
| `references/motion-3d.md` | 過程動畫 `SV.motion`、Auto-Animate、影片、可轉動的 3D `SV.scene3d`、粒子 `SV.particles`，以及技術怎麼選、離線與會場備援 |
| `audience-wordcloud`／`audience-poll` 技能 | 聽眾即時互動頁（文字雲／投票），本 Skill 只放 QR 連過去 |
| `scripts/bundle.py` | 把簡報打包成單一離線 HTML 檔（內嵌 CDN 的 CSS／JS 與本機圖片） |
| `scripts/remove_bg.py` | PIL 圖標去背腳本（對 images/icon_*.png 執行） |
