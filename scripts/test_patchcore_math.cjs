const {test} = require('node:test');
const assert = require('node:assert/strict');
const {nearest, evaluate, candidate} = require('../assets/patchcore-lab.js');
const bank = [
  {id:'N1', xy:[1,1]},
  {id:'N2', xy:[2,1]},
  {id:'N3', xy:[4,1]},
  {id:'N4', xy:[4,2]},
  {id:'N5', xy:[2,3]},
  {id:'N6', xy:[5,2]},
];
test('selected query uses exact global L2, deterministic tie and no PCA', () => {
  const found = nearest([8,6], bank);
  assert.equal(found.sample.id,'N6');
  assert.deepEqual(found.delta,[3,4]);
  assert.equal(found.score,5);
  assert.equal(nearest([2,2],bank).sample.id,'N2'); // tie with N5
  assert.equal(nearest([1,1],bank).score,0);
  assert.throws(()=>nearest([1,1],[]), RangeError);
});
test('bank coverage changes a normal reflected patch without hiding the damage', () => {
  const expanded = [...bank,{id:'N7',xy:[2,7]}];
  const query = [[2,6],[8,6],[1,1]];
  assert.deepEqual(evaluate(query,bank).map(x=>x.score),[3,5,0]);
  assert.deepEqual(evaluate(query,expanded).map(x=>x.score),[1,5,0]);
  assert.equal(candidate(1,2),false);
  assert.equal(candidate(2,2),true);
});
