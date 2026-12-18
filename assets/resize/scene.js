/* Both SVGs share a coordinate system; their underlying rasters are different. */
for (const scene of document.querySelectorAll('[data-resize-scene]')) {
  const camera = scene.querySelectorAll('[data-resize-camera]');
  const marks = scene.querySelectorAll('.rs-moving');
  const button = scene.querySelector('[data-rs-replay]');
  const status = scene.querySelector('[role=status]');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let frame = null;

  function paint(p) {
    const t = p * p * (3 - 2 * p);
    const span = 160 * Math.pow(24 / 160, t);
    const x = 80 + 12 * t - span / 2;
    const y = 45 - 25 * t - span / 2;
    const box = p === 1 ? '80 8 24 24' : [x,y,span,span].join(' ');
    camera.forEach(svg => svg.setAttribute('viewBox', box));
    marks.forEach(g => g.setAttribute('opacity', Math.max(0,Math.min(1,(0.65-p)/0.15))));
  }
  function finish() {
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null;
    paint(1);
    button.textContent = '확대 과정 보기';
    status.textContent = '확대 결과: 같은 영역의 가로 픽셀 수는 각각 24칸과 96칸입니다.';
  }
  function replay() {
    if (frame !== null || reduce.matches) { finish(); return; }
    button.textContent = '결과 바로 보기';
    status.textContent = '두 화면이 같은 위치로 확대됩니다.';
    const start = performance.now();
    paint(0);
    function tick(now) {
      const p = Math.max(0,Math.min(1,(now-start-200)/2700));
      if (p >= 1) { finish(); return; }
      paint(p);
      frame = requestAnimationFrame(tick);
    }
    frame = requestAnimationFrame(tick);
  }
  function syncMotion() {
    if (reduce.matches && frame !== null) finish();
    button.hidden = reduce.matches;
  }
  button.addEventListener('click', replay);
  reduce.addEventListener('change', syncMotion);
  syncMotion();
}
