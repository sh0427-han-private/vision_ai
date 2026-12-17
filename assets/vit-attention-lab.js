'use strict';
(function () {
  function project(vector, matrix) {
    return matrix[0].map((_, col) => vector.reduce((sum, value, i) => sum + value * matrix[i][col], 0));
  }

  function tokensFromImage(cfg) {
    const {image, side, patchSide, E, posStep} = cfg;
    const tokens = [];
    for (let r = 0; r < side; r++) {
      for (let c = 0; c < side; c++) {
        const pixels = image.slice(r * patchSide, (r + 1) * patchSide).flatMap(row => row.slice(c * patchSide, (c + 1) * patchSide));
        tokens.push({
          id: String.fromCharCode(65 + c) + String(r + 1),
          pixels, embedding: project(pixels, E),
          position: [0, posStep * (c - (side - 1) / 2), posStep * (r - (side - 1) / 2)],
        });
      }
    }
    return tokens;
  }

  function softmax(scores) {
    const max = Math.max(...scores);
    const exps = scores.map(score => Math.exp(score - max));
    const denom = exps.reduce((sum, v) => sum + v, 0);
    return exps.map(v => v / denom);
  }

  function attention(cfg, q, usePosition) {
    const {WQ, WK, WV} = cfg;
    const tokens = tokensFromImage(cfg).map(token => {
      const z = token.embedding.map((v, i) => v + (usePosition ? token.position[i] : 0));
      return {...token, z, q: project(z, WQ), k: project(z, WK), v: project(z, WV)};
    });
    const query = tokens[q];
    const dot = tokens.map(token => query.q.reduce((sum, v, d) => sum + v * token.k[d], 0));
    const scale = Math.sqrt(query.q.length);
    const scores = dot.map(v => v / scale);
    const weights = softmax(scores);
    const terms = tokens.map((token, j) => token.v.map(v => weights[j] * v));
    const result = terms[0].map((_, d) => terms.reduce((sum, v) => sum + v[d], 0));
    return {tokens, query, dot, scale, scores, weights, terms, result};
  }

  if (typeof module === 'object' && module.exports) module.exports = {project, tokensFromImage, softmax, attention};
  if (typeof document === 'undefined') return;

  const dec = (value, n=3) => value.toFixed(n).replace(/^-0(?:\.0+)?$/, v => v.slice(1)).replace('-', '−');
  const vec = (v, precision) => '[' + v.map(a => dec(a, precision)).join(', ') + ']';
  function setText(root, selector, value) {
    root.querySelector(selector).textContent = value;
  }

  for (const lab of document.querySelectorAll('[data-va-fixture]')) {
    const cfg = JSON.parse(lab.dataset.vaFixture);
    const ctrl = lab.querySelector('[data-va-position]');
    const groups = [...lab.querySelectorAll('[data-va-grid]')];
    let query = cfg.query, key = cfg.key;

    function render() {
      const view = attention(cfg, query, ctrl.checked);
      const here = view.query, selected = view.tokens[key], peak = Math.max(...view.weights);
      const pairA = view.tokens[cfg.query], pairB = view.tokens[cfg.key];
      const pct = v => dec(v * 100, 2) + '%';
      for (const group of groups) {
        const name = group.dataset.vaGrid;
        const idx = name === 'query' ? query : key;
        for (const btn of group.querySelectorAll('button')) {
          const i = Number(btn.dataset.vaButton), token = view.tokens[i];
          btn.setAttribute('aria-pressed', String(i === idx));
          btn.tabIndex = i === idx ? 0 : -1;
          btn.toggleAttribute('data-va-query', i === query);
          btn.toggleAttribute('data-va-key', i === key && name !== 'query');
          if (name === 'weight') {
            btn.querySelector('[data-va-value]').textContent = pct(view.weights[i]);
            btn.style.setProperty('--va-share', String(Math.min(1, view.weights[i] / peak)));
            btn.setAttribute('aria-label', token.id + ' 가중치 ' + pct(view.weights[i]) + (i === query ? ', 현재 질의' : ''));
          } else if (name === 'token') {
            [...btn.querySelectorAll('.va-vector i')].forEach((bar, d) => {
              const v = token.z[d];
              bar.style.setProperty('--va-magnitude', String(Math.max(.08, Math.min(1, Math.abs(v)))));
              bar.toggleAttribute('data-va-negative', v < 0);
            });
            btn.setAttribute('aria-label', '비교 토큰 ' + token.id + ' (' + (i+1) + '번째)' + (i === query ? ', 현재 질의' : ''));
          }
        }
      }
      const a = view.weights[cfg.query], b = view.weights[cfg.key];
      setText(lab, '[data-va-pair]', '픽셀이 같은 ' + pairA.id + '와 ' + pairB.id + '의 가중치: ' + pct(a) + ' / ' + pct(b) + ' (질의 ' + here.id + ').' + (ctrl.checked ? '' : ' 위치를 빼면 두 토큰이 같습니다.'));
      setText(lab, '[data-va-encoding]', here.id + ' 밝기 ' + vec(here.pixels, 2) + ' → 임베딩 ' + vec(here.embedding) + ' + 위치 ' + vec(ctrl.checked ? here.position : [0,0,0]) + ' → 토큰 ' + vec(here.z));
      setText(lab, '[data-va-active]', '질의 ' + here.id + ' · 비교 키 ' + selected.id);
      setText(lab, '[data-va-qk]', 'Q ' + vec(here.q) + ' · K ' + vec(selected.k));
      setText(lab, '[data-va-score]', dec(view.dot[key]) + ' ÷ √2 = ' + dec(view.scores[key]) + ' → softmax ' + pct(view.weights[key]));
      setText(lab, '[data-va-term]', 'V ' + vec(selected.v) + ' × ' + dec(view.weights[key], 4) + ' = ' + vec(view.terms[key]));
      setText(lab, '[data-va-sum]', '16개 가중치 합: ' + dec(view.weights.reduce((s,v)=>s+v,0), 4) + ' · 이 행에서 비중이 큰 칸이 더 짙습니다.');
      setText(lab, '[data-va-result]', '16개 Value의 가중합 → ' + vec(view.result));
      lab.dataset.vaQuery = here.id;
      lab.dataset.vaKey = selected.id;
      lab.dataset.vaResult = JSON.stringify(view.result);
      lab.dataset.vaWeights = JSON.stringify(view.weights);
      lab.dataset.vaPositionOn = String(ctrl.checked);
    }

    function select(group, index) {
      if (group.dataset.vaGrid === 'query') query = index;
      else key = index;
      render();
    }
    for (const group of groups) {
      const buttons = [...group.querySelectorAll('button')];
      group.addEventListener('click', event => {
        const target = event.target.closest('[data-va-button]');
        if (target) select(group, Number(target.dataset.vaButton));
      });
      group.addEventListener('keydown', event => {
        const a = {ArrowRight:[0,1],ArrowLeft:[0,-1],ArrowUp:[-1,0],ArrowDown:[1,0]}[event.key];
        const from = buttons.indexOf(event.target);
        if (!a || from < 0) return;
        event.preventDefault();
        const clamp = n => Math.max(0, Math.min(cfg.side - 1, n));
        const i = clamp(Math.floor(from / cfg.side) + a[0]) * cfg.side + clamp(from % cfg.side + a[1]);
        select(group, i);
        buttons[i].focus();
      });
    }
    ctrl.addEventListener('change', render);
    render();
    lab.querySelector('fieldset').disabled = false;
  }
}());
