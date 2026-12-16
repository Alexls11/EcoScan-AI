# Ejecutar en una celda de un nuevo notebook Kaggle (CPU; Internet Off).
# Inputs: 02, 05, 17 (E11), 18 (E12), 21 R2. No dataset de imágenes.
from pathlib import Path
import hashlib, json, zipfile, csv
import numpy as np
I=Path('/kaggle/input')
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def one(seq, label):
    p=sorted(set(seq)); assert len(p)==1, f'{label}: se esperaba un archivo, encontrados {p}'
    return p[0]
prep=one((p.parent for p in I.rglob('dataset_particionado.csv') if p.parent.name=='Preparacion'),'02')
assert sha(prep/'dataset_particionado.csv')=='e6e24355e603109ac7d000dfbd190510e969280856b5f14d42cdcdd2b88e6feb'
manifest=one((p for p in I.rglob('manifest.json') if p.parent.name=='cache' and p.parent.parent.name=='Pipeline_Optimizado'),'05')
assert sha(manifest)=='929ec2078a8f11ff76ed05ddddc9071b1790ce58655769b07c0275afdfed655a'
labels=prep/'class_to_idx.json'; assert sha(labels)==json.loads(manifest.read_text())['sha256_class_to_idx']
mapping=json.loads(labels.read_text()); assert sorted(mapping.values())==list(range(23))
files={'models/class_to_idx.json':labels,'models/manifest_cache_original.json':manifest}
models=[('E12_fine_tuning_42','E12_Fine_Tuning_EfficientNetB0','efficientnetb0','d6ca37c80575161b49333b870f3b60e7c7d44baf3ad45b6905232970937d268c'),('E11_fine_tuning_42','E11_Fine_Tuning_MobileNetV2','mobilenetv2','c3bffa5d7dd55e9b92c720c24ebdfb497d128bf8ab21e088ff75825e71719e9e')]
for mid,folder,key,h in models:
    p=one((p for p in I.rglob('mejor_modelo.keras') if p.parent.name=='seed_42_fine_tuning' and p.parent.parent.name==folder),mid)
    assert sha(p)==h; files[f'models/{key}_ft.keras']=p
    print('Checkpoint verificado:',mid,h)
# Referencias de las siete fotos propias; no se exportan fotografías ni imágenes de Marketplace.
p=one((p for p in I.rglob('config_externa.json') if p.parent.name=='Validacion_Externa_21'),'21 R2'); ext=p.parent
em=json.loads((ext/'manifest_evidencias.json').read_text()); cfg=json.loads(p.read_text())
assert cfg['n']==15 and cfg['entrenamientos_nuevos']==0 and cfg['principal']==models[0][0] and cfg['modelos']=={m[0]:m[3] for m in models}
for name in ['config_externa.json','inventario_externo_pre_inferencia.csv']+[f'probabilidades_{m[0]}.npy' for m in models]:
    assert sha(ext/name)==em[name],name
with (ext/'inventario_externo_pre_inferencia.csv').open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
assert len(rows)==15
ref=[]
arrays={key:np.load(ext/f'probabilidades_{mid}.npy',allow_pickle=False) for mid,_,key,_ in models}
for a in arrays.values(): assert a.shape==(15,23) and np.isfinite(a).all()
for i,r in enumerate(rows):
    if r['Procedencia']=='propia_declarada':
        assert int(r['Etiqueta'])==mapping[r['Categoria']]
        ref.append({'sha256':r['SHA256'],'category':r['Categoria'],'scores':{k:a[i].tolist() for k,a in arrays.items()}})
assert len(ref)==7 and len({r['sha256'] for r in ref})==7
assert all(np.argmax(r['scores'][key])==mapping[r['category']] for r in ref for key in arrays)
out=Path('/kaggle/working/EcoScan_AI_Modelos_Web.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for arc,p in files.items(): z.write(p,arc)
    z.writestr('models/referencias_piloto.json',json.dumps({'source':'Notebook 21 R2, solo fotografías propias','samples':ref},ensure_ascii=False,indent=2))
with zipfile.ZipFile(out) as z: assert z.testzip() is None and len(z.namelist())==5
print('EXPORTACIÓN COMPLETA:',out,'| 2 checkpoints exactos, 23 etiquetas, 7 referencias; 0 entrenamientos; sin imágenes.')
