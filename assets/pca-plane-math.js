'use strict';
(function () {
  const dot = (a,b) => a.reduce((s,v,i)=>s+v*b[i],0);
  const add = (a,b) => a.map((v,i)=>v+b[i]);
  const sub = (a,b) => a.map((v,i)=>v-b[i]);
  const mul = (a,t) => a.map(v=>v*t);
  const cross = (a,b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
  const unit = a => mul(a,1/Math.hypot(...a));
  const projectPoint = (original,projected,t) => add(original,mul(sub(projected,original),t));

  function trainingCloud() {
    const mean=[1.25,-.8,.6], u=[2/3,1/3,2/3], v=[-1/Math.sqrt(5),2/Math.sqrt(5),0], w=cross(u,v);
    const data=[];
    let state=528790;
    const random=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);
    for(let j=0;j<32;j++){
      const a=random()*Math.PI/2, r=Math.sqrt(.06+.94*random());
      const x=4.7*r*Math.cos(a), y=2.7*r*Math.sin(a), z=.06+random()*.29;
      // Eight reflections balance the directions exactly without putting them on a regular grid.
      for(const dx of [-1,1]) for(const dy of [-1,1]) for(const dz of [-1,1])
        data.push(add(mean,add(mul(u,x*dx),add(mul(v,y*dy),mul(w,z*dz)))));
    }
    return data;
  }

  function cameraBasis(right,front) {
    const n=unit(front), h=unit(sub(right,mul(n,dot(n,right))));
    return {right:h,up:cross(n,h),front:n};
  }
  const interpolateCamera=(a,b,t)=>cameraBasis(projectPoint(a.right,b.right,t),projectPoint(a.front,b.front,t));
  function screenCoordinates(point,center,camera){
    const q=sub(point,center);
    return [dot(q,camera.right),dot(q,camera.up),dot(q,camera.front)];
  }

  function makeLesson(pca) {
    const training=trainingCloud(), model=pca.fit(training);
    const [u,v]=model.axes, w=cross(u,v), sin=.5, cos=Math.sqrt(3)/2;
    function describe(a,b,phase) {
      const normal=cross(a,b);
      const error=training.reduce((total,point)=>total+dot(sub(point,model.mean),normal)**2,0);
      return {u:a,v:b,normal,error,phase};
    }
    const optimum=describe(u,v,0);
    // Both options are exactly 30° away, rotated around different in-plane axes.
    const candidates=[describe(sub(mul(u,cos),mul(w,sin)),v,1),
                      describe(u,sub(mul(v,cos),mul(w,sin)),2)];
    const p=add(model.mean,add(mul(u,1.32),mul(v,-.56)));
    function sample(label,height){
      const input=add(p,mul(w,height)), scores=pca.project(model,input,2);
      const restored=pca.reconstruct(model,scores);
      return {label,input,scores,restored,error:Math.hypot(...sub(input,restored))};
    }
    return {training,model,optimum,candidates,
      comparison:[sample('A',.18),sample('B',1.85)],
      projected:training.map(point=>pca.reconstruct(model,pca.project(model,point,2))),
      explained:model.ratios[0]+model.ratios[1],cameraPC:cameraBasis(u,w)};
  }
  const api=Object.freeze({makeLesson,projectPoint,screenCoordinates,cameraBasis,interpolateCamera});
  if(typeof module==='object'&&module.exports) module.exports=api;
  else globalThis[Symbol.for('vision-ai.pca-plane')]=api;
}());
