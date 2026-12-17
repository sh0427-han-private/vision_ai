// Generated renderer/data come from the approved offline educational CNN v6.
// Face, event lifecycle and host layout below are the only presentation adaptations.
const DATA_TEXT = @@PAYLOAD@@;
const INPUT_IMAGES = @@IMAGES@@;
const fonts = new WeakMap();

function loadFont(doc, url) {
  if (!fonts.has(doc)) {
    const face = new doc.defaultView.FontFace('Display', 'url("' + url + '") format("woff2")', {weight:'100 900'});
    doc.fonts.add(face);
    fonts.set(doc, face.load());
  }
  return fonts.get(doc);
}

const ui = '<section class="cnn-root" aria-label="CNN 실제 계산 시각화">'+
  '<main id="view"><h2 id="title" class="visually-hidden"></h2><canvas id="scan" role="img" data-state="idle" data-filled="[0,0,0,0]" tabindex="0"></canvas></main><p id="caption"></p>'+
  '<footer><div id="path" aria-label="모델 층"><div id="layers"><div class="pathline"><div id="trail"></div></div></div></div>'+
  '<nav aria-label="CNN 단계 이동"><button id="hold" hidden type="button">일시정지</button><button id="prev" type="button" aria-label="이전 CNN 단계">←</button><button id="next" type="button" aria-label="다음 CNN 단계">→</button></nav></footer>'+
  '<script id="data" type="application/json"></script></section>';

const css = [
  ':host{display:block;width:100%;height:100%;contain:layout style;box-sizing:border-box;color:#122d49}',
  '*{box-sizing:border-box}.cnn-root{height:100%;display:grid;grid-template-rows:minmax(0,1fr) auto auto;font:14px/1.35 Display,sans-serif;color:#122d49;word-break:keep-all}',
  '#view{position:relative;overflow:hidden;min-height:0;background:#f4f8fd;isolation:isolate;touch-action:pan-y;user-select:none}',
  '#scan{position:absolute;inset:0;width:100%;height:100%;display:block}',
  '#caption{margin:0;padding:3px 2%;background:#f4f8fd;text-align:center;color:#34526c;font-size:.88em;text-wrap:pretty}',
  '#caption a{pointer-events:auto;color:inherit;text-underline-offset:2px}',
  'footer{min-width:0;display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:10px;padding:6px 0;border-top:1px solid #dce8f2}',
  '#path{overflow:auto;scrollbar-width:none;min-width:0;width:100%}#layers{display:grid;width:max-content;min-width:100%;grid-auto-flow:column;grid-auto-columns:minmax(44px,1fr);position:relative}',
  '.pathline{position:absolute;top:4px;height:2px;background:#dce8f2}#trail{height:2px;background:#2a75b6;width:0%}',
  '.pathnode{display:grid;place-items:center;color:#607993;font-size:.78em;gap:4px;position:relative}.pathnode span{border-radius:50%;height:9px;width:9px;background:#e5edf4;border:1px solid #b8cee0}',
  '.pathnode[aria-current] span,.pathnode[data-done] span{background:#2d79b8}.pathnode[aria-current] b{color:#164f7b}',
  'nav{display:flex;align-items:center;gap:5px}button{cursor:pointer;background:#fff;color:#205581;border:1px solid #abc6dd;border-radius:5px;min-height:42px;min-width:42px;font:inherit;font-weight:680;padding:0 6px}',
  'button:disabled{opacity:.38}button[hidden],.cnn-root[data-controls="external"] footer{display:none}.cnn-root[data-controls="external"] #scan{pointer-events:none}',
  '.visually-hidden{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden;white-space:nowrap}',
  ':focus-visible{outline:2px solid #2a75b6;outline-offset:-2px}',
].join('\n');

// Public mount API for both hosts. No global keyboard capture or script injection
// into the surrounding document. Disposal of a host cancels all its work.
export function mountCnn(host, options = {}) {
  const doc = host.ownerDocument;
  const browser = doc.defaultView;
  const shadow = host.shadowRoot || host.attachShadow({mode:'open'});
  shadow.innerHTML = '<style>'+css+'</style>'+ui;
  const shell = shadow.querySelector('.cnn-root');
  const stageEl = shadow.getElementById('scan');
  shell.dataset.controls = options.controls === false ? 'external' : 'internal';
  stageEl.tabIndex = options.controls === false ? -1 : 0;
  shadow.getElementById('data').textContent = DATA_TEXT;
  for (const [id, data] of Object.entries(INPUT_IMAGES)) {
    const image = doc.createElement('img');
    image.id = id;
    image.hidden = true;
    image.alt = '';
    image.src = data;
    shell.append(image);
  }
  const signals = new browser.AbortController();
  const frames = new Set();
  const observers = new Set();
  if (options.returnPointerFocus) shell.addEventListener('click', event => {
    if (event.detail > 0 && event.target.closest('button')) event.target.closest('button').blur();
  }, {capture:true, signal:signals.signal});
  const fontsReady = loadFont(doc, options.fontUrl || new URL('./pretendard.woff2', import.meta.url));
  let disposed = false;

  // A thin lexical environment for the unmodified original drawing source.
  const document = {
    body: shell, createElement: tag => doc.createElement(tag), fonts: doc.fonts,
    getElementById: id => shadow.getElementById(id), querySelector: sel => shadow.querySelector(sel),
  };
  const devicePixelRatio = browser.devicePixelRatio;
  const assetReady = fontsReady.then(() => {
    if (disposed) return null;
    return initialize();
  });

  function initialize() {
    const matchMedia = query => query === '(max-aspect-ratio:10/11)' ? {
      get matches() { return (stageEl.clientWidth / Math.max(1,stageEl.clientHeight)) < 10/11; },
    } : browser.matchMedia(query);
    const addEventListener = (name, fn) => {
      shell.addEventListener(name, event => {
        if (shell.dataset.controls === 'external') return;
        if (event.key === 'Escape') {
          event.stopPropagation();
          shadow.activeElement?.blur();
          return;
        }
        // In a deck the optional widget can step layers without also stepping
        // the lesson. Ordinary deck arrows still work outside this focused area.
        if (['ArrowLeft','ArrowRight','Home','End',' '].includes(event.key)) event.stopPropagation();
        fn(event);
      }, {signal:signals.signal});
    };
    const requestAnimationFrame = fn => {
      const id = browser.requestAnimationFrame(now => {
        frames.delete(id);
        if (!disposed) fn(now);
      });
      frames.add(id);
      return id;
    };
    const cancelAnimationFrame = id => { frames.delete(id); browser.cancelAnimationFrame(id); };
    const ResizeObserver = class extends browser.ResizeObserver {
      constructor(fn) {
        super((...args) => { if (!disposed) fn(...args); });
        observers.add(this);
      }
    };
    // The renderer's last boot call is kept verbatim inside a defer hook.
    function startApprovedRenderer() {
/* UPSTREAM_RENDERER_BEGIN */
@@RENDERER@@
/* UPSTREAM_RENDERER_END */
      function completeCurrent() {
        cancelAnimationFrame(tick);
        elapsed = 0;
        if (chain[step].kind === 'conv') {
          counts(total);
          stage.dataset.state = 'done';
          $('hold').textContent = '다시 스캔';
        }
        draw(1);
        stage.dataset.demoDone = '1';
      }
      return {step: () => step, move, hold, completeCurrent, size: chain.length, ready: rendererReady};
    }
    const engine = startApprovedRenderer();
    return engine.ready.then(() => engine);
  }

  function moveTo(next, {animate = true} = {}) {
    return assetReady.then(engine => {
      if (!engine || disposed || !Number.isInteger(next) || next < 0 || next >= engine.size) return;
      engine.move(next);
      if (!animate) engine.completeCurrent();
    });
  }
  return {
    ready:assetReady, moveTo,
    controls(visible) {
      shell.dataset.controls = visible ? 'internal' : 'external';
      stageEl.tabIndex = visible ? 0 : -1;
    },
    pause() {
      return assetReady.then(engine => { if (engine && !disposed && stageEl.dataset.state === 'running') engine.hold(); });
    },
    destroy() {
      disposed = true;
      signals.abort();
      for (const id of frames) browser.cancelAnimationFrame(id);
      for (const observer of observers) observer.disconnect();
      shadow.replaceChildren();
    },
  };
}
