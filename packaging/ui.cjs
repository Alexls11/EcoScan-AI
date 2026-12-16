const {chromium}=require('playwright'),fs=require('fs'),assert=require('assert/strict');
const [base,tag]=process.argv.slice(2);
const buffer=fs.readFileSync(0);
(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true});
 try{
 const p=await b.newPage({viewport:{width:1440,height:960},reducedMotion:'reduce'});
 const errors=[],external=[];
 const checks={};
 const dir='evidencias/capturas/v1.0.2/';
 fs.mkdirSync(dir,{recursive:true});
 p.on('pageerror',e=>errors.push(e.message));
 await p.route('**/*',route=>{
  const url=route.request().url();
  if(url.startsWith(base+'/'))return route.continue();
  external.push(url.split(':')[0]);return route.abort();
 });
 const shot=async(name,fullPage=true)=>{
  await p.evaluate(async()=>{await Promise.all([...document.images].filter(i=>i.getAttribute('src')).map(i=>i.decode()))});
  await p.screenshot({path:dir+name+'.png',fullPage});
 };
 const click=sel=>p.locator(sel).click();
 const fit=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 const nav=async page=>{await click('nav a[href="#'+page+'"]');await p.waitForSelector('#'+page);await fit()};
 await p.goto(base);await p.waitForSelector('#status.ok');
 const classes=Object.entries(JSON.parse(fs.readFileSync('models/class_to_idx.json','utf8'))).sort((a,b)=>a[1]-b[1]).map(([k])=>k);
 assert.deepEqual(await p.locator('#classes small').allTextContents(),classes);
 assert.deepEqual(await p.evaluate(()=>Object.keys(labels).sort()),[...classes].sort());
 checks.classMap=classes.length;
 await shot('01_inicio');
 await click('.intro .primary');await p.waitForSelector('#clasificador');
 await shot('02_clasificador');
 await p.setInputFiles('#file',{name:'bad.jpg',mimeType:'image/jpeg',buffer:Buffer.from('bad')});
 await p.waitForSelector('#error');
 await p.setInputFiles('#file',{name:'propia.jpg',mimeType:'image/jpeg',buffer});
 await p.waitForSelector('#preview');
 const analyze=async(value,name,cam=false)=>{
  await p.selectOption('#model',value);await p.locator('#cam').setChecked(cam);
  await click('#predict');await p.waitForSelector('#output',{timeout:45000});
  assert.equal(await p.locator('.prediction').count(),value==='compare'?2:1);
  assert.equal(await p.locator('.track').count(),value==='compare'?6:3);
  assert.equal(await p.locator('.triptych img').count(),cam?3:0);
  assert.match(await p.innerText('#output'),/Ratón/);
  await shot(name);
 };
 await analyze('efficientnetb0','03_efficientnet');
 await analyze('mobilenetv2','04_mobilenet');
 await analyze('efficientnetb0','05_gradcam',true);
 await analyze('compare','06_comparacion');
 assert.equal(await p.locator('.inconclusive').count(),0);
 assert.equal(await p.locator('.agreement').count(),1);
 assert.equal(await p.innerText('.agreement'),'Ambos modelos coinciden.');
 await click('#crop');
 const stage=await p.locator('#cropStage').boundingBox();
 const drag=async(x1,y1,x2,y2)=>{
  await p.mouse.move(x1,y1); await p.mouse.down(); await p.mouse.move(x2,y2,{steps:10}); await p.mouse.up();
 };
 const pt=(x,y)=>[stage.x+x*stage.width,stage.y+y*stage.height];
 await drag(...pt(.04,.04),...pt(.85,.85));
 const initial=await p.innerText('#cropSize');
 const handle=await p.locator('[data-handle="se"]').boundingBox();
 await drag(handle.x+16,handle.y+16,...pt(.90,.95));
 assert.notEqual(initial,await p.innerText('#cropSize'));
 await drag(...pt(.5,.5),...pt(.55,.52));
 await shot('11_recorte',false);
 await click('#cancelCrop');
 assert(await p.isVisible('#output'));
 await click('#crop'); await click('#applyCrop');
 assert(await p.isHidden('#output'));
 await click('#undoCrop');assert(await p.isHidden('#undoCrop'));
 assert((await p.getAttribute('#preview','src')).startsWith('blob:'));
 checks.cropDrawMoveResizeCancelRestore=true;
 if(process.env.ECO_CAPTURE){
  await p.setInputFiles('#file',process.env.ECO_CAPTURE);
  await p.waitForSelector('#preview');await click('#crop');
  await click('#cropFields summary');
  const fill=async(k,n)=>p.fill('#crop-'+k,String(n));
  await fill('w',12);
  assert(await p.isDisabled('#applyCrop'));
  await fill('w',385);await fill('h',238);await fill('x',136);await fill('y',216);
  await click('#applyCrop');
  await p.locator('#cam').setChecked(true);
  const answer=p.waitForResponse(r=>r.url().endsWith('/api/predict'));
  await click('#predict');
  const response=await (await answer).json();
  assert.equal(response.agree,false);
  await p.waitForSelector('.inconclusive');
  assert.match(await p.innerText('.inconclusive'),/Predicción no concluyente/);
  assert.match(await p.innerText('.inconclusive'),/heurístico/);
  assert.equal(await p.locator('.triptych img').count(),6);
  assert.equal(await p.locator('figcaption').first().textContent(),'Recorte analizado');
  for(const [index,result] of response.results.entries()){
   const prediction=p.locator('.prediction').nth(index);
   assert.equal(await prediction.locator('h2').textContent(),await p.evaluate(c=>labels[c][0],result.category));
   await prediction.locator('.showFive').click();
   assert.equal(await prediction.locator('.track').count(),5);
   assert.deepEqual(await prediction.locator('.rankRow small').allTextContents(),result.top5.map(r=>'· '+r.category));
   for(const entry of result.top5)assert.equal(entry.score,result.scores[classes.indexOf(entry.category)]);
  }
  await shot('12_no_concluyente');
  await p.locator('.showFive').first().click();
  assert.equal(await p.locator('.track').count(),8);
  checks.disagreement={source:'Captura adjunta, región de la fotografía',crop:'136,216,385,238',
    categories:response.results.map(r=>r.category),scores:response.results.map(r=>r.score),top5:true};
  await p.setViewportSize({width:390,height:844});
  await fit();await click('#retryCrop');await fit();
  assert.equal(await p.innerText('#cropSize'),'385 × 238 px');
  await click('#cropFull');await click('#applyCrop');assert(await p.isHidden('#undoCrop'));
  await p.setViewportSize({width:1440,height:960});
  await p.setInputFiles('#file',{name:'propia.jpg',mimeType:'image/jpeg',buffer});
  await p.waitForSelector('#preview'); await p.locator('#cam').setChecked(false);
  await click('#predict');await p.waitForSelector('#output');
 }
 await click('#again');assert(await p.isDisabled('#predict'));
 await p.evaluate(b64=>{
  const dt=new DataTransfer();
  dt.items.add(new File([Uint8Array.from(atob(b64),c=>c.charCodeAt(0))],'propia.jpg',{type:'image/jpeg'}));
  document.querySelector('#drop').dispatchEvent(new DragEvent('drop',{dataTransfer:dt}));
 },buffer.toString('base64'));
 await p.waitForSelector('#preview');await click('#remove');
 await p.evaluate(()=>{Object.defineProperty(navigator,'mediaDevices',{configurable:true,value:{getUserMedia:async()=>{throw new DOMException('','NotAllowedError')}}})});
 await click('#camera');await p.waitForSelector('#error');assert.match(await p.innerText('#error'),/Permite/);
 await nav('categorias');assert.equal(await p.locator('#classes article').count(),23);
 await shot('07_catalogo');await p.fill('#search','raton');assert.equal(await p.locator('#classes article:visible').count(),1);
 await p.fill('#search','');await nav('investigacion');await shot('09_investigacion');await nav('acerca');
 for(const width of [1024,768,390,320]){
  await p.setViewportSize({width,height:844});
  for(const name of ['inicio','clasificador','categorias','investigacion','acerca']){
   await nav(name);
   if(width===390&&name==='inicio')await shot('10_movil');
  }
 }
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 await click('#exit');await click('#finish');await p.getByText('EcoScan AI se ha cerrado').waitFor();
 const report={checks,edge:b.version(),tag,errors,external,viewport:[1440,1024,768,390,320],camera:'denegación simulada',photo:'referencias_piloto.samples[3]',passed:true};
 fs.writeFileSync('evidencias/pruebas/ui_'+tag+'.json',JSON.stringify(report,null,2));
 console.log(report);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
