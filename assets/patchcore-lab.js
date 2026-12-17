'use strict';

// A deliberately small 2-D example. These coordinates ARE the feature vectors,
// not a PCA projection of any hidden data. Use the first sample to break ties.
(function () {
  function nearest(query, bank) {
    if (!bank.length) throw new RangeError('The normal bank must not be empty.');
    let best;
    for (const sample of bank) {
      const delta = query.map((value, i) => value - sample.xy[i]);
      const squared = delta.reduce((total, value) => total + value * value, 0);
      if (!best || squared < best.squared) best = { sample, delta, squared };
    }
    return { ...best, score: Math.sqrt(best.squared) };
  }

  const evaluate = (patches, bank) => patches.map(query => nearest(query, bank));
  const candidate = (score, cutoff) => score >= cutoff;

  if (typeof module === 'object' && module.exports) {
    module.exports = { nearest, evaluate, candidate };
  }
  if (typeof document === 'undefined') return;

  const svgNs = 'http://www.w3.org/2000/svg';
  function svgElement(tag, attrs, text) {
    const node = document.createElementNS(svgNs, tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    if (text !== undefined) node.textContent = text;
    return node;
  }

  const point = ([x, y]) => [42 + 23 * x, 205 - 23 * y];
  const coord = (i, side) => 'ABCD'[i % side] + (Math.floor(i / side) + 1);
  const tuple = xy => '(' + xy.join(', ') + ')';

  function drawChart(chart, query, bank, winner) {
    const [qx, qy] = point(query);
    const [nx, ny] = point(winner.xy);
    const nodes = [];
    function add(tag, attrs, text) { nodes.push(svgElement(tag, attrs, text)); }
    add('title', {}, '검사 특징 ' + tuple(query) + '에서 ' + winner.id + ' ' + tuple(winner.xy) + '까지');
    for (const tick of [0, 2, 4, 6, 8]) {
      const [x, y] = point([tick, tick]);
      add('path', { d: 'M' + x + ' 21V205 M42 ' + y + 'H226', class: 'pc-chart-grid' });
      add('text', { x, y: 222, 'text-anchor': 'middle' }, tick);
      add('text', { x: 35, y: y + 4, 'text-anchor': 'end' }, tick);
    }
    add('path', { d: 'M42 21V205H226', class: 'pc-chart-axis' });
    add('text', { x: 42, y: 13, class: 'pc-axis-title' }, '반사 강도');
    add('text', { x: 226, y: 240, 'text-anchor': 'end', class: 'pc-axis-title' }, '윤곽 강도');
    add('line', { x1: qx, y1: qy, x2: nx, y2: ny, class: 'pc-nearest-line' });
    for (const sample of bank) {
      const [x, y] = point(sample.xy);
      const own = sample.id === winner.id;
      add('circle', { cx: x, cy: y, r: own ? 5.8 : 4.2, class: own ? 'pc-nearest-point' : 'pc-normal-point' });
      const right = sample.xy[0] < 4;
      add('text', { x: x + (right ? -7 : 7), y: y - 7, 'text-anchor': right ? 'end' : 'start',
        class: own ? 'pc-nearest-name' : 'pc-normal-name' }, sample.id);
    }
    add('path', { d: 'M' + qx + ' ' + (qy-8) + 'l8 8 -8 8 -8 -8z', class: 'pc-query-point' });
    add('text', { x: qx + (query[0] > 5 ? -10 : 10), y: qy - 10,
      'text-anchor': query[0] > 5 ? 'end' : 'start', class: 'pc-query-name' }, '검사');
    chart.replaceChildren(...nodes);
  }

  for (const lab of document.querySelectorAll('[data-pc-fixture]')) {
    const fixtures = JSON.parse(lab.dataset.pcFixture);
    const { side, target, scenarios } = fixtures;
    const $ = selector => lab.querySelector(selector);
    const mode = $('[data-pc-mode]');
    const extra = $('[data-pc-extra]');
    const cutoffInput = $('[data-pc-cutoff]');
    const imgCells = [...lab.querySelectorAll('.pc-hit button')];
    const heatCells = [...lab.querySelectorAll('.pc-heat button')];
    let selected = target;
    cutoffInput.value = String(fixtures.threshold);

    function render() {
      const scene = mode.value;
      const bank = extra.checked ? [...fixtures.bank, fixtures.extra] : fixtures.bank;
      const patches = fixtures.base.map((xy, i) => i === target ? scenarios[scene].xy : xy);
      const results = evaluate(patches, bank);
      const limit = Number(cutoffInput.value);
      const current = results[selected];
      const xy = patches[selected];
      const key = coord(selected, side);

      $('[data-pc-threshold]').textContent = limit.toFixed(1);
      $('[data-pc-threshold]').setAttribute('for', cutoffInput.id);
      for (const piece of lab.querySelectorAll('[data-part-look]')) {
        piece.toggleAttribute('hidden', piece.dataset.partLook !== scene);
      }
      $('.pc-plate').setAttribute('aria-label', '교육용 금속 부품, C3에 ' + scenarios[scene].label);
      for (const [i, row] of results.entries()) {
        const mark = i === selected;
        const name = coord(i, side);
        const score = row.score.toFixed(2);
        const flagged = candidate(row.score, limit);
        for (const button of [imgCells[i], heatCells[i]]) {
          button.setAttribute('aria-pressed', String(mark));
          button.tabIndex = mark ? 0 : -1;
        }
        imgCells[i].setAttribute('aria-label', '검사 사진 ' + name);
        heatCells[i].setAttribute('aria-label', '이상 지도 ' + name + ', 거리 ' + score + (flagged ? ', 후보' : ''));
        heatCells[i].dataset.level = String(Math.min(5, Math.floor(row.score)));
        heatCells[i].classList.toggle('pc-flag', flagged);
        heatCells[i].querySelector('span').textContent = score;
      }
      drawChart($('[data-pc-chart]'), xy, bank, current.sample);
      const flagLabel = candidate(current.score, limit) ? '이상 후보' : '후보 아님';
      $('[data-pc-summary]').textContent = key + ' · ' + flagLabel;
      $('[data-pc-math]').textContent = '검사 특징 ' + tuple(xy) + ' · 최근접 ' + current.sample.id + ' ' + tuple(current.sample.xy) +
        ' → √((' + current.delta[0] + ')² + (' + current.delta[1] + ')²) = ' + current.score.toFixed(2);
      $('[data-pc-origin]').textContent = '비교 기준: ' + current.sample.source +
        ' · 후보 ' + results.filter(row => candidate(row.score, limit)).length + ' / ' + patches.length + '칸';
    }

    function inGrid(grid, cells) {
      grid.addEventListener('click', event => {
        const button = event.target.closest('[data-pc-patch]');
        if (!button) return;
        selected = Number(button.dataset.pcPatch);
        render();
      });
      grid.addEventListener('keydown', event => {
        const horizontal = { ArrowLeft: -1, ArrowRight: 1 }[event.key] || 0;
        const vertical = { ArrowUp: -1, ArrowDown: 1 }[event.key] || 0;
        if (!horizontal && !vertical) return;
        event.preventDefault();
        const col = Math.max(0, Math.min(side - 1, selected % side + horizontal));
        const row = Math.max(0, Math.min(side - 1, Math.floor(selected / side) + vertical));
        selected = row * side + col;
        render();
        cells[selected].focus();
      });
    }
    inGrid($('.pc-hit'), imgCells);
    inGrid($('.pc-heat'), heatCells);
    mode.addEventListener('change', render);
    extra.addEventListener('change', render);
    cutoffInput.addEventListener('input', render);
    render();
    $('.pc-controls').disabled = false;
  }
}());
