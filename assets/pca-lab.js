'use strict';

(function () {
  const dot = (a,b) => a.reduce((sum,x,i)=>sum+x*b[i],0);
  const distance = (a,b) => Math.hypot(...a.map((x,i)=>x-b[i]));
  const identity = () => [[1,0,0],[0,1,0],[0,0,1]];

  // Symmetric 3×3 Jacobi diagonalization. V stores eigenvectors in columns.
  function eigen(cov) {
    const A = cov.map(row=>row.slice()), V = identity();
    for (let iteration=0; iteration<48; iteration++) {
      const [p,q] = [[0,1],[0,2],[1,2]].reduce((best,pair)=>
        Math.abs(A[pair[0]][pair[1]]) > Math.abs(A[best[0]][best[1]]) ? pair : best);
      const apq=A[p][q], app=A[p][p], aqq=A[q][q];
      const size=Math.max(Math.abs(apq), ...A.map((row,i)=>Math.abs(row[i])));
      if (!size || Math.abs(apq)<1e-14*size) break;
      const theta=.5*Math.atan2(2*apq,aqq-app), c=Math.cos(theta), s=Math.sin(theta);
      for (let i=0;i<3;i++) {
        if (i!==p && i!==q) {
          const x=A[i][p], y=A[i][q];
          A[i][p]=A[p][i]=c*x-s*y;
          A[i][q]=A[q][i]=s*x+c*y;
        }
        const x=V[i][p], y=V[i][q];
        V[i][p]=c*x-s*y; V[i][q]=s*x+c*y;
      }
      A[p][p]=c*c*app-2*c*s*apq+s*s*aqq;
      A[q][q]=s*s*app+2*c*s*apq+c*c*aqq;
      A[p][q]=A[q][p]=0;
    }
    const order=[0,1,2].sort((i,j)=>A[j][j]-A[i][i]||i-j);
    return {
      values:order.map(i=>Math.max(0,A[i][i])),
      axes:order.map(i=>{
        const v=V.map(row=>row[i]);
        // The sign is arbitrary; make the displayed direction deterministic.
        return v.find(x=>Math.abs(x)>1e-12)<0 ? v.map(x=>-x) : v;
      }),
    };
  }

  function fit(training, standardized=false) {
    if (training.length<2 || training.some(x=>x.length!==3 || !x.every(Number.isFinite))) {
      throw new RangeError('PCA needs at least two finite vectors with three features.');
    }
    const n=training.length;
    const mean=[0,1,2].map(i=>training.reduce((sum,row)=>sum+row[i],0)/n);
    const centered=training.map(row=>row.map((x,i)=>x-mean[i]));
    // StandardScaler uses population standard deviation of the fit data.
    const scale=mean.map((_,i)=>standardized ? Math.sqrt(centered.reduce((sum,row)=>sum+row[i]**2,0)/n)||1 : 1);
    const z=centered.map(row=>row.map((x,i)=>x/scale[i]));
    const covariance=mean.map((_,i)=>mean.map((_,j)=>z.reduce((sum,row)=>sum+row[i]*row[j],0)/(n-1)));
    const {values,axes}=eigen(covariance);
    const denominator=values.reduce((sum,value)=>sum+value,0);
    return {mean,scale,covariance,values,axes,ratios:values.map(x=>denominator ? x/denominator : 0)};
  }

  function project(p, x, k) {
    const z=x.map((value,i)=>(value-p.mean[i])/p.scale[i]);
    return p.axes.slice(0,k).map(u=>dot(z,u));
  }

  function reconstruct(p, scores) {
    return p.mean.map((value,i)=>value+p.scale[i]*scores.reduce((sum,s,j)=>sum+s*p.axes[j][i],0));
  }

  const pcaMath=Object.freeze({fit,project,reconstruct,distance});
  if (typeof module === 'object' && module.exports) module.exports=pcaMath;
  if (typeof document === 'undefined') return;
  globalThis[Symbol.for('vision-ai.pca-math')]=pcaMath;

  const fmt=(x,d=2)=>(Math.abs(x) < .5*10**(-d) ? 0 : x).toFixed(d);
  const tuple=(x,d=2)=>'('+x.map(v=>fmt(v,d)).join(', ')+')';
  const svgNS='http://www.w3.org/2000/svg';
  function draw(svg, rows, axis, mode, title) {
    const children=[], k=axis.length;
    const range=Math.ceil(Math.max(1,...rows.flatMap(r=>r.xy.map(Math.abs))));
    const set=(tag,props,text)=>{
      const n=document.createElementNS(svgNS,tag);
      for (const [key,value] of Object.entries(props)) n.setAttribute(key,value);
      if (text!==undefined) n.textContent=text;
      children.push(n);
    };
    const pos=(pt)=>{
      const [x,y=0,z=0]=pt.map(v=>v/range);
      if (k===1) return [162+118*x,124];
      if (k===2) return [162+83*x,124-83*y];
      // Fixed orthographic camera: horizontal and vertical basis vectors are orthogonal.
      const yaw=35*Math.PI/180, pitch=30*Math.PI/180;
      const h=Math.cos(yaw)*x-Math.sin(yaw)*y;
      const depth=Math.sin(yaw)*x+Math.cos(yaw)*y;
      return [161+83*h,125+83*(Math.sin(pitch)*depth-Math.cos(pitch)*z)];
    };
    const line=(a,b,cls)=>set('line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],class:cls});
    const label=(at,txt,cls,align='start')=>set('text',{x:at[0],y:at[1],class:cls,'text-anchor':align},txt);
    const origin=pos([0,0,0]);
    set('title',{},title);
    for (let i=0;i<k;i++) {
      const a=[0,0,0], b=[0,0,0];a[i]=-range;b[i]=range;
      const start=pos(a), end=pos(b);
      line(start,end,'pca-axis pca-axis-'+i);
      if (k===3) {
        const offsets=[[11,16],[-9,16],[0,-10]];
        label([end[0]+offsets[i][0],end[1]+offsets[i][1]],axis[i],'pca-axis-title',i===0?'start':i===1?'end':'middle');
      } else {
        label([end[0]+(i===0?12:0),end[1]+(i===0?4:-10)],axis[i],'pca-axis-title',i===0?'start':'middle');
      }
      if (k<=2) {
        label([start[0]+(i===0?0:5), start[1]+(i===0?16:0)],'−'+range,'pca-tick',i===0?'middle':'start');
        label([end[0]+(i===0?0:5), end[1]+(i===0?16:0)],String(range),'pca-tick',i===0?'middle':'start');
      }
    }
    label([origin[0]-5,origin[1]+17],'0','pca-tick','end');
    const anchor=rows.find(row=>row.reference), query=rows.find(row=>row.query);
    if (anchor && query) line(pos(anchor.xy),pos(query.xy),'pca-sample-distance');
    const reconstructed=rows.find(row=>row.reconstruction);
    if (reconstructed&&query&&distance(reconstructed.xy,query.xy)>1e-9) {
      const [rx,ry]=pos(reconstructed.xy);
      set('circle',{cx:rx,cy:ry,r:7,class:'pca-recon-mark'});
    }
    for (const row of rows.filter(row=>!row.reconstruction)) {
      const [x,y]=pos(row.xy);
      if (row.query) {
        set('path',{d:'M'+x+' '+(y-7)+'l7 7 -7 7 -7 -7z',class:'pca-query'});
        label([x+(x>245?-11:11),y-10],'검사점','pca-query-label',x>245?'end':'start');
      } else {
        set('circle',{cx:x,cy:y,r:row.reference?5.2:3.7,class:row.reference?'pca-ref':'pca-dot'});
        if (row.reference||mode==='raw') label([x+(row.reference?-7:6),y+(row.reference?13:-5)],row.id,'pca-sample-label',row.reference?'end':'start');
      }
    }
    svg.replaceChildren(...children);
  }

  for (const lab of document.querySelectorAll('[data-pca-fixture]')) {
    const f=JSON.parse(lab.dataset.pcaFixture), training=f.training.map(r=>r.xy);
    const $=selector=>lab.querySelector(selector), control=$('[data-pca-standardize]');
    const dims=[...lab.querySelectorAll('[data-pca-dim]')];
    const ref=f.training.find(r=>r.id===f.reference).xy;
    const query=f.test;
    let k=2, p=fit(training);

    function render() {
      for (const b of dims) b.setAttribute('aria-pressed',String(Number(b.dataset.pcaDim)===k));
      const scores=project(p,query,k), rec=reconstruct(p,scores);
      const raw=distance(query,ref), displayed=distance(scores,project(p,ref,k));
      const ratio=p.ratios.slice(0,k).reduce((sum,r)=>sum+r,0);
      $('[data-pca-variance]').textContent=fmt(100*ratio)+'%';
      $('[data-pca-rawdistance]').textContent=fmt(raw);
      $('[data-pca-newdistance]').textContent=fmt(displayed);
      $('[data-pca-caption]').textContent=displayed<1e-9
        ? '검사점과 정상 A가 남긴 축에서 완전히 겹칩니다. 원래 값이 같다는 뜻은 아닙니다.'
        : '남긴 축에서도 검사점과 정상 A를 구분할 수 있습니다. 이 거리만으로 불량을 판단할 수는 없습니다.';
      $('[data-pca-reconstruct]').textContent='검사점 복원 '+tuple(rec)+' · 원래 단위 복원 오차 '+fmt(distance(query,rec));
      $('[data-pca-bars]').replaceChildren(...p.ratios.map((r,i)=>{
        const item=document.createElement('div');
        item.className='pca-pc'+(i<k?' pca-kept':'');
        const name=document.createElement('span'), pct=document.createElement('strong'), track=document.createElement('div'), fill=document.createElement('i');
        name.textContent='PC'+(i+1)+(i<k?' · 유지':' · 제외');
        pct.textContent=fmt(r*100)+'%';
        track.className='pca-bar-track';
        track.setAttribute('aria-hidden','true');
        fill.style.width=(r*100)+'%';
        track.append(fill);item.append(name,pct,track);
        return item;
      }));
      $('[data-pca-fit-info]').textContent='학습 평균 '+tuple(p.mean)+
        (control.checked?' · 학습 표준편차 '+tuple(p.scale):' · 표준화 없음')+
        ' · 학습 고윳값 '+tuple(p.values,4);
      const normal=f.training.map(row=>({...row,reference:row.id===f.reference}));
      const input=normal.concat([{id:'검사점',xy:query,query:true}]);
      const rawRows=input.concat([{xy:rec,reconstruction:true}]).map(row=>({
        ...row,xy:row.xy.map((v,i)=>v-p.mean[i]),
      }));
      const projected=input.map(row=>({...row,xy:project(p,row.xy,k)}));
      draw($('[data-pca-raw]'),rawRows,f.features,'raw','학습 평균을 뺀 세 개의 원래 특징 좌표');
      draw($('[data-pca-proj]'),projected,['PC1','PC2','PC3'].slice(0,k),'pc','상위 '+k+'개 주성분에 투영한 특징 좌표');
      $('[data-pca-table]').replaceChildren(...input.map((row,i)=>{
        const tr=document.createElement('tr');
        [row.id,tuple(row.xy,0),tuple(projected[i].xy)].forEach((value,j)=>{
          const el=document.createElement(j===0?'th':'td');
          if (j===0) el.scope='row';
          el.textContent=value;tr.append(el);
        });
        return tr;
      }));
    }

    control.addEventListener('change',()=>{p=fit(training,control.checked);render();});
    for (const button of dims) button.addEventListener('click',()=>{k=Number(button.dataset.pcaDim);render();});
    render();
    $('.pca-controls').disabled=false;
  }
}());
