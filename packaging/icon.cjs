const fs=require('fs'),{chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true});
 try {
 const p=await b.newPage();
 await p.setContent('<style>*{margin:0}</style>'+fs.readFileSync('static/logo.svg','utf8'));
 const sizes=[16,24,32,48,64,128,256], head=Buffer.alloc(6+16*sizes.length);
 head[2]=1;head[4]=sizes.length;
 let offset=head.length,parts=[head];
 for(const [i,size] of sizes.entries()){
  await p.setViewportSize({width:size,height:size});
  const data=await p.screenshot({omitBackground:true});
  if(size===64)fs.writeFileSync('static/logo.png',data);
  const pos=6+i*16;
  head[pos]=head[pos+1]=size%256;head[pos+4]=1;head[pos+6]=32;
  head.writeUInt32LE(data.length,pos+8);head.writeUInt32LE(offset,pos+12);
  parts.push(data);offset+=data.length;
 }
 fs.writeFileSync('static/EcoScan.ico',Buffer.concat(parts));
 } finally {await b.close()}
})();
