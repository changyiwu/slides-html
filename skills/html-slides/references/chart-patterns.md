# 資訊圖表頁與重點頁元件庫

搭配 `reveal-template.md` 的骨架使用（畫布 1920×1080，所有尺寸以 px 計）。

**組裝方式**：本檔的程式碼區塊可以直接組合——
- 所有 ` ```css ` 區塊 → 貼進骨架 `<style>` 的最後
- 所有 ` ```html ` 區塊 → 一個 `<section>` 一頁，貼進 `.slides`
- 所有 ` ```js ` 區塊 → 依序貼進 Reveal 初始化**之後**的同一個 `<script>`；**共用工具（第 0 節）一定要先貼**

圖表一律用原生 HTML／CSS／SVG＋少量原生 JS 畫，**不引入圖表函式庫**：版面、互動、動畫可以完全照我們的規格，也少一個 CDN 失效的風險。每個元件都是「資料物件 → 渲染函式」，做新簡報時只改資料，不改渲染邏輯；需要新功能時才改函式，而且要改回本檔。

範例資料都是虛構的，只用來說明格式。**實際簡報的每個數字都必須來自使用者給的資料**（見 SKILL.md〈數字的來源〉）。

---

## 0. 共用工具（每份用到本檔元件的簡報都要貼）

```css
/* --- 控制列（篩選、切換、播放）--- */
.ctrl { display: flex; gap: 16px; align-items: center; margin-bottom: 20px; flex-wrap: wrap; }
.ctrl .right { margin-left: auto; }
.seg { display: inline-flex; background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 4px; gap: 4px; }
.seg button {
  font: inherit; font-size: 22px; color: var(--muted); background: transparent; border: 0;
  padding: 8px 18px; border-radius: 9px; cursor: pointer; display: inline-flex; align-items: center; gap: 8px;
  transition: background .2s, color .2s;
}
.seg button:hover { color: var(--ink); }
.seg button.on { background: rgba(79,195,247,.16); color: var(--ink); }
.seg button i { width: 14px; height: 14px; border-radius: 4px; display: inline-block; }
.seg button:not(.on) i { opacity: .3; }

/* --- 明細面板（點選後顯示內容）--- */
.detail {
  width: 460px; flex: none; background: var(--panel); border: 1px solid var(--line);
  border-radius: 18px; padding: 32px 36px; font-size: 24px; line-height: 1.6; color: var(--text);
}
.detail h4 { font-size: 34px; margin: 0 0 20px; color: var(--sub); }
.detail dl { display: grid; grid-template-columns: auto 1fr; gap: 10px 20px; margin: 0; }
.detail dt { color: var(--muted); }
.detail dd { margin: 0; color: var(--ink); font-weight: 600; }
.detail .big { font-size: 64px; font-weight: 800; color: var(--accent2); line-height: 1.1; margin: 8px 0 16px; }

/* --- 滑過提示框（掛在 body，不受 Reveal 縮放影響）--- */
#sv-tip {
  position: fixed; z-index: 99; pointer-events: none; opacity: 0; transition: opacity .12s;
  background: #161b22; border: 1px solid rgba(79,195,247,.5); border-radius: 10px;
  padding: .6em .9em; font: 15px/1.5 'Segoe UI','Noto Sans TC','Microsoft JhengHei',sans-serif; color: #e6edf3;
  box-shadow: 0 8px 24px rgba(0,0,0,.4); max-width: 21em;   /* 字級由 SV.tip 依畫布縮放比例設定 */
}
#sv-tip.show { opacity: 1; }
#sv-tip b { color: #4fc3f7; }

/* --- 光點爆開（SV.burst）與共用進場動畫 --- */
.burst { position: absolute; left: 50%; top: 50%; pointer-events: none; }
.burst span { position: absolute; width: 12px; height: 12px; border-radius: 50%; margin: -6px; opacity: 0; animation: burst 1s ease-out forwards; }
@keyframes burst {
  0%   { opacity: 1; transform: rotate(var(--a)) translateX(0) scale(1); }
  100% { opacity: 0; transform: rotate(var(--a)) translateX(var(--d)) scale(.3); }
}
@keyframes sv-rise { from { opacity: 0; transform: translateY(30px); } to { opacity: 1; transform: none; } }
```

```js
// ===== 共用工具 SV =====
const SV = {
  fmt(v, dec = 0) {
    return Number(v).toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
  },
  // 數字從 from 跑到 to；onFrame(目前值, 進度 0–1) 可同步驅動其他元素
  countUp(el, to, { dur = 1600, dec = 0, from = 0, onFrame } = {}) {
    cancelAnimationFrame(el._raf);
    const t0 = performance.now();
    const step = now => {
      const p = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - p, 3), v = from + (to - from) * e;
      el.textContent = SV.fmt(v, dec);
      if (onFrame) onFrame(v, p);
      if (p < 1) el._raf = requestAnimationFrame(step);
    };
    el._raf = requestAnimationFrame(step);
  },
  // 進入某頁時執行（每次進入都會重播）；section 要有 id
  _enter: {},
  onEnter(id, fn) { SV._enter[id] = fn; },
  // 離開某頁時執行：有計時器的頁（逐步播放）要在這裡停掉
  _leave: {},
  onLeave(id, fn) { SV._leave[id] = fn; },
  // 重播 CSS 動畫：拿掉 .play → 強制 reflow → 加回 .play
  replay(el) { el.classList.remove('play'); void el.offsetWidth; el.classList.add('play'); },
  // 光點爆開（目標達成之類的時刻）
  burst(host, { n = 28, color = 'var(--warn)', dist = 220 } = {}) {
    const b = document.createElement('div');
    b.className = 'burst';
    for (let i = 0; i < n; i++) {
      const s = document.createElement('span');
      s.style.setProperty('--a', (360 / n * i + Math.random() * 8) + 'deg');
      s.style.setProperty('--d', (dist * (0.6 + Math.random() * 0.5)) + 'px');
      s.style.background = color;
      b.appendChild(s);
    }
    host.appendChild(b);
    setTimeout(() => b.remove(), 1200);
  },
  tip: {
    el: null,
    show(html, ev) {
      if (!this.el) { this.el = document.createElement('div'); this.el.id = 'sv-tip'; document.body.appendChild(this.el); }
      this.el.style.fontSize = Math.max(13, 22 * Reveal.getScale()) + 'px';   // 跟著畫布縮放，投影時才不會太小
      this.el.innerHTML = html; this.el.classList.add('show'); this.move(ev);
    },
    move(ev) {
      if (!this.el) return;
      const w = this.el.offsetWidth, x = ev.clientX + 16 + w > innerWidth ? ev.clientX - w - 16 : ev.clientX + 16;
      this.el.style.left = x + 'px'; this.el.style.top = (ev.clientY + 16) + 'px';
    },
    hide() { if (this.el) this.el.classList.remove('show'); }
  },
  // 依剛好能整除的刻度算出座標範圍
  scale(lo, hi, ticks = 5) {
    const raw = (hi - lo) / ticks || 1, mag = Math.pow(10, Math.floor(Math.log10(raw)));
    const step = [1, 2, 2.5, 5, 10].map(m => m * mag).find(s => s >= raw);
    return { lo: Math.floor(lo / step) * step, hi: Math.ceil(hi / step) * step, step };
  }
};
(function () {
  const fire = ev => {
    const s = ev.currentSlide, p = ev.previousSlide;
    SV.tip.hide();
    if (p && SV._leave[p.id]) SV._leave[p.id](p);
    if (s && SV._enter[s.id]) SV._enter[s.id](s);
  };
  Reveal.on('slidechanged', fire);
  if (Reveal.isReady()) setTimeout(() => fire({ currentSlide: Reveal.getCurrentSlide() })); else Reveal.on('ready', fire);
  // 點過的按鈕、核取方塊立刻失焦：焦點留在上面時，空白鍵會變成「再按一次」而不是換頁
  document.addEventListener('click', e => { const b = e.target.closest('button, input[type=checkbox], input[type=radio]'); if (b) b.blur(); });
})();
```

---

## 1. 重點頁：大數字跳動＋目標線 `[HERO:數字]`

適合「一個數字就說完」的頁：銷量、達成率、成長率。數字從 0 跑到實際值，下方長條同步填滿；越過目標時變色並爆出光點。

```css
.hero { justify-content: center; }
.hero-num { display: flex; align-items: baseline; font-size: 260px; font-weight: 900; line-height: 1; color: var(--ink); letter-spacing: -0.03em; font-variant-numeric: tabular-nums; transition: color .3s; }
.hero-num small { font-size: 72px; font-weight: 700; color: var(--muted); margin-left: 16px; }
.hero-num.hit { color: var(--warn); }
.hero-sub { font-size: 40px; color: var(--text); margin-top: 28px; }
.hero-sub b { color: var(--ink); }
.goal-bar { position: relative; height: 28px; width: 1400px; background: rgba(255,255,255,.08); border-radius: 14px; margin-top: 48px; }
.goal-bar .fill { position: absolute; left: 0; top: 0; bottom: 0; width: 0; border-radius: 14px; background: var(--accent2); transition: background .3s; }
.goal-bar.hit .fill { background: var(--warn); box-shadow: 0 0 24px rgba(255,183,77,.6); }
.goal-bar .goal { position: absolute; top: -22px; bottom: -22px; border-left: 3px dashed var(--accent); }
.goal-bar .goal span { position: absolute; top: -40px; left: -80px; width: 160px; text-align: center; font-size: 22px; color: var(--accent); }
```

```html
<section id="s-first-month">
  <div class="frame hero">
    <div class="kicker">首月</div>
    <h2 class="headline">上市第一個月，銷量就<em>超出目標 28.6%</em></h2>
    <div class="hero-num"><span class="n">0</span><small>台</small></div>
    <div class="goal-bar"><i class="fill"></i><b class="goal"><span>目標 10,000</span></b></div>
    <p class="hero-sub">首月營收 <b>3,200 萬</b>以上</p>
  </div>
</section>
```

```js
// 每頁一段：改 id、數值、目標、長條上限
(function () {
  const ID = 's-first-month', VALUE = 12860, GOAL = 10000, MAX = 14000;
  const sec = document.getElementById(ID);
  const num = sec.querySelector('.hero-num'), n = sec.querySelector('.n');
  const bar = sec.querySelector('.goal-bar'), fill = bar.querySelector('.fill');
  bar.querySelector('.goal').style.left = (GOAL / MAX * 100) + '%';
  SV.onEnter(ID, () => {
    let hit = false;
    num.classList.remove('hit'); bar.classList.remove('hit');
    SV.countUp(n, VALUE, {
      dur: 2200,
      onFrame(v) {
        fill.style.width = (v / MAX * 100) + '%';
        if (!hit && v >= GOAL) {
          hit = true; num.classList.add('hit'); bar.classList.add('hit');
          SV.burst(bar.querySelector('.goal'));
        }
      }
    });
  });
})();
```

---

## 2. 重點頁：產品照＋主標 `[HERO:照片]`

把一整份規格濃縮成**一個主標數字＋一段副標**，配一張使用者提供的產品照（沒有照片才用 draw 技能生成）。照片從模糊滑入、對焦，背後亮起光暈，主標數字跳到定位，同時掃過一道光。

```css
.ph { position: relative; flex-direction: row; align-items: center; overflow: hidden; }
.ph .glow { position: absolute; left: 6%; top: 18%; width: 1100px; height: 760px; border-radius: 50%;
  background: radial-gradient(closest-side, rgba(232,100,58,.55), transparent); opacity: 0; filter: blur(20px); }
.ph .photo { position: absolute; left: 0; top: 160px; width: 1250px; height: 820px; object-fit: contain; opacity: 0; }
.ph .copy { position: relative; margin-left: auto; width: 640px; }
.ph .lead { font-size: 30px; color: var(--muted); }
.ph .main { font-size: 200px; font-weight: 900; line-height: 1; font-variant-numeric: tabular-nums; }
.ph .main small { font-size: 60px; color: var(--muted); margin-left: 12px; }
.ph .sub { font-size: 30px; line-height: 1.7; color: var(--text); margin-top: 28px; border-left: 4px solid var(--accent); padding-left: 24px; }
.ph .flash { position: absolute; inset: 0; background: linear-gradient(100deg, transparent 40%, rgba(255,255,255,.35) 50%, transparent 60%); transform: translateX(-100%); pointer-events: none; }
.ph .lines { position: absolute; left: 0; right: 0; bottom: 120px; height: 60px; pointer-events: none;
  background: repeating-linear-gradient(0deg, transparent 0 10px, rgba(232,100,58,.7) 10px 12px); opacity: 0; }
.play.ph .photo { animation: ph-in 1.4s cubic-bezier(.2,.8,.2,1) forwards; }
.play.ph .glow  { animation: fade-in 1s .6s forwards; }
.play.ph .copy  { animation: rise 0.8s 1.1s both; }
.play.ph .flash { animation: sweep .9s 2.2s ease-out; }
.play.ph .lines { animation: lines 1.2s 2.2s ease-out; }
@keyframes ph-in { 0% { opacity: 0; transform: translateX(-260px); filter: blur(18px); } 60% { opacity: 1; filter: blur(6px); } 100% { opacity: 1; transform: none; filter: none; } }
@keyframes fade-in { to { opacity: 1; } }
@keyframes rise { from { opacity: 0; transform: translateY(40px); } to { opacity: 1; transform: none; } }
@keyframes sweep { to { transform: translateX(100%); } }
@keyframes lines { 0% { opacity: 0; transform: translateX(-100%) scaleY(.4); } 30% { opacity: 1; } 100% { opacity: 0; transform: translateX(100%) scaleY(.4); } }
```

```html
<section id="s-launch-car">
  <div class="frame ph">
    <div class="glow"></div>
    <img class="photo" src="images/product.png" alt="產品照">
    <div class="copy">
      <div class="kicker">性能</div>
      <div class="lead">0–100 km/h 加速</div>
      <div class="main"><span class="n">0.0</span><small>秒</small></div>
      <p class="sub">830 匹馬力・極速 340 km/h<br>全台限量 50 台・1,680 萬元起</p>
    </div>
    <div class="lines"></div>
    <div class="flash"></div>
  </div>
</section>
```

```js
(function () {
  const ID = 's-launch-car', VALUE = 2.9, DEC = 1;
  const sec = document.getElementById(ID), frame = sec.querySelector('.ph'), n = sec.querySelector('.n');
  SV.onEnter(ID, () => {
    SV.replay(frame);
    n.textContent = SV.fmt(0, DEC);
    setTimeout(() => SV.countUp(n, VALUE, { dur: 1000, dec: DEC }), 1200);
  });
})();
```

---

## 3. 資訊圖表頁：長條圖（群組／堆疊、目標線、切換、明細、表格）`[DATA:長條]`

一個函式涵蓋：
- **群組長條**（各部門三季達成率）或 **堆疊長條**（`stacked: true`，例如每月營收依通路疊起來）
- **目標線**（`target`），未達標的長條自動標示：有數值標籤時標籤變琥珀色，標籤因長條太多而隱藏時改在長條上方畫琥珀色倒三角
- **篩選**（`filters`，例如「全部／只看增加」）：只留下符合條件的類別
- **多個檢視**（`views`，例如「達成率」與「年增率」切換），可含負值
- **圖例即開關**：點系列按鈕可隱藏／顯示
- **滑過**顯示提示框；**點類別**（或表格的列）在右側明細面板顯示內容
- 右上角**圖表／表格**切換

```css
.bc { flex: 1; display: flex; flex-direction: column; min-width: 0; }
.bc [hidden] { display: none !important; }
.bc-main { flex: 1; display: flex; flex-direction: column; padding: 0 130px 0 90px; min-height: 0; }
.bc-plot { position: relative; flex: 1; border-bottom: 2px solid rgba(255,255,255,.3); }
.bc-grid { position: absolute; left: 0; right: 0; border-top: 1px solid var(--line); }
.bc-grid span { position: absolute; right: calc(100% + 14px); top: -14px; font-size: 20px; color: var(--muted); white-space: nowrap; }
.bc-zero { position: absolute; left: 0; right: 0; border-top: 2px solid rgba(255,255,255,.35); }
.bc-target { position: absolute; left: 0; right: 0; border-top: 3px dashed var(--accent); z-index: 2; pointer-events: none; }
.bc-target span { position: absolute; left: calc(100% + 12px); top: -15px; font-size: 20px; color: var(--accent); white-space: nowrap; }
.bc-cats { position: absolute; inset: 0; display: flex; }
.bc-cat { flex: 1; display: flex; justify-content: center; gap: 8px; padding: 0 14px; position: relative; cursor: pointer; border-radius: 10px; }
.bc-cat:hover, .bc-cat.sel { background: rgba(255,255,255,.04); }
.bc-col { flex: 1; max-width: 150px; position: relative; }
.bc-bar { position: absolute; left: 0; right: 0; border-radius: 6px 6px 0 0; transition: height .7s cubic-bezier(.2,.8,.2,1), bottom .7s cubic-bezier(.2,.8,.2,1); }
.bc-bar.neg { border-radius: 0 0 6px 6px; }
.bc-bar:hover { filter: brightness(1.25); }
.bc-val { position: absolute; left: -20px; right: -20px; text-align: center; font-size: 19px; color: var(--text); transition: bottom .7s cubic-bezier(.2,.8,.2,1); }
.bc-val.low { color: var(--warn); font-weight: 700; }
.bc-mark { position: absolute; left: -10px; right: -10px; text-align: center; font-size: 16px; line-height: 1; color: var(--warn); pointer-events: none; transition: bottom .7s cubic-bezier(.2,.8,.2,1); }
.bc-x { display: flex; min-height: 52px; }
.bc-x div { flex: 1; text-align: center; font-size: 24px; line-height: 1.25; color: var(--text); padding: 12px 6px 0; cursor: pointer; }
.bc-x div.sel { color: var(--accent2); font-weight: 700; }
.bc-table { flex: 1; overflow: auto; }
.bc-table table { width: 100%; border-collapse: collapse; font-size: 24px; }
.bc-table th, .bc-table td { padding: 14px 18px; border-bottom: 1px solid var(--line); text-align: right; }
.bc-table th:first-child, .bc-table td:first-child { text-align: left; }
.bc-table th { color: var(--muted); font-weight: 600; }
.bc-table tr.sel td { background: rgba(79,195,247,.1); }
.bc-table tbody tr { cursor: pointer; }
.bc-table td.low { color: var(--warn); font-weight: 700; }
```

```html
<section id="s-kpi">
  <div class="frame">
    <div class="kicker">達成</div>
    <h2 class="headline">第二季<em>全數未達標</em>，第三季回升</h2>
    <div class="body">
      <div class="bc" id="kpi-chart"></div>
      <div class="detail" id="kpi-detail"></div>
    </div>
    <div class="source">資料來源：KPI 達成表.xlsx（達成率＝實際 ÷ 目標；離職率越低越好，改用目標 ÷ 實際）</div>
  </div>
</section>
```

```js
// ===== 長條圖渲染函式（貼一次即可，多頁共用；要放在各頁程式之前）=====
SV.barChart = function (root, cfg) {
  const st = { view: 0, hidden: new Set(), table: false, sel: cfg.initial ?? null, filter: 0 };
  root.classList.add('bc');
  root.innerHTML = '<div class="ctrl"></div><div class="bc-main"><div class="bc-plot"></div><div class="bc-x"></div></div><div class="bc-table" hidden></div>';
  const $ = s => root.querySelector(s), ctrl = $('.ctrl'), main = $('.bc-main'), plot = $('.bc-plot'), xr = $('.bc-x'), tbl = $('.bc-table');
  const V = () => cfg.views[st.view];
  const fmtV = (v, view) => SV.fmt(v, view.dec ?? 0) + (view.unit || '');
  const isLow = (v, view) => view.target != null && (view.lowerIsBetter ? v > view.target : v < view.target);
  // 目前要畫的類別（原始索引）；filters[].test(ci, view) 回傳 true 的才留下
  const cats = () => { const f = cfg.filters?.[st.filter]?.test; return cfg.categories.map((_, i) => i).filter(i => !f || f(i, V())); };

  function drawCtrl() {
    const view = V();
    let h = '';
    if (cfg.views.length > 1)
      h += '<div class="seg">' + cfg.views.map((v, i) => `<button data-view="${i}" class="${i === st.view ? 'on' : ''}">${v.name}</button>`).join('') + '</div>';
    if (view.series.length > 1)
      h += '<div class="seg">' + view.series.map((s, i) => `<button data-ser="${i}" class="${st.hidden.has(i) ? '' : 'on'}"><i style="background:${s.color}"></i>${s.name}</button>`).join('') + '</div>';
    if (cfg.filters)
      h += '<div class="seg">' + cfg.filters.map((f, i) => `<button data-flt="${i}" class="${i === st.filter ? 'on' : ''}">${f.name}</button>`).join('') + '</div>';
    if (cfg.table !== false) h += `<div class="seg right"><button data-table class="on">${st.table ? '看圖表' : '看表格'}</button></div>`;
    ctrl.innerHTML = h;
  }
  function select(ci) {
    st.sel = ci;
    root.querySelectorAll('[data-ci]').forEach(e => e.classList.toggle('sel', +e.dataset.ci === ci));
    if (cfg.detailEl && cfg.detail && ci != null) cfg.detailEl.innerHTML = cfg.detail(ci, V());
  }
  function drawPlot() {
    const view = V(), vis = view.series.map((s, i) => ({ ...s, i })).filter(s => !st.hidden.has(s.i)), ids = cats();
    let lo = 0, hi = view.target ?? 0;
    ids.forEach(ci => {
      if (cfg.stacked) hi = Math.max(hi, vis.reduce((a, s) => a + Math.max(0, s.values[ci]), 0));
      else vis.forEach(s => { hi = Math.max(hi, s.values[ci]); lo = Math.min(lo, s.values[ci]); });
    });
    if (view.min != null) lo = view.min;   // 數值都擠在目標附近時，可指定座標軸起點（例如 80%），差異才看得出來
    const sc = SV.scale(lo, lo + (hi - lo) * 1.08), y = v => Math.max(0, (v - sc.lo) / (sc.hi - sc.lo) * 100);
    // 數值標籤：預設只在長條不多（≤ 8 根）時顯示，多了會互相重疊，改靠滑過提示與表格；cfg.values 可強制開關
    const showVal = cfg.values ?? (cfg.stacked || vis.length * ids.length <= 8);
    let h = '';
    for (let t = sc.lo; t <= sc.hi + 1e-9; t += sc.step)
      h += `<div class="bc-grid" style="bottom:${y(t)}%"><span>${SV.fmt(t, view.tickDec ?? 0)}${view.unit || ''}</span></div>`;
    if (sc.lo < 0 && sc.hi > 0) h += `<div class="bc-zero" style="bottom:${y(0)}%"></div>`;
    if (view.target != null) h += `<div class="bc-target" style="bottom:${y(view.target)}%"><span>${view.targetLabel || '目標'}</span></div>`;
    h += '<div class="bc-cats">' + ids.map(ci => {
      let cols = '';
      if (cfg.stacked) {
        let acc = 0, segs = '';
        vis.forEach(s => {
          const v = s.values[ci];
          segs += `<div class="bc-bar" data-s="${s.i}" data-h="${y(acc + v) - y(acc)}" data-b="${y(acc)}" style="bottom:${y(0)}%;height:0;background:${s.color};border-radius:0"></div>`;
          acc += v;
        });
        cols = `<div class="bc-col">${segs}<div class="bc-val" ${showVal ? '' : 'hidden'} data-b="${y(acc)}" style="bottom:${y(0)}%">${fmtV(acc, view)}</div></div>`;
      } else {
        cols = vis.map(s => {
          const v = s.values[ci], b = Math.min(y(v), y(0)), hh = Math.abs(y(v) - y(0));
          return `<div class="bc-col"><div class="bc-bar ${v < 0 ? 'neg' : ''}" data-s="${s.i}" data-h="${hh}" data-b="${b}" style="bottom:${y(0)}%;height:0;background:${s.color}"></div>` +
                 `<div class="bc-val ${isLow(v, view) ? 'low' : ''}" ${showVal ? '' : 'hidden'} data-b="${v < 0 ? b - 5 : b + hh}" style="bottom:${y(0)}%">${fmtV(v, view)}</div>` +
                 (isLow(v, view) && !showVal ? `<div class="bc-mark" data-b="${b + hh}" style="bottom:${y(0)}%">▼</div>` : '') + '</div>';
        }).join('');
      }
      return `<div class="bc-cat" data-ci="${ci}">${cols}</div>`;
    }).join('') + '</div>';
    plot.innerHTML = h;
    xr.innerHTML = ids.map(ci => `<div data-ci="${ci}">${cfg.categories[ci]}</div>`).join('');
    void plot.offsetHeight;   // 先以高度 0 排版，下一步再長到實際高度，才有長出來的動畫
    plot.querySelectorAll('.bc-bar').forEach(b => { b.style.bottom = b.dataset.b + '%'; b.style.height = b.dataset.h + '%'; });
    plot.querySelectorAll('.bc-val, .bc-mark').forEach(v => { v.style.bottom = `calc(${v.dataset.b}% + 6px)`; });
  }
  function drawTable() {
    const view = V(), vis = view.series.map((s, i) => ({ ...s, i })).filter(s => !st.hidden.has(s.i));
    let h = '<table><thead><tr><th></th>' + vis.map(s => `<th>${s.name}</th>`).join('') + (cfg.stacked ? '<th>合計</th>' : '') + '</tr></thead><tbody>';
    cats().forEach(ci => {
      h += `<tr data-ci="${ci}"><td>${cfg.categories[ci]}</td>` + vis.map(s => `<td class="${isLow(s.values[ci], view) ? 'low' : ''}">${fmtV(s.values[ci], view)}</td>`).join('');
      if (cfg.stacked) h += `<td>${fmtV(vis.reduce((a, s) => a + s.values[ci], 0), view)}</td>`;
      h += '</tr>';
    });
    tbl.innerHTML = h + '</tbody></table>';
  }
  function render() {
    const ids = cats();
    if (st.sel != null && !ids.includes(st.sel)) st.sel = ids[0] ?? null;   // 選中的類別被篩掉時，改選第一個
    drawCtrl();
    main.hidden = st.table; tbl.hidden = !st.table;
    st.table ? drawTable() : drawPlot();
    select(st.sel);
  }
  ctrl.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.view != null) { st.view = +b.dataset.view; st.hidden.clear(); }
    else if (b.dataset.ser != null) {
      const i = +b.dataset.ser;
      if (st.hidden.has(i)) st.hidden.delete(i);
      else if (st.hidden.size < V().series.length - 1) st.hidden.add(i);   // 至少留一個系列
    } else if (b.dataset.flt != null) st.filter = +b.dataset.flt;
    else if (b.hasAttribute('data-table')) st.table = !st.table;
    render();
  });
  root.addEventListener('click', e => { const c = e.target.closest('[data-ci]'); if (c && !e.target.closest('.ctrl')) select(+c.dataset.ci); });
  plot.addEventListener('mousemove', e => {
    const bar = e.target.closest('.bc-bar'); if (!bar) return SV.tip.hide();
    const view = V(), ci = +bar.closest('.bc-cat').dataset.ci, s = view.series[+bar.dataset.s];
    const extra = cfg.tip ? cfg.tip(ci, +bar.dataset.s, view) : '';
    SV.tip.show(`<b>${cfg.categories[ci]}｜${s.name}</b><br>${fmtV(s.values[ci], view)}${extra ? '<br>' + extra : ''}`, e);
  });
  plot.addEventListener('mouseleave', () => SV.tip.hide());
  render();
  return { render };
};
```

```js
(function () {
  const depts = ['業務', '行銷', '研發', '客服', '人資', '財務'];
  const chart = SV.barChart(document.getElementById('kpi-chart'), {
    categories: depts,
    views: [{
      name: '達成率', unit: '%', dec: 1, target: 100, targetLabel: '目標', min: 80,
      series: [
        { name: 'Q1', color: '#4fc3f7', values: [102.5, 98.0, 105.2, 99.1, 101.0, 100.4] },
        { name: 'Q2', color: '#e8643a', values: [91.3, 88.6, 95.0, 93.2, 90.1, 96.7] },
        { name: 'Q3', color: '#81c784', values: [104.8, 97.5, 108.1, 101.6, 99.2, 103.3] }
      ]
    }],
    initial: 4,
    // 點類別時呼叫：回傳的 HTML 放進明細面板
    detail(ci, view) {
      const q3 = view.series[2].values[ci], gap = q3 - view.target;
      const rows = view.series.map(s => `<dt>${s.name}</dt><dd>${SV.fmt(s.values[ci], 1)}%</dd>`).join('');
      return `<h4>${depts[ci]}部</h4><div class="big" style="color:var(${gap < 0 ? '--warn' : '--success'})">${SV.fmt(q3, 1)}%</div>
              <p style="margin:0 0 24px">第三季${gap < 0 ? '距目標還差' : '超出目標'} <b>${SV.fmt(Math.abs(gap), 1)}</b> 個百分點</p>
              <dl>${rows}</dl>`;
    },
    detailEl: document.getElementById('kpi-detail')
  });
  SV.onEnter('s-kpi', () => chart.render());
})();
```

### 堆疊長條（每月營收依通路疊起來；點月份看該月各通路）

```html
<section id="s-monthly">
  <div class="frame">
    <div class="kicker">高峰</div>
    <h2 class="headline">營收逐月走高，<em>12 月</em>衝上 9,950 萬</h2>
    <div class="body">
      <div class="bc" id="monthly-chart"></div>
      <div class="detail" id="monthly-detail"></div>
    </div>
    <div class="source">資料來源：第四季業績數據.xlsx（單位：萬元）</div>
  </div>
</section>
```

```js
(function () {
  const months = ['10 月', '11 月', '12 月'];
  const chart = SV.barChart(document.getElementById('monthly-chart'), {
    categories: months, stacked: true, initial: 2,
    views: [{ name: '營收', unit: ' 萬', series: [
      { name: '北區', color: '#4fc3f7', values: [3100, 3300, 3600] },
      { name: '中區', color: '#81c784', values: [2000, 2150, 2300] },
      { name: '南區', color: '#ffb74d', values: [1700, 1750, 1850] },
      { name: '網路', color: '#e8643a', values: [1800, 2000, 2200] } ] }],
    detail(ci, view) {
      const total = view.series.reduce((a, s) => a + s.values[ci], 0);
      return `<h4>${months[ci]}</h4><div class="big">${SV.fmt(total)} 萬</div><dl>` +
        view.series.map(s => `<dt>${s.name}</dt><dd>${SV.fmt(s.values[ci])} 萬</dd>`).join('') + '</dl>';
    },
    detailEl: document.getElementById('monthly-detail')
  });
  SV.onEnter('s-monthly', () => chart.render());
})();
```

### 兩期比較＋篩選（今年實際 vs 明年預算，「只看增加」）

`filters` 是一組篩選按鈕；每個 `test(ci, view)` 回傳 `true` 的類別才畫出來，沒有 `test` 的就是「全部」。類別名稱長的時候會自動換行。

```html
<section id="s-budget">
  <div class="frame">
    <div class="kicker">預算</div>
    <h2 class="headline">明年多花的錢，集中在<em>舊車換新補貼</em></h2>
    <div class="body">
      <div class="bc" id="budget-chart"></div>
      <div class="detail" id="budget-detail"></div>
    </div>
    <div class="source">資料來源：明年預算規劃.xlsx（單位：萬元；增減＝明年預算 − 今年實際）</div>
  </div>
</section>
```

```js
(function () {
  const items = ['廣告投放', '門市租金', '人事費用', '舊車換新補貼', '充電站合作', '活動贊助'];
  const cur = [2400, 1800, 5200, 0, 600, 450], next = [2100, 1800, 5500, 1200, 900, 300];
  const chart = SV.barChart(document.getElementById('budget-chart'), {
    categories: items, initial: 3, values: true,
    views: [{ name: '金額', unit: '', series: [
      { name: '今年實際', color: '#8b949e', values: cur },
      { name: '明年預算', color: '#4fc3f7', values: next } ] }],
    filters: [
      { name: '全部' },
      { name: '只看增加', test: ci => next[ci] > cur[ci] }
    ],
    detail(ci) {
      const d = next[ci] - cur[ci];
      return `<h4>${items[ci]}</h4><div class="big" style="color:var(${d > 0 ? '--accent' : '--success'})">${d > 0 ? '+' : ''}${SV.fmt(d)} 萬</div>
              <dl><dt>今年實際</dt><dd>${SV.fmt(cur[ci])} 萬</dd><dt>明年預算</dt><dd>${SV.fmt(next[ci])} 萬</dd></dl>`;
    },
    detailEl: document.getElementById('budget-detail')
  });
  SV.onEnter('s-budget', () => chart.render());
})();
```

---

## 4. 資訊圖表頁：甘特圖 `[DATA:甘特]`

- 左側工作項目與負責單位，右側橫條對齊週次
- **點部門**：其他部門的工作變淡
- **滑過工作**：標出它的前置工作，提示框顯示起訖日與**工作天數**（扣掉週末與 `holidays`，並註明扣了幾天連假）
- 虛線標出**今天**（`today`，不給就用系統日期；超出時程範圍就不畫）

```css
.gantt { flex: 1; display: flex; flex-direction: column; min-width: 0; font-size: 22px; }
.g-head, .g-row { display: grid; grid-template-columns: 380px 1fr; align-items: center; }
.g-head { color: var(--muted); font-size: 18px; height: 40px; }
.g-weeks { display: flex; }
.g-weeks span { flex: 1; text-align: center; }
.g-body { position: relative; flex: 1; display: flex; flex-direction: column; margin-bottom: 30px; }
.g-row { flex: 1; min-height: 0; border-top: 1px solid var(--line); transition: opacity .25s; }
.g-row.dim { opacity: .18; }
.g-name { display: flex; align-items: center; gap: 12px; padding-right: 16px; color: var(--ink); white-space: nowrap; overflow: hidden; }
.g-name small { font-size: 17px; padding: 2px 10px; border-radius: 999px; color: #0d1117; font-weight: 700; flex: none; }
.g-track { position: relative; height: 100%; }
.g-bar { position: absolute; top: 22%; height: 56%; border-radius: 8px; cursor: pointer; transition: box-shadow .2s, filter .2s; }
.g-row.hl .g-bar { box-shadow: 0 0 0 3px #fff, 0 0 24px rgba(255,255,255,.4); }
.g-row.dep .g-bar { box-shadow: 0 0 0 3px var(--accent); }
.g-row.dep .g-name { color: var(--accent); }
.g-grid { position: absolute; top: 0; bottom: 0; left: 380px; right: 0; pointer-events: none;
  background-image: linear-gradient(90deg, var(--line) 1px, transparent 1px); }
.g-today { position: absolute; top: 0; bottom: -6px; border-left: 3px dashed var(--accent2); pointer-events: none; z-index: 2; }
.g-today span { position: absolute; bottom: -30px; left: -40px; width: 80px; text-align: center; font-size: 17px; color: var(--accent2); }
.reveal ul.todo-list { list-style: none; margin: 0; padding: 0; }
.todo-list label { display: flex; gap: 14px; align-items: flex-start; padding: 10px 0; border-bottom: 1px solid var(--line); cursor: pointer; font-size: 22px; }
.todo-list input { width: 24px; height: 24px; margin-top: 4px; accent-color: var(--success); flex: none; }
.todo-list input:checked + span { color: var(--muted); text-decoration: line-through; }
```

```html
<section id="s-schedule">
  <div class="frame">
    <div class="kicker">時程</div>
    <h2 class="headline">發表會倒數 15 週，<em>邀請函</em>是最緊的一段</h2>
    <div class="body">
      <div class="gantt" id="launch-gantt"></div>
      <div class="detail">
        <h4>會議待辦</h4>
        <ul class="todo-list">
          <li><label><input type="checkbox"><span>確認場地合約（總務，1/16 前）</span></label></li>
          <li><label><input type="checkbox"><span>邀請名單定稿（業務，1/23 前）</span></label></li>
          <li><label><input type="checkbox"><span>樣機數量回報（研發，1/30 前）</span></label></li>
        </ul>
      </div>
    </div>
    <div class="source">資料來源：新品發表會籌備會議紀錄（工作天已扣除週末與春節連假）</div>
  </div>
</section>
```

```js
// ===== 甘特圖渲染函式（貼一次即可；要放在各頁程式之前）=====
SV.gantt = function (root, cfg) {
  const D = s => new Date(s + 'T00:00:00Z'), DAY = 864e5;
  const t0 = D(cfg.start), total = cfg.weeks * 7;
  const idx = s => (D(s) - t0) / DAY;
  const md = s => { const d = D(s); return `${d.getUTCMonth() + 1}/${d.getUTCDate()}`; };
  const hol = new Set();
  (cfg.holidays || []).forEach(h => { const [a, b] = Array.isArray(h) ? h : [h, h]; for (let d = D(a); d <= D(b); d = new Date(+d + DAY)) hol.add(+d); });
  function workdays(task) {
    let n = 0, off = 0;
    for (let d = D(task.start); d <= D(task.end); d = new Date(+d + DAY)) {
      const wd = d.getUTCDay(); if (wd === 0 || wd === 6) continue;
      if (hol.has(+d)) off++; else n++;
    }
    return { n, off };
  }
  let owner = null;
  root.classList.add('gantt');
  function render() {
    const owners = Object.keys(cfg.owners);
    let h = '<div class="ctrl"><div class="seg"><button data-o="" class="' + (owner ? '' : 'on') + '">全部</button>' +
      owners.map(o => `<button data-o="${o}" class="${owner === o ? 'on' : ''}"><i style="background:${cfg.owners[o]}"></i>${o}</button>`).join('') + '</div></div>';
    h += '<div class="g-head"><div></div><div class="g-weeks">' + Array.from({ length: cfg.weeks }, (_, i) => `<span>W${i + 1}</span>`).join('') + '</div></div>';
    h += `<div class="g-body"><div class="g-grid" style="background-size:${100 / cfg.weeks}% 100%">`;
    const today = cfg.today || new Date().toISOString().slice(0, 10), ti = idx(today);
    if (ti >= 0 && ti <= total) h += `<div class="g-today" style="left:${ti / total * 100}%"><span>今天</span></div>`;
    h += '</div>';
    cfg.tasks.forEach(t => {
      const c = cfg.owners[t.owner], l = idx(t.start) / total * 100, w = (idx(t.end) - idx(t.start) + 1) / total * 100;
      h += `<div class="g-row ${owner && owner !== t.owner ? 'dim' : ''}" data-id="${t.id}">` +
        `<div class="g-name"><small style="background:${c}">${t.owner}</small>${t.name}</div>` +
        `<div class="g-track"><div class="g-bar" style="left:${l}%;width:0;background:${c}" data-w="${w}"></div></div></div>`;
    });
    root.innerHTML = h + '</div>';
    void root.offsetHeight;
    root.querySelectorAll('.g-bar').forEach((b, i) => {
      b.style.transition = `width .6s ${i * 0.06}s cubic-bezier(.2,.8,.2,1)`; b.style.width = b.dataset.w + '%';
    });
  }
  root.addEventListener('click', e => { const b = e.target.closest('[data-o]'); if (b) { owner = b.dataset.o || null; render(); } });
  root.addEventListener('mousemove', e => {
    const row = e.target.closest('.g-row');
    root.querySelectorAll('.g-row').forEach(r => r.classList.remove('hl', 'dep'));
    if (!row || !e.target.closest('.g-bar')) return SV.tip.hide();
    const t = cfg.tasks.find(x => x.id === row.dataset.id);
    row.classList.add('hl');
    (t.deps || []).forEach(d => { const r = root.querySelector(`.g-row[data-id="${d}"]`); if (r) r.classList.add('dep'); });
    const w = workdays(t), deps = (t.deps || []).map(d => cfg.tasks.find(x => x.id === d)?.name).filter(Boolean);
    SV.tip.show(`<b>${t.name}</b>（${t.owner}）<br>${md(t.start)} – ${md(t.end)}｜${w.n} 個工作天` +
      (w.off ? `<br>已扣 ${w.off} 天連假` : '') + (deps.length ? `<br>前置：${deps.join('、')}` : ''), e);
  });
  root.addEventListener('mouseleave', () => { SV.tip.hide(); root.querySelectorAll('.g-row').forEach(r => r.classList.remove('hl', 'dep')); });
  render();
  return { render };
};
```

```js
(function () {
  const g = SV.gantt(document.getElementById('launch-gantt'), {
    start: '2027-01-04', weeks: 15, today: '2027-02-03',
    holidays: [['2027-02-08', '2027-02-11']],
    owners: { 業務: '#4fc3f7', 行銷: '#e8643a', 研發: '#81c784', 總務: '#ffb74d' },
    tasks: [
      { id: 'venue',  name: '場地確認',   owner: '總務', start: '2027-01-04', end: '2027-01-15' },
      { id: 'list',   name: '邀請名單',   owner: '業務', start: '2027-01-11', end: '2027-01-22' },
      { id: 'invite', name: '寄送邀請函', owner: '業務', start: '2027-01-25', end: '2027-02-19', deps: ['venue', 'list'] },
      { id: 'demo',   name: '樣機準備',   owner: '研發', start: '2027-01-11', end: '2027-03-12' },
      { id: 'press',  name: '新聞稿',     owner: '行銷', start: '2027-03-01', end: '2027-03-26', deps: ['demo'] },
      { id: 'event',  name: '發表會執行', owner: '行銷', start: '2027-04-05', end: '2027-04-16', deps: ['invite', 'press'] }
    ]
  });
  SV.onEnter('s-schedule', () => g.render());
})();
```

---

## 5. 資訊圖表頁：流程圖（分流、情境、逐步播放）`[DATA:流程]`

- 步驟由左到右排開；某一步可以有**分流**（例如依金額分三條路）
- 上方**情境按鈕**：只亮出該情境走的步驟與分流，並在明細面板說明（例如緊急採購的例外規定）
- **點步驟或分流**：明細面板顯示負責單位、時限、要做的事
- **播放流程**：從第一步依序亮起，走完整條路

```css
.body.col { flex-direction: column; gap: 24px; }
.body.col .detail { width: auto; flex: 1; }
.flow-wrap { flex: none; display: flex; flex-direction: column; min-width: 0; }
.flow { display: flex; align-items: stretch; gap: 44px; height: 330px; padding: 12px 0 0; }
.fstep {
  flex: 1; position: relative; background: var(--panel); border: 2px solid var(--line); border-radius: 16px;
  padding: 24px 20px; cursor: pointer; transition: opacity .3s, border-color .3s, box-shadow .3s, transform .3s;
  display: flex; flex-direction: column; gap: 12px;
}
.fstep:not(:last-child)::after {
  content: ''; position: absolute; right: -36px; top: 50%; width: 0; height: 0;
  border: 13px solid transparent; border-left: 18px solid rgba(255,255,255,.35); transform: translateY(-50%);
}
.fstep .no { font-size: 20px; font-weight: 800; color: var(--accent2); letter-spacing: .1em; }
.fstep .tt { font-size: 30px; font-weight: 800; color: var(--sub); line-height: 1.3; }
.fstep .ow { font-size: 19px; color: var(--muted); }
.fstep.dim, .fbr.dim { opacity: .2; }
.fstep.sel { border-color: var(--accent2); box-shadow: 0 0 28px rgba(79,195,247,.35); }
.fstep.active { border-color: var(--warn); box-shadow: 0 0 32px rgba(255,183,77,.5); transform: translateY(-8px); }
.fbrs { display: flex; flex-direction: column; gap: 8px; margin-top: auto; }
.fbr { font-size: 19px; padding: 8px 12px; border-radius: 10px; background: rgba(255,255,255,.06); border: 1px solid var(--line); color: var(--text); transition: opacity .3s, border-color .3s; }
.fbr.sel { border-color: var(--accent2); color: var(--ink); }
```

```html
<section id="s-purchase">
  <div class="frame">
    <div class="kicker">請購</div>
    <h2 class="headline">請購六步驟，<em>金額</em>決定誰核准</h2>
    <div class="body col">
      <div class="flow-wrap" id="po-flow"></div>
      <div class="detail" id="po-detail"></div>
    </div>
    <div class="source">資料來源：請購及採購作業規定</div>
  </div>
</section>
```

```js
// ===== 流程圖渲染函式（貼一次即可；要放在各頁程式之前）=====
// scenarios[].steps：該情境走的步驟（索引，0 起算）；不給就是全部
// scenarios[].branch：該情境在分流步驟走哪一條；scenarios[].note：明細面板顯示的情境說明
SV.flow = function (root, cfg) {
  let sc = cfg.scenarios?.[0] || { key: 'all' }, timer = null;
  const showDetail = html => { if (cfg.detailEl) cfg.detailEl.innerHTML = html; };
  root.classList.add('flow-wrap');
  root.innerHTML = '<div class="ctrl">' +
    (cfg.scenarios ? '<div class="seg">' + cfg.scenarios.map(s => `<button data-sc="${s.key}">${s.label}</button>`).join('') + '</div>' : '') +
    '<div class="seg right"><button data-play class="on">▶ 播放流程</button></div></div><div class="flow"></div>';
  const flow = root.querySelector('.flow');
  flow.innerHTML = cfg.steps.map((s, i) =>
    `<div class="fstep" data-i="${i}"><div class="no">STEP ${i + 1}</div><div class="tt">${s.title}</div><div class="ow">${s.owner}</div>` +
    (s.branches ? '<div class="fbrs">' + s.branches.map(b => `<div class="fbr" data-b="${b.key}">${b.label}</div>`).join('') + '</div>' : '') +
    '</div>').join('');
  const steps = [...flow.querySelectorAll('.fstep')], brs = [...flow.querySelectorAll('.fbr')];
  const onPath = i => !sc.steps || sc.steps.includes(i);
  function stepHtml(i) {
    const s = cfg.steps[i];
    return `<h4>STEP ${i + 1}　${s.title}</h4><dl><dt>負責</dt><dd>${s.owner}</dd><dt>時限</dt><dd>${s.limit}</dd></dl>` +
           `<p style="margin-top:20px">${s.todo}</p>`;
  }
  function applyScenario(key) {
    sc = cfg.scenarios.find(s => s.key === key);
    root.querySelectorAll('[data-sc]').forEach(b => b.classList.toggle('on', b.dataset.sc === key));
    steps.forEach((el, i) => { el.classList.toggle('dim', !onPath(i)); el.classList.remove('sel', 'active'); });
    brs.forEach(el => { el.classList.toggle('dim', !!sc.branch && el.dataset.b !== sc.branch); el.classList.toggle('sel', el.dataset.b === sc.branch); });
    showDetail(sc.note ? `<h4>${sc.label}</h4><p>${sc.note}</p>` : '<h4>點一個步驟</h4><p style="color:var(--muted)">查看負責單位、時限與要做的事。</p>');
  }
  function selectStep(i) {
    steps.forEach((el, j) => el.classList.toggle('sel', j === i));
    showDetail(stepHtml(i));
  }
  function stop() { clearInterval(timer); timer = null; steps.forEach(el => el.classList.remove('active')); }
  function play() {
    stop();
    const path = cfg.steps.map((_, i) => i).filter(onPath);
    let k = 0;
    const tick = () => {
      steps.forEach(el => el.classList.remove('active'));
      if (k >= path.length) return stop();
      steps[path[k]].classList.add('active'); selectStep(path[k]); k++;
    };
    tick(); timer = setInterval(tick, 1200);
  }
  root.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (b?.dataset.sc) { stop(); return applyScenario(b.dataset.sc); }
    if (b?.hasAttribute('data-play')) return play();
    const br = e.target.closest('.fbr');
    if (br) {
      stop();
      const s = cfg.steps.find(x => x.branches)?.branches.find(x => x.key === br.dataset.b);
      brs.forEach(el => el.classList.toggle('sel', el === br));
      return showDetail(`<h4>${s.label}</h4><dl><dt>核准</dt><dd>${s.owner}</dd></dl><p style="margin-top:20px">${s.todo}</p>`);
    }
    const st = e.target.closest('.fstep');
    if (st) { stop(); selectStep(+st.dataset.i); }
  });
  function reset() { stop(); applyScenario(cfg.scenarios?.[0]?.key || 'all'); }
  if (!cfg.scenarios) cfg.scenarios = [{ key: 'all', label: '全部' }];
  reset();
  return { reset, play, stop };
};
```

```js
(function () {
  const f = SV.flow(document.getElementById('po-flow'), {
    detailEl: document.getElementById('po-detail'),
    steps: [
      { title: '提出請購', owner: '需求單位', limit: '—', todo: '填寫請購單，註明品名、數量、預估金額與用途' },
      { title: '主管審核', owner: '部門主管', limit: '2 個工作天', todo: '確認需求必要性與預算科目' },
      { title: '依金額核決', owner: '見分流', limit: '3 個工作天', todo: '依請購金額送不同層級核准',
        branches: [
          { key: 'lt5',  label: '未滿 5 萬',   owner: '部門主管', todo: '主管核准即可' },
          { key: 'lt50', label: '5–50 萬',    owner: '副總經理', todo: '副總經理核准' },
          { key: 'ge50', label: '50 萬以上',   owner: '財務部 → 總經理', todo: '財務部確認預算後，呈總經理核准' }
        ] },
      { title: '採購作業', owner: '採購部', limit: '依案而定', todo: '詢價、比價、議價後下單' },
      { title: '交貨驗收', owner: '需求單位＋品保', limit: '到貨 3 個工作天', todo: '核對規格與數量，填驗收單' },
      { title: '請款付款', owner: '財務部', limit: '月結', todo: '憑驗收單與發票辦理付款' }
    ],
    scenarios: [
      { key: 'all',  label: '全部' },
      { key: 'lt5',  label: '未滿 5 萬',  branch: 'lt5' },
      { key: 'lt50', label: '5–50 萬',   branch: 'lt50' },
      { key: 'ge50', label: '50 萬以上',  branch: 'ge50' },
      { key: 'urgent', label: '緊急採購', steps: [1, 3, 4, 5],
        note: '主管口頭同意後即可先採購，事後 3 個工作天內補辦請購手續。' }
    ]
  });
  SV.onEnter('s-purchase', () => f.reset());
  SV.onLeave('s-purchase', () => f.stop());   // 播放到一半換頁時停掉計時器
})();
```

---

## 6. 重點頁：可切換的大數字 `[HERO:切換]`

同一個主題有兩三個面向要輪流講時用（各區的缺口與原因、市場的三個變化）。上方按鈕切換，大數字重新跳動，右側換成該項的重點。**預設就停在最有說服力的那一項**，不操作也讀得懂。

要配照片時，把 `<section>` 加上 `data-background-image` 與漸層遮罩（見 `reveal-template.md`〈選用：AI 底圖或照片當背景〉），元件本身不用改。

```css
.hs { flex: 1; min-width: 0; display: flex; flex-direction: column; }
.hs-body { flex: 1; min-height: 0; display: flex; align-items: center; gap: 80px; }
.hs-left { flex: none; width: 800px; }
.hs-lead { font-size: 32px; color: var(--muted); }
.hs-num { font-size: 220px; font-weight: 900; line-height: 1.08; color: var(--accent); letter-spacing: -0.03em; font-variant-numeric: tabular-nums; white-space: nowrap; }
.hs-num.txt { font-size: 110px; letter-spacing: 0; white-space: normal; line-height: 1.25; }
.hs-num small { font-size: 64px; font-weight: 700; color: var(--muted); margin-left: 12px; }
.hs-num .n::before { content: attr(data-pre); }
.hs-note { font-size: 30px; color: var(--text); margin-top: 12px; }
.reveal ul.hs-points { flex: 1; list-style: none; margin: 0; padding: 0; }
.hs-points li { font-size: 32px; line-height: 1.45; color: var(--ink); background: var(--panel); border-left: 5px solid var(--accent);
  border-radius: 0 14px 14px 0; padding: 22px 30px; margin-bottom: 18px; animation: sv-rise .5s both; }
```

```html
<section id="s-gap">
  <div class="frame">
    <div class="kicker">缺口</div>
    <h2 class="headline">南區只達成 <em>81.6%</em>，是全公司最大的缺口</h2>
    <div class="body"><div class="hs" id="gap-hs"></div></div>
    <div class="source">資料來源：第四季營運檢討報告 §3、第四季業績數據.xlsx（達成率＝營收 ÷ 目標）</div>
  </div>
</section>
```

```js
// ===== 可切換大數字（貼一次即可；要放在各頁程式之前）=====
// items[]：label 按鈕文字、value 數字（或一句短語）、dec 小數位、prefix／unit 前後綴、lead 數字上方說明、note 數字下方說明、points 右側重點
SV.heroSwitch = function (root, cfg) {
  const first = cfg.initial ?? 0;
  root.classList.add('hs');
  root.innerHTML =
    (cfg.items.length > 1 ? '<div class="ctrl"><div class="seg">' + cfg.items.map((it, i) => `<button data-i="${i}">${it.label}</button>`).join('') + '</div></div>' : '') +
    '<div class="hs-body"><div class="hs-left"><div class="hs-lead"></div><div class="hs-num"><span class="n"></span><small></small></div><div class="hs-note"></div></div><ul class="hs-points"></ul></div>';
  const $ = s => root.querySelector(s), n = $('.n');
  function show(i) {
    const it = cfg.items[i], isNum = typeof it.value === 'number';
    root.querySelectorAll('[data-i]').forEach(b => b.classList.toggle('on', +b.dataset.i === i));
    $('.hs-lead').textContent = it.lead || '';
    $('.hs-note').textContent = it.note || '';
    $('.hs-num small').textContent = it.unit || '';
    $('.hs-num').classList.toggle('txt', !isNum);
    $('.hs-num').style.color = it.color || '';
    cancelAnimationFrame(n._raf);
    if (isNum) SV.countUp(n, it.value, { dur: 1000, dec: it.dec ?? 0 }); else n.textContent = it.value;
    n.dataset.pre = it.prefix || '';
    $('.hs-points').innerHTML = (it.points || []).map((p, k) => `<li style="animation-delay:${0.3 + k * 0.15}s">${p}</li>`).join('');
  }
  root.addEventListener('click', e => { const b = e.target.closest('[data-i]'); if (b) show(+b.dataset.i); });
  show(first);
  return { show, reset: () => show(first) };
};
```

```js
(function () {
  const h = SV.heroSwitch(document.getElementById('gap-hs'), {
    items: [
      { label: '南區', value: 81.6, dec: 1, unit: '%', lead: '南區第四季達成率', note: '距目標還差 18.4 個百分點',
        points: ['對手降價 8%', '充電站太少', '少了兩家經銷店'] },
      { label: '中區', value: 92.9, dec: 1, unit: '%', lead: '中區第四季達成率', note: '距目標還差 7.1 個百分點', color: 'var(--warn)',
        points: ['主力車款缺貨三週', '展間改裝停業'] }
    ]
  });
  SV.onEnter('s-gap', () => h.reset());
})();
```

---

## 7. 可展開清單與卡片 `[DATA:清單]`

多個並列的項目（五項策略、三件待決事項），每項都有一段說明：**標題全部看得到，說明點了才出現**，取代條列文字頁。

- `layout: 'list'`（預設）：直排清單，點一項展開、其他收合；左邊可以搭配一個大數字（`.side-num`）
- `layout: 'cards'`：橫排卡片，點一張，下方升起該項的詳細說明

```css
.pk { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 16px; }
.pk [hidden] { display: none !important; }
.pk-item { background: var(--panel); border: 2px solid var(--line); border-radius: 16px; padding: 22px 30px; cursor: pointer; transition: border-color .25s, background .25s; }
.pk-item:hover { border-color: rgba(79,195,247,.5); }
.pk-item.on { border-color: var(--accent2); background: rgba(79,195,247,.08); }
.pk-item .t { display: flex; align-items: baseline; gap: 18px; font-size: 32px; font-weight: 700; color: var(--sub); }
.pk-item .t i { font-style: normal; font-size: 22px; font-weight: 800; color: var(--accent2); letter-spacing: .08em; flex: none; }
.pk-item .t b { margin-left: auto; font-size: 26px; color: var(--accent); white-space: nowrap; }
.pk-item .d { display: grid; grid-template-rows: 0fr; transition: grid-template-rows .35s ease; }
.pk-item .d > div { overflow: hidden; font-size: 25px; line-height: 1.6; color: var(--text); }
.pk-item.on .d { grid-template-rows: 1fr; }
.pk-item.on .d > div { padding-top: 12px; }
.pk.cards { flex-direction: row; flex-wrap: wrap; gap: 28px; align-content: flex-start; }
.pk.cards .pk-item { flex: 1; min-height: 240px; padding: 32px; }
.pk.cards .pk-item .t { flex-direction: column; gap: 14px; font-size: 38px; line-height: 1.3; }
.pk.cards .pk-item .t b { margin-left: 0; }
.pk.cards .pk-item .d { display: none; }
.pk.cards .detail { flex: 1 0 100%; width: auto; box-sizing: border-box; font-size: 28px; animation: sv-rise .4s both; }
.side-num { flex: none; width: 620px; font-size: 220px; font-weight: 900; line-height: 1; color: var(--accent); letter-spacing: -0.03em; font-variant-numeric: tabular-nums; }
.side-num small { font-size: 64px; font-weight: 700; color: var(--muted); margin-left: 12px; }
.side-num p { font-size: 30px; font-weight: 400; letter-spacing: 0; color: var(--text); margin: 20px 0 0; }
```

```html
<section id="s-strategy">
  <div class="frame">
    <div class="kicker">策略</div>
    <h2 class="headline">明年營收目標 <em>11 億</em>，靠五件事達成</h2>
    <div class="body" style="align-items:center;">
      <div class="side-num"><span class="n">0</span><small>億</small><p>2027 年營收目標</p></div>
      <div class="pk" id="strategy-list"></div>
    </div>
    <div class="source">資料來源：第四季營運檢討報告 §4</div>
  </div>
</section>

<section id="s-decision">
  <div class="frame">
    <div class="kicker">決策</div>
    <h2 class="headline">有<em>三件事</em>需要今天拍板</h2>
    <div class="body"><div class="pk" id="decision-cards"></div></div>
    <div class="source">資料來源：第四季營運檢討報告 §5</div>
  </div>
</section>
```

```js
// ===== 可展開清單／卡片（貼一次即可；要放在各頁程式之前）=====
// items[]：title 標題、body 說明（HTML）、tag 左側小標（不給就是 01、02…）、value 右側數字（選用）
SV.picker = function (root, cfg) {
  const cards = cfg.layout === 'cards', first = cfg.initial ?? (cards ? null : 0);
  let cur = null;
  root.classList.add('pk'); root.classList.toggle('cards', cards);
  root.innerHTML = cfg.items.map((it, i) =>
    `<div class="pk-item" data-i="${i}"><div class="t"><i>${it.tag ?? String(i + 1).padStart(2, '0')}</i><span>${it.title}</span>${it.value ? `<b>${it.value}</b>` : ''}</div>` +
    `<div class="d"><div>${it.body}</div></div></div>`).join('') + (cards ? '<div class="detail" hidden></div>' : '');
  const det = root.querySelector('.detail');
  function show(i) {
    cur = i;
    root.querySelectorAll('.pk-item').forEach(el => el.classList.toggle('on', +el.dataset.i === i));
    if (!det) return;
    det.hidden = i == null;
    if (i != null) {
      det.innerHTML = `<h4>${cfg.items[i].title}</h4><div>${cfg.items[i].body}</div>`;
      det.style.animation = 'none'; void det.offsetWidth; det.style.animation = '';   // 每次換卡片都重播升起動畫
    }
  }
  root.addEventListener('click', e => {
    const el = e.target.closest('.pk-item'); if (!el) return;
    const i = +el.dataset.i;
    show(!cards && i === cur ? null : i);   // 清單：再點一次收合
  });
  show(first);
  return { show, reset: () => show(first) };
};
```

```js
(function () {
  const sec = document.getElementById('s-strategy');
  const list = SV.picker(document.getElementById('strategy-list'), {
    items: [
      { title: '舊車換新補貼', value: '1,200 萬', body: '每台補貼 8,000 元，目標帶動 1,500 台換購。' },
      { title: '南區補兩家經銷店', body: '第一季在台南、高雄各簽一家，補回流失的據點。' },
      { title: '充電站合作', value: '900 萬', body: '與連鎖超商合作設站，南區站點數從 40 增到 100。' },
      { title: '網路下單再加碼', body: '線上訂車、到店交車，交車天數從 21 天縮到 9 天。' },
      { title: '試乘轉單', body: '試乘後 7 天內由專人追蹤，轉單率目標 30%。' }
    ]
  });
  SV.onEnter('s-strategy', () => { list.reset(); SV.countUp(sec.querySelector('.side-num .n'), 11, { dur: 1200 }); });
})();

(function () {
  const cards = SV.picker(document.getElementById('decision-cards'), {
    layout: 'cards',
    items: [
      { tag: '預算', title: '行銷預算增加 15%', body: '主要用於舊車換新補貼 1,200 萬；不增加的話，南區缺口預估延續到第二季。' },
      { tag: '合約', title: '充電站合約簽 3 年或 5 年', body: '5 年約每站月費低 12%，但中途解約要付違約金。' },
      { tag: '據點', title: '是否開設台南直營門市', body: '初期投入 800 萬，預估 18 個月回本；替代方案是先簽經銷店。' }
    ]
  });
  SV.onEnter('s-decision', () => cards.reset());
})();
```

---

## 8. 課堂出題：點選項揭曉答案 `[QUIZ]`

講者主持的單題選擇題：點一個選項就揭曉正確答案與解說，每次進入該頁都會重置。這是「台上問、台下舉手、講者點」用的；要**收集每位聽眾的作答**請改用 `audience-poll` 技能（見 SKILL.md〈聽眾即時互動〉）。

```css
.qz { flex: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 24px; align-content: center; }
.qz-opt { position: relative; display: flex; align-items: center; gap: 22px; font-size: 34px; color: var(--ink); background: var(--panel);
  border: 2px solid var(--line); border-radius: 18px; padding: 30px 34px; cursor: pointer; transition: opacity .3s, border-color .3s, background .3s; }
.qz-opt i { font-style: normal; flex: none; width: 56px; height: 56px; border-radius: 50%; display: grid; place-items: center; background: rgba(255,255,255,.08); font-size: 26px; font-weight: 800; }
.qz:not(.done) .qz-opt:hover { border-color: var(--accent2); }
.qz.done .qz-opt { opacity: .35; }
.qz.done .qz-opt.ok { opacity: 1; border-color: var(--success); background: rgba(129,199,132,.14); }
.qz.done .qz-opt.picked:not(.ok) { opacity: 1; border-color: var(--accent); }
.qz-exp { grid-column: 1 / -1; min-height: 90px; font-size: 28px; line-height: 1.6; color: var(--text); }
```

```html
<section id="s-quiz">
  <div class="frame">
    <div class="kicker">想一想</div>
    <h2 class="headline">哪一個通路的達成率<em>最低</em>？</h2>
    <div class="body"><div class="qz" id="quiz-1"></div></div>
  </div>
</section>
```

```js
// ===== 測驗（貼一次即可；要放在各頁程式之前）=====
// options：選項文字；answer：正確選項的索引（0 起算）；explain：揭曉後顯示的解說
SV.quiz = function (root, cfg) {
  root.classList.add('qz');
  function reset() {
    root.classList.remove('done');
    root.innerHTML = cfg.options.map((o, i) => `<div class="qz-opt" data-i="${i}"><i>${'ABCDEF'[i]}</i><span>${o}</span></div>`).join('') + '<div class="qz-exp"></div>';
  }
  root.addEventListener('click', e => {
    const el = e.target.closest('.qz-opt'); if (!el || root.classList.contains('done')) return;
    const right = +el.dataset.i === cfg.answer, ok = root.querySelector(`[data-i="${cfg.answer}"]`);
    root.classList.add('done'); el.classList.add('picked'); ok.classList.add('ok');
    root.querySelector('.qz-exp').innerHTML =
      `<b style="color:var(${right ? '--success' : '--accent'})">${right ? '答對了。' : '答案是 ' + 'ABCDEF'[cfg.answer] + '。'}</b>${cfg.explain || ''}`;
    if (right) SV.burst(el, { color: 'var(--success)' });
  });
  reset();
  return { reset };
};
```

```js
(function () {
  const q = SV.quiz(document.getElementById('quiz-1'), {
    options: ['北區', '中區', '南區', '網路'],
    answer: 2,
    explain: '南區只達成 81.6%，主因是對手降價與充電站不足。'
  });
  SV.onEnter('s-quiz', () => q.reset());
})();
```

---

## 9. 其他圖型怎麼做

本檔沒有現成函式的圖型，照同樣原則手寫：資料物件在上、渲染在下，互動只做「篩選／滑過提示／點選看明細／切換檢視／逐步播放」這五種，數值標籤直接寫在圖上。

| 內容 | 建議圖型 | 做法提示 |
|------|---------|---------|
| 隨時間的變化（月營收、使用人數） | 折線圖 | 一個 `<svg viewBox>` 裡畫 `<polyline>`，點用 `<circle>`，滑過顯示提示框 |
| 組成比例（預算結構） | 橫向百分比長條 | 比圓餅好讀；一條 100% 長條切成多段，段內寫百分比 |
| 今年 vs 明年（預算比較） | 並排長條＋「只看增加」篩選 | 用本檔 `SV.barChart` 的 `filters`（第 3 節〈兩期比較＋篩選〉） |
| 區域差異 | 卡片或簡化地圖 | 真的需要地圖才畫 SVG；多數時候四張區域卡更清楚 |
| 多個選項可點開 | 可展開清單／卡片 | 用本檔 `SV.picker`（第 7 節） |
