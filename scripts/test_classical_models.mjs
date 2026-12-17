import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import test from 'node:test';
import { knn, logistic, knnCells, logisticRegion } from '../assets/classical-ml/lab.mjs';

const fixture = JSON.parse(readFileSync(new URL('../assets/classical-ml/fixture.json', import.meta.url)));
const { training, probes, model, domain } = fixture;
const q = probes[0].point;
const constantsClose = (actual, expected, tolerance = 1e-9) => assert.ok(Math.abs(actual-expected)<tolerance, String(actual));

test('same new probe changes vote only when the distance scale or k changes', () => {
    assert.equal(training.length, 12);
    assert.equal(training.filter(p => p.label === 1).length, 6);
    assert.ok(probes.every(p => !training.some(t => t.point.join() === p.point.join())));
    const byScale = knn(training, q, 3, model.scale);
    assert.deepEqual(byScale.neighbors.map(p => p.id), [7, 6, 2]);
    assert.equal(byScale.votes, 1);
    assert.equal(byScale.label, 0);
    constantsClose(byScale.neighbors[0].distance, .4425432133848145);
    const raw = knn(training, q, 3, [1,1]);
    assert.deepEqual(raw.neighbors.map(p => p.id), [7, 6, 8]);
    assert.equal(raw.label, 1);
    assert.equal(knn(training, q, 1, model.scale).label, 1);
});

test('exact ties have a documented stable ordering by ID', () => {
    const symmetrical = [{id: 2, point: [1,0], label: 1},{id: 1, point: [-1,0], label: 0}];
    assert.equal(knn(symmetrical,[0,0],1,[1,1]).neighbors[0].id, 1);
});

test('moving threshold changes decision and geometry but leaves fitted score unchanged', () => {
    const defaultPoint = logistic(model, q, .5);
    constantsClose(defaultPoint.logit,.13777135704633897);
    constantsClose(defaultPoint.score,.5343884626628163);
    assert.equal(defaultPoint.label,1);
    const strict = logistic(model,q,.65);
    assert.equal(strict.label,0);
    assert.equal(strict.logit,defaultPoint.logit);
    assert.equal(strict.score,defaultPoint.score);
    for (const threshold of [.35,.50,.65]) {
        const region = logisticRegion(model, threshold, domain);
        assert.ok(region.polygon.length>=3);
        assert.equal(region.boundary.length,2);
        for(const p of region.boundary){
            assert.ok(p[0]>=domain.x[0] && p[0]<=domain.x[1] && p[1]>=domain.y[0] && p[1]<=domain.y[1]);
            constantsClose(logistic(model,p,threshold).score,threshold);
        }
    }
});

function contains(polygon, q) {
    const cross = (a,b) => (b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0]);
    return polygon.every((a,i)=>cross(a,polygon[(i+1)%polygon.length])>=-1e-9);
}

test('computed order-k cells tile the domain and match direct votes, without an arbitrary grid', () => {
    for (const [k, scale] of [[3, model.scale],[3,[1,1]],[1,model.scale]]) {
        const regions=knnCells(training,k,scale,domain);
        assert.ok(regions.length>3);
        assert.equal(regions.every(cell => cell.polygon.length>=3),true);
        let area=0;
        for (const {polygon} of regions) {
            area+=polygon.reduce((sum,a,i) => {
                const b=polygon[(i+1)%polygon.length];
                return sum+a[0]*b[1]-a[1]*b[0];
            },0)/2;
        }
        constantsClose(area,30,1e-8);
        for (let x=5.371;x<65;x+=1.29) for(let y=.05319;y<.55;y+=.01691){
            const point=[x,y];
            const hit=regions.filter(c=>contains(c.polygon,point));
            assert.equal(hit.length,1,`domain sample ${point} in ${hit.length} cells`);
            assert.equal(hit[0].label, knn(training,point,k,scale).label);
        }
    }
});
