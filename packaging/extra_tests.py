"""Run the original verifier through loopback. Check concurrent submissions."""
import os, subprocess, time, sys, re, glob, json, zipfile, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
from threading import Barrier
root=Path(__file__).resolve().parents[1]
portfile=Path(os.environ['LOCALAPPDATA'])/'EcoScanAI_Test/port.txt'
assert not portfile.exists()
p=subprocess.Popen([root/'build/instalada/EcoScan_AI.exe','--test-local'])
for _ in range(180):
    if portfile.exists() and portfile.stat().st_size:break
    assert p.poll() is None
    time.sleep(.5)
port=portfile.read_text()
base='http://127.0.0.1:'+port
s=requests.Session()
s.trust_env=False
token=re.search('eco-session" content="([a-f0-9]+)"',s.get(base,timeout=5).text)[1]
try:
    source=next(root.glob('*R2*.zip'))
    subprocess.run([sys.executable,'verificar_web.py',source,'--puerto',port],check=True)
    ref=json.loads((root/'models/referencias_piloto.json').read_text('utf8'))['samples'][0]
    with zipfile.ZipFile(source) as z:
        photo=next(d for n in z.namelist() if hashlib.sha256(d:=z.read(n)).hexdigest()==ref['sha256'])
    start=Barrier(3)
    def submit(i):
        client=requests.Session()
        client.trust_env=False
        start.wait(timeout=5)
        resp=client.post(base+'/api/predict',files={'image':('test.jpg',photo)},data={'gradcam':'1','model':'compare'},timeout=30)
        if resp.status_code==200:
            assert resp.json()['agree'] and all(r['gradcam'] and r['heatmap'] for r in resp.json()['results'])
        return resp.status_code
    with ThreadPoolExecutor(max_workers=3) as pool:
        codes=sorted(pool.map(submit,range(3)))
    print(codes,flush=True)
    assert codes==[200,429,429]
    (root/'evidencias/pruebas/concurrencia.json').write_text(json.dumps(dict(codes=codes,compare_maps=True)))
finally:
    s.post(base+'/api/close',headers={'X-EcoScan':token},timeout=5)
    assert p.wait(timeout=20)==0
