import hashlib, json
from pathlib import Path
MODELS = {
    'efficientnetb0': {'label':'EfficientNetB0 FT','id':'E12_fine_tuning_42','file':'efficientnetb0_ft.keras','sha256':'d6ca37c80575161b49333b870f3b60e7c7d44baf3ad45b6905232970937d268c','params':4216506},
    'mobilenetv2': {'label':'MobileNetV2 FT','id':'E11_fine_tuning_42','file':'mobilenetv2_ft.keras','sha256':'c3bffa5d7dd55e9b92c720c24ebdfb497d128bf8ab21e088ff75825e71719e9e','params':2424919},
}
CACHE_SHA='929ec2078a8f11ff76ed05ddddc9071b1790ce58655769b07c0275afdfed655a'
def sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()
def verify_assets(root):
    root=Path(root)
    required=['class_to_idx.json','manifest_cache_original.json']+[v['file'] for v in MODELS.values()]
    missing=[n for n in required if not (root/n).is_file()]
    if missing: raise ValueError('Faltan archivos en models/: '+', '.join(missing)+'. Extrae el ZIP de Kaggle en la raíz del proyecto.')
    manifest=root/'manifest_cache_original.json'
    if sha256(manifest)!=CACHE_SHA: raise ValueError('Manifiesto original incorrecto.')
    info=json.loads(manifest.read_text(encoding='utf-8'))
    mapping=root/'class_to_idx.json'
    if sha256(mapping)!=info['sha256_class_to_idx']: raise ValueError('El mapa de clases no coincide con el original.')
    classes=json.loads(mapping.read_text(encoding='utf-8'))
    if not isinstance(classes,dict) or len(classes)!=23 or any(type(v)!=int for v in classes.values()) or sorted(classes.values())!=list(range(23)):
        raise ValueError('Mapa de clases inválido.')
    for m in MODELS.values():
        if sha256(root/m['file'])!=m['sha256']: raise ValueError('Checkpoint incorrecto: '+m['file'])
    return [k for k,v in sorted(classes.items(),key=lambda x:x[1])]
