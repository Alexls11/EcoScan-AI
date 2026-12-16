"""Prueba con cliente Flask o por HTTP contra la aplicación instalada en 127.0.0.1."""
import argparse, hashlib, json, zipfile
from io import BytesIO
from pathlib import Path
import numpy as np
from app import create_app, ROOT

class LocalHTTP:
    """Same checks and tolerances through the real local transport."""
    def __init__(self, port):
        import requests
        self.base=f'http://127.0.0.1:{port}'
        self.session=requests.Session()
        self.session.trust_env=False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.session.close()

    def send(self, method, path, **kwargs):
        from types import SimpleNamespace
        r=self.session.request(method,self.base+path,timeout=90,allow_redirects=False,**kwargs)
        return SimpleNamespace(status_code=r.status_code,json=r.json() if path.startswith('/api/') else None)

    def get(self,path):
        return self.send('GET',path)

    def post(self,path,data,content_type=None):
        data=dict(data)
        image=data.pop('image',None)
        files={'image':(image[1],image[0])} if image else {}
        return self.send('POST',path,data=data,files=files)


def main():
    p=argparse.ArgumentParser(); p.add_argument('zip_fotos',type=Path,help='ZIP privado R2 usado en Kaggle'); p.add_argument('--puerto',type=int,help='Puerto local del ejecutable en prueba'); args=p.parse_args()
    refs=json.loads((ROOT/'models/referencias_piloto.json').read_text(encoding='utf-8'))['samples']; assert len(refs)==7
    by_hash={r['sha256']:r for r in refs}; found={}
    with zipfile.ZipFile(args.zip_fotos) as z:
        for f in z.infolist():
            if not f.is_dir() and Path(f.filename).suffix.lower() in ('.jpg','.jpeg','.png') and f.file_size<=12*1024*1024:
                data=z.read(f); h=hashlib.sha256(data).hexdigest()
                if h in by_hash: found[h]=data
    assert set(found)==set(by_hash),'Se requieren las 7 fotografías propias originales, sin editar.'
    report=[]
    with (LocalHTTP(args.puerto) if args.puerto else create_app().test_client()) as c:
        assert c.get('/').status_code==200
        s=c.get('/api/status'); assert s.status_code==200,s.json
        assert len(s.json['classes'])==23
        assert c.post('/api/predict',data={}).status_code==400
        assert c.post('/api/predict',data={'image':(BytesIO(b'no es imagen'),'x.jpg')}).status_code==400
        assert c.post('/api/predict',data={'model':'no_existe','image':(BytesIO(b'x'),'x.jpg')}).status_code==400
        for h,data in found.items():
            r=by_hash[h]
            for key,q in r['scores'].items():
                v=c.post('/api/predict',data={'image':(BytesIO(data),'test.jpg'),'model':key,'gradcam':'1'},content_type='multipart/form-data')
                assert v.status_code==200,v.json
                d=v.json; local=np.array(d['scores']); ref=np.array(q)
                close=bool(np.allclose(local,ref,rtol=2e-3,atol=2e-4)); same=int(local.argmax())==int(ref.argmax()) and d['category']==r['category']
                report.append({'sha256':h,'model':key,'category':d['category'],'same_argmax':bool(same),'scores_within_tolerance':close,'max_abs_delta':float(np.max(np.abs(local-ref))),'gradcam_available':bool(d['gradcam']),'warning':d['warning'],'request_ms':d['request_ms']})
                print(key,r['category'],'argmax',same,'scores',close,'Grad-CAM',bool(d['gradcam']))
    passed=all(r['same_argmax'] and r['scores_within_tolerance'] and (r['gradcam_available'] or r['warning']=='Grad-CAM no produjo activaciones positivas.') for r in report)
    out=ROOT/('evidencias/pruebas/verificar_instalado.json' if args.puerto else 'verificacion_web.json'); out.write_text(json.dumps({'passed':passed,'samples':7,'predictions':report},indent=2),encoding='utf-8')
    print('Informe:',out,'|', 'CORRECTO' if passed else 'REVISAR DIFERENCIAS (no reentrenar)')
    if not passed: raise SystemExit(1)
if __name__=='__main__': main()

