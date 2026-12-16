'use strict';
const $=id=>document.getElementById(id);
const session=document.querySelector('meta[name=eco-session]').content;
const pct=v=>v>0&&v<.00005?'&lt;0,01 %':(v*100).toFixed(2).replace('.',',')+' %';
const ms=v=>v.toLocaleString('es-PE')+' ms';
let selected=null,url=null,stream=null,busy=false,ready=false,revision=0,cameraRequest=0;
document.querySelectorAll('[data-icon]').forEach(i=>i.innerHTML=svg(icons[i.dataset.icon]));
const cropEditor=createCropEditor(()=>{error('');resetResult()});
function navigate(){
 const pages=[...document.querySelectorAll('main>section')];
 const id=pages.some(s=>s.id===location.hash.slice(1))?location.hash.slice(1):'inicio';
 pages.forEach(s=>s.hidden=s.id!==id);
 document.querySelectorAll('nav a').forEach(a=>{
  if(a.hash==='#'+id)a.setAttribute('aria-current','page');
  else a.removeAttribute('aria-current');
 });
 if(id!=='clasificador')stopCamera();
 window.scrollTo(0,0);
}
window.addEventListener('hashchange',navigate);
function error(message){$('error').textContent=message;$('error').hidden=!message}
function update(){
 for(const id of ['choose','camera','model','cam','remove','drop','exit','again','crop','undoCrop'])$(id).disabled=busy;
 $('predict').disabled=busy||!ready||!selected;
 $('predict').querySelector('span').textContent=busy?'Analizando…':$('model').value==='compare'?'Comparar modelos':'Clasificar imagen';
 $('remove').hidden=!selected;
 $('choose').querySelector('span').textContent=selected?'Reemplazar':'Elegir foto';
 $('preview').hidden=!selected;
 $('placeholder').hidden=!!selected;
}
function resetResult(){
 for(const id of ['output','maps']){$(id).hidden=true;$(id).replaceChildren()}
 $('again').hidden=true;
 $('empty').hidden=false;
 $('empty').classList.toggle('busy',busy);
 $('empty').querySelector('h3').textContent=busy?'Analizando la imagen…':selected?'Imagen lista':'Esperando una imagen';
 $('empty').querySelector('p').textContent=busy?'La primera carga de cada modelo puede tardar unos segundos.':selected?'Elige el modelo e inicia el análisis.':'Selecciona una foto y pulsa Clasificar imagen.';
 update();
}
function remove(){
 revision++;
 cropEditor.setImage(null);
 if(url)URL.revokeObjectURL(url);
 url=selected=null;
 $('file').value='';
 $('preview').removeAttribute('src');
 error('');resetResult();
}
async function selectFile(file){
 if(!file||busy)return;
 remove();
 const ticket=revision;
 if(!/\.(png|jpe?g)$/i.test(file.name)||!file.size||file.size>12582912)return error('Selecciona una foto JPG o PNG de hasta 12 MB.');
 const candidate=URL.createObjectURL(file);
 try{
  const img=new Image();
  img.src=candidate;
  await img.decode();
  if(ticket!==revision)return;
  const w=img.naturalWidth,h=img.naturalHeight;
  if(Math.min(w,h)<32||w*h>24000000||Math.max(w,h)>12000)return error('Usa una foto de 32 a 12 000 px por lado y hasta 24 megapíxeles.');
  selected=file;url=candidate;
  cropEditor.setImage(img);
 }catch{if(ticket===revision)error('No se pudo leer la foto. Comprueba que sea un JPG o PNG válido.')}
 finally{if(url!==candidate)URL.revokeObjectURL(candidate)}
}
$('choose').onclick=$('drop').onclick=()=>$('file').click();
$('file').onchange=e=>selectFile(e.target.files[0]);
$('remove').onclick=remove;
$('again').onclick=()=>{remove();$('choose').focus()};
for(const name of ['dragenter','dragover','dragleave','drop']){
 $('drop').addEventListener(name,e=>{
  e.preventDefault();
  $('drop').classList.toggle('over',name==='dragenter'||name==='dragover');
  if(name==='drop')selectFile(e.dataTransfer.files[0]);
 });
}
function stopCamera(){
 cameraRequest++;
 stream?.getTracks().forEach(t=>t.stop());
 stream=null;$('video').srcObject=null;
 if($('cameraBox').open)$('cameraBox').close();
}
$('camera').onclick=async()=>{
 error('');
 const ticket=++cameraRequest;
 try{
  const live=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'},width:{ideal:1280}},audio:false});
  if(ticket!==cameraRequest||busy){live.getTracks().forEach(t=>t.stop());return}
  stream=live;
  $('video').srcObject=live;
  $('cameraBox').showModal();
 }catch(e){error(e.name==='NotAllowedError'?'Permite el uso de la cámara en el navegador o elige una foto.':'Cámara no disponible. Comprueba la conexión o elige una foto.')}
};
$('closeCamera').onclick=stopCamera;
$('cameraBox').oncancel=stopCamera;
$('snap').onclick=()=>{
 const video=$('video');
 if(!video.videoWidth)return;
 const canvas=document.createElement('canvas');
 canvas.width=video.videoWidth;canvas.height=video.videoHeight;
 canvas.getContext('2d').drawImage(video,0,0);
 stopCamera();
 canvas.toBlob(b=>b?selectFile(new File([b],'captura.jpg',{type:'image/jpeg'})):error('No se pudo capturar la foto.'),'image/jpeg',.95);
};
window.addEventListener('pagehide',stopCamera);
$('model').onchange=$('cam').onchange=resetResult;
const normalize=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
$('search').oninput=()=>{
 const q=normalize($('search').value);
 let n=0;
 for(const card of $('classes').children){
  card.hidden=!card.dataset.name.includes(q);
  if(!card.hidden)n++;
 }
 $('noMatches').hidden=n!==0;
};
async function statusCheck(){
 try{
  const r=await fetch('/api/status'),d=await r.json();
  if(!r.ok||!d.ready)throw Error();
  const catalog=Object.keys(labels);
  if(catalog.length!==d.classes.length||new Set(d.classes).size!==catalog.length||
     !d.classes.every(key=>Object.hasOwn(labels,key)))throw Error('catalog');
  for(const key of d.classes){
   const [name,description,path]=labels[key];
   const card=document.createElement('article');
   card.className='panel';card.dataset.name=normalize(name+' '+key);
   card.innerHTML='<i>'+svg(path)+'</i><h3>'+name+'</h3><small>'+key+'</small><p>'+description+'</p>';
   $('classes').append(card);
  }
  ready=true;$('status').textContent='Modo local';$('status').className='ok';
 }catch(e){
  $('status').textContent='Sin conexión local';
  error(e.message==='catalog'?'El catálogo no coincide con las etiquetas originales. Reinstala EcoScan AI.':'No se pudo iniciar el motor. Vuelve a abrir EcoScan AI.');
 }
 update();
}
function ranks(items){
 return items.map((p,i)=>
  '<div class="rankRow"><div class="line"><span>'+labels[p.category][0]+
  ' <small lang="en">· '+p.category+'</small></span><b>'+pct(p.score)+'</b></div>'+
  '<div class="track"><div style="width:'+100*p.score+'%"></div></div></div>').join('');
}
function rank(d){
 return '<div class="prediction"><div class="line"><b>'+d.model_name+'</b><small>CPU · '+ms(d.inference_ms)+'</small></div>'+
 '<div class="line"><h2>'+labels[d.category][0]+'</h2><strong>'+pct(d.score)+'</strong></div>'+
 '<div class="line"><span lang="en">'+d.category+'</span><small>Puntuación softmax</small></div>'+
 '<div class="line rankTitle"><h4>Categorías principales</h4><button class="showFive" aria-expanded="false" aria-controls="list-'+d.model+'">Ver 5 categorías</button></div>'+
 '<div class="ranks" id="list-'+d.model+'">'+ranks(d.top3)+'</div>'+
 '<p>'+labels[d.category][1]+'</p></div>';
}
function comparison(data){
 if(!data.results)return '';
 if(data.agree)return '<p class="agreement"><b>Ambos modelos coinciden.</b> La coincidencia no garantiza un acierto.</p>';
 return '<div class="inconclusive" role="status"><h3>'+svg(icons.alert)+'Predicción no concluyente</h3>'+
 '<p>Los modelos eligieron categorías distintas. Aísla una sola pieza o prueba otra foto con mejor luz.</p>'+
 '<button id="retryCrop">'+svg(icons.crop)+'Ajustar encuadre</button>'+
 '<small>Aviso heurístico por discrepancia. Su capacidad para detectar errores no se ha validado experimentalmente.</small></div>';
}
function display(data){
 const results=data.results||[data];
 $('output').innerHTML=comparison(data)+results.map(rank).join('')+
 '<div class="advice"><b>Gestión responsable</b><br>Si ya no lo usas, consulta las opciones de reutilización o llévalo a un punto de recogida de residuos electrónicos.</div>'+
 '<small>Tiempo total del servidor · '+ms(data.request_ms)+'</small>';
 if($('retryCrop'))$('retryCrop').onclick=cropEditor.open;
 $('output').querySelectorAll('.showFive').forEach((button,i)=>{
  button.onclick=()=>{
   const expanded=button.getAttribute('aria-expanded')!=='true';
   button.setAttribute('aria-expanded',String(expanded));
   button.textContent=expanded?'Ver solo 3':'Ver 5 categorías';
   $(button.getAttribute('aria-controls')).innerHTML=ranks(expanded?results[i].top5:results[i].top3);
  };
 });
 $('output').hidden=$('again').hidden=false;
 $('empty').hidden=true;
 for(const d of results){
  if(!d.gradcam&&!d.warning)continue;
  const block=document.createElement('article');block.className='panel';
  block.innerHTML='<h3>Grad-CAM · '+d.model_name+'</h3>';
  if(d.warning)block.append(d.warning);
  else{
   const row=document.createElement('div');row.className='triptych';
   for(const [caption,src] of [[cropEditor.coords()?'Recorte analizado':'Original',cropEditor.preview()],['Mapa de calor',d.heatmap],['Superposición',d.gradcam]]){
    const fig=document.createElement('figure');
    fig.innerHTML='<img alt="'+caption+'"><figcaption>'+caption+'</figcaption>';
    fig.firstChild.src=src;row.append(fig);
   }
   block.append(row);
   block.insertAdjacentHTML('beforeend','<p>Las zonas cálidas indican mayor contribución positiva a la clase predicha. El mapa usa la entrada con relleno de 224 × 224 px y no delimita el objeto con exactitud.</p>');
  }
  $('maps').append(block);$('maps').hidden=false;
 }
 if(matchMedia('(max-width: 800px)').matches&&!$('clasificador').hidden)document.querySelector('.result').scrollIntoView();
}
$('predict').onclick=async()=>{
 if(!ready||busy||!selected)return;
 busy=true;error('');resetResult();
 try{
  const form=new FormData();
  form.append('image',selected,'imagen.jpg');form.append('model',$('model').value);
  if(cropEditor.coords())form.append('crop',cropEditor.coords());
  form.append('gradcam',$('cam').checked?'1':'0');
  const r=await fetch('/api/predict',{method:'POST',body:form});
  const d=await r.json();
  if(r.ok)display(d);else error(d.error);
 }catch{error('No se completó el análisis. Comprueba que EcoScan AI siga abierto.')}
 finally{busy=false;if($('output').hidden)resetResult();else update()}
};
$('exit').hidden=!session;
$('exit').onclick=()=>$('confirm').showModal();
$('cancel').onclick=()=>$('confirm').close();
$('finish').onclick=async()=>{
 try{
  const r=await fetch('/api/close',{method:'POST',headers:{'X-EcoScan':session}});
  if(!r.ok)throw Error();
  stopCamera();remove();
  document.body.innerHTML='<main class="wrap about"><h2>EcoScan AI se ha cerrado</h2><p>Ya puedes cerrar esta pestaña.</p></main>';
 }catch{$('confirm').querySelector('p').textContent='No se pudo contactar con el servidor local. Es posible que ya se haya cerrado.'}
};
navigate();statusCheck();

