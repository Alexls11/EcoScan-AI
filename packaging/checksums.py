import hashlib
from pathlib import Path
release=Path(__file__).resolve().parents[1]/'release'
setup=release/'EcoScan_AI_Setup.exe'
assert setup.stat().st_size>0
lines=[]
for f in sorted(release.iterdir()):
    if f.name=='SHA256SUMS.txt' or not f.is_file(): continue
    with f.open('rb') as stream:
        digest=hashlib.file_digest(stream,'sha256').hexdigest()
    lines.append(f'{digest}  {f.name}')
    print(f.name, f.stat().st_size, digest)
(release/'SHA256SUMS.txt').write_text('\n'.join(lines)+'\n','ascii')
