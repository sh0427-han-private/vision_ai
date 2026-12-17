import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.env.PCA_TEST_URL || 'http://127.0.0.1:8000';
const browser = await chromium.launch({
  headless: true, args: ['--no-sandbox','--disable-dev-shm-usage'],
  executablePath: process.env.PCA_TEST_CHROMIUM || undefined,
});
try {
  for (const [width,touch,reduced] of [[1440,false,false],[390,true,false],[390,true,true]]) {
    const context=await browser.newContext({
      viewport:{width,height:870},hasTouch:touch,isMobile:touch,reducedMotion:reduced?'reduce':'no-preference',
    });
    try {
      const page=await context.newPage();
      const errors=[];page.on('pageerror',e=>errors.push(String(e)));
      await page.route('https://cdn.jsdelivr.net/**',route=>route.abort());
      const r=await page.goto(base+'/notes/prml.html#pca-plane',{waitUntil:'domcontentloaded'});
      assert.equal(r.status(),200);
      const lab=page.locator('#pca-plane'), next=lab.locator('[data-plane-next]'), back=lab.locator('[data-plane-prev]');
      const orbit=lab.locator('[data-plane-turn="1"]'), canvas=lab.locator('canvas'), pause=lab.locator('[data-plane-pause]');
      const act=control=>touch?control.tap():control.click();
      const read=k=>lab.getAttribute('data-plane-'+k);
      const snap=()=>canvas.evaluate(c=>c.toDataURL());
      const stable=n=>page.waitForFunction(n=>{
        const d=document.querySelector('#pca-plane').dataset;
        return d.planeStep===String(n)&&d.planeMotion==='still';
      },n,{timeout:7000});
      const flight=()=>page.waitForFunction(()=>{
        const d=document.querySelector('#pca-plane').dataset;
        return d.planeStep==='4'&&d.planeMotion==='moving'&&+d.planeProjection>.28&&+d.planeProjection<.75;
      },null,{timeout:6500});
      await page.waitForSelector('#pca-plane[data-plane-ready=true]');
      await canvas.scrollIntoViewIfNeeded();
      await act(next);await stable(2);
      await act(next);await stable(3);
      const before=await read('view');
      await (touch?orbit.tap():orbit.press('Enter'));
      await stable(3);
      const fixedView=await read('view');
      assert.notEqual(fixedView,before,'illustration orbit really moved');
      const beforePixels=await snap();

      await act(next);
      if(reduced){
        await stable(4);
        assert.equal(await read('projection'),'1.000');
        assert.equal(await read('view'),fixedView,'reduce keeps the selected camera too');
        assert.ok(await pause.isDisabled());
        assert.notEqual(await snap(),beforePixels,'projection updated actual canvas');
        await act(next);await stable(5);
      }else{
        await flight();
        assert.equal(await read('view'),fixedView,'projection keeps the selected camera');
        const p1=Number(await read('projection')), pose1=await snap();
        assert.notEqual(pose1,beforePixels,'the actual canvas changed with projection');
        await act(pause);
        assert.equal(await read('motion'),'paused');
        const p2=await read('projection'),pose2=await snap();
        await page.waitForTimeout(145);
        assert.equal(await read('projection'),p2);
        assert.equal(await snap(),pose2,'pause freezes the actual pixels');
        assert.ok(Number(p2)>=p1);
        await act(next); // A paused projection resumes, queues the final stage, but does not turn yet.
        assert.equal(await read('step'),'4');
        assert.equal(await read('advance'),'queued');
        assert.equal(await read('view'),fixedView);
        await act(back);await stable(3); // Back cancels the pending advance, and reverses in the same view.
        assert.equal(await read('advance'),'idle');
        assert.equal(await read('view'),fixedView);
        assert.equal(await read('projection'),'0.000');

        // Capture every rendered state through the projection/rotation handoff.
        await lab.evaluate(el=>{
          window.__planeTest=[];
          const push=()=>{
            const d=el.dataset;
            window.__planeTest.push([d.planeStep,d.planeProjection,d.planeFlat,d.planeView]);
          };
          new MutationObserver(push).observe(el,{attributes:true,attributeFilter:['data-plane-step','data-plane-projection','data-plane-flat']});
          push();
        });
        await act(next);await flight();
        if(touch)await next.tap();
        else{await canvas.focus();await page.keyboard.press('ArrowRight');}
        assert.equal(await read('step'),'4','an early single Next does not rotate immediately');
        assert.equal(await read('advance'),'queued');
        await stable(5);
        const trace=await page.evaluate(()=>window.__planeTest);
        const startOf5=trace.findIndex(state=>state[0]==='5');
        assert.ok(startOf5>0,'one early Next eventually reaches stage 5');
        assert.ok(trace.slice(0,startOf5).some(s=>s[0]==='4'&&s[1]==='1.000'&&s[2]==='0.000'&&s[3]===fixedView),
          'the completed projection was drawn in the original camera before rotation');
        assert.ok(trace.slice(startOf5).every(s=>s[1]==='1.000'),'no moving projection during PC1/PC2 rotation');
        assert.ok(trace.slice(0,startOf5).filter(s=>s[0]==='4').every(s=>s[3]===fixedView),
          'the camera is fixed for the whole rendered projection');
      }
      assert.equal(await read('flat'),'1.000');
      assert.notEqual(await read('view'),fixedView);
      await act(back);await stable(4);
      assert.equal(await read('view'),fixedView,'back from PC1/PC2 restores the chosen 3D view');
      assert.equal(await read('projection'),'1.000');
      assert.equal(await read('flat'),'0.000');
      assert.deepEqual(errors,[]);
      console.log('PASS PCA projection handoff', width, reduced?'reduced':'animated');
    } finally {
      await context.close();
    }
  }
} finally {
  await browser.close();
}
