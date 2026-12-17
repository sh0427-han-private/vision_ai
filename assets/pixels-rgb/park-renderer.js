// Port of the approved v14 renderer. This module paints only the supplied
// canvases. Slidev owns chapter navigation; the component owns text and controls.
export const PARK_CROP = Object.freeze({ x: 852, y: 537, n: 160 })
export const PARK_INSPECTION = 40
export const PARK_TILE = 5
export function interpolateParkScale(a, b, progress) {
 return a * Math.pow(b / a, progress)
}
const config={"focus":[0.733,0.703],"human":[{"button":"대상","marks":[[0.714,0.67,"사람"],[0.863,0.743,"자전거"]]},{"button":"행동","marks":[[0.734,0.765,"달리는 중"],[0.878,0.709,"자전거 타는 중"]]},{"button":"앞과 뒤","marks":[[0.219,0.38,"가까이 보이는 나무"],[0.408,0.52,"뒤로 보이는 나무"]]}],"credit":{"text":"Central Park in Autumn — Paul Harrison / Wikimedia Commons","url":"https://commons.wikimedia.org/wiki/File:Central_Park_in_Autumn.jpg","license":"https://creativecommons.org/licenses/by-sa/4.0/"},"w":1280,"h":853};

const {w:iw,h:ih}=config,crop=PARK_CROP,inspectN=PARK_INSPECTION,
 bands=['#a53033','#166948','#15599c'],center=[crop.x+crop.n/2,crop.y+crop.n/2],
 starts=[0,9,18,31,37,43,51,58],settles=[0,15,20.35,34.35,40.1,46.5,55.2,61.1],
 inspectFrom=22.85,inspectTo=27.45,inspectStop=starts[3]-.08,
 cues=[[.65,3.22],[3.22,6.13],[6.13,8.75]];

export function createParkRenderer({ host, bg, stage, annot, photo, initial, onFrame, onError, outlineChannelCells = false }) {
 const doc=host.ownerDocument,win=doc.defaultView;
 const paper=bg.getContext('2d'),ink=annot.getContext('2d'),still=photo;
 const motion=win.matchMedia('(prefers-reduced-motion: reduce)'),events=new AbortController();
 const {signal}=events;
 let mode='2D',destroyed=false;
  let W,H,DPR,raw,gl=null,renderGL,raf=0,frame,t=0,s=-1,inspectLast=0,inspecting=false,flight=null,
   introIdle=!motion.matches,introTime=0,introLast=0,introOn=true,hilite=-1,manual=null,showPhoto=false,photoMix=0,fadeMode=null,
   px=938,py=599,numericBand=0,brightness=100,tint=true,splitOverride=0,splitEase=null,task='detect';
  const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k,lerp=(a,b,k)=>a.map((v,i)=>mix(v,b[i],k));
  function ease(a,b,k){const x=clamp((k-a)/(b-a));return x*x*(3-2*x)}
  function rgb(x,y){
   const j=(clamp(y,0,ih-1)*iw+clamp(x,0,iw-1))*4;return [raw[j],raw[j+1],raw[j+2]]
  }
  function geometry(){
   const top=8,bottom=H-8;
   const fit=Math.max(92,Math.floor(Math.min(W-2*Math.max(14,W*.039),bottom-top))),cropCenter=[W*.5,(top+bottom)*.5];
   return {fit,cropCenter,deep:Math.min(fit,H*.75,W*.77),top,bottom}
  }
  function photoCamera(q,cx,cy,X=iw*.5,Y=ih*.5,clip=null){
   const x=cx-(X-iw*.5)*q,y=cy-(Y-ih*.5)*q;
   return {q,x,y,clip:clip||[x-iw*q*.5,y-ih*q*.5,iw*q,ih*q]}
  }
  function cropCamera(g){
   const q=g.fit/crop.n,cx=g.cropCenter[0],cy=g.cropCenter[1];
   return photoCamera(q,cx,cy,...center,[cx-g.fit*.5,cy-g.fit*.5,g.fit,g.fit])
  }
  function deepCamera(g){
   const cx=g.cropCenter[0],cy=g.cropCenter[1],k=(PARK_TILE-1)/2,x=clamp(px,crop.x+k,crop.x+crop.n-k-1)+.5,y=clamp(py,crop.y+k,crop.y+crop.n-k-1)+.5;
   return photoCamera(g.deep/PARK_TILE,cx,cy,x,y,[cx-g.deep*.5,cy-g.deep*.5,g.deep,g.deep])
  }
  function detailBlend(a,b,p){
   if(p<=0)return a;if(p>=1)return b;
   const q=interpolateParkScale(a.q,b.q,p);
   return blendCamera(a,b,Math.abs(b.q-a.q)>1e-9?(q-a.q)/(b.q-a.q):p)
  }
  function taskCamera(){
   const q=Math.min(W*.42/iw,H*.86/ih);
   return photoCamera(q,W*.25,H*.5)
  }
  function flowCamera(){return taskCamera()}
  function blendCamera(a,b,k){
   return {q:mix(a.q,b.q,k),x:mix(a.x,b.x,k),y:mix(a.y,b.y,k),clip:lerp(a.clip,b.clip,k)}
  }
  function pushCamera(p,C){
   const fromQ=Math.min(W*.9/iw,(geometry().bottom-geometry().top)/ih),fromY=geometry().cropCenter[1],O=photoCamera(fromQ,W*.5,fromY);
   if(p<=0)return O;
   if(p>=1)return C;
   const q=fromQ*Math.pow(C.q/fromQ,p),sx=px+.5,sy=py+.5;
   // Both screen anchor and aperture move monotonically between the same two cameras.
   const [x,y]=lerp(onPhoto(O,sx,sy),onPhoto(C,sx,sy),p);
   return photoCamera(q,x,y,sx,sy,lerp(O.clip,C.clip,p))
  }
  function automaticArrayCamera(C,g){
   const p=ease(inspectFrom,inspectTo,t);
   if(p<=0)return C;
   const n=inspectN,half=n/2;
   const at=[clamp(px-half,crop.x,crop.x+crop.n-n)+half,clamp(py-half,crop.y,crop.y+crop.n-n)+half];
   const D=photoCamera(g.fit/n,...g.cropCenter,...at,C.clip);
   if(p>=1)return D;
   const q=interpolateParkScale(C.q,D.q,p);
   // Interpolate screen offsets and scale using the same ratio so no source
   // point reverses or drifts outside the 160-pixel array during the push.
   return blendCamera(C,D,(q-C.q)/(D.q-C.q));
  }
  function flatCamera(p,g){
   const C=cropCamera(g),D=deepCamera(g);
   if(p<1)return pushCamera(p,C);
   if(p<2)return C; // The entire 160² photo-to-array conversion is unchanged.
   const centerView=manual?manualCamera(C):automaticArrayCamera(C,g);
   if(p<=2)return centerView;
   if(p<=3)return detailBlend(centerView,D,p-2);
   if(p>=4&&p<5)return detailBlend(D,C,ease(4.65,5,p));
   if(p>=5&&p<=6){
    const spread=splitOverride*(1-ease(5,5.23,p)),merged=detailBlend(C,D,spread);
    return blendCamera(merged,taskCamera(),p-5)
   }
   if(p>6)return blendCamera(taskCamera(),flowCamera(),p-6);
   return D
  }
  function manualCamera(C){
   const cx=C.clip[0]+C.clip[2]*.5,cy=C.clip[1]+C.clip[3]*.5,qq=C.q*manual.z;
   return photoCamera(qq,cx+manual.dx,cy+manual.dy,...center,C.clip)
  }
  // A direct seek previews a pose. Only section 03 has a bounded local clock;
  // section changes otherwise come from a manual jump, never the clock.
  const isAnimatedChapter=n=>n===1||n===2||n===3||n===5||n===6;
  function phaseAt(sec){
   const n=starts.findLastIndex(x=>sec>=x);
   if(n<=0)return 0;
   if(motion.matches&&!isAnimatedChapter(n))return n;
   return n-1+ease(starts[n],settles[n],sec)
  }
  function currentPhase(){return flight?.p??phaseAt(t)}
  const travelTime=[5650,1550,1720,1700,2650,1550,1150];
  function route(from,to){
   let a=from,ms=0;const legs=[],up=to>=from;
   while(Math.abs(to-a)>.00001){
    const n=clamp(up?Math.floor(a+.00001):Math.ceil(a-.00001)-1,0,6);
    const b=up?Math.min(to,n+1):Math.max(to,n);
    const duration=Math.max(80,Math.abs(b-a)*travelTime[n]);
    legs.push({a,b,ms,duration});ms+=duration;a=b
   }
   return {legs,ms:Math.max(400,ms)}
  }
  function routeAt(f,elapsed){
   if(elapsed>=f.ms)return f.goal;
   for(const leg of f.legs)if(elapsed<leg.ms+leg.duration)return mix(leg.a,leg.b,ease(0,leg.duration,elapsed-leg.ms));
   return f.goal
  }
  function announce(){
   hilite=s===0&&introOn?cues.findIndex(([a,b])=>{const v=introIdle?introTime:t;return v>=a&&v<b}):-1;
  }
  function applyScene(n){
   if(n===s)return;
   const prev=s;s=n;
   if(prev!==2&&n===2){showPhoto=false;photoMix=0;fadeMode=null}
   if(n!==5)splitEase=null;
  }
  function jump(n){
   if(!raw||n===s)return;
   const from=frame?.phase??currentPhase(),goal=n;
   if(from<4.74||from>=5.3)splitOverride=0;
   const fromCam=frame?.camera,oldNumeric=frame?.numeric??0,oldRGB=frame?.rgbMix??0;
   const rgbLeg=from>=2&&from<=3&&n>=2&&n<=3&&from!==n;
   const channelLeg=from>=3&&from<=4&&n>=3&&n<=4&&from!==n;
   const reframe=n<=2&&Math.abs(from-goal)<.015&&(manual||(n===2&&fromCam&&fromCam.q>cropCamera(geometry()).q+.001));
   inspecting=false;introIdle=false;manualEase=null;inspectLast=0;t=settles[n];
   applyScene(n);manual=null;showPhoto=false;photoMix=0;fadeMode=null;
   if((!motion.matches||isAnimatedChapter(n)||channelLeg||from>=4.62&&from<=6)&&(Math.abs(from-goal)>.012||reframe||n===2&&oldNumeric<.98)){
    const path=route(from,goal);
    flight={...path,from,goal,p:from,start:0,ms:reframe?630:path.ms,fromCam,reframe,oldNumeric,oldRGB,rgbLeg,channelLeg,k:0};
   }else {
    flight=null;
    if(n===2)inspecting=true;
    if(n===0)restartIntro()
   }
   request()
  }
  function restartIntro(){
   if(s!==0||!introOn||motion.matches)return;
   introTime=0;introLast=0;introIdle=true
  }
  function prepare(){
   if(still.naturalWidth!==iw||still.naturalHeight!==ih)throw Error('Raster size');
   const c=doc.createElement('canvas');c.width=iw;c.height=ih;
   const ctx=c.getContext('2d',{willReadFrequently:true});ctx.drawImage(still,0,0);raw=ctx.getImageData(0,0,iw,ih).data
  }
  const cache={};
  function plane(a,o={}){return {a,x:0,y:0,z:0,w:1,h:1,alpha:1,uv:[0,0,1,1],...o}}
  const depth=7.7,corners=[[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]];
  function project(f,x,y,z){
   const a=f.c*x-f.s*z,b=f.s*x+f.c*z,k=f.q*y+f.p*b,h=f.q*b-f.p*y,w=f.scale/(1-h/depth);
   return [f.ox+w*a,f.oy+w*k,h]
  }
  function uv(f,pl,x,y){return project(f,pl.x+(x-.5)*pl.w,pl.y+(y-.5)*pl.h,pl.z)}
  const photoSurface={key:'photo',c:still};
  function renderer(){
   let g=stage.getContext('webgl2',{antialias:true,depth:true,alpha:true,premultipliedAlpha:false,stencil:false});
   if(!g)return null;
   let v=`#version 300 es
   precision highp float;
   in vec3 pos; uniform vec4 basis,camera; uniform vec3 center; uniform vec2 size;
   out vec2 uv; flat out float wall;
   void main(){
    vec3 P=vec3(center.xy+pos.xy*size,center.z+min(0.,pos.z)*.018);
    vec2 h=mat2(basis.x,basis.y,-basis.y,basis.x)*P.xz;
    vec2 v=mat2(basis.z,-basis.w,basis.w,basis.z)*vec2(P.y,h.y);
    float d=1.-v.y/7.7;
    gl_Position=vec4(camera.xy*d+camera.zw*vec2(h.x,v.x),-v.y*.25,d);
    uv=pos.xy+.5;wall=abs(pos.z);
   }`;
   let f=`#version 300 es
   precision highp float;
   uniform sampler2D tex,source; uniform float fade; uniform vec4 rect,grade; uniform vec2 res; uniform vec3 edge;
   uniform float grid,alpha,native,nearest; in vec2 uv; flat in float wall; out vec4 color;
   void main(){
    vec2 pixel=(rect.xy+rect.zw*uv)*res;
    vec2 texUV=rect.xy+rect.zw*uv;
    vec3 c=texture(tex,texUV).rgb;
    if(fade<1.)c=mix(texture(source,texUV).rgb,c,fade);
    if(nearest>0.&&max(fwidth(pixel.x),fwidth(pixel.y))<=1.)c=mix(c,texelFetch(tex,clamp(ivec2(floor(pixel)),ivec2(0),ivec2(res)-1),0).rgb,nearest);
    if(native>0.){
     vec2 delta=max(fwidth(pixel),vec2(.00001)), f=fract(pixel);
     float cell=min(1./delta.x,1./delta.y);
     float d=min(min(f.x,1.-f.x)/delta.x,min(f.y,1.-f.y)/delta.y);
     vec3 pane=mix(vec3(.96,.978,1.),vec3(.70,.79,.89),(1.-smoothstep(.33,1.12,d))*smoothstep(1.6,6.,cell));
     c=mix(c,pane,native);
    }
    if(grid>0.){
     vec2 pd=max(fwidth(pixel),vec2(.00001));
     vec3 n=texelFetch(tex,clamp(ivec2(floor(pixel)),ivec2(0),ivec2(res)-1),0).rgb;
     float g=grid*smoothstep(3.2,8.,1./max(pd.x,pd.y));
     vec2 d=min(fract(pixel),1.-fract(pixel))/pd;
     float line=1.-smoothstep(.48,1.5,min(d.x,d.y));c=mix(mix(c,n,g),vec3(.86,.91,.96),g*line*.90);
    }
    if(grade.w>.5){
     float a=grade.x<.5?c.r:(grade.x<1.5?c.g:c.b);
     if(grade.x>=-.5)c=a*mix(vec3(1.),edge,grade.z);
     c=mix(vec3(0.),c,grade.y);
    }
    vec2 d=min(uv,1.-uv)/max(fwidth(uv),vec2(.00001));
    float k=min(d.x,d.y);
    c=mix(c,edge, (1.-smoothstep(.15,2.,k))*.68);
    if(wall>.1)c=edge*(.24+uv.x*.21+uv.y*.3);
    color=vec4(c,alpha);
   }`;
   let prog=g.createProgram();
   for(const [type,src] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){
    let sh=g.createShader(type);g.shaderSource(sh,src);g.compileShader(sh);
    if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));
    g.attachShader(prog,sh);g.deleteShader(sh)
   }
   g.linkProgram(prog);if(!g.getProgramParameter(prog,g.LINK_STATUS))throw Error(g.getProgramInfoLog(prog));g.useProgram(prog);
   let ul={};for(const k of ['tex','source','fade','rect','grade','res','edge','grid','alpha','native','nearest','basis','camera','center','size'])ul[k]=g.getUniformLocation(prog,k);
   let geo=[];const quad=(a,b,c,d)=>geo.push(...a,...b,...c,...a,...c,...d);
   let pts=corners.map(([x,y])=>[x,y,0]);quad(...pts);
   for(let i=0;i<4;i++){
    let a=pts[i].slice(0,2),b=pts[(i+1)%4].slice(0,2);quad([...a,1],[...b,1],[...b,-1],[...a,-1])
   }
   g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array(geo),g.STATIC_DRAW);
   let at=g.getAttribLocation(prog,'pos');g.enableVertexAttribArray(at);g.vertexAttribPointer(at,3,g.FLOAT,false,0,0);
   g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL,g.NONE);
   g.enable(g.DEPTH_TEST);g.enable(g.BLEND);g.blendFuncSeparate(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA,g.ONE,g.ONE_MINUS_SRC_ALPHA);g.depthFunc(g.LEQUAL);g.clearColor(0,0,0,0);gl=g;
   return f=>{
    g.viewport(0,0,stage.width,stage.height);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
    if(f.clip){const {x,y,w,h}=f.clip;g.enable(g.SCISSOR_TEST);g.scissor(Math.round(x*DPR),stage.height-Math.round((y+h)*DPR),Math.round(w*DPR),Math.round(h*DPR))}
    g.uniform4f(ul.basis,f.c,f.s,f.q,f.p);
    g.uniform4f(ul.camera,f.ox*2/W-1,1-f.oy*2/H,f.scale*2/W,-f.scale*2/H);
    g.uniform1i(ul.tex,0);g.uniform1i(ul.source,1);
    function tex(a,unit){
      g.activeTexture(g.TEXTURE0+unit);
      let first=!a.tex;if(first)a.tex=g.createTexture();g.bindTexture(g.TEXTURE_2D,a.tex);
      if(first||a.updated){
       if(a.c===photo&&raw)g.texImage2D(g.TEXTURE_2D,0,g.RGBA,iw,ih,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(raw.buffer));
       else g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,a.c);g.generateMipmap(g.TEXTURE_2D);
       g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);a.updated=false
      }
    }
    for(const p of f.planes){
     tex(p.a,0);tex(p.under||p.a,1);g.uniform1f(ul.fade,p.fade??1);
     const e=p.band===0?[1,.115,.08]:p.band===1?[.11,1,.31]:p.band===2?[.15,.43,1]:[.65,.75,.86];
     g.uniform3fv(ul.edge,e);g.uniform4fv(ul.rect,p.uv);g.uniform4fv(ul.grade,p.graded||[0,0,0,0]);
     g.uniform2f(ul.res,p.a.c.naturalWidth||p.a.c.width,p.a.c.naturalHeight||p.a.c.height);g.uniform1f(ul.grid,p.grid||0);g.uniform1f(ul.alpha,p.alpha);g.uniform1f(ul.native,p.native||0);g.uniform1f(ul.nearest,p.nearest||0);
     g.uniform3f(ul.center,p.x,p.y,p.z);g.uniform2f(ul.size,p.w,p.h);g.drawArrays(g.TRIANGLES,0,30)
    }
    if(f.clip)g.disable(g.SCISSOR_TEST);
   }
  }

  const glyphs=[
   [7,5,5,5,7],[2,6,2,2,7],[7,1,7,4,7],[7,1,7,1,7],[5,5,7,1,1],
   [7,4,7,1,7],[7,4,7,5,7],[7,1,1,2,2],[7,5,7,5,7],[7,5,7,1,7]
  ], gw=12,gh=8;
  function glyphGrid(ch=numericBand){
   if(cache.glyphs?.ch===ch)return cache.glyphs.c;
   // Cache the 256 exact triplet bitmaps and reuse them at the native source coordinates.
   const c=doc.createElement('canvas');c.width=crop.n*gw;c.height=crop.n*gh;
   const ctx=c.getContext('2d'),d=ctx.createImageData(c.width,c.height),buf=new Uint32Array(d.data.buffer);
   if(!cache.parts)cache.parts=Array.from({length:256},(_,r)=>{
    const tone=Math.round(r*.22),bg=(255<<24)|((252-tone)<<16)|((243-tone)<<8)|(230-tone),
     line=(255<<24)|((235-tone)<<16)|((223-tone)<<8)|(208-tone),
     digits=[Math.floor(r/100),Math.floor(r/10)%10,r%10];
    return Array.from({length:gh},(_,k)=>{
     const row=new Uint32Array(gw);row.fill(k===7?line:bg);
     if(k>=1&&k<=5)for(let j=0;j<3;j++){
      const bits=glyphs[digits[j]][k-1];
      for(let i=0;i<3;i++)if(bits&(4>>i))row[j*4+i]=0xff593a24
     }
     return row
    })
   });
   for(let y=0;y<crop.n;y++)for(let x=0;x<crop.n;x++){
    const parts=cache.parts[raw[((crop.y+y)*iw+crop.x+x)*4+ch]],base=y*gh*c.width+x*gw;
    for(let k=0;k<gh;k++)buf.set(parts[k],base+k*c.width)
   }
   ctx.putImageData(d,0,0);
   cache.glyphs={ch,c};return c
  }
  function centerTile(){
   return [clamp(px,crop.x+2,crop.x+crop.n-3)-2,clamp(py,crop.y+2,crop.y+crop.n-3)-2]
  }
  function channelTile(ch,k=0,fromSize=0){
   const [X,Y]=centerTile(),key='ch'+ch,stamp=[X,Y,k,tint,fromSize].join('-');
   const entry=cache[key]??(cache[key]={key,c:doc.createElement('canvas')});
   if(entry.stamp===stamp)return entry;
   entry.stamp=stamp;entry.updated=true;entry.c.width=entry.c.height=530;
   const cx=entry.c.getContext('2d'),cell=106;
   const trio=fromSize?clamp(fromSize/5*.245,10,23)*530/fromSize:26;
   cx.fillStyle=fromSize?'#9fb7d0':'#b7cbdf';cx.fillRect(0,0,530,530);cx.textAlign='center';cx.textBaseline='middle';
   cx.font='700 '+(ch<0?trio:38)+'px Consolas, monospace';
   for(let j=0;j<5;j++)for(let i=0;i<5;i++){
    const v=rgb(X+i,Y+j),m=v[ch],x=i*cell,y=j*cell;
    const goal=ch<0?v:tint?[0,1,2].map(c=>c===ch?m:Math.round(m*.14)):[m,m,m];
    const paper=fromSize?[240,246,252]:[241,247,255];
    cx.fillStyle='rgb('+goal.map((v,i)=>Math.round(mix(paper[i],v,k))).join(',')+')';
    cx.fillRect(x+1,y+1,cell-2,cell-2);
    cx.globalAlpha=1-ease(.36,.99,k);
    for(const a of ch<0?[0,1,2]:[ch]){
     cx.fillStyle=bands[a];
     cx.fillText(v[a],x+cell*.5,y+cell*.5+(ch<0?(a-1)*trio*1.12:0))
    }
    cx.globalAlpha=1
   }
   return entry
  }
  function frameForCamera(cam,grade=100){
   const [x,y,w,h]=cam.clip;
   return {ox:cam.x,oy:cam.y,scale:cam.q*ih,c:1,s:0,q:1,p:0,clip:{x,y,w,h},
    planes:[plane(photoSurface,{w:iw/ih,nearest:ease(.92,2.7,cam.q),graded:[-1,grade/100,0,1]})]}
  }
  function compose(){
   const phase=currentPhase(),layout=geometry(),D=deepCamera(layout);
   let camera=flatCamera(phase,layout);
   const rgbFlight=flight?.rgbLeg?flight:null;
   const rgbProgress=rgbFlight?clamp((phase-rgbFlight.from)/(rgbFlight.goal-rgbFlight.from)):0;
   if(rgbFlight?.fromCam){
    const end=rgbFlight.goal===3?D:flatCamera(2,layout);
    camera=detailBlend(rgbFlight.fromCam,end,rgbProgress)
   }else if(flight?.fromCam&&flight.from>.001&&flight.from<=3&&phase<=3&&flight.k<.3){
    camera=blendCamera(flight.fromCam,camera,ease(0,.3,flight.k))
   }
   if(flight?.reframe&&flight.fromCam)camera=blendCamera(flight.fromCam,flatCamera(flight.goal,layout),ease(0,1,flight.k));
   const q=phase<3?0:phase<4?phase-3:phase<5?1-ease(4,4.64,phase):phase<=5.99?splitOverride*(1-ease(5,5.23,phase)):0;
   const split=ease(0,.92,q);
   const grade=phase<4?100:phase<5?mix(100,brightness,phase-4):mix(brightness,100,ease(5,6,phase));
   const f=frameForCamera(camera,grade);
   f.phase=phase;f.camera=camera;f.anchor=[camera.x+(px+.5-iw*.5)*camera.q,camera.y+(py+.5-ih*.5)*camera.q];
   f.numeric=phase<1?0:phase<2?phase-1:phase<=3?1:1-ease(3,3.31,phase);
   if(phase>=1.98&&phase<2.26)f.numeric*=1-photoMix*(1-ease(2,2.26,phase));
   if(rgbFlight)f.numeric=mix(rgbFlight.oldNumeric,1,ease(0,.64,rgbProgress));
   else if(flight?.fromCam&&flight.from<=3&&phase<=3&&flight.k<.23)f.numeric=mix(flight.oldNumeric,f.numeric,ease(0,.23,flight.k));
   // An unchanged cell grows before its existing value separates into R, G and B.
   f.rgbMix=phase<=2?0:phase>=3?1:ease(2.32,2.97,phase)*ease(.27,.77,camera.q/D.q);
   if(rgbFlight){
    const entering=rgbFlight.goal===3;
    const amount=entering?ease(.29,.98,rgbProgress)*ease(.27,.77,camera.q/D.q):ease(.03,.78,rgbProgress);
    f.rgbMix=mix(rgbFlight.oldRGB,+entering,amount)
   }
   // Display exact nearest source cells at the restored 160×160 combination.
   const exact=ease(4.65,4.99,phase)*(1-ease(5.01,5.28,phase));
   f.planes[0].nearest=mix(f.planes[0].nearest,1,exact);
   const fitGrid=.22*ease(1.35,2.65,camera.q*DPR)*ease(.72,1,phase);
   f.grid=phase<.10||phase>=2.32?0:Math.max(fitGrid,ease(2.1,6.05,camera.q))*(1-f.numeric)*(1-ease(2.11,2.32,phase));
   if(phase>=3&&phase<=5.99&&split>0){
    const unfold=phase<4,packing=unfold?ease(.08,.89,q):ease(.03,.89,q);
    const opening=unfold?1:ease(0,.38,q),r=phase<=4?0:mix(.18,.99,1-split);
    const y=gl?.085*packing:0,yaw=gl?.75*packing:0;
    const spreadSize=Math.min(layout.deep*.9,W*(gl?.38:.273)),ideal=mix(layout.deep,spreadSize,packing),
     scale=gl||unfold?ideal:Math.min(ideal,W*.93/(1+2.18*packing)),layers={ox:layout.cropCenter[0],oy:layout.cropCenter[1],scale,
     c:Math.cos(yaw),s:Math.sin(yaw),q:Math.cos(y),p:Math.sin(y),planes:[]};
    for(const b of [2,1,0]){
     // In 2D, move each center by screen distance so shrinking the tile
     // never briefly pulls the layers together again on a narrow viewport.
     const offset=1.09*packing*(unfold?spreadSize/scale:1);
     const surface=plane(channelTile(b,r),{x:gl?0:(b-1)*offset,z:gl?(1-b)*1.28*packing:0,alpha:opening,band:b});
     // All three 5×5 sheets start registered on chapter 04's cells. The
     // front sheet carries that same RGB grid as it moves, then resolves to R.
     if(unfold&&b===0){
      surface.under=channelTile(-1,0,layout.deep);
      surface.fade=ease(.18,.77,q);
     }
     layers.planes.push(surface)
    }
    f.layer=layers;
    if(unfold){
     f.numeric=1-ease(0,.16,q);
     f.channelGuides=ease(.38,.79,q);
     f.flatAlpha=0;
    }else f.flatAlpha=1-ease(0,.32,q)
   }
   return f
  }
  function backdrop(){
   paper.clearRect(0,0,W,H);

  }
  function clipCamera(ctx,cam){
   const [x,y,w,h]=cam.clip;ctx.beginPath();ctx.rect(x,y,w,h);ctx.clip()
  }
  function drawFlat2D(f,alpha=1){
   const C=f.camera;
   paper.save();clipCamera(paper,C);
   paper.globalAlpha=alpha;
   const sharp=f.planes[0].nearest;
   paper.imageSmoothingEnabled=sharp<.999;
   if(f.planes[0].graded[1]<.999)paper.filter='brightness('+Math.round(f.planes[0].graded[1]*100)+'%)';
   const area=[C.x-iw*C.q*.5,C.y-ih*C.q*.5,iw*C.q,ih*C.q];
   paper.drawImage(still,...area);
   if(sharp>0&&sharp<.999){
    paper.globalAlpha=alpha*sharp;paper.imageSmoothingEnabled=false;paper.drawImage(still,...area)
   }
   paper.restore()
  }
  function drawLayers2D(layer){
   for(const p of layer.planes){
    if(p.alpha<.001)continue;
    const [x,y]=uv(layer,p,0,0),[a,b]=uv(layer,p,1,1);
    paper.save();paper.globalAlpha=p.alpha;
    if(p.under&&p.fade<1){
     paper.drawImage(p.under.c,x,y,a-x,b-y);
     paper.globalAlpha=p.alpha*p.fade
    }
    paper.drawImage(p.a.c,x,y,a-x,b-y);
    paper.globalAlpha=p.alpha;paper.strokeStyle=p.band>=0?bands[p.band]:'#8da9bf';paper.strokeRect(x,y,a-x,b-y);paper.restore()
   }
  }
  function paint(f){
   backdrop();
   if(f.layer){
    if(f.flatAlpha>.001)drawFlat2D(f,f.flatAlpha);
    if(gl)renderGL(f.layer);else drawLayers2D(f.layer)
   }else if(gl)renderGL(f);else drawFlat2D(f)
  }
  function regionOf(cam){
   const [x,y,w,h]=cam.clip,step=cam.q,l=cam.x+(crop.x-iw*.5)*step,u=cam.y+(crop.y-ih*.5)*step;
   return {x:l,y:u,cell:step,x0:clamp(crop.x+Math.floor((x-l)/step+1e-8),crop.x,crop.x+crop.n-1),x1:clamp(crop.x+Math.ceil((x+w-l)/step-1e-8)-1,crop.x,crop.x+crop.n-1),
    y0:clamp(crop.y+Math.floor((y-u)/step+1e-8),crop.y,crop.y+crop.n-1),y1:clamp(crop.y+Math.ceil((y+h-u)/step-1e-8)-1,crop.y,crop.y+crop.n-1)}
  }
  function visibleNative(f){return f.phase>=1&&f.phase<=3?regionOf(f.camera):null}
  function labelData(f){
   if(f.numeric<.03||f.phase<1.01)return [];
   const a=regionOf(f.camera);
   if(a.cell<7)return [];
   const one=f.rgbMix<.5,ret=[];
   for(let y=a.y0;y<=a.y1;y++)for(let x=a.x0;x<=a.x1;x++){
    const v=rgb(x,y);ret.push({x,y,values:one?[v[numericBand]]:v})
   }
   return ret
  }
  function nativeLines(a,reg,style,width){
   const {x,y,cell}=a;
   ink.strokeStyle=style;ink.lineWidth=width;ink.beginPath();
   for(let i=reg.x0;i<=reg.x1+1;i++){
    const X=x+(i-reg.X)*cell;ink.moveTo(X,reg.top);ink.lineTo(X,reg.bottom)
   }
   for(let j=reg.y0;j<=reg.y1+1;j++){
    const Y=y+(j-reg.Y)*cell;ink.moveTo(reg.left,Y);ink.lineTo(reg.right,Y)
   }
   ink.stroke()
  }
  function photoGrid(f){
   if(f.grid<.002)return;
   const a=f.camera,[l,u,w,h]=a.clip,cell=a.q,x=a.x-iw*cell*.5,y=a.y-ih*cell*.5;
   const reg={X:0,Y:0,left:Math.max(l,x),top:Math.max(u,y),right:Math.min(l+w,x+iw*cell),bottom:Math.min(u+h,y+ih*cell),
    x0:clamp(Math.floor((l-x)/cell),0,iw),x1:clamp(Math.ceil((l+w-x)/cell)-1,0,iw),
    y0:clamp(Math.floor((u-y)/cell),0,ih),y1:clamp(Math.ceil((u+h-y)/cell)-1,0,ih)};
   ink.save();clipCamera(ink,a);ink.globalAlpha=f.grid;
   nativeLines({x,y,cell},reg,'#16284275',clamp(cell*.055,.42,1));ink.restore()
  }
  function drawNumeric(f){
   const a=regionOf(f.camera),sz=a.cell*crop.n,q=a.cell;
   if(f.numeric<.001)return;
   ink.save();clipCamera(ink,f.camera);ink.globalAlpha=f.numeric;
   const detail=ease(7,9.1,q);
   if(detail<1){
    const bitmap=glyphGrid(),cx=a.x0-crop.x,cy=a.y0-crop.y,nx=a.x1-a.x0+1,ny=a.y1-a.y0+1;
    ink.imageSmoothingEnabled=q<5;ink.imageSmoothingQuality=manualEase?'medium':'high';
    // Only resample the visible atlas rectangle while panning and zooming.
    ink.drawImage(bitmap,cx*gw,cy*gh,nx*gw,ny*gh,a.x+cx*q,a.y+cy*q,nx*q,ny*q)
   }
   if(detail>0){
    ink.globalAlpha=f.numeric*detail;
    const data=labelData(f),m=f.rgbMix;
    ink.textAlign='center';ink.textBaseline='middle';
    const scalarSize=clamp(q*.52+1,4,23),trioSize=clamp(q*.245,10,23),szText=mix(scalarSize,trioSize,m);
    const rgbInk=[[165,48,51],[22,105,72],[21,89,156]],monoInk=[21,46,76];
    ink.font=Math.round(mix(600,700,m))+' '+szText+'px Consolas, monospace';
    for(const d of data){
     const x=a.x+(d.x-crop.x)*q,y=a.y+(d.y-crop.y)*q,v=m>0?rgb(d.x,d.y):null,z=v?v[numericBand]:d.values[0];
     const base=[221+Math.round(z*.105),233+Math.round(z*.067),244+Math.round(z*.035)];
     // Show a trace of the underlying photo while splitting the values, then
     // settle into the same high-contrast RGB notation used by the channel cards.
     const tone=v?lerp(lerp(base,[240,246,252],m),v,.32*4*m*(1-m)):base;
     ink.fillStyle='rgb('+tone.map(Math.round).join(',')+')';ink.fillRect(x,y,q+.03,q+.03)
    }
    nativeLines(a,{X:crop.x,Y:crop.y,x0:a.x0,x1:a.x1,y0:a.y0,y1:a.y1,left:a.x,top:a.y,right:a.x+sz,bottom:a.y+sz},'#9fb7d0',clamp(q*.035,.43,1));
    for(const d of data){
     const X=a.x+(d.x-crop.x+.5)*q,Y=a.y+(d.y-crop.y+.5)*q;
     if(m<=0){
      ink.fillStyle='#152e4c';ink.fillText(d.values[0],X,Y,q-Math.min(3,q*.16));continue
     }
     const v=m>=.5?d.values:rgb(d.x,d.y);
     for(let i=0;i<3;i++){
      const main=i===numericBand,a=main?1:ease(.18,.9,m);
      if(a<.003)continue;
      ink.globalAlpha=f.numeric*detail*a;
      ink.fillStyle='rgb('+lerp(monoInk,rgbInk[i],m).map(Math.round).join(',')+')';
      ink.fillText(v[i],X,Y+(i-1)*trioSize*1.12*m,q-mix(Math.min(3,q*.16),1,m))
     }
    }
   }
   ink.restore()
  }
  function dot(X,Y,r=6){
   ink.beginPath();ink.arc(X,Y,r,0,Math.PI*2);ink.strokeStyle='#fff';ink.lineWidth=3.5;ink.stroke();ink.strokeStyle='#15599c';ink.lineWidth=1.6;ink.stroke()
  }
  function line(a,b,c='#15599c',w=1){
   ink.beginPath();ink.moveTo(...a);ink.lineTo(...b);ink.strokeStyle=c;ink.lineWidth=w;ink.stroke()
  }
  function label(X,Y,text,color='#15599c'){
   const size=clamp(W/100,10,17);ink.font='650 '+size+'px "Malgun Gothic","Noto Sans CJK KR",sans-serif';
   ink.textAlign='left';ink.textBaseline='middle';
   const w=Math.min(W-12,ink.measureText(text).width+16),h=size*1.65,x=clamp(X,6,W-w-6),y=clamp(Y-h/2,1,H-h-1);
   ink.beginPath();ink.roundRect(x,y,w,h,5);ink.fillStyle='#fff';ink.fill();ink.strokeStyle='#9db6d0';ink.lineWidth=1;ink.stroke();
   ink.fillStyle=color;ink.fillText(text,x+8,y+h*.51,w-15)
  }
  function onPhoto(c,x,y){return [c.x+(x-iw*.5)*c.q,c.y+(y-ih*.5)*c.q]}
  function outline(f){
   const a=f.phase,cam=f.camera;
   const hasInk=(a<.09&&hilite>=0)||(a>.14&&a<1)||f.grid>.002||(a>1&&f.numeric>.001&&a<3.31)||
    f.layer?.planes.some(p=>p.band>=0&&p.alpha>.55)||(a>5.62&&a<6.35&&task==='detect');
   annot.style.visibility=hasInk?'visible':'hidden';
   ink.clearRect(0,0,W,H);
   if(a>0&&a<1){
    ink.save();clipCamera(ink,cam);ink.globalAlpha=.55*ease(.14,.42,a)*(1-ease(.88,1,a));
    const [x,y]=onPhoto(cam,crop.x,crop.y),d=cam.q*crop.n;
    ink.strokeStyle='#fff';ink.lineWidth=2;ink.strokeRect(x,y,d,d);ink.restore()
   }
   if(a<.09&&hilite>=0){
    ink.save();ink.globalAlpha=1-ease(.01,.09,a);
    for(const [i,[x,y,str]] of config.human[hilite].marks.entries()){
     const P=onPhoto(cam,iw*x,ih*y),side=i===0?-1:1;
     const X=P[0]+side*16,Y=P[1]-17;
     // Keep each of the two labels on the outside of its own anchor. One
     // leader cannot cross the other even where the photo is letterboxed.
     ink.font='650 '+clamp(W/100,10,17)+'px "Malgun Gothic","Noto Sans CJK KR",sans-serif';
     const w=ink.measureText(str).width+16;
     line(P,[X,Y],'#fff',1.5);dot(...P,6);label(side<0?X-w:X,Y,str)
    }
    ink.restore()
   }
   photoGrid(f);drawNumeric(f);
   if(f.layer){
    const each=f.layer.planes.filter(p=>p.band>=0)
    if(each.length===3&&each[0].alpha>.55&&(f.channelGuides??1)>.002){
     ink.save();ink.globalAlpha=f.channelGuides??1;
     const points=[];
     for(const item of each){
      const P=uv(f.layer,item,.5,.5),L=uv(f.layer,item,.55,.025);
      points.push(P.slice(0,2));label(L[0]-9,L[1]-14,'RGB'[item.band],bands[item.band])
     }
     if(outlineChannelCells){
      // The study canvas is smaller: select the center cell at its edges so
      // neither the marker nor a guide line can overwrite the value inside.
      for(const item of each){
       const corners=[[.4,.4],[.6,.4],[.6,.6],[.4,.6]].map(([u,v])=>uv(f.layer,item,u,v));
       ink.beginPath();ink.moveTo(corners[0][0],corners[0][1]);
       for(const [x,y] of corners.slice(1))ink.lineTo(x,y);
       ink.closePath();ink.strokeStyle=bands[item.band];ink.lineWidth=1.1;ink.stroke()
      }
     }else{
      ink.setLineDash([3,4]);line(points[0],points[2],'#15599c9e');ink.setLineDash([]);points.forEach(p=>dot(...p,4))
     }
     ink.restore()
    }
   }
   if(a>=5.62&&a<6.35&&task==='detect'){
    ink.save();ink.globalAlpha=ease(5.62,5.94,a)*(1-ease(6.05,6.35,a));
    const c=cam;
    for(const [x,y,r,b,text,color] of [[.701,.648,.755,.803,'사람','#166948'],[.814,.691,.918,.798,'자전거','#15599c']]){
     const [X,Y]=onPhoto(c,iw*x,ih*y),[XX,YY]=onPhoto(c,iw*r,ih*b);
     ink.lineWidth=3.5;ink.strokeStyle='#fff';ink.strokeRect(X,Y,XX-X,YY-Y);ink.lineWidth=1.65;ink.strokeStyle=color;ink.strokeRect(X,Y,XX-X,YY-Y);label(X,Y-13,text,color)
    }
    ink.restore()
   }
  }
  function publish(f){
   const r=regionOf(f.camera),layers=f.layer?.planes.filter(p=>p.band>=0);
   const points=layers?.map(p=>uv(f.layer,p,.5,.5)[0])??[];
   onFrame({
    mode,phase:f.phase,travelling:!!flight, cue:hilite<0?'':config.human[hilite].button,
    numeric:f.numeric, rgbMix:f.rgbMix, scale:f.camera.q,
    region:[r.x0,r.y0,r.x1-r.x0+1,r.y1-r.y0+1],
    xy:[px,py],rgb:rgb(px,py), gap:points.length===3?Math.abs(points[0]-points[2]):0,
    channels:layers?.length??0,
    photo:showPhoto, band:numericBand, arrayReady:numReady(), auto:inspecting&&t<inspectTo,
    brightness, split:splitOverride>.001||!!splitEase, tint,
    levelsReady:s===5&&f.phase>=4.995&&f.phase<=5.24,
    resultOpacity:ease(5.57,6,f.phase)*(1-ease(6,6.39,f.phase)),
    flowOpacity:ease(6.67,6.99,f.phase),
   });
  }
  function draw(){
   announce();
   frame=compose();
   paint(frame);outline(frame);publish(frame)
  }
  function request(){if(!raf&&W&&raw&&!destroyed)raf=win.requestAnimationFrame(tick)}
  let manualEase=null;
  function tick(now){
   raf=0;
   if(flight){
    if(!flight.start)flight.start=now;
    const elapsed=now-flight.start,r=clamp(elapsed/flight.ms);flight.k=r;
    flight.p=flight.reframe?flight.goal:routeAt(flight,elapsed);
    if(r>=1){
     const landedOnArray=flight.goal===2,landedOnIntro=flight.goal===0;
     flight=null;
     if(landedOnArray){inspecting=true;inspectLast=now}
     else if(landedOnIntro)restartIntro()
    }
   }
   if(fadeMode){
    if(!fadeMode.start)fadeMode.start=now;
    const p=clamp((now-fadeMode.start)/550);
    photoMix=mix(fadeMode.a,fadeMode.b,ease(0,1,p));
    if(p===1)fadeMode=null
   }
   if(splitEase){
    if(!splitEase.start)splitEase.start=now;
    const p=clamp((now-splitEase.start)/780);
    splitOverride=mix(splitEase.a,splitEase.b,ease(0,1,p));
    if(p===1)splitEase=null
   }
   if(manualEase){
    if(!manualEase.start)manualEase.start=now;
    const p=clamp((now-manualEase.start)/950),k=ease(0,1,p),a=manualEase.a,b=manualEase.b;
    const z=Math.exp(mix(Math.log(a.z),Math.log(b.z),k));
    const lens=Math.abs(b.z-a.z)>1e-8?(z-a.z)/(b.z-a.z):k;
    // Interpolate screen offsets with the actual scale change, not with
    // source offsets that are multiplied by a changing scale.
    manual=limitView({z,dx:mix(a.dx,b.dx,lens),dy:mix(a.dy,b.dy,lens)});
    if(p===1)manualEase=null
   }
   if(introIdle&&s===0&&!flight){
    if(introLast&&!doc.hidden)introTime+=Math.min(.2,(now-introLast)/1000);
    introLast=now;if(introTime>=starts[1])introIdle=false
   }
   if(inspecting&&s===2&&!flight){
    if(inspectLast)t=Math.min(inspectStop,t+Math.min(.2,(now-inspectLast)/1000));
    inspectLast=now;
    if(t>=inspectStop)inspecting=false
   }
   try{draw()}catch(err){
    if(!gl){staticView(err);return}
    use2D();try{draw()}catch(e){staticView(e);return}
   }

   if(inspecting||flight||fadeMode||splitEase||manualEase||introIdle&&s===0&&!doc.hidden)request()
  }
  function numReady(){return s===2&&!flight&&frame&&frame.phase>=2&&frame.phase<=2.02}
  function stopInput(){
   if(numReady())manual=viewState(); // Take over from the exact viewport, not from the full crop.
   inspecting=false;manualEase=null;inspectLast=0
  }
  function selectAt(X,Y){
   if(!numReady())return;
   const cam=frame.camera,[lx,ly,w,h]=cam.clip;
   if(X<lx||Y<ly||X>=lx+w||Y>=ly+h)return;
   const x=Math.floor((X-cam.x)/cam.q+iw*.5),y=Math.floor((Y-cam.y)/cam.q+ih*.5);
   if(x<crop.x||y<crop.y||x>=crop.x+crop.n||y>=crop.y+crop.n)return;
   stopInput();px=x;py=y;manual=viewState();request()
  }
  function limitView(o){
   const z=geometry().fit*(o.z-1)*.5;
   return {z:o.z,dx:o.z<=1?0:clamp(o.dx,-z,z),dy:o.z<=1?0:clamp(o.dy,-z,z)}
  }
  function viewState(){
   const C=cropCamera(geometry()),a=frame?.camera;
   return a?{z:a.q/C.q,dx:a.x-C.x-(C.q-a.q)*(center[0]-iw*.5),dy:a.y-C.y-(C.q-a.q)*(center[1]-ih*.5)}:{z:1,dx:0,dy:0}
  }
  function zoom(z,animate=false,point=geometry().cropCenter){
   if(!numReady())return;
   stopInput();
   const a=viewState(),[X,Y]=geometry().cropCenter,ratio=z/a.z;
   const b=limitView({z,dx:point[0]-X-(point[0]-X-a.dx)*ratio,dy:point[1]-Y-(point[1]-Y-a.dy)*ratio});
   if(animate&&!motion.matches)manualEase={a,b,start:0};else manual=b;
   request()
  }
  function zoomStep(mult){
   const a=viewState();zoom(clamp(a.z*mult,1,90*crop.n/geometry().fit),true)
  }
  function compare(){
   if(s!==2||flight)return;
   stopInput();showPhoto=!showPhoto;
   if(motion.matches)photoMix=+showPhoto;else fadeMode={a:photoMix,b:+showPhoto,start:0};
   request()
  }
  let drag=null,pinch=null;const fingers=new Map();
  const listen=(type,handler,options={})=>stage.addEventListener(type,handler,{...options,signal});
  function localPoint(e){
   const rect=stage.getBoundingClientRect();
   return [(e.clientX-rect.left)*W/rect.width,(e.clientY-rect.top)*H/rect.height];
  }
  const centerOf=(a,b)=>[(a[0]+b[0])*.5,(a[1]+b[1])*.5];
  const gap=(a,b)=>Math.max(1,Math.hypot(b[0]-a[0],b[1]-a[1]));
  listen('pointerdown',e=>{
   if(!numReady()||e.button!==0)return;
   stopInput();stage.setPointerCapture(e.pointerId);
   const [X,Y]=localPoint(e);
   if(e.pointerType==='touch'){
    fingers.set(e.pointerId,[X,Y]);
    if(fingers.size>1){
     const [a,b]=fingers.values();pinch={start:gap(a,b),where:centerOf(a,b),camera:viewState()};drag=null;return
    }
   }
   drag={id:e.pointerId,x:X,y:Y,moved:false}
  });
  listen('pointermove',e=>{
   const [X,Y]=localPoint(e);
   if(fingers.has(e.pointerId))fingers.set(e.pointerId,[X,Y]);
   if(pinch&&fingers.size>=2){
    const [a,b]=fingers.values(),now=centerOf(a,b),[X,Y]=geometry().cropCenter,prev=pinch.camera;
    const z=clamp(prev.z*gap(a,b)/pinch.start,1,90*crop.n/geometry().fit),r=z/prev.z;
    manual=limitView({z,dx:now[0]-X-(pinch.where[0]-X-prev.dx)*r,dy:now[1]-Y-(pinch.where[1]-Y-prev.dy)*r});
    request();return
   }
   if(!drag||e.pointerId!==drag.id)return;
   const dx=X-drag.x,dy=Y-drag.y;
   if(!drag.moved&&Math.hypot(dx,dy)<5)return;
   drag.moved=true;stage.classList.add('drag');const a=manual||viewState();
   manual=limitView({z:a.z,dx:a.dx+dx,dy:a.dy+dy});drag.x=X;drag.y=Y;request()
  });
  function releasePointer(e,select=false){
   fingers.delete(e.pointerId);
   if(pinch){
    if(fingers.size<2)pinch=null;
    drag=null;
   }else if(drag?.id===e.pointerId){
    if(select&&!drag.moved)selectAt(...localPoint(e));
    drag=null
   }
   if(!drag)stage.classList.remove('drag')
  }
  listen('pointerup',e=>releasePointer(e,true));
  listen('pointercancel',e=>releasePointer(e));
  listen('lostpointercapture',e=>releasePointer(e));
  listen('wheel',e=>{
   if(!numReady()||e.ctrlKey)return;e.preventDefault();
   const z=clamp(viewState().z*Math.exp(-e.deltaY*(e.deltaMode===1?.12:.0032)),1,90*crop.n/geometry().fit);
   zoom(z,false,localPoint(e))
  },{passive:false});
  function resize(){
   const oldFit=W?geometry().fit:0;
   W=host.clientWidth;H=host.clientHeight;
   if(!W||!H)return;
   if(oldFit){
    const r=geometry().fit/oldFit,scaleView=a=>limitView({z:a.z,dx:a.dx*r,dy:a.dy*r});
    // Keep a panned array centred on the same source location through a viewport change.
    if(manual)manual=scaleView(manual);
    if(manualEase){manualEase.a=scaleView(manualEase.a);manualEase.b=scaleView(manualEase.b)}
    // A cached transition frame belonged to the old viewport. Continue at
    // the same progress using the current viewport's camera, not stale pixel offsets.
    if(flight)flight.fromCam=null;
   }
   DPR=Math.min(Math.max(1.3,win.devicePixelRatio||1),2,Math.sqrt(3.55e6/(W*H)));
   for(const c of [bg,stage,annot]){c.width=Math.round(W*DPR);c.height=Math.round(H*DPR)}
   for(const c of [paper,ink])c?.setTransform(DPR,0,0,DPR,0,0);
   request()
  }
  function use2D(){gl=null;mode='2D'}
  function staticView(error){
   raw=null;inspecting=false;onError(error)
  }
  try {
   prepare();
   try{renderGL=renderer();if(!gl)use2D();else mode='WebGL2'}catch{use2D()}
   const loss=event=>{event.preventDefault();use2D();request()};
   listen('webglcontextlost',loss);
   doc.addEventListener('visibilitychange',()=>{inspectLast=0;introLast=0;if(!doc.hidden)request()},{signal});
   motion.addEventListener('change',()=>{
    if(motion.matches){introIdle=false;manualEase=null;fadeMode=null;splitEase=null;photoMix=+showPhoto}
    request()
   },{signal});
   if(initial){
    introIdle=false;
    t=initial===2?inspectTo:settles[initial];
   }
   applyScene(initial);resize();
  }catch(error){staticView(error)}
  const observer=new win.ResizeObserver(resize);
  observer.observe(host);
  return {
   moveTo:jump, compare, zoomStep, fit:()=>{if(showPhoto)compare();zoom(1,true)},
   channel(value){numericBand=value;if(showPhoto)compare();else request()},
   intro(value){introOn=!!value;if(introOn&&s===0&&!motion.matches)restartIntro();request()},
   offset(dx,dy){
    if(!numReady())return false;
    px=clamp(px+dx,crop.x,crop.x+crop.n-1);py=clamp(py+dy,crop.y,crop.y+crop.n-1);request();return true
   },
   setBrightness(value){if(s===5&&!flight&&splitOverride<.001&&!splitEase){brightness=clamp(value,0,100);request()}},
   blend(){if(s===5&&!flight){const goal=splitEase?splitEase.b:splitOverride;splitEase={a:splitOverride,b:goal>.5?0:1,start:0};request()}},
   setTint(value){tint=!!value;request()},
   task(value){task=value;request()},
   destroy(){
    destroyed=true;events.abort();observer.disconnect();
    if(raf)win.cancelAnimationFrame(raf);
    gl?.getExtension('WEBGL_lose_context')?.loseContext();
   }
  };
}
