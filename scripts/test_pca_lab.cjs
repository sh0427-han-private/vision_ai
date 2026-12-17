const {test} = require('node:test');
const assert = require('node:assert/strict');
const {fit, project, reconstruct, distance} = require('../assets/pca-lab.js');
const train = [[8,8,3],[2,2,3],[7,3,3],[3,7,3],[5,5,4],[5,5,2]];
const inspection = [8,8,6];
const approx = (a,b) => assert.ok(Math.abs(a-b)<1e-9, a + ' ≠ ' + b);
const vector = (a,b) => { assert.equal(a.length,b.length); a.forEach((x,i)=>approx(x,b[i])); };

test('fit on normal training only, exact covariance, ordered eigenvalues/original-unit residuals', () => {
  const p = fit(train, false);
  vector(p.mean,[5,5,3]);
  p.covariance.forEach((row,i)=>vector(row,[[5.2,2,0],[2,5.2,0],[0,0,.4]][i]));
  vector(p.values,[7.2,3.2,.4]);
  approx(p.ratios[0]+p.ratios[1],26/27);
  vector(project(p, inspection, 3), [3*Math.sqrt(2),0,3]);
  vector(reconstruct(p,project(p,inspection,2)),[8,8,3]);
  approx(distance(inspection,train[0]),3);
  approx(distance(project(p,inspection,2),project(p,train[0],2)),0);
  approx(train.reduce((s,x)=>s+distance(x,reconstruct(p,project(p,x,2)))**2,0),2);
  approx(train.reduce((s,x)=>s+distance(x,reconstruct(p,project(p,x,1)))**2,0),18);
});

test('z-score fitted on the same training set changes order and preserves the held-out direction at k=2', () => {
  const p = fit(train, true);
  vector(p.scale,[Math.sqrt(13/3),Math.sqrt(13/3),Math.sqrt(1/3)]);
  vector(p.values,[108/65,6/5,48/65]);
  approx(p.ratios[0]+p.ratios[1],31/39);
  vector(project(p,inspection,2),[3*Math.sqrt(6/13),3*Math.sqrt(3)]);
  vector(reconstruct(p,project(p,inspection,2)),inspection);
  approx(train.reduce((s,x)=>s+distance(x,reconstruct(p,project(p,x,2)))**2,0),16);
});

test('arbitrary correlated 3-D input produces orthonormal eigenvectors and exact forward/inverse map', () => {
  const points=[[4,1,3],[2,0,-1],[5,8,1],[-4,5,2],[3,4,2],[1,2,9]];
  const p=fit(points);
  const tiny=fit(points.map(row=>row.map(x=>x*1e-10)));
  vector(tiny.ratios,p.ratios);
  for (const [i,u] of p.axes.entries()) {
    vector(p.covariance.map(row=>row.reduce((t,x,j)=>t+x*u[j],0)),u.map(x=>x*p.values[i]));
    for (const [j,v] of p.axes.entries()) approx(u.reduce((t,x,k)=>t+x*v[k],0),i===j?1:0);
  }
  vector(reconstruct(p,project(p,inspection,3)),inspection);
  assert.throws(()=>fit([[1,2,3]]),RangeError);
  const degenerate=fit([[0,0,0],[0,0,0]],true);
  vector(degenerate.ratios,[0,0,0]);
});
