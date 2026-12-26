# 動畫、影片與 3D 元件庫

搭配 `reveal-template.md` 的骨架與 `chart-patterns.md` 第 0 節共用工具（`SV`）使用。組裝方式相同：css 貼進 `<style>` 最後、html 一個 `<section>` 一頁、js 依序貼在 `SV` 之後。**只貼用到的那幾節。**

## 0. 先選對技術

從上往下挑，**上面做得到就不要用下面的**：

| 技術 | 適合 | 不適合 | 離線 |
|---|---|---|---|
| CSS 動畫、Reveal `fragment` | 進場、數字跳動、逐步出現 | 多個元素要精準接續 | 直接可用 |
| Reveal Auto-Animate（第 2 節） | 同一個東西換位置、變大、變色（前後對比） | 兩頁沒有共同元素 | 直接可用 |
| `SV.motion`（第 1 節） | 演出「過程」：流程、資料流向、一份變多份、幾何作圖 | 要讓人操作的內容 | 直接可用 |
| 影片（第 3 節） | 軟體操作錄影、太複雜的 3D | 要互動 | 影片檔要和 HTML 放一起 |
| `SV.scene3d`（第 4 節） | **轉動它才看得懂**：立體圖形、展開圖、截面、產品模型 | 長條圖、文字、流程（2D 更清楚） | 用 r160 的傳統版，見第 6 節 |
| `SV.particles`（第 5 節） | 封面、章節轉場、一個關鍵數字，要有「發表會」的感覺；使用者要求才用 | 要讀數值的圖表頁 | 直接可用 |

- 一份簡報的互動 3D 以 **1–2 頁**為限；動畫 4 秒內跑完，之後靜止。
- GSAP 只在 `SV.motion` 不夠用（要拖拉時間軸、變形路徑）時才引入，用 `<script src>` 載入傳統版，打包腳本才抓得到。
- **每一種都要有備援**：動畫停在最後一格就是完整畫面；影片有封面圖；3D 有靜態圖。

---

## 1. 過程動畫 `SV.motion` `[MOTION]`

在 HTML／SVG 元素上標記，不用寫時間軸。**沒標記動畫時的樣子就是最後畫面**，所以沒有 JS、減少動態、選頁縮圖都看得到完整內容。

| 屬性 | 意思 |
|---|---|
| `data-fx` | `rise` 上浮、`pop` 彈出、`fade` 淡入、`draw` 線條畫出來（只用在 SVG 線條）、`move` 從別處移過來 |
| `data-at` | 第幾毫秒開始 |
| `data-dur` | 播多久（預設 600） |
| `data-from` | 只給 `move`：`"x位移 y位移 起始縮放"`，例如 `"-400 0 .5"` |

SVG 元素有 `transform` 屬性時會被動畫蓋掉：外面包一層 `<g transform>`，`data-fx` 標在裡面那層。

```css
[data-fx] { transform-box: fill-box; transform-origin: center; }
```

```html
<section id="s-motion">
  <div class="frame">
    <div class="kicker">流程</div>
    <h2 class="headline">一份資料進去，<em>三份成品</em>出來</h2>
    <div class="body">
      <svg viewBox="0 0 1700 640" style="width:100%;height:100%" role="img" aria-label="一份資料變成三份成品">
        <g data-fx="rise"><rect x="60" y="220" width="300" height="200" rx="20" fill="#e6edf3"/><text x="210" y="336" text-anchor="middle" font-size="44" font-weight="700" fill="#0d1117">原始資料</text></g>
        <g fill="none" stroke="#4fc3f7" stroke-width="6" stroke-linecap="round">
          <path data-fx="draw" data-at="600" d="M380 320 C700 320 760 110 1080 110"/>
          <path data-fx="draw" data-at="800" d="M380 320 H1080"/>
          <path data-fx="draw" data-at="1000" d="M380 320 C700 320 760 530 1080 530"/>
        </g>
        <g font-size="40" font-weight="700" fill="#e6edf3" text-anchor="middle">
          <g data-fx="pop" data-at="1200"><rect x="1100" y="40" width="420" height="140" rx="20" fill="#1b2a44" stroke="#4fc3f7" stroke-width="3"/><text x="1310" y="124">簡報</text></g>
          <g data-fx="pop" data-at="1400"><rect x="1100" y="250" width="420" height="140" rx="20" fill="#1b2a44" stroke="#4fc3f7" stroke-width="3"/><text x="1310" y="334">講義</text></g>
          <g data-fx="pop" data-at="1600"><rect x="1100" y="460" width="420" height="140" rx="20" fill="#1b2a44" stroke="#e8643a" stroke-width="3"/><text x="1310" y="544">通知單</text></g>
        </g>
      </svg>
    </div>
  </div>
</section>
```

```js
// ===== 過程動畫：照 data-fx／data-at 播放，播完回到元素原本的樣子 =====
SV.motion = function (root) {
  const FX = {
    rise: [{ opacity: 0, transform: 'translateY(30px)' }, { opacity: 1, transform: 'none' }],
    pop:  [{ opacity: 0, transform: 'scale(.5)' }, { opacity: 1, transform: 'scale(1.08)', offset: .7 }, { opacity: 1, transform: 'none' }],
    fade: [{ opacity: 0 }, { opacity: 1 }],
    draw: [{ opacity: 0, strokeDashoffset: 1 }, { opacity: 1, offset: .02 }, { opacity: 1, strokeDashoffset: 0 }]
  };
  let run = [];
  const els = [...root.querySelectorAll('[data-fx]')];
  els.forEach(el => { if (el.dataset.fx === 'draw') { el.setAttribute('pathLength', 1); el.style.strokeDasharray = 1; } });
  const stop = () => { run.forEach(a => a.cancel()); run = []; };
  function play() {
    stop();
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    run = els.map(el => {
      const d = el.dataset, [x, y, k = 1] = (d.from || '0 0').split(' ');
      const kf = d.fx === 'move' ? [{ opacity: 0, transform: `translate(${x}px,${y}px) scale(${k})` }, { opacity: 1, offset: .15 }, { opacity: 1, transform: 'none' }] : FX[d.fx];
      const a = el.animate(kf, { delay: +d.at || 0, duration: +d.dur || 600, easing: 'cubic-bezier(.2,.7,.2,1)', fill: 'both' });
      a.onfinish = () => a.cancel();
      return a;
    });
  }
  return { play, stop };
};
```

```js
(function () {
  const m = SV.motion(document.getElementById('s-motion'));
  SV.onEnter('s-motion', m.play); SV.onLeave('s-motion', m.stop);
})();
```

---

## 2. 前後變化：Reveal Auto-Animate

相鄰兩個 `<section>` 都加 `data-auto-animate`，同一個元素給相同的 `data-id`，Reveal 會自動補間位置、大小與顏色。不用寫 JS。兩頁各算一頁（章節導覽也各占一格）。

```html
<section id="s-before" data-auto-animate>
  <div class="frame"><div class="kicker">之前</div><h2 class="headline">三件事<em>各做各的</em></h2>
    <div class="body" style="gap:120px;align-items:center;justify-content:center">
      <div data-id="a" style="width:260px;height:260px;border-radius:24px;background:var(--accent)"></div>
      <div data-id="b" style="width:260px;height:260px;border-radius:24px;background:var(--accent2)"></div>
      <div data-id="c" style="width:260px;height:260px;border-radius:24px;background:var(--success)"></div>
    </div></div>
</section>
<section id="s-after" data-auto-animate>
  <div class="frame"><div class="kicker">之後</div><h2 class="headline">合成<em>同一條流程</em></h2>
    <div class="body" style="gap:0;align-items:center;justify-content:center">
      <div data-id="a" style="width:480px;height:160px;background:var(--accent)"></div>
      <div data-id="b" style="width:480px;height:160px;background:var(--accent2)"></div>
      <div data-id="c" style="width:480px;height:160px;background:var(--success)"></div>
    </div></div>
</section>
```

---

## 3. 影片（附封面備援）`[VIDEO]`

進頁自動播、離頁自動停（Reveal 內建），點一下暫停或繼續。封面圖墊在影片底下：**影片檔忘了帶或格式不支援時，自動剩下封面圖**，不會出現黑框。

- 用 H.264 的 `.mp4`，1920×1080 以內；自動播放一定要 `muted`。
- 影片不會打包進單檔：和 HTML 放在同一個相對位置，一起帶去會場。
- 封面圖用影片裡最能說明重點的一格，不要用全黑的第一格。

```text
<div class="vid"><img src="images/demo-poster.jpg" alt="操作過程"><video src="demo.mp4" data-autoplay muted playsinline></video></div>
```

```css
.vid { position: relative; flex: 1; min-height: 0; border-radius: 18px; overflow: hidden; background: #0b0f18; }
.reveal .vid img, .reveal .vid video { position: absolute; inset: 0; width: 100%; height: 100%; max-width: none; max-height: none; margin: 0; object-fit: contain; }
.vid video { cursor: pointer; }
```

```js
// ===== 影片：點一下暫停／繼續；載入失敗就拿掉，露出底下的封面圖 =====
document.querySelectorAll('.vid video').forEach(v => {
  const drop = () => v.remove();
  v.addEventListener('error', drop); if (v.error) drop();
  v.addEventListener('click', () => v.paused ? v.play() : v.pause());
});
```

---

## 4. 可以轉動的 3D `SV.scene3d` `[3D]`

拖曳轉動、連點兩下回到原本角度。元件已處理：進到那頁才建立、沒有動作就不繪圖、拖曳不換頁、畫布縮放。

**自動退回靜態圖**的情況：Three.js 沒載入、沒有 WebGL、瀏覽器用 CPU 模擬繪圖、開頭 12 格實際繪圖都太慢（中位數超過 50 毫秒）、顯示卡中途斷線。講者不用做任何事。

- 容器裡**一定要放一張靜態圖**當備援，挑「不轉也看得懂」的角度。做法：在瀏覽器主控台對元件呼叫 `snapshot()` 取得 PNG，存進 `images/`。
- 操作按鈕放在 `.s3d-ctl`，退回靜態圖時會一起隱藏。文字說明不要寫「可以轉動」，備援時才不會講錯。
- 網址加 `?no3d` 可強制走備援，**交付前一定要用它檢查一次**。
- `<head>` 或 Reveal 之前加：`<script src="https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.min.js"></script>`

```css
.s3d { position: relative; flex: 1; min-height: 0; border-radius: 18px; overflow: hidden; background: #0b0f18; }
.reveal .s3d > img { position: absolute; inset: 0; width: 100%; height: 100%; max-width: none; max-height: none; margin: 0; object-fit: contain; }
.s3d.live > img, .s3d:not(.live) .s3d-ctl { visibility: hidden; }
.s3d canvas { position: absolute; inset: 0; width: 100%; height: 100%; cursor: grab; touch-action: none; }
.s3d canvas:active { cursor: grabbing; }
.s3d-ctl { position: absolute; left: 0; right: 0; bottom: 0; padding: 16px 28px 20px; background: rgba(11,15,24,.88); display: flex; align-items: center; gap: 24px; font-size: 28px; color: var(--text); }
.s3d-ctl input[type=range] { flex: 1; min-width: 0; height: 32px; accent-color: var(--accent); cursor: pointer; }
.s3d-ctl span, .s3d-ctl button { white-space: nowrap; }
.s3d-info { position: absolute; left: 32px; top: 24px; font-size: 30px; font-weight: 700; color: var(--sub); pointer-events: none; }
```

```js
// ===== 3D 共用：能不能跑 3D、跑得順不順 =====
SV.can3d = () => SV._can3d ??= (() => {
  if (/[?&]no3d\b/.test(location.search) || typeof THREE === 'undefined') return false;
  try {
    const g = document.createElement('canvas').getContext('webgl2');
    if (!g) return false;
    const x = g.getExtension('WEBGL_debug_renderer_info'), name = x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : '';
    g.getExtension('WEBGL_lose_context')?.loseContext();
    return !/swiftshader|llvmpipe|softpipe|basic render/i.test(name);   // 用 CPU 模擬的跑不動，直接用備援
  } catch { return false; }
})();
// 代替 R.render：前 12 格順便量實際繪圖時間（不看兩格的間隔，視窗被蓋住時才不會誤判），中位數超過 limit 毫秒就回傳 true
SV.renderMeter = (limit = 50) => {
  let L = [];
  return (R, scene, camera) => {
    const t = performance.now(); R.render(scene, camera); if (!L) return false;
    const g = R.getContext(); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, new Uint8Array(4));   // 等顯示卡真的畫完
    L.push(performance.now() - t); if (L.length < 12) return false;
    const mid = L.sort((a, b) => a - b)[6]; L = null; return mid > limit;
  };
};
```

```js
// ===== 可以轉動的 3D：build({ scene, camera, root, redraw, tween }) 把東西加進 root；host 裡要有一張備援 <img> =====
SV.scene3d = function (host, { build, cam = 10, fov = 35, view = [.5, -.6] }) {
  let R, scene, camera, root, raf = 0, on = false, dead = !SV.can3d(), jobs = [], yaw = view[1], tilt = view[0];
  const render = SV.renderMeter(), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  host.classList.add('no-advance'); host.setAttribute('data-prevent-swipe', '');
  const redraw = () => { if (on && !dead && !raf) raf = requestAnimationFrame(draw); };
  // 補間：fn(0–1) 每格呼叫；減少動態時直接跳到最後
  const tween = (ms, fn) => { jobs = []; if (calm || dead) fn(1); else jobs.push({ ms, fn, t0: 0 }); redraw(); };
  function fail(why) {
    if (dead) return;
    dead = true; cancelAnimationFrame(raf); raf = 0; host.classList.remove('live');
    if (R) { R.domElement.remove(); R.dispose(); }
    console.info('3D 改用靜態圖：' + why);
  }
  function size() {
    const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return;
    R.setPixelRatio(Math.min(2, Math.max(1, devicePixelRatio * Reveal.getScale()))); R.setSize(w, h, false);
    camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  function draw(now) {
    raf = 0; if (!on || dead) return;
    jobs = jobs.filter(j => { j.t0 ||= now; const p = Math.min(1, (now - j.t0) / j.ms); j.fn(p * p * (3 - 2 * p)); return p < 1; });
    root.rotation.set(tilt, yaw, 0);
    if (render(R, scene, camera)) return fail('這台電腦跑起來太慢');
    if (jobs.length) redraw();
  }
  function init() {
    R = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    const c = R.domElement; host.prepend(c);
    c.addEventListener('webglcontextlost', () => fail('顯示卡連線中斷'));
    scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(fov, 1, .1, 100); camera.position.z = cam;
    root = new THREE.Group(); root.rotation.order = 'XYZ'; scene.add(root);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x35415c, 2.2));
    const sun = new THREE.DirectionalLight(0xffffff, 2.2); sun.position.set(4, 8, 7); scene.add(sun);
    build({ scene, camera, root, redraw, tween });
    c.addEventListener('pointerdown', e => { c.setPointerCapture(e.pointerId); });
    c.addEventListener('pointermove', e => {
      if (!c.hasPointerCapture(e.pointerId)) return;
      yaw += e.movementX * .008; tilt = Math.max(-1.5, Math.min(1.5, tilt + e.movementY * .008)); redraw();
    });
    c.addEventListener('dblclick', () => { [tilt, yaw] = view; redraw(); });
    addEventListener('resize', () => { if (on && !dead) { size(); redraw(); } });
  }
  return {
    tween, redraw, get live() { return !dead; },
    enter() {   // 容器要先看得到（有寬高）再呼叫
      on = true; [tilt, yaw] = view; if (dead) return false;
      try { if (!R) init(); size(); host.classList.add('live'); redraw(); return true; } catch (e) { fail(e.message); return false; }
    },
    leave() { on = false; jobs = []; cancelAnimationFrame(raf); raf = 0; },
    snapshot() { root.rotation.set(tilt, yaw, 0); R.render(scene, camera); return R.domElement.toDataURL('image/png'); }
  };
};
```

### 範例：正多角柱的展開圖（選底面邊數、拖滑桿收合）

```html
<section id="s-prism">
  <div class="frame">
    <div class="kicker">展開圖</div>
    <h2 class="headline">攤平再收起來，<em>面</em>一個都沒少</h2>
    <div class="body"><div class="s3d" id="prism"><img src="images/prism.jpg" alt="五角柱的展開圖與立體圖"></div></div>
  </div>
</section>
```

```js
// ===== 正多角柱展開圖：每個側面以底邊為軸往上摺，頂面接在第一個側面上 =====
SV.prismNet = function (host, { n = 5, height = 1.9, radius = 1.15 } = {}) {
  let sides = n, fold = 1, inner, folds, lid, g3;
  const ctl = document.createElement('div'); ctl.className = 's3d-ctl';
  ctl.innerHTML = '<div class="seg">' + [3, 4, 5, 6].map(k => `<button type="button" data-n="${k}">${'三四五六'[k - 3]}角柱</button>`).join('') +
    '</div><span>攤平</span><input type="range" min="0" max="1" step=".005" aria-label="展開或收合"><span>收合</span>';
  const info = document.createElement('div'); info.className = 's3d-info';
  host.append(info, ctl);
  const bar = ctl.querySelector('input');
  const box = SV.scene3d(host, { cam: 11.5, view: [.62, -.5], build(g) { g3 = g; make(); } });
  function make() {
    if (inner) { g3.root.remove(inner); inner.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); }
    inner = new THREE.Group(); g3.root.add(inner); folds = [];
    const a = 2 * radius * Math.sin(Math.PI / sides), ap = radius * Math.cos(Math.PI / sides);
    const face = (pts, color) => {   // pts：[x, z]，躺在 y＝0
      const g = new THREE.Group(), s = new THREE.Shape(pts.map(p => new THREE.Vector2(p[0], p[1]))), m = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshStandardMaterial({ color, roughness: .55, side: THREE.DoubleSide }));
      m.rotation.x = Math.PI / 2; g.add(m);
      pts.forEach((p, i) => {
        const q = pts[(i + 1) % pts.length], d = new THREE.Vector3(q[0] - p[0], 0, q[1] - p[1]);
        const e = new THREE.Mesh(new THREE.CylinderGeometry(.018, .018, d.length(), 8), new THREE.MeshBasicMaterial({ color: '#ffffff' }));
        e.position.set((p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2); e.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); g.add(e);
      });
      return g;
    };
    const poly = Array.from({ length: sides }, (_, i) => { const t = -Math.PI / 2 - Math.PI / sides + i * 2 * Math.PI / sides; return [radius * Math.cos(t), ap + radius * Math.sin(t)]; });
    for (let i = 0; i < sides; i++) {
      const t = i * 2 * Math.PI / sides, hinge = new THREE.Group(), f = new THREE.Group();
      hinge.position.set(ap * Math.cos(t), 0, ap * Math.sin(t)); hinge.rotation.y = Math.PI / 2 - t;
      f.add(face([[-a / 2, 0], [a / 2, 0], [a / 2, height], [-a / 2, height]], i % 2 ? '#3f9fd0' : '#4fc3f7')); hinge.add(f); inner.add(hinge); folds.push(f);
      if (i) continue;
      const base = face(poly, '#e8643a'); base.rotation.y = Math.PI; hinge.add(base);
      lid = new THREE.Group(); lid.position.z = height; lid.add(face(poly, '#e8643a')); f.add(lid);
    }
    inner.userData.ap = ap; setFold(fold);
  }
  function setFold(v) {
    fold = v; bar.value = v; if (!inner) return;
    folds.forEach(f => f.rotation.x = -v * Math.PI / 2); lid.rotation.x = -v * Math.PI / 2;
    inner.position.set(-inner.userData.ap * (1 - v), .45 - height * v * .7, 0); inner.scale.setScalar(1 + v * .4); g3.redraw();
  }
  const label = () => { ctl.querySelectorAll('[data-n]').forEach(b => b.classList.toggle('on', +b.dataset.n === sides)); info.textContent = `${sides + 2} 個面・${sides * 3} 條邊・${sides * 2} 個頂點`; };
  const demo = () => box.tween(2600, setFold);   // 從攤平收成立體
  ctl.addEventListener('click', e => { const b = e.target.closest('[data-n]'); if (!b) return; sides = +b.dataset.n; label(); make(); demo(); b.blur(); });
  bar.addEventListener('input', () => { const v = +bar.value; box.tween(1, () => setFold(v)); });
  bar.addEventListener('change', () => bar.blur());   // 失焦，方向鍵才會照常換頁
  label();
  return { enter() { sides = n; label(); if (box.enter()) { make(); demo(); } }, leave: box.leave, snapshot: box.snapshot, setFold };
};
```

```js
(function () {
  const p = SV.prismNet(document.getElementById('prism'));
  SV.onEnter('s-prism', p.enter); SV.onLeave('s-prism', p.leave);
})();
```

換成別的立體時，照 `SV.prismNet` 的寫法另寫一個 `build`：物件加進 `root`、變動後呼叫 `redraw()`、要動畫用 `tween(毫秒, fn)`。顏色用調色盤的橘與青，不加陰影與後製特效。

---

## 5. 粒子 `SV.particles` `[SHOW]`

一群粒子貫穿整份簡報，換頁時重新排成下一頁的形狀：大字、圓環、長條、折線，或自己畫的圖。沒有指定形狀的頁，粒子會散開消失，不干擾內容。

- **只用在封面、章節轉場、一兩個關鍵數字**；要讓人讀數值的頁用一般圖表。
- 不需要 Three.js，也不用準備備援圖：跑不動時直接顯示同一個形狀的平面圖，位置完全一樣。`?no3d`、減少動態、斷網都適用。
- 形狀只負責視覺，**數字一定要另外用文字寫出來**（長條的 `labels` 會自動產生文字標籤）。形狀放在版面的空白處，不要墊在內文底下。
- 粒子排字以數字、英文為主，字級 130 以上；**中文筆畫多，至少 260，否則改用一般文字**。
- 按 `M` 暫停或繼續飄動。
- **要連第 4 節「3D 共用」那一段 js 一起貼**（用到裡面的 `SV.renderMeter`），其餘 3D 的部分不用。
- 整份簡報只呼叫一次，`shapes` 的鍵是 `<section>` 的 `id`。

| 形狀（座標都是 1920×1080 的 px） | 寫法 |
|---|---|
| 文字、數字 | `{ text: '81.6%', x: 1360, y: 560, size: 340 }`（x、y 是中心） |
| 圓環（0–100） | `{ ring: 81.6, x: 1400, y: 560, r: 260, w: 70 }` |
| 長條 | `{ bars: [210, 268, 305], labels: ['7 月', '8 月', '9 月'], hot: 2, x: 700, y: 300, w: 1100, h: 560 }`（x、y 是左上角；從 0 起算） |
| 折線 | `{ line: [3, 5, 4, 8], x: 700, y: 300, w: 1100, h: 560 }`（從 0 起算） |
| 自己畫 | `{ draw(c) { … } }`，`c` 是 1920×1080 的 2D 畫布，畫什麼顏色粒子就是什麼顏色 |
| 組合 | 上面幾種放進陣列：`[{ ring: … }, { text: … }]` |

共用選項：`color`（預設青色，可寫 `'--accent'`）。同一頁要分段變化時，呼叫回傳值的 `show(形狀)`。

```css
.sv-pt { position: fixed; left: 50%; top: 50%; transform: translate(-50%, -50%); pointer-events: none; }
canvas.sv-pt { transition: opacity .5s; }
.pt-l { position: absolute; transform: translateX(-50%); text-align: center; font-size: 28px; line-height: 1.3; color: var(--text); white-space: nowrap; }
.pt-l b { display: block; font-size: 36px; color: var(--ink); }
```

```html
<section id="s-pt-num">
  <div class="frame">
    <div class="kicker">達成</div>
    <h2 class="headline">全年達成 <em>92.4%</em></h2>
    <div class="body" style="align-items:center"><p style="width:640px;font-size:34px;color:var(--text)">還差 7.6 個百分點，缺口集中在南區。</p></div>
  </div>
</section>
<section id="s-pt-bars">
  <div class="frame">
    <div class="kicker">走勢</div>
    <h2 class="headline">第四季<em>一路往上</em></h2>
  </div>
</section>
<section id="s-pt-ring">
  <div class="frame">
    <div class="kicker">南區</div>
    <h2 class="headline">南區只到 <em>81.6%</em></h2>
    <div class="body" style="align-items:center"><p style="width:640px;font-size:34px;color:var(--text)">對手降價，加上充電站不足。</p></div>
  </div>
</section>
```

```js
// ===== 粒子：每頁把形狀畫在平面畫布上，再取樣成粒子的目標位置；跑不動就直接顯示那張平面圖 =====
SV.particles = function ({ shapes = {}, count = 14000, size = 5 } = {}) {
  const W = 1920, H = 1080, MORPH = 1700, css = v => v.startsWith('--') ? getComputedStyle(document.documentElement).getPropertyValue(v).trim() : v;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const flat = document.createElement('canvas'), pen = flat.getContext('2d', { willReadFrequently: true });
  flat.width = W; flat.height = H; flat.className = 'sv-pt'; flat.style.opacity = 0;
  const reveal = document.querySelector('.reveal'); reveal.before(flat);

  // ---- 形狀 → 平面圖 ----
  const top = s => Math.max(...s.bars || s.line) || 1;
  function paint(s) {
    const c = pen, col = css(s.color || '--accent2');
    c.save(); c.fillStyle = c.strokeStyle = col;
    if (s.draw) s.draw(c);
    else if (s.text != null) {
      c.font = `900 ${s.size || 340}px ${getComputedStyle(reveal).fontFamily}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s.text, s.x ?? 960, s.y ?? 560);
    } else if (s.ring != null) {
      const { x = 1400, y = 560, r = 260, w = 70 } = s, a = -Math.PI / 2, z = a + Math.PI * 2 * Math.min(100, s.ring) / 100;
      c.lineWidth = w; c.beginPath(); c.arc(x, y, r, a, z); c.stroke();
      if (s.ring < 100) { c.strokeStyle = 'rgba(139,148,158,.3)'; c.beginPath(); c.arc(x, y, r, z, a + Math.PI * 2); c.stroke(); }
    } else if (s.bars) {
      const n = s.bars.length, step = s.w / n, m = top(s);
      s.bars.forEach((v, i) => { const h = s.h * v / m; c.fillStyle = i === s.hot ? css('--accent') : col; c.fillRect(s.x + step * (i + .18), s.y + s.h - h, step * .64, h); });
    } else if (s.line) {
      const m = top(s); c.lineWidth = 16; c.lineJoin = c.lineCap = 'round'; c.beginPath();
      s.line.forEach((v, i) => c.lineTo(s.x + s.w * i / (s.line.length - 1), s.y + s.h * (1 - v / m))); c.stroke();
    }
    c.restore();
  }
  const draw = s => { pen.clearRect(0, 0, W, H); [].concat(s).forEach(paint); };
  // 長條的文字標籤：真的文字，看得清楚也能核對
  Object.entries(shapes).forEach(([id, s]) => [].concat(s).forEach(q => {
    const sec = document.getElementById(id); if (!q.bars || !q.labels || !sec) return;
    q.bars.forEach((v, i) => {
      const x = q.x + q.w / q.bars.length * (i + .5), add = (y, html) => { const e = document.createElement('div'); e.className = 'pt-l'; e.style.cssText = `left:${x}px;top:${y}px`; e.innerHTML = html; sec.append(e); };
      add(q.y + q.h * (1 - v / top(q)) - 56, `<b>${SV.fmt(v, Number.isInteger(v) ? 0 : 1)}</b>`); add(q.y + q.h + 10, q.labels[i]);
    });
  }));

  // ---- 粒子（WebGL2）----
  let gl, cv, U, raf = 0, shape = null, t0 = 0, t = 1, still = calm, clock = 0, last = 0, meter;
  const seed = new Float32Array(count * 4).map(() => Math.random());
  const A = new Float32Array(count * 2), Bp = new Float32Array(count * 2), Ca = new Float32Array(count * 4), Cb = new Float32Array(count * 4), buf = {};
  for (let i = 0; i < count; i++) { A[i * 2] = Bp[i * 2] = seed[i * 4] * W; A[i * 2 + 1] = Bp[i * 2 + 1] = seed[i * 4 + 1] * H; }
  // 著色器與 now() 是同一套公式：每顆錯開出發，途中繞一個弧
  const ease = (i, k) => { const p = Math.min(1, Math.max(0, k * 1.5 - seed[i * 4 + 2] * .5)); return p * p * (3 - 2 * p); };
  function now() {   // 把目前畫面上的位置存成新的起點，快速連按換頁才不會跳動
    for (let i = 0; i < count; i++) {
      const p = ease(i, t), bow = Math.sin(p * Math.PI) * 130, j = i * 2;
      A[j] += (Bp[j] - A[j]) * p + (seed[i * 4] - .5) * bow; A[j + 1] += (Bp[j + 1] - A[j + 1]) * p + (seed[i * 4 + 1] - .5) * bow;
      for (let k = i * 4; k < i * 4 + 4; k++) Ca[k] += (Cb[k] - Ca[k]) * p;
    }
  }
  function aim(s) {
    now();
    let hit = [];
    if (s) {
      draw(s); const d = pen.getImageData(0, 0, W, H).data;
      for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) { const k = (y * W + x) * 4; if (d[k + 3] > 24) hit.push(k); }
      for (let i = 0; i < count && hit.length; i++) {
        const k = hit[Math.random() * hit.length | 0], q = k / 4;
        Bp[i * 2] = q % W + Math.random() * 2; Bp[i * 2 + 1] = (q / W | 0) + Math.random() * 2;
        for (let j = 0; j < 4; j++) Cb[i * 4 + j] = d[k + j] / 255;
      }
    }
    if (!hit.length) for (let i = 0; i < count; i++) {   // 沒有形狀：往外散開、變透明
      Bp[i * 2] = A[i * 2] + (seed[i * 4] - .5) * 900; Bp[i * 2 + 1] = A[i * 2 + 1] + (seed[i * 4 + 1] - .5) * 700; Cb.set(Ca.subarray(i * 4, i * 4 + 3), i * 4); Cb[i * 4 + 3] = 0;
    }
    Object.entries({ a: A, b: Bp, ca: Ca, cb: Cb }).forEach(([k, v]) => { gl.bindBuffer(gl.ARRAY_BUFFER, buf[k]); gl.bufferData(gl.ARRAY_BUFFER, v, gl.DYNAMIC_DRAW); });
    t = still ? 1 : 0; t0 = 0;
  }
  function init() {
    if (/[?&]no3d\b/.test(location.search)) throw Error('指定使用平面圖');
    cv = document.createElement('canvas'); cv.className = 'sv-pt'; gl = cv.getContext('webgl2', { alpha: true, antialias: false });
    if (!gl) throw Error('沒有 WebGL');
    const x = gl.getExtension('WEBGL_debug_renderer_info');
    if (x && /swiftshader|llvmpipe|softpipe|basic render/i.test(gl.getParameter(x.UNMASKED_RENDERER_WEBGL))) throw Error('沒有顯示卡加速');
    const vs = `#version 300 es
      in vec2 a, b; in vec4 ca, cb, s; uniform float t, time, px; out vec4 c;
      void main() {
        float p = clamp(t * 1.5 - s.z * .5, 0., 1.); p = p * p * (3. - 2. * p);
        vec2 q = mix(a, b, p) + (s.xy - .5) * sin(p * 3.14159265) * 130. + vec2(sin(time * .9 + s.x * 40.), cos(time * .7 + s.y * 40.)) * 2.2;
        c = mix(ca, cb, p); c.a *= .7 + .3 * sin(time * 1.3 + s.w * 40.);
        gl_Position = vec4(q.x / 960. - 1., 1. - q.y / 540., 0., 1.); gl_PointSize = ${size.toFixed(1)} * px * (.55 + s.w * .8);
      }`, fs = `#version 300 es
      precision mediump float; in vec4 c; out vec4 o;
      void main() { float d = length(gl_PointCoord - .5), k = c.a * smoothstep(.5, .3, d); o = vec4(c.rgb * k, k); }`;
    const g = gl.createProgram();
    [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]].forEach(([k, src]) => { const h = gl.createShader(k); gl.shaderSource(h, src); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(h)); gl.attachShader(g, h); });
    gl.linkProgram(g); if (!gl.getProgramParameter(g, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(g)); gl.useProgram(g);
    U = n => gl.getUniformLocation(g, n); U = { t: U('t'), time: U('time'), px: U('px') };
    [['a', 2], ['b', 2], ['ca', 4], ['cb', 4], ['s', 4]].forEach(([n, k]) => { buf[n] = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf[n]); if (n === 's') gl.bufferData(gl.ARRAY_BUFFER, seed, gl.STATIC_DRAW); const l = gl.getAttribLocation(g, n); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, k, gl.FLOAT, false, 0, 0); });
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    cv.addEventListener('webglcontextlost', () => fail('顯示卡連線中斷')); flat.after(cv);
    meter = SV.renderMeter();
  }
  function fail(why) {
    if (!cv && !gl && fail.done) return;
    fail.done = true; cancelAnimationFrame(raf); raf = 0; cv?.remove(); cv = gl = null; console.info('粒子改用平面圖：' + why); flatten();
  }
  function flatten() { if (shape) draw(shape); flat.style.opacity = shape ? .92 : 0; }
  function place() {
    const k = Reveal.getScale(), d = k * Math.min(2, devicePixelRatio || 1);
    [flat, cv].forEach(e => { if (e) { e.style.width = W * k + 'px'; e.style.height = H * k + 'px'; } });
    if (gl) { cv.width = W * d; cv.height = H * d; gl.viewport(0, 0, cv.width, cv.height); gl.uniform1f(U.px, d); kick(); }
  }
  const kick = () => { if (gl && !raf) raf = requestAnimationFrame(frame); };
  function frame(ms) {
    raf = 0; if (!gl) return;
    if (last && ms - last < 15) return kick();   // 高更新率螢幕也不超過每秒 60 格左右
    if (t < 1) { t0 ||= ms; t = Math.min(1, (ms - t0) / MORPH); }
    if (!still) clock += Math.min(50, ms - (last || ms)) / 1000; last = ms;
    const slow = meter({ getContext: () => gl, render() { gl.uniform1f(U.t, t); gl.uniform1f(U.time, clock); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.POINTS, 0, count); } });
    if (slow) return fail('這台電腦跑起來太慢');
    if (t < 1 || (shape && !still)) kick(); else last = 0;   // 沒有形狀又散完了就停止繪圖
  }
  function show(s) { shape = s || null; if (gl) { aim(shape); kick(); } else flatten(); }

  try { init(); } catch (e) { fail(e.message); }
  const go = () => show(shapes[Reveal.getCurrentSlide()?.id]);
  Reveal.on('ready', () => { place(); go(); }); Reveal.on('slidechanged', go); Reveal.on('resize', place); addEventListener('resize', () => requestAnimationFrame(place));
  if (Reveal.isReady()) { place(); go(); }
  Reveal.addKeyBinding({ keyCode: 77, key: 'M', description: '暫停／繼續粒子' }, () => { still = !still; kick(); });
  return { show, get live() { return !!gl; } };
};
```

```js
SV.particles({ shapes: {
  's-pt-num':  { text: '92.4%', x: 1340, y: 580, size: 330 },
  's-pt-bars': { bars: [1280, 1410, 1630], labels: ['10 月', '11 月', '12 月'], hot: 2, x: 360, y: 330, w: 1200, h: 560 },
  's-pt-ring': [{ ring: 81.6, x: 1340, y: 580, r: 270, w: 80, color: '--accent' }, { text: '81.6%', x: 1340, y: 580, size: 130, color: '--ink' }]
} });
```

---

## 6. 離線與備援

**Three.js 用 `0.160.1` 的 `build/three.min.js`**（還提供傳統 `<script src>` 版本的最後一版）。它會在主控台印一則棄用提醒，可以忽略。

- `bundle.py` 只內嵌 `<script src>`，**不處理 JS 裡的 `import`**。照新版官網範例寫 `import * as THREE from ...`，打包後在沒有網路的地方會是空白。
- 一定要用新版或 `examples/jsm` 的附加功能時，先用 esbuild 之類的工具把場景連同 Three.js 合成一個 IIFE 檔，再用 `<script src>` 載入。這條路還沒在本技能實測過，做了要自己驗證離線。
- `.glb` 模型與貼圖也不會自動內嵌：轉成 data URI 寫進 JS，或直接用程式畫。

**會場的三層備援**，交付時照這個順序告訴使用者：

| 狀況 | 怎麼辦 |
|---|---|
| 自己的電腦、沒網路 | 開打包的單檔（影片放旁邊），功能完整 |
| 改用會場電腦 | 同一個單檔放隨身碟；跑不動 3D 時會自動換成靜態圖 |
| 會場電腦已知很舊 | 網址後面加 `?no3d`，一開始就不啟用 3D |
