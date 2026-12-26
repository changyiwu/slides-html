# Reveal.js HTML 基礎模板

畫布固定 **1920×1080（16:9）**，Reveal.js 會依視窗等比縮放、不捲動。換頁：空白鍵／右方向鍵／滑鼠左鍵點空白處＝下一頁，左方向鍵＝上一頁；點圖表與按鈕只互動、不換頁。所有新元件都用 **px（以 1920×1080 畫布計）** 排版，縮放交給 Reveal，畫面在任何螢幕上比例都一樣。

每頁的共同結構：`.frame`（整頁容器）→ `.kicker`（一個詞的頁標題）→ `.headline`（一句核心重點）→ 內容區。資訊圖表頁與重點頁的元件在 `references/chart-patterns.md`。

**每頁文字分三層顏色**：主標題 `--ink`（關鍵詞用 `<em>` 變 `--accent`）、副標題與區塊標題 `--sub`、內文 `--text`。照這三層套，不另外加新顏色，也不要把三色調近：投影後會分不出來。

**內容不要低於 1003px**：左下角是章節導覽，再低會壓到。`.frame` 的下邊距已經留好，不要改小。

## 完整 HTML 骨架

```html
<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title><!-- 簡報標題 --></title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5.1.0/dist/reset.css" />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5.1.0/dist/reveal.css" />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5.1.0/dist/theme/night.css" />
  <!-- 若有 QR Code 頁（連到文字雲／投票互動頁），加這行 -->
  <!-- <script defer src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script> -->
  <style>
    /* === 全域變數 === */
    :root {
      --accent:  #e8643a;   /* 橘紅：主強調、目標線、警示數字 */
      --accent2: #4fc3f7;   /* 青：次強調、選取狀態 */
      --success: #81c784;   /* 綠：達標、正面 */
      --warn:    #ffb74d;   /* 琥珀：提示、未達標 */
      --ink:     #e6edf3;   /* 主標題 */
      --sub:     #5cc6fb;   /* 副標題、區塊標題 */
      --text:    #b7c0cb;   /* 內文 */
      --muted:   #8b949e;   /* 次要文字、軸標籤 */
      --line:    rgba(255,255,255,.12);
      --panel:   rgba(255,255,255,.05);
      --r-main-font-size: 40px;
    }

    html, body, .reveal-viewport {
      background: radial-gradient(ellipse at 20% 0%, #1b2540 0%, #0d1117 55%, #090c12 100%);
    }
    .reveal {
      font-family: 'Segoe UI', 'Noto Sans TC', 'Microsoft JhengHei', sans-serif;
      color: var(--ink);
    }
    .reveal h1, .reveal h2, .reveal h3 {
      font-family: 'Segoe UI', 'Noto Sans TC', 'Microsoft JhengHei', sans-serif;
      font-weight: 700; letter-spacing: -0.01em; text-transform: none;
    }
    .reveal .slides { text-align: left; }
    .reveal .slides section { height: 100%; padding: 0; }
    .reveal .slide-number {
      right: 32px; bottom: 24px; left: auto;
      background: transparent; color: var(--muted); font-size: 22px;
    }

    /* === 整頁框架：每頁都用 === */
    .frame {
      box-sizing: border-box; width: 1920px; height: 1080px;
      padding: 72px 104px 80px; display: flex; flex-direction: column;
    }
    .kicker {                       /* 一個詞的頁標題 */
      font-size: 26px; font-weight: 700; letter-spacing: .2em;
      color: var(--accent2); margin: 0 0 14px;
    }
    .headline {                     /* 一句核心重點 */
      font-size: 54px; font-weight: 800; line-height: 1.25;
      margin: 0 0 40px; color: var(--ink); max-width: 1600px;
    }
    .headline em { font-style: normal; color: var(--accent); }
    .body { flex: 1; min-height: 0; display: flex; gap: 40px; }   /* 內容區：吃掉剩下的高度 */
    .source { font-size: 18px; color: var(--muted); margin-top: 16px; }  /* 資料來源註記 */

    /* === 封面 === */
    .cover { justify-content: center; }
    .cover .tag {
      align-self: flex-start; background: var(--accent); color: #fff;
      padding: 6px 20px; border-radius: 999px; font-size: 24px; font-weight: 600; letter-spacing: .08em;
    }
    .cover h1 { font-size: 112px; line-height: 1.1; margin: 32px 0 24px; color: var(--ink); }
    .cover .subtitle { font-size: 40px; color: var(--sub); margin: 0; }
    .cover .author   { font-size: 26px; color: var(--text); margin-top: 64px; }

    /* === 章節導覽兼進度條（左下角，由下方程式產生）=== */
    #chap {
      --u: min(100vw / 1920, 100vh / 1080);   /* 跟著畫布縮放 */
      position: fixed; z-index: 30; display: flex; gap: calc(26 * var(--u));
      left: calc((100vw - 1920 * var(--u)) / 2 + 104 * var(--u)); bottom: calc((100vh - 1080 * var(--u)) / 2 + 14 * var(--u));
      width: calc(1330 * var(--u));
    }
    #chap button {
      flex: 1 1 0; padding: 0; border: 0; background: none; cursor: pointer; text-align: left; white-space: nowrap;
      font: 700 calc(28 * var(--u))/1.2 'Segoe UI', 'Noto Sans TC', 'Microsoft JhengHei', sans-serif; color: #9fabc0;
    }
    #chap button:hover, #chap button.on { color: #fff; }
    #chap div { display: flex; gap: calc(5 * var(--u)); margin-top: calc(6 * var(--u)); }
    #chap i { flex: 1; height: calc(8 * var(--u)); border-radius: 9px; background: rgba(160,178,210,.28); transition: background .3s; }
    #chap i.done { background: var(--accent2); }
    #chap i.now  { background: var(--accent); }

    /* === 引用（說明頁的金句也可用）=== */
    .quote-box {
      border-left: 6px solid var(--accent); padding: 8px 0 8px 40px;
      font-size: 56px; line-height: 1.5; font-weight: 700; color: var(--ink);
    }
    .quote-author { font-size: 26px; color: var(--muted); margin-top: 24px; }

    /* === 減少動態 === */
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { animation-duration: .01ms !important; transition-duration: .01ms !important; }
    }

    /* === 圖表與重點頁元件：從 chart-patterns.md 貼到這裡 === */
  </style>
</head>
<body>
<div class="reveal">
  <div class="slides">

    <!-- 投影片從這裡開始。底圖、照片都是選用的；沒有就用 body 的深色漸層。 -->

    <!-- 封面 -->
    <section>
      <div class="frame cover">
        <div class="tag"><!-- 場次標籤，如：2026 Q4 · 營運報告 --></div>
        <h1><!-- 主標題 --></h1>
        <p class="subtitle"><!-- 一句話說這份簡報要回答什麼 --></p>
        <p class="author"><!-- 報告人 / 日期 --></p>
      </div>
    </section>

    <!-- 每章的第一頁加 data-chapter，其餘頁不用寫；講者備忘每頁都寫，按 S 開啟 -->
    <section data-chapter="<!-- 章節名稱，如：能做到什麼 -->">
      <div class="frame">
        <div class="kicker"><!-- 一個詞 --></div>
        <h2 class="headline"><!-- 一句核心重點 --></h2>
        <div class="body"><!-- 圖表、照片、截圖等 --></div>
      </div>
      <aside class="notes"><!-- 這頁要講的話；畫面上只放重點 --></aside>
    </section>

    <!-- 更多投影片... -->

    <!-- 結束頁：一定是最後一頁 -->
    <section data-chapter="">
      <div class="frame cover">
        <div class="tag">簡報結束</div>
        <h1>感謝聆聽</h1>
        <p class="subtitle"><!-- 如：歡迎現在提問 --></p>
        <p class="author"><!-- 聯絡方式；選用 --></p>
      </div>
      <aside class="notes"><!-- 收尾的話；這頁停著開放提問 --></aside>
    </section>

  </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/reveal.js@5.1.0/dist/reveal.js"></script>
<script src="https://cdn.jsdelivr.net/npm/reveal.js@5.1.0/plugin/notes/notes.js"></script>
<script>
  Reveal.initialize({
    width: 1920, height: 1080, margin: 0,
    minScale: 0.1, maxScale: 2,
    center: false,               // 版面由 .frame 自己排，不讓 Reveal 垂直置中
    hash: true,
    transition: 'fade', transitionSpeed: 'fast',
    backgroundTransition: 'fade',
    controls: false,             // 用空白鍵／方向鍵換頁；右下角只留頁碼
    progress: false,             // 進度看左下角的章節導覽（#chap）
    slideNumber: 'c/t',
    plugins: [RevealNotes]       // 按 S 開講者檢視
  });

  // 滑鼠左鍵點空白處＝下一頁。點到可互動的東西（按鈕、表單元件、cursor:pointer 的元素、.no-advance）只互動、不換頁，
  // 所以**任何可以點的元件都要設 cursor: pointer**，不然點它會同時換頁。
  document.querySelector('.reveal').addEventListener('click', e => {
    const t = e.target;
    if (e.button !== 0 || !t.isConnected || String(getSelection())) return;
    if (t.closest('button, a, input, label, select, textarea, summary, .no-advance')) return;
    if (getComputedStyle(t).cursor === 'pointer') return;
    Reveal.next();
  });

  // 章節導覽兼進度條：一格一頁，走過的青色、目前這頁橘色，點章節名跳到該章第一頁。
  // 每章的第一頁寫 <section data-chapter="章節名稱">，結束頁寫 data-chapter=""（不屬於任何一章）；封面不寫。
  (function () {
    const S = [...document.querySelectorAll('.slides > section')], marks = [];
    S.forEach((s, i) => { if (s.dataset.chapter !== undefined) marks.push({ name: s.dataset.chapter, at: i }); });
    const C = marks.map((m, k) => ({ ...m, end: marks[k + 1] ? marks[k + 1].at : S.length })).filter(c => c.name);
    if (!C.length) { Reveal.configure({ progress: true }); return; }   // 沒分章就退回 Reveal 的進度條
    const bar = document.createElement('nav');
    bar.id = 'chap'; bar.className = 'no-advance'; bar.setAttribute('aria-label', '章節進度');
    C.forEach(c => {
      const b = document.createElement('button'), n = c.end - c.at;
      b.type = 'button'; b.style.flexGrow = n; b.style.minWidth = `calc(${c.name.length * 28 + 8} * var(--u))`;
      b.append(c.name); b.insertAdjacentHTML('beforeend', `<div>${'<i></i>'.repeat(n)}</div>`);
      b.addEventListener('click', () => { Reveal.slide(c.at); b.blur(); });
      bar.append(b);
    });
    const upd = () => {
      const h = Reveal.getIndices().h;
      C.forEach((c, k) => {
        const b = bar.children[k], on = h >= c.at && h < c.end;
        b.classList.toggle('on', on);
        if (on) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
        b.querySelectorAll('i').forEach((x, i) => { x.className = c.at + i < h ? 'done' : c.at + i === h ? 'now' : ''; });
      });
    };
    Reveal.on('ready', upd); Reveal.on('slidechanged', upd); if (Reveal.isReady()) upd();
    document.querySelector('.reveal').after(bar);
  })();
</script>

<!-- 圖表與重點頁的 script（chart-patterns.md 的共用工具＋各頁程式）放在這裡，Reveal 初始化之後 -->
<!-- 若有 QR Code 頁，產生 QR 的 script 也加在這裡（見 SKILL.md） -->

</body>
</html>
```

---

## 選用：AI 底圖或照片當背景

底圖不再是每頁必填。要用時，背景圖應該是**有內容的主視覺**（照片、場景），不是 0.15 透明度的壁紙：

```html
<!-- 照片滿版、左側壓暗讓文字可讀 -->
<section data-background-image="images/street.jpg" data-background-size="cover">
  <div class="frame" style="background:linear-gradient(90deg, rgba(13,17,23,.92) 0%, rgba(13,17,23,.6) 45%, transparent 75%);">
    <div class="kicker">趨勢</div>
    <h2 class="headline">通勤族正在換車</h2>
  </div>
</section>
```

## 常用 Section 片段

### 金句頁（說明頁的一種）

要配一張照片或插圖當背景（寫法見上一節），不要只有文字。

```html
<section>
  <div class="frame" style="justify-content:center;">
    <div class="kicker">定位</div>
    <div class="quote-box">把每天 40 分鐘的通勤，<br>變成一天裡最自由的時間。</div>
    <div class="quote-author">— 產品定位聲明</div>
  </div>
</section>
```
