/* Pure classifiers and exact planar decision geometry; all points are synthetic. */
const EPS = 1e-11;

export function knn(training, point, k, scale) {
  const neighbors = training.map(p => {
    const d2 = ((p.point[0] - point[0]) / scale[0]) ** 2 + ((p.point[1] - point[1]) / scale[1]) ** 2;
    return { ...p, d2, distance: Math.sqrt(d2) };
  }).sort((a, b) => a.d2 - b.d2 || a.id - b.id).slice(0, k);
  const votes = neighbors.reduce((sum, p) => sum + p.label, 0);
  return { neighbors, votes, label: Number(votes > k / 2) };
}

export function logistic(model, point, threshold) {
  const logit = model.bias + model.weights.reduce((s, w, i) => s + w * (point[i] - model.mean[i]) / model.scale[i], 0);
  const score = 1 / (1 + Math.exp(-logit));
  return { logit, score, label: Number(score >= threshold) };
}

function rectangle({x: [left,right], y: [bottom,top]}) {
  return [[left,bottom],[right,bottom],[right,top],[left,top]];
}

function mix(a, b, k) {
  return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
}

// Clip to the closed half-plane a*x + b*y <= c.
function clip(vertices, a, b, c) {
  const side = p => a*p[0] + b*p[1] - c;
  const out = [];
  for (let i = 0; i < vertices.length; i++) {
    const from = vertices[i], to = vertices[(i+1) % vertices.length];
    const f = side(from), t = side(to);
    if (f <= EPS) out.push(from);
    if ((f < -EPS && t > EPS) || (f > EPS && t < -EPS)) out.push(mix(from,to,f/(f-t)));
  }
  return out;
}

function choose(values, k, start = 0, selected = []) {
  if (!k) return [selected];
  return values.slice(start, values.length-k+1).flatMap((value,i) => choose(values,k-1,start+i+1,[...selected,value]));
}

function area(vertices) {
  return vertices.reduce((sum,a,i) => {
    const b = vertices[(i+1) % vertices.length];
    return sum+a[0]*b[1]-a[1]*b[0];
  },0)/2;
}

export function knnCells(training, k, scale, domain) {
  const inverseSquares = scale.map(s => 1 / s ** 2);
  const byId = new Set(training.map(p => p.id));
  if (byId.size !== training.length) throw new Error('Point IDs must be unique');
  const result = [];
  for (const selected of choose(training,k)) {
    const included = new Set(selected.map(p => p.id));
    const remaining = training.filter(p => !included.has(p.id));
    let polygon = rectangle(domain);
    for (const {point: a} of selected) {
      for (const {point: b} of remaining) {
        if (polygon.length < 3) break;
        // A point belongs to this order-k cell iff every selected point
        // is no farther than every point outside the subset.
        const normal = a.map((value,i) => 2*(b[i]-value)*inverseSquares[i]);
        const offset = a.reduce((sum,value,i) => sum+(b[i]**2-value**2)*inverseSquares[i],0);
        polygon = clip(polygon, ...normal, offset);
      }
      if (polygon.length < 3) break;
    }
    if (polygon.length >= 3 && area(polygon) > EPS) {
      result.push({polygon, label: Number(selected.reduce((sum,p) => sum+p.label,0) > k/2)});
    }
  }
  return result;
}

export function logisticRegion(model, threshold, domain) {
  const [a,b] = model.weights.map((w,i) => w/model.scale[i]);
  const c = Math.log(threshold/(1-threshold)) - model.bias + a*model.mean[0] + b*model.mean[1];
  const vertices = rectangle(domain);
  const polygon = clip(vertices,-a,-b,-c);
  const boundary = polygon.filter(p => Math.abs(a*p[0]+b*p[1]-c) < EPS)
    .filter((p,i,all) => !all.slice(0,i).some(q => Math.hypot(p[0]-q[0],p[1]-q[1])<EPS));
  return {polygon,boundary};
}

const choices = { scale3: [true,3], raw3: [false,3], scale1: [true,1] };
const names = ['정상 예측','확인 후보 예측'];
const colors = ['#245a8f','#a45314'];
const fills = ['#e8f2fc','#ffeedc'];
const ink = '#203455';

function chart(domain) {
  const sx = x => 51 + (x-domain.x[0])/(domain.x[1]-domain.x[0])*289;
  const sy = y => 202 - (y-domain.y[0])/(domain.y[1]-domain.y[0])*173;
  const num = n => n.toFixed(3);
  const tx = (x,y,label,anchor='middle') => `<text x="${x}" y="${y}" text-anchor="${anchor}" fill="${ink}" font-size="11.8">${label}</text>`;
  const ln = (x1,y1,x2,y2,stroke,width=1,dash='') => `<line x1="${num(x1)}" y1="${num(y1)}" x2="${num(x2)}" y2="${num(y2)}" stroke="${stroke}" stroke-width="${width}"${dash ? ` stroke-dasharray="${dash}"` : ''}/>`;
  const pair = p => `${num(sx(p[0]))},${num(sy(p[1]))}`;
  const path = polygon => polygon.length ? `M ${polygon.map(pair).join(' L ')} Z` : '';
  let grid = '';
  for (const x of [10,20,30,40,50,60]) grid += ln(sx(x),29,sx(x),202,'#aabacf',.66,'2 4') + tx(sx(x),219,x);
  for (const y of [.1,.2,.3,.4,.5]) grid += ln(51,sy(y),340,sy(y),'#aabacf',.66,'2 4') + tx(44,sy(y)+4,y.toFixed(1),'end');
  grid += `<rect x="51" y="29" width="289" height="173" fill="none" stroke="#8699b3"/>` +
    tx(50,17,'경계 불규칙도 (0–1)','start') + tx(195,239,'밝기 차이 (0–255 단계)');
  function marker(point,label){
    const x=sx(point[0]), y=sy(point[1]);
    if (label === 0) return `<circle cx="${num(x)}" cy="${num(y)}" r="4.8" fill="${colors[0]}" stroke="#fff" stroke-width="1.1"/>`;
    return `<path d="M ${num(x)},${num(y-6)} L ${num(x+5.6)},${num(y+4.5)} L ${num(x-5.6)},${num(y+4.5)} Z" fill="${colors[1]}" stroke="#fff" stroke-width="1.1"/>`;
  }
  return {sx,sy,path,grid,tx,ln,marker};
}

function draw(plot, kind, fixture, probe, classification, territory) {
  const {domain,training}=fixture;
  const c = chart(domain);
  const points = training.map(p => `<g><title>학습 ${p.id}번, ${p.label ? '확인 후보' : '정상'}</title>${c.marker(p.point,p.label)}</g>`).join('');
  const [x,y] = [c.sx(probe.point[0]),c.sy(probe.point[1])];
  const trace = kind === 'knn' ? classification.neighbors.map((p,i) => {
    const px=c.sx(p.point[0]),py=c.sy(p.point[1]);
    const away=px>=x?1:-1;
    return c.ln(x,y,px,py,colors[p.label],1.5,'4 2') +
      `<circle cx="${px.toFixed(3)}" cy="${py.toFixed(3)}" r="8" fill="none" stroke="${colors[p.label]}" stroke-width="1.3"/>` +
      c.tx(px+away*11,py+(i%2?-8:12),`#${p.id}`,away>0?'start':'end');
  }).join('') : '';
  const query = `<circle cx="${x.toFixed(3)}" cy="${y.toFixed(3)}" r="8" fill="white" stroke="${ink}" stroke-width="2.3"/>` +
    c.ln(x-3,y,x+3,y,ink,1.3) + c.ln(x,y-3,x,y+3,ink,1.3);
  plot.innerHTML = `${territory(c)}${c.grid}${trace}${points}${query}`;
  plot.setAttribute('aria-label', `${kind === 'knn' ? '최근접 이웃' : '로지스틱'} 결정 영역. 새 점 ${probe.id} 밝기 차이 ${probe.point[0]}, 경계 불규칙도 ${probe.point[1].toFixed(2)}: ${names[classification.label]}.`);
}

function bind() {
  const root = document.querySelector('[data-classical-lab]');
  const stored = document.querySelector('#classical-ml-fixture');
  if (!root || !stored) return;
  const fixture = JSON.parse(stored.textContent);
  const {training, probes, model, domain} = fixture;
  const $ = sel => root.querySelector(sel);
  const cached = new Map();
  const summary = $('[data-ml-summary]');
  function render() {
    const pointId = $('[data-ml-probe]').value;
    const probe = probes.find(sample => sample.id===pointId) ?? probes[0];
    const choice = $('[data-ml-mode]').value;
    const [scaled,k] = choices[choice] ?? choices.scale3;
    const scale = scaled ? model.scale : [1,1];
    const threshold = Number($('[data-ml-threshold]').value);
    const nearest = knn(training,probe.point,k,scale);
    const linear = logistic(model,probe.point,threshold);
    if (!cached.has(choice)) cached.set(choice,knnCells(training,k,scale,domain));
    draw($('[data-ml-knn-svg]'),'knn',fixture,probe,nearest,c => {
      const cells = cached.get(choice);
      return [0,1].map(label => `<path fill="${fills[label]}" d="${cells.filter(cell=>cell.label===label).map(cell=>c.path(cell.polygon)).join(' ')}"/>`).join('');
    });
    draw($('[data-ml-logistic-svg]'),'logistic',fixture,probe,linear,c => {
      const {polygon,boundary} = logisticRegion(model,threshold,domain);
      let figure = `<rect x="51" y="29" width="289" height="173" fill="${fills[0]}"/><path d="${c.path(polygon)}" fill="${fills[1]}"/>`;
      if (boundary.length===2) figure+=c.ln(c.sx(boundary[0][0]),c.sy(boundary[0][1]),c.sx(boundary[1][0]),c.sy(boundary[1][1]),ink,1.8);
      return figure;
    });
    const vote = $('[data-ml-vote]');
    vote.textContent = `${names[nearest.label]} · 정상 ${k-nearest.votes}표 / 후보 ${nearest.votes}표`;
    vote.dataset.label = String(nearest.label);
    const logResult = $('[data-ml-logit]');
    logResult.textContent = `${names[linear.label]} · z ${linear.logit.toFixed(4)}, σ(z) ${linear.score.toFixed(4)} / 기준 ${threshold.toFixed(2)}`;
    logResult.dataset.label = String(linear.label);
    logResult.dataset.score = String(linear.score);
    const details = $('[data-ml-neighbors]');
    details.replaceChildren(...nearest.neighbors.map(p => {
      const row = document.createElement('li');
      row.textContent = `#${p.id} · ${p.label ? '확인 후보' : '정상'} · 거리 ${p.distance.toFixed(4)}`;
      return row;
    }));
    $('[data-ml-point-text]').textContent = `두 그래프가 같은 새 점 ${probe.id} (${probe.point[0]}, ${probe.point[1].toFixed(2)})을 봅니다.`;
    summary.textContent = `${probe.id}: k-NN ${names[nearest.label]}, 로지스틱 ${names[linear.label]}.`;
  }
  root.querySelectorAll('select').forEach(select => select.addEventListener('change',render));
  render();
}

if (typeof document !== 'undefined') bind();
