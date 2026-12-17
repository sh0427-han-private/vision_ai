'use strict';

document.addEventListener('DOMContentLoaded',() => {
  const math=globalThis[Symbol.for('vision-ai.pca-plane')], pca=globalThis[Symbol.for('vision-ai.pca-math')];
  const lab=document.querySelector('#pca-plane');
  if(!lab||!math||!pca) return;
  const data=math.makeLesson(pca);
  const {training,projected,model,optimum,candidates,comparison,cameraPC}=data;
  const $=s=>lab.querySelector(s), canvas=$('[data-plane-canvas]');
  const ctx=canvas.getContext('2d');
  if(!ctx) return;
  const origin=model.mean, reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const prev=$('[data-plane-prev]'),next=$('[data-plane-next]'),pause=$('[data-plane-pause]'),replay=$('[data-plane-replay]');
  const title=$('[data-plane-title]'),count=$('[data-plane-count]'),legend=$('[data-plane-legend]'),result=$('[data-plane-readout]');
  const candBox=$('[data-plane-candidates]'),candButtons=[...candBox.querySelectorAll('button')],orbit=$('[data-plane-orbit]');
  const dots=[...lab.querySelectorAll('.plane-steps li')], turnButtons=[...orbit.querySelectorAll('button')];
  const add=(a,b)=>a.map((v,i)=>v+b[i]), mul=(a,s)=>a.map(v=>v*s);
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), rad=x=>x*Math.PI/180;
  const mix=(a,b,t)=>a+(b-a)*t, lerp=math.projectPoint;
  const fixed=(x,d=2)=>x.toFixed(d).replace(/^-/,'−');
  const settled=['3D에 흩어진 학습점 256개','같은 30°, 다른 평면','학습점에 가장 잘 맞는 PCA 평면','각 점을 평면에 직각으로 내리기','평면을 정면에서 보면 2D 좌표'];
  const explanatory=[
    '한 점은 특징값 세 개를 뜻합니다. 밝고 어두운 차이는 이 그림의 깊이이며, 점의 등급이 아닙니다.',
    '두 후보 모두 십자로 표시한 학습 평균을 지납니다. 최적 평면에서 똑같이 30° 기울였지만 회전축이 다릅니다. 같은 256개 점에서 평면까지의 수직거리를 제곱한 뒤 모두 더해 비교합니다.',
    '가장 넓게 퍼진 두 방향 PC1·PC2가 평면을 만듭니다. 평균을 지나는 평면 중 수직거리 제곱합이 가장 작습니다. 표의 후보 두 장만 대조한 것이 아니라 학습 공분산에서 최적 평면을 계산했습니다.',
    '평면이 점구름을 잘라 내는 것이 아닙니다. 학습점과 비교점이 평면까지 직각으로 이동합니다. 일부 학습점과 A·B의 이동 경로를 선으로 남겼습니다. A·B는 평면을 맞추는 데 쓰지 않았습니다.',
    '평면 위의 위치는 바뀌지 않고 보는 각도만 달라집니다. 2D에서 비교점 A와 B가 한 자리에 겹칩니다. 학습 분산을 대부분 남겨도 검사에 중요한 차이를 버릴 수 있습니다.',
  ];
  const keys=[
    '파란 점: 학습점 · 십자: 학습 평균 · X/Y/Z 특징의 단위 스케일은 동일',
    '주황 평면: 비교 후보 · 점선: 직각거리 일부 · 십자: 학습 평균',
    '청록 평면: PC1·PC2 · 점선: 직각거리 일부 · 십자: 학습 평균',
    '원 A와 마름모 B: 학습 제외 · 주황 선: B가 평면으로 이동한 수직 경로',
    'PC1·PC2 좌표: A와 B가 같은 점으로 겹침 · 원래 수직거리의 차이는 2D에 없음',
  ];
  const elapsedLimit=[1050,840,920,2200,1450];
  let step=0, variant=0, turn=0, mode='still', frame=0, motion=null, intent=0;
  let wide=0,high=0,advanceAfterProjection=false,projectionView=null;

  function orbitPose(yaw,elev) {
    const y=rad(yaw), e=rad(elev);
    return math.cameraBasis([-Math.sin(y),Math.cos(y),0],[Math.cos(y)*Math.cos(e),Math.sin(y)*Math.cos(e),Math.sin(e)]);
  }
  function preset(n,firstAngle=false) {
    const camera=n===4?cameraPC:orbitPose((firstAngle?-45:[-31,-39,-43,-43][n])+turn,firstAngle?-10:[-18,-20,-15,-15][n]);
    const plane=n===1?candidates[variant]:optimum;
    return {camera,pu:plane.u,pv:plane.v, plane:n===0?0:1, lines:n===0||n===4?0:1, paired:n>=3?1:0,
      projection:n>=3?1:0, flat:n===4?1:0, color:n===1?0:1};
  }
  const raw=preset(0,true);
  let pose=raw;

  function blend(a,b,t) {
    const basis=math.cameraBasis(lerp(a.pu,b.pu,t),lerp(cross(a.pu,a.pv),cross(b.pu,b.pv),t));
    const pairBlend=a.paired<b.paired?clamp(.54+t*8):clamp(t*4);
    return {camera:a.camera===b.camera?a.camera:math.interpolateCamera(a.camera,b.camera,t),pu:basis.right,pv:basis.up,
      plane:mix(a.plane,b.plane,t),lines:mix(a.lines,b.lines,t),paired:mix(a.paired,b.paired,pairBlend),
      projection:mix(a.projection,b.projection,t),flat:mix(a.flat,b.flat,t),color:mix(a.color,b.color,t)};
  }

  function begin(to,duration,start=pose) {
    ++intent;
    cancelAnimationFrame(frame);
    if(reduced.matches) {
      motion=null;mode='still';pose=to;draw();buttonState();finishAdvance();return;
    }
    motion={start,to,duration,t0:null,used:0};
    pose=start;mode='moving';draw();buttonState();
    frame=requestAnimationFrame(tick);
  }
  function tick(t) {
    if(mode!=='moving'||!motion) return;
    if(motion.t0===null) motion.t0=t-motion.used;
    motion.used=Math.min(motion.duration,t-motion.t0);
    const x=clamp(motion.used/motion.duration);
    const ease=x*x*(3-2*x);
    pose=x===1?motion.to:blend(motion.start,motion.to,ease);
    if(x===1){mode='still';motion=null;}
    draw();
    if(mode==='moving')frame=requestAnimationFrame(tick);else {buttonState();finishAdvance();}
  }
  function buttonState() {
    lab.dataset.planeMotion=mode;
    lab.dataset.planeAdvance=advanceAfterProjection?'queued':'idle';
    next.disabled=step===4||advanceAfterProjection;
    next.textContent=advanceAfterProjection?'투영 후 →':'다음 →';
    next.setAttribute('aria-label',advanceAfterProjection?'투영 뒤 다음 단계로 이동 예정':'다음 단계');
    turnButtons.forEach(b=>b.disabled=step===3&&mode!=='still');
    pause.disabled=mode==='still'||reduced.matches;
    pause.textContent=mode==='paused'?'이어 보기':'잠깐 멈춤';
    replay.disabled=reduced.matches;
  }
  function finishAdvance(){
    if(!advanceAfterProjection||step!==3||mode!=='still'||pose.projection!==1)return;
    const request=intent;
    // Render the completed projection for a frame before starting any rotation.
    requestAnimationFrame(()=>{
      if(advanceAfterProjection&&intent===request&&step===3&&mode==='still')move(4);
    });
  }
  function move(n){
    if(n<0||n>4||n===step) return;
    if(n===4&&step===3&&(pose.projection!==1||mode!=='still')){
      advanceAfterProjection=true;
      if(mode==='paused'&&motion){mode='moving';motion.t0=null;frame=requestAnimationFrame(tick);}
      buttonState();return;
    }
    const old=step, goingBack=n<old;
    advanceAfterProjection=false;
    if(old===3&&n===4)projectionView=pose.camera;
    if(old===2&&n===3)projectionView=pose.camera;
    if(!((old>=2&&n>=2)))turn=0;
    step=n;say();
    let to=preset(step);
    if(step===3&&projectionView)to={...to,camera:projectionView};
    if(old===3&&step===2)to={...to,camera:pose.camera};
    const duration=goingBack&&(step===2||step===3)?1520:elapsedLimit[step];
    begin(to,duration);
  }
  function say(){
    lab.dataset.planeStep=String(step+1);
    lab.dataset.planeCandidate=String(variant);
    prev.disabled=step===0;next.disabled=step===4;
    title.textContent=settled[step];count.textContent='0'+(step+1)+' / 05';legend.textContent=keys[step];
    canvas.setAttribute('aria-label',settled[step]);
    candBox.hidden=step!==1;orbit.hidden=step===4;
    dots.forEach((li,i)=>i===step?li.setAttribute('aria-current','step'):li.removeAttribute('aria-current'));
    candButtons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===variant)));
    result.replaceChildren();
    function p(text,cls){
      const el=document.createElement('p');el.textContent=text;if(cls)el.className=cls;result.append(el);return el;
    }
    p(explanatory[step]);
    const rawDistance=Math.hypot(...comparison[0].input.map((x,i)=>x-comparison[1].input[i]));
    const pcDistance=Math.hypot(...comparison[0].scores.map((x,i)=>x-comparison[1].scores[i]));
    function chips(labels,active=-1){
      const row=p('','plane-values');
      labels.forEach((text,i)=>{const ch=document.createElement('span');ch.textContent=text;if(i===active)ch.dataset.active='';row.append(ch);});
    }
    if(step===1)chips(candidates.map(({error},i)=>'후보 '+(i?'B':'A')+' · 총 제곱오차 '+fixed(error)),variant);
    if(step===2)chips(['최적 평면 · 총 제곱오차 '+fixed(optimum.error),'학습 분산 보존 '+fixed(data.explained*100)+'%'],0);
    if(step===3)chips(comparison.map(r=>r.label+'의 수직거리 '+fixed(r.error)));
    if(step===4)chips(['원래 3D 거리 '+fixed(rawDistance),'평면 위 거리 '+fixed(pcDistance),'같은 PC 좌표 ('+comparison[0].scores.map(x=>fixed(x)).join(', ')+')'],1);
  }

  function draw() {
    lab.dataset.planeMotion=mode;
    lab.dataset.planeProjection=pose.projection.toFixed(3);
    lab.dataset.planeFlat=pose.flat.toFixed(3);
    lab.dataset.planeView=pose.camera.front.map(x=>x.toFixed(8)).join(',');
    if(!wide||!high)return;
    const cam=pose.camera, pixel=Math.min(wide/11.7,high/11.4);
    const map=point=>{
      const [x,y,z]=math.screenCoordinates(point,origin,cam);
      return [wide*.5+x*pixel,high*.51-y*pixel,z];
    };
    const uv=(x,y)=>add(origin,add(mul(pose.pu,x),mul(pose.pv,y)));
    const at=(ax,s)=>add(origin,mul(ax,s));
    const line=(a,b,rgba,width=1,dash=[])=>{
      ctx.strokeStyle=rgba;ctx.lineWidth=width;ctx.setLineDash(dash);ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke();ctx.setLineDash([]);
    };
    const label=(str,a,color='#375577',ox=0,oy=0)=>{
      ctx.font='700 '+(wide<440?11:13)+'px system-ui';ctx.textBaseline='middle';
      const w=ctx.measureText(str).width,x=clamp(a[0]+ox,8,wide-w-8),y=clamp(a[1]+oy,10,high-10);
      ctx.lineWidth=3;ctx.strokeStyle='#f7fbff';ctx.strokeText(str,x,y);ctx.fillStyle=color;ctx.fillText(str,x,y);
    };
    function point(x,y,r,color,mark='dot',border=''){
      ctx.beginPath();
      if(mark==='diamond'){ctx.moveTo(x,y-r);ctx.lineTo(x+r,y);ctx.lineTo(x,y+r);ctx.lineTo(x-r,y);ctx.closePath();}
      else ctx.arc(x,y,r,0,2*Math.PI);
      if(color){ctx.fillStyle=color;ctx.fill();}
      if(border){ctx.strokeStyle=border;ctx.lineWidth=1.35;ctx.stroke();}
    }
    const g=ctx.createRadialGradient(wide*.46,high*.46,10,wide*.48,high*.48,Math.max(wide,high)*.66);
    g.addColorStop(0,'#fbfdff');g.addColorStop(1,'#e0ecfa');
    ctx.fillStyle=g;ctx.fillRect(0,0,wide,high);
    const t=pose.flat;
    if(t<1){
      const oo=map(origin);
      const world=[[1,0,0],[0,1,0],[0,0,1]];
      ctx.globalAlpha=1-t;
      const floor=-2.45;
      const floorAt=(x,y)=>map(add(origin,[x,y,floor]));
      for (let i=-4;i<=4;i++){
        line(floorAt(i,-4),floorAt(i,4),'#8aaacc31');
        line(floorAt(-4,i),floorAt(4,i),'#8aaacc31');
      }
      world.forEach((v,i)=>{
        const tip=map(at(v,4.1)),tipNeg=map(at(v,-3.9));
        line(tipNeg,oo,'#7795b77b',1,[4,4]);line(oo,tip,'#4c6e97a6',1.25);
        label(['X','Y','Z'][i],tip,'#3c6189',3,i===2?-9:3);
      });
      ctx.globalAlpha=1;
    }
    if(pose.plane>.002) {
      const corners=[uv(-5.1,-3),uv(5.1,-3),uv(5.1,3),uv(-5.1,3)].map(map);
      const rgb=[mix(180,25,pose.color),mix(97,134,pose.color),mix(36,135,pose.color)].map(Math.round).join(',');
      ctx.globalAlpha=pose.plane;
      ctx.beginPath();ctx.moveTo(corners[0][0],corners[0][1]);corners.slice(1).forEach(q=>ctx.lineTo(q[0],q[1]));ctx.closePath();
      ctx.fillStyle='rgba('+rgb+',.11)';ctx.fill();
      ctx.strokeStyle='rgba('+rgb+',.70)';ctx.lineWidth=1.6;ctx.stroke();
      for(let i=-5;i<=5;i++) line(map(uv(i,-3)),map(uv(i,3)),'rgba('+rgb+',.20)');
      for(let i=-3;i<=3;i++) line(map(uv(-5.1,i)),map(uv(5.1,i)),'rgba('+rgb+',.20)');
      if(pose.color>.98){
        line(map(uv(-5.25,0)),map(uv(5.3,0)),'#1c777c98',1.35);
        line(map(uv(0,-3.15)),map(uv(0,3.22)),'#1c777c98',1.35);
        label('PC1',map(uv(5.25,0)),'#1b686e',5,0);label('PC2',map(uv(0,3.17)),'#1b686e',5,-9);
        if(t>.60) {
          ctx.globalAlpha=clamp((t-.60)/.4);
          for(let i=-4;i<=4;i+=2) label(String(i),map(uv(i,0)),'#2f657c',5,12);
          for(let i=-2;i<=2;i+=2) if(i)label(String(i),map(uv(0,i)),'#2f657c',5,12);
        }
      }
      ctx.globalAlpha=1;
    }
    if(pose.lines>.006){
      const qa=pose.pu,qb=pose.pv;
      const centeredOnPlane=x=>{
        const v=x.map((n,i)=>n-origin[i]);
        const ax=v.reduce((s,n,i)=>s+n*qa[i],0),by=v.reduce((s,n,i)=>s+n*qb[i],0);
        return uv(ax,by);
      };
      ctx.globalAlpha=pose.lines*.72;
      for(let i=4;i<training.length;i+=9)line(map(training[i]),map(centeredOnPlane(training[i])),'#487185c2',.75,[2.5,2]);
      ctx.globalAlpha=1;
    }
    const radius=wide<440?2.15:2.65;
    const scene=training.map((x,i)=>map(lerp(x,projected[i],pose.projection))).sort((a,b)=>a[2]-b[2]);
    for(const [x,y,z] of scene){
      const depth=clamp(.5+z/9), r=radius*(.76+.32*depth);
      point(x,y,r,'rgba(43,92,169,'+(t>.95?.65:.43+depth*.39)+')');
    }
    const mean=map(origin);
    line([mean[0]-5,mean[1]],[mean[0]+5,mean[1]],'#233f669d',1.45);
    line([mean[0],mean[1]-5],[mean[0],mean[1]+5],'#233f669d',1.45);
    if(t<.5)label('평균',mean,'#365573',8,11);
    if(pose.paired>.005){
      ctx.globalAlpha=pose.paired;
      const ac=map(lerp(comparison[0].input,comparison[0].restored,pose.projection));
      const bc=map(lerp(comparison[1].input,comparison[1].restored,pose.projection));
      if(t<.999){
        ctx.globalAlpha=pose.paired*(1-t);
        const bs=map(comparison[1].input),be=map(comparison[1].restored);
        const bsA=map(comparison[0].input);
        const rightA=map(add(comparison[1].restored,mul(optimum.v,.21)));
        const rightB=map(add(add(comparison[1].restored,mul(optimum.v,.21)),mul(optimum.normal,.21)));
        const rightC=map(add(comparison[1].restored,mul(optimum.normal,.21)));
        line(bsA,be,'#217861',1.6);
        line(bs,be,'#a04d17e1',2.25,[4,3]);
        line(rightA,rightB,'#883f17',1.3);line(rightB,rightC,'#883f17',1.3);
        point(bs[0],bs[1],7,'rgba(252,242,218,.80)','diamond','#a04d17e1');
        label('B 원래 위치',bs,'#8a3d19',11,-10);
        ctx.globalAlpha=pose.paired;
      }
      if(pose.projection<.9999){
        point(ac[0],ac[1],6,'#e9fbf1','dot','#147159');label('A',ac,'#12684d',8,11);
        point(bc[0],bc[1],7.2,'#d16b2a','diamond','#8d471d');label('B',bc,'#843916',-15,9);
      }else{
        point(ac[0],ac[1],10.1,'#edfff6','dot','#176f5b');
        point(bc[0],bc[1],6.5,'#cd6b2c','diamond','#8d471d');
        label('A와 B',bc,'#1a5f62',13,0);
      }
      ctx.globalAlpha=1;
    }
  }

  function resize() {
    const bounds=canvas.getBoundingClientRect(),scale=Math.min(2,devicePixelRatio||1);
    if(!bounds.width||!bounds.height)return;
    wide=bounds.width;high=bounds.height;
    const w=Math.round(wide*scale),h=Math.round(high*scale);
    if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
    ctx.setTransform(w/wide,0,0,h/high,0,0);draw();
  }

  prev.addEventListener('click',()=>move(step-1));
  next.addEventListener('click',()=>move(step+1));
  canvas.addEventListener('keydown',e=>{
    if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight')return;
    e.preventDefault();move(step+(e.key==='ArrowRight'?1:-1));
  });
  lab.addEventListener('keydown',e=>{
    if(e.target===canvas||!e.target.matches('button[data-plane-next], button[data-plane-prev]'))return;
    if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight')return;
    e.preventDefault();move(step+(e.key==='ArrowRight'?1:-1));
  });
  pause.addEventListener('click',()=>{
    if(mode==='moving'){cancelAnimationFrame(frame);mode='paused';}
    else if(mode==='paused'&&motion){mode='moving';motion.t0=null;frame=requestAnimationFrame(tick);}
    buttonState();
  });
  replay.addEventListener('click',()=>{
    advanceAfterProjection=false;
    if(step===3){
      projectionView=pose.camera;
      const target={...preset(3),camera:projectionView};
      begin(target,elapsedLimit[3],{...target,projection:0});
    }else if(step===4){
      begin(preset(4),elapsedLimit[4],{...preset(3),camera:projectionView||preset(3).camera});
    }else begin(preset(step),elapsedLimit[step],step===0?raw:preset(step-1));
  });
  candButtons.forEach((b,i)=>b.addEventListener('click',()=>{if(i===variant)return;variant=i;say();begin(preset(step),690);}));
  turnButtons.forEach(b=>b.addEventListener('click',()=>{
    turn=clamp(turn+Number(b.dataset.planeTurn)*12,-30,30);begin(preset(step),550);
  }));
  reduced.addEventListener('change',()=>{
    if(reduced.matches&&motion){cancelAnimationFrame(frame);pose=motion.to;motion=null;mode='still';draw();}
    buttonState();finishAdvance();
  });
  say();buttonState();$('[data-plane-interactive]').disabled=false;
  lab.dataset.planeReady='true';resize();
  new ResizeObserver(resize).observe(canvas);
  // The first scene makes one orbit on entry; it never switches teaching stages on its own.
  if(reduced.matches)begin(preset(0),0);
  else{
    const seen=new IntersectionObserver(entries=>{
      if(!entries.some(entry=>entry.isIntersecting))return;
      seen.disconnect();
      if(intent===0&&step===0){
        window.setTimeout(()=>{if(intent===0&&step===0)begin(preset(0),elapsedLimit[0]);},120);
      }
    },{threshold:.14});
    seen.observe(canvas);
  }
});
