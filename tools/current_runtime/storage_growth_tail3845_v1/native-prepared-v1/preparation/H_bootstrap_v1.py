import hashlib,json,os,runpy,sys
from pathlib import Path,PurePosixPath
ROOT=Path('/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
os.umask(0o022)
payload=json.load(sys.stdin)
assert set(payload)=={'files','source_index'}
files=payload['files'];index_raw=files['runtime-source-index.json'].encode()
assert pin(index_raw)==payload['source_index']
index=json.loads(index_raw)['files']
assert len(index)==36 and set(files)==set(index)|{'runtime-source-index.json'}
for name,want in index.items():
 p=PurePosixPath(name);assert not p.is_absolute()and '..'not in p.parts and str(p)==name
 assert type(files[name])is str and pin(files[name].encode())==want
ROOT.mkdir(parents=True,exist_ok=False)
package=ROOT/'package';package.mkdir()
for name,text in files.items():
 p=package/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(text.encode())
 p.chmod(0o644);assert p.read_bytes()==text.encode()
with(ROOT/'installed-source-index.json').open('xb')as f:f.write(index_raw)
os.chdir(ROOT)
runpy.run_path(str(package/'guard.py'),run_name='__main__')
