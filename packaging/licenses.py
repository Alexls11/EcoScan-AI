"""Collect installed package notices without copying the virtual environment."""
from importlib.metadata import distribution
from pathlib import Path
from shutil import copyfile
import sys
root=Path(__file__).resolve().parents[1]
out=root/'dist/EcoScan_AI/Licencias'
out.mkdir(exist_ok=True)
entries=(root/'requirements.txt').read_text().splitlines()+['pyinstaller']
entries=[e for e in entries if not e.startswith(('wheel==','libclang=='))]
for entry in entries:
    d=distribution(entry.split('==')[0])
    folder=out/d.name
    folder.mkdir(exist_ok=True)
    for f in d.files:
        if '..' in f.parts or not (f.name.lower().startswith(('license','notice','copying','third_party_notices')) or 'licenses' in f.parts and '.dist-info' in str(f)):
            continue
        if f.suffix in ('.py','.pyc'): continue
        target=folder/Path(*f.parts[1:])
        target.parent.mkdir(parents=True,exist_ok=True)
        copyfile(f.locate(),target)
    if d.name.lower() in ('tensorflow','keras'):
        copyfile(next((out/'absl-py').rglob('LICENSE')),folder/'Apache-2.0.txt')
    assert any(folder.rglob('*')),entry
copyfile(Path(sys.base_prefix)/'LICENSE.txt',out/'Python.txt')
copyfile(Path(sys.base_prefix)/'tcl/tk8.6/license.terms',out/'Tk.txt')
copyfile(root/'build/tools/Inno/license.txt',out/'Inno-Setup.txt')
(out/'Avisos.txt').write_text("""EcoScan AI 1.0.2
TensorFlow © The TensorFlow Authors. Keras © The Keras Authors.
Ambos se distribuyen bajo Apache License 2.0. Se incluyen sus avisos disponibles.
El entorno incluye CPython, Tcl/Tk y el cargador de PyInstaller con su excepción de distribución.
El instalador usa Inno Setup de Jordan Russell y Martijn Laan.
Microsoft Visual C++ Redistributable x64 conserva la licencia de Microsoft.
Componentes y avisos de los paquetes utilizados
"""+'\n'.join(entries),encoding='utf8')
