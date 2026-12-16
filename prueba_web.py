"""Validación HTTP del servidor real y pruebas de interfaz con Edge local."""
import sys, os, re, json, subprocess, time, zipfile, hashlib, base64, statistics
from pathlib import Path
from io import BytesIO
import requests
from PIL import Image
import numpy as np
from utils.contract import verify_assets

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'evidencias/pruebas'
HOME=Path(os.environ['LOCALAPPDATA'])/'EcoScanAI_Test'
state=HOME/'port.txt'
tag=sys.argv[1]
cmd=sys.argv[2:]
session=requests.Session()
session.trust_env=False
def request(path,**kw):
    return session.request('POST' if kw else 'GET',base+path,timeout=90,**kw)
def post(data,model='efficientnetb0',cam='0'):
    return request('/api/predict',files={'image':('test.jpg',data)},data={'model':model,'gradcam':cam})

def validate():
    classes=verify_assets(ROOT/'models')
    assert request('/api/status').json()['classes']==classes
    assert request('/api/close',headers={'X-EcoScan':'bad'}).status_code==403
    assert request('/api/predict',data={}).status_code==400
    assert request('/api/predict',headers={'Origin':'https://example.org'}).status_code==403
    assert post(b'no es imagen').status_code==400
    assert post(b'x','wrong').status_code==400
    assert post(b'x'*(13*1024*1024)).status_code==413
    for kind,size in [('GIF',(100,100)),('PNG',(31,32)),('PNG',(12001,40)),('PNG',(5000,5000))]:
        buf=BytesIO()
        Image.new('L',size).save(buf,kind)
        assert post(buf.getvalue()).status_code==400
    buf=BytesIO()
    Image.new('L',(160,80)).save(buf,'PNG')
    png=post(buf.getvalue()).json()
    assert not png['gradcam'] and len(png['scores'])==23
    refs=json.loads((ROOT/'models/referencias_piloto.json').read_text('utf8'))['samples']
    with zipfile.ZipFile(next(ROOT.glob('*R2*.zip'))) as z:
        photos={hashlib.sha256(d:=z.read(n)).hexdigest():d for n in z.namelist()}
    results=[]
    for r in refs:
        photo=photos[r['sha256']]
        for key,q in r['scores'].items():
            response=post(photo,key,'1')
            assert response.ok,response.text[:300]
            d=response.json()
            local=np.array(d['scores'])
            same=int(local.argmax())==int(np.argmax(q)) and d['category']==r['category']==classes[local.argmax()]
            close=bool(np.allclose(local,q,rtol=2e-3,atol=2e-4))
            assert d['top5']==[dict(category=classes[i],score=local[i]) for i in np.argsort(-local,kind='stable')[:5]]
            assert d['top3']==d['top5'][:3]
            for name in ['gradcam','heatmap']:
                with Image.open(BytesIO(base64.b64decode(d[name].split(',')[1]))) as im:
                    assert im.size==(224,224)
                    im.verify()
            results.append(dict(sha256=r['sha256'],model=key,category=d['category'],same_argmax=same,
                scores_within_tolerance=close,max_abs_delta=float(np.max(abs(local-q))),
                gradcam_available=bool(d['gradcam']),request_ms=d['request_ms'],inference_ms=d['inference_ms']))
            assert same and close
    assert len(results)==14
    photo=photos[refs[3]['sha256']]
    for key in ['efficientnetb0','mobilenetv2','compare']:
        obj=post(photo,key).json()
        if key=='compare':
            assert obj['agree'] and len(obj['results'])==2
        for d in obj.get('results',[obj]):
            assert d['category']=='Mouse' and not d['gradcam']
            assert np.allclose(d['scores'],refs[3]['scores'][d['model']],rtol=2e-3,atol=2e-4)
    (OUT/(tag+'.json')).write_text(json.dumps(dict(passed=True,samples=7,predictions=results,
        checks=['PNG','JPEG','413','400','corrupt','dimensions','format','origin','close-token','top3','top5','compare','no-cam','heatmap']),indent=2),'utf8')
    print('OK HTTP + Kaggle 14/14',tag,flush=True)
    if 'NODE_EXE' in os.environ:
        subprocess.run([os.environ['NODE_EXE'],'packaging/ui.cjs',base,tag],input=photo,check=True,timeout=150)

if __name__=='__main__':
    assert not state.exists(),'Ya hay una instancia de prueba de EcoScan AI.'
    env=os.environ.copy()
    if tag!='fuente':
        env.update(PATH=os.environ['SystemRoot']+'\\System32;'+os.environ['SystemRoot'],PYTHONPATH='',PYTHONHOME='')
    p=subprocess.Popen(cmd+['--test-local'],env=env)
    for _ in range(180):
        if state.exists() and state.stat().st_size:break
        assert p.poll() is None,'Error de arranque'
        time.sleep(.5)
    base='http://127.0.0.1:'+state.read_text('ascii')
    home=request('/').text
    token=re.search('eco-session" content="([a-f0-9]+)"',home)[1]
    try:
        duplicate=subprocess.run(cmd+['--test-local'],env=env,timeout=30,check=True)
        assert p.poll() is None and base.endswith(state.read_text('ascii'))
        validate()
    finally:
        if state.exists() and p.poll() is None and 'NODE_EXE' in os.environ:
            time.sleep(1)
        if state.exists():
            request('/api/close',headers={'X-EcoScan':token})
        assert p.wait(timeout=30)==0 and not state.exists()
        print('Cierre correcto',flush=True)

