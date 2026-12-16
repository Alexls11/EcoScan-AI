"""Mediciones locales repetibles, sin extraer fotos ni escribir imágenes."""
from io import BytesIO
from time import perf_counter
import json, hashlib, zipfile, sys, statistics
from app import ROOT, create_app

sample=json.loads((ROOT/'models/referencias_piloto.json').read_text('utf8'))['samples'][0]
with zipfile.ZipFile(next(ROOT.glob('*R2*.zip'))) as z:
    data=next(d for n in z.namelist() if hashlib.sha256(d:=z.read(n)).hexdigest()==sample['sha256'])
rows=[]
start=perf_counter()
with create_app().test_client() as c:
    assert c.get('/api/status').status_code==200
    init=round((perf_counter()-start)*1000,2)
    for model in sample['scores']:
        for cam in ('0','1'):
            for i in range(4):
                t=perf_counter()
                r=c.post('/api/predict',data={'image':(BytesIO(data),'test.jpg'),'model':model,'gradcam':cam})
                total=round((perf_counter()-t)*1000,2)
                d=r.json
                assert r.status_code==200 and d['category']==sample['category'] and bool(d['gradcam'])==(cam=='1'),d.get('error')
                rows.append(dict(model=model,gradcam=cam=='1',iteration=i,total_ms=total,inference_ms=d['inference_ms'],bytes=len(r.data)))
            print(model,cam,statistics.median(x['total_ms'] for x in rows[-3:]),flush=True)
(ROOT/'evidencias/pruebas'/sys.argv[1]).write_text(json.dumps(dict(sha256=sample['sha256'],init_ms=init,runs=rows),indent=2),'utf8')
