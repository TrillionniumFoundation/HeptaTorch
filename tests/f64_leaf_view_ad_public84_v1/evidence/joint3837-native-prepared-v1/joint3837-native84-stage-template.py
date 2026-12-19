import base64,hashlib,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
ROOT=Path(ROOT_TOKEN)
FILES=FILES_TOKEN
ROOT.mkdir(exist_ok=False);pkg=ROOT/'package';pkg.mkdir()
for row in FILES:
 name=Path(row['path']);assert not name.is_absolute()and '..'not in name.parts
 if 'source_path'in row:
  source=Path(row['source_path']);s=source.lstat()
  assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row['mode']and not source.is_symlink()
  raw=source.read_bytes()
 else:raw=base64.b64decode(row['base64'],validate=True)
 assert len(raw)==row['bytes']and hashlib.sha256(raw).hexdigest()==row['sha256']
 p=pkg/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(raw)
 p.chmod(row['mode']);assert p.read_bytes()==raw and p.stat().st_nlink==1
assert {p.relative_to(pkg).as_posix()for p in pkg.rglob('*')if p.is_file()}=={r['path']for r in FILES}
ref=Path('/tmp/HeptaTorch-leaf-view-ad84-retain800-native-H-v1/fixed-reference-originals.tar.gz').read_bytes()
assert len(ref)==1928520 and hashlib.sha256(ref).hexdigest()=='95836d4713d8719e01547fee9816183fd037822d47b8aa35cd7fad86d5f17382'
p=ROOT/'fixed-reference-originals.tar.gz'
with p.open('xb')as f:f.write(ref)
p.chmod(0o644);assert p.read_bytes()==ref
argv=ARGV_TOKEN
with(ROOT/'materialized-inputs.json').open('x')as f:f.write(json.dumps({'files':[{k:v for k,v in r.items()if k!='base64'}for r in FILES],'reference':{'bytes':len(ref),'sha256':hashlib.sha256(ref).hexdigest()},'argv':argv},sort_keys=True,indent=2)+'\n')
(ROOT/'materialized-inputs.json').chmod(0o644);os.execv(argv[0],argv)
