const {chromium}=require('playwright'),fs=require('fs'),assert=require('assert/strict');
const [base,tag]=process.argv.slice(2);
const buffer=fs.readFileSync(0);
(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true});
 try{
 const p=await b.newPage({viewport:{width:1440,height:960},reducedMotion:'reduce'});
 const errors=[],external=[];
 p.on('pageerror',e=>errors.push(e.message));
 await p.route('**/*',route=>{
  const url=route.request().url();
  if(url.startsWith(base+'/'))return route.continue();
  external.push(url.split(':')[0]);return route.abort();
 });
 const shot=async(name,fullPage=true)=>{
  await p.evaluate(async()=>{await Promise.all([...document.images].filter(i=>i.getAttribute('src')).map(i=>i.decode()))});
  await p.screenshot({path:'evidencias/capturas/'+name+'.png',fullPage});
 };
 const click=sel=>p.locator(sel).click();
 const fit=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 const nav=async page=>{await click('nav a[href="#'+page+'"]');await p.waitForSelector('#'+page);await fit()};
 await p.goto(base);await p.waitForSelector('#status.ok');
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
 const report={edge:b.version(),tag,errors,external,viewport:[1440,1024,768,390,320],camera:'denegación simulada',photo:'referencias_piloto.samples[3]',passed:true};
 fs.writeFileSync('evidencias/pruebas/ui_'+tag+'.json',JSON.stringify(report,null,2));
 console.log(report);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
