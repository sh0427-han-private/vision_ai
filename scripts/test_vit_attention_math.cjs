'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const core=require('../assets/vit-attention-lab.js');
const fixture=JSON.parse(execFileSync('python3',['scripts/vit_attention_lab.py','--fixture'],{encoding:'utf8'}));
const near=(x,y)=>assert.ok(Math.abs(x-y)<=2e-12,`diff ${x} != ${y}`);
const mapNear=(x,y)=>{assert.equal(x.length,y.length);x.forEach((v,i)=>near(v,y[i]))};

test('fixture is a physical 8×8 pixel plane, row-wise 2×2 patches use every pixel once',()=>{
 assert.equal(fixture.image.length,8);assert.equal(fixture.image[0].length,8);
 let tokens=core.tokensFromImage(fixture);
 assert.equal(tokens.length,16);
 assert.deepEqual(tokens.map(o=>o.id),['A1','B1','C1','D1','A2','B2','C2','D2','A3','B3','C3','D3','A4','B4','C4','D4']);
 assert.deepEqual(tokens[4].pixels,tokens[11].pixels);
 assert.deepEqual(tokens[4].pixels,[.82,.19,.79,.24]);
 assert.deepEqual(tokens[6].pixels,[.83,.66,.64,.28]);
});

test('independent explicit full two-mode 16×16 attention and 16 output vectors agree',()=>{
 for(const usePos of [false,true]){
  const z=[];
  for(let r=0;r<4;r++)for(let c=0;c<4;c++){
   const [[a,b],[d,e]]=fixture.image.slice(r*2,r*2+2).map(x=>x.slice(c*2,c*2+2));
   z.push([(a+b+d+e)/4,(-a+b-d+e)/2+(usePos?.19*(c-1.5):0),(-a-b+d+e)/2+(usePos?.19*(r-1.5):0)]);
  }
  const triples=z.map(([a,b,c])=>({q:[1.65*a-1.15*b+c,.75*a+1.75*b+.6*c],k:[1.4*a-2.15*b+1.45*c,-.65*a+1.7*b+c],v:[a+.5*b-.8*c,.25*a-1.5*b+1.3*c]}));
  for(let q=0;q<16;q++){
   const [x,y]=triples[q].q;
   const logits=triples.map(({k})=>(x*k[0]+y*k[1])/Math.sqrt(2));
   const sum=logits.reduce((n,z)=>n+Math.exp(z),0);
   const w=logits.map(z=>Math.exp(z)/sum);
   const expV=[0,1].map(i=>triples.reduce((n,el,k)=>n+el.v[i]*w[k],0));
   const v=core.attention(fixture,q,usePos);
   mapNear(v.query.q,triples[q].q);mapNear(v.scores,logits);mapNear(v.weights,w);mapNear(v.result,expV);near(v.weights.reduce((a,b)=>a+b),1);
   assert(v.weights.every(a=>a>0&&a<1));
   mapNear(v.tokens[11].v,triples[11].v);
   assert.equal(v.tokens.length,16);
  }
 }
});

test('identical A2 and D3 weight match with position off and differ with genuine encodings on',()=>{
 const off=core.attention(fixture,4,false),on=core.attention(fixture,4,true);
 assert.deepEqual(off.tokens[4].embedding,off.tokens[11].embedding);
 assert.deepEqual(off.tokens[4].k,off.tokens[11].k);
 assert.equal(off.weights[4],off.weights[11]);
 assert.notDeepEqual(on.tokens[4].position,on.tokens[11].position);
 assert(Math.abs(on.weights[4]-on.weights[11])>.01);
 assert(on.result.some((v,i)=>Math.abs(v-off.result[i])>.002));
 const extreme=core.softmax([1800,1801,1799]);
 assert(extreme.every(Number.isFinite));near(extreme.reduce((a,b)=>a+b),1);assert(extreme[1]>extreme[0]&&extreme[0]>extreme[2]);
});
