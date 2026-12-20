from pathlib import Path
import base64,hashlib,json,runpy,sys,zlib
root=Path('/var/tmp/HeptaTorch-original-resource7-b689-successors-H-v1')
root.mkdir(exist_ok=False)
package=root/'package';package.mkdir()
files=json.loads(zlib.decompress(base64.b64decode(sys.argv[1],validate=True)))
assert set(files)=={'runtime.py','source-proof.py','actual-domain.py','run.py','adapter.py','qualify.py','source-lock.json'}
for name,row in sorted(files.items()):
 assert Path(name).name==name
 raw=row['content'].encode();assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 path=package/name
 with path.open('xb') as handle:handle.write(raw)
 path.chmod(row['mode']);assert path.read_bytes()==raw and path.stat().st_mode&511==row['mode']
sys.argv=[str(package/'run.py'),'--output',str(root/'source-preparation-v1'),'--prepare-only']
runpy.run_path(str(package/'run.py'),run_name='__main__')
