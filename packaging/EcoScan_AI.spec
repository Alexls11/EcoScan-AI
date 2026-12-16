from pathlib import Path
import sys
from PyInstaller.utils.hooks import copy_metadata, collect_submodules
root = Path(SPECPATH).parent
sys.path.insert(0,str(root))
from utils.contract import verify_assets, MODELS
verify_assets(root/'models')
data = [(str(root/d), d) for d in ('templates','static')]
for name in ['class_to_idx.json', 'manifest_cache_original.json', *[m['file'] for m in MODELS.values()]]:
    data.append((str(root/'models'/name), 'models'))
for package in ('keras','tensorflow','numpy','h5py','Flask','Werkzeug','optree','ml_dtypes','rich'):
    data += copy_metadata(package)
a = Analysis([str(root/'launcher.py')], pathex=[str(root)], datas=data,
    hiddenimports=collect_submodules('PIL')+['optree','h5py','keras','tensorflow','app'],
    excludes=['IPython','matplotlib','torch','jax','pandas','cv2','scipy','pytest','notebook','pip','clang'])
# Windows 10/11 provide UCRT. Install the official VC runtime only if needed.
a.binaries = [b for b in a.binaries if not b[0].lower().startswith(
    ('api-ms-win-', 'ucrtbase.dll','msvcp140.dll','vcruntime140_threads.dll'))]
pyz = PYZ(a.pure)
exe = EXE(pyz,a.scripts,[],exclude_binaries=True,name='EcoScan_AI',console=False,
          upx=False,icon=str(root/'static/EcoScan.ico'))
coll = COLLECT(exe,a.binaries,a.datas,upx=False,name='EcoScan_AI')

