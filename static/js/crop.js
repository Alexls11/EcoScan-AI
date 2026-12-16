'use strict';

// Store full-resolution coordinates. Only the on-screen preview uses a canvas.
function createCropEditor(onChange){
 const el=id=>document.getElementById(id);
 const dialog=el('cropBox'),stage=el('cropStage'),frame=el('selection');
 const fields=['x','y','w','h'].map(k=>el('crop-'+k));
 const clamp=(v,min,max)=>Math.min(max,Math.max(min,v));
 let source=null,applied=null,draft=null,drag=null;
 const full=()=>[0,0,source.naturalWidth,source.naturalHeight];

 function render(){
  const [x,y,w,h]=draft,[,,W,H]=full();
  Object.assign(frame.style,{left:x*100/W+'%',top:y*100/H+'%',width:w*100/W+'%',height:h*100/H+'%'});
  el('cropSize').textContent=w+' × '+h+' px';
  fields.forEach((field,i)=>{
   field.min=i<2?0:32;
   field.max=[W-w,H-h,W-x,H-y][i];
   field.value=draft[i];
  });
  el('cropError').hidden=true;
  el('applyCrop').disabled=false;
 }

 function open(){
  if(!source||dialog.open)return;
  const [,,W,H]=full();
  const dx=Math.floor(W*.1),dy=Math.floor(H*.1);
  draft=applied?.slice()||[dx,dy,W-2*dx,H-2*dy];
  if(Math.min(draft[2],draft[3])<32)draft=full();
  el('cropPhoto').src=source.src;
  el('cropFields').open=false;
  render();
  dialog.showModal();
 }
 function commit(region){
  applied=region;
  let preview=source.src;
  if(region){
   const [x,y,w,h]=region;
   const canvas=document.createElement('canvas');
   const scale=Math.min(1,1024/Math.max(w,h));
   canvas.width=Math.max(1,Math.round(w*scale));
   canvas.height=Math.max(1,Math.round(h*scale));
   canvas.getContext('2d').drawImage(source,x,y,w,h,0,0,canvas.width,canvas.height);
   preview=canvas.toDataURL('image/png');
  }
  el('preview').src=preview;
  el('preview').alt=region?'Recorte seleccionado para clasificar':'Foto seleccionada';
  el('crop').querySelector('span').textContent=region?'Editar recorte':'Recortar foto';
  el('undoCrop').hidden=!region;
  el('cropInfo').textContent=region?'Recorte activo · '+region[2]+' × '+region[3]+' px':'';
  onChange();
 }
 function point(e){
  const r=stage.getBoundingClientRect(),[,,W,H]=full();
  return [clamp(Math.round((e.clientX-r.left)*W/r.width),0,W),
          clamp(Math.round((e.clientY-r.top)*H/r.height),0,H)];
 }
 stage.onpointerdown=e=>{
  if(!e.isPrimary||e.button!==0||drag)return;
  const [x,y,w,h]=draft;
  const handle=e.target.dataset.handle;
  let [a,b]=point(e);
  const move=e.target===frame&&draft.join()!==full().join();
  if(handle){
   a=handle.includes('w')?x+w:x;
   b=handle.includes('n')?y+h:y;
  }
  drag={id:e.pointerId,move,a,b,start:draft.slice()};
  stage.setPointerCapture(e.pointerId);
  e.preventDefault();
 };
 function adjust(e){
  if(!drag||drag.id!==e.pointerId)return;
  const [u,v]=point(e),[,,W,H]=full();
  const {a,b,start:[x,y,w,h]}=drag;
  if(drag.move){
   draft=[clamp(x+u-a,0,W-w),clamp(y+v-b,0,H-h),w,h];
  }else{
   const width=Math.max(32,Math.abs(a-u)),height=Math.max(32,Math.abs(b-v));
   draft=[clamp(Math.min(a,u),0,W-width),clamp(Math.min(b,v),0,H-height),width,height];
  }
  render();
 }
 stage.onpointermove=adjust;
 stage.onpointerup=stage.onpointercancel=stage.onlostpointercapture=e=>{
  if(drag?.id!==e.pointerId)return;
  if(e.type==='pointercancel'){draft=drag.start;render()}
  drag=null;
 };
 for(const field of fields)field.oninput=()=>{
  const values=fields.map(f=>f.valueAsNumber);
  const [x,y,w,h]=values,[,,W,H]=full();
  const valid=values.every(Number.isInteger)&&x>=0&&y>=0&&w>=32&&h>=32&&x+w<=W&&y+h<=H;
  el('applyCrop').disabled=!valid;
  el('cropError').hidden=valid;
  if(valid){draft=values;render()}
  else el('cropError').textContent='El área debe medir al menos 32 × 32 px y quedar dentro de la foto de '+W+' × '+H+' px.';
 };
 el('crop').onclick=open;
 el('cancelCrop').onclick=()=>dialog.close();
 dialog.onclose=()=>{drag=null;el('cropPhoto').removeAttribute('src')};
 el('cropFull').onclick=()=>{draft=full();render()};
 el('applyCrop').onclick=()=>{
  const region=draft.join()===full().join()?null:draft.slice();
  dialog.close();
  if(region?.join()!==applied?.join())commit(region);
 };
 el('undoCrop').onclick=()=>commit(null);
 return {
  open,
  setImage(img){
   if(dialog.open)dialog.close();
   source=img;
   applied=null;
   el('cropTools').hidden=!img;
   if(img)commit(null);
  },
  coords:()=>applied?.join(','),
  preview:()=>el('preview').src
 };
}
