'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const pca = require('../assets/pca-lab.js');
const plane = require('../assets/pca-plane-math.js');

const dot = (x,y) => x.reduce((s,v,i) => s + v*y[i],0);
const diff = (x,y) => x.map((v,i) => v-y[i]);
const near = (a,b,n=2e-10) => assert.ok(Math.abs(a-b) < n,`${a} != ${b}`);
const nearVec = (a,b) => a.forEach((x,i)=>near(x,b[i]));

test('the affine training cloud has a learned tilted PCA plane with the least orthogonal SSE',() => {
  const plain = plane.makeLesson(pca);
  assert.equal(plain.training.length,256);
  assert.equal(new Set(plain.training.map(p=>p.join())).size,256);
  nearVec(plain.model.mean,[1.25,-.8,.6]);
  const n = [-4,-2,5].map(x=>x/(3*Math.sqrt(5)));
  near(Math.abs(dot(n,plain.optimum.normal)),1);
  const costs = [plain.optimum,...plain.candidates].map(p => {
    near(Math.hypot(...p.normal),1);
    const expected = plain.training.reduce((s,x)=>s+dot(diff(x,plain.model.mean),p.normal)**2,0);
    near(p.error,expected);
    return p.error;
  });
  assert.ok(costs[0]<costs[1] && costs[0]<costs[2] && costs[1]>costs[2]);
  near(costs[0],(plain.training.length-1)*plain.model.values[2]);
  for (const candidate of plain.candidates) near(dot(candidate.normal,plain.optimum.normal),Math.sqrt(3)/2);
  assert.ok(plain.explained > .97 && plain.explained < 1);
});

test('unseen A and B differ only perpendicular to plane and actually disappear into the same PC point', () => {
  const lesson=plane.makeLesson(pca);
  const [A,B] = lesson.comparison;
  for(const row of [A,B]){
    assert.ok(!lesson.training.some(v=>JSON.stringify(v)===JSON.stringify(row.input)));
    nearVec(row.scores,pca.project(lesson.model,row.input,2));
    nearVec(pca.reconstruct(lesson.model,row.scores),row.restored);
    const e=diff(row.input,row.restored);
    for(const axis of lesson.model.axes.slice(0,2)) near(dot(e,axis),0);
  }
  near(Math.hypot(...diff(A.input,B.input)),1.67);
  near(A.error,.18); near(B.error,1.85);
  nearVec(A.scores,B.scores); nearVec(A.restored,B.restored);
  const half=plane.projectPoint(B.input,B.restored,.5);
  near(Math.hypot(...diff(half,B.restored)), .925);
  nearVec(plane.projectPoint(B.input,B.restored,0),B.input);
  nearVec(plane.projectPoint(B.input,B.restored,1),B.restored);
});

test('a true planar camera uses PC coordinates and all intermediate viewing bases remain orthogonal', () => {
  const lesson=plane.makeLesson(pca);
  const basis=lesson.cameraPC;
  const B=lesson.comparison[1];
  nearVec(plane.screenCoordinates(B.restored,lesson.model.mean,basis).slice(0,2),B.scores);
  const view=plane.cameraBasis([.65,-.7,.15],[.47,.45,.75]);
  const between=plane.interpolateCamera(view,basis,.53);
  for(const axis of [between.right,between.up,between.front]) near(Math.hypot(...axis),1);
  near(dot(between.right,between.front),0);
  near(dot(between.up,between.front),0);
  near(dot(between.up,between.right),0);
  assert.ok(Math.abs(dot(view.front,basis.front))<.999);
});
