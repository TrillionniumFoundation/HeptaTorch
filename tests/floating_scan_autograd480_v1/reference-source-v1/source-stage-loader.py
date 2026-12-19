from pathlib import Path
import hashlib,json,os,sys
os.umask(0o022)
b=sys.stdin.buffer.read(709793)
assert len(b)==709792 and hashlib.sha256(b).hexdigest()=="1a87fece8eb2651a95f9dac4427e7b018466ceec8bdb674477c11cfc9222a644"
d=json.loads(b);root=Path("/tmp/HeptaTorch-floating-scan-ad480-reference-source-H-v1");root.mkdir(parents=True,exist_ok=False);package=root/'package';package.mkdir()
for row in d['files']:
 p=Path(row['path']);assert not p.is_absolute() and '..'not in p.parts and '\\\\'not in row['path'];p=package/p;p.parent.mkdir(parents=True,exist_ok=True);raw=row['content'].encode();assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
 with p.open('xb')as f:f.write(raw)
 p.chmod(0o644);assert p.read_bytes()==raw
assert {p.relative_to(package).as_posix()for p in package.rglob('*')if p.is_file()}=={r['path']for r in d['files']}
check=package/'check_source.py';sys.argv=[str(check),'--output',str(root/'complete-source-gate.json')]
exec(compile(check.read_bytes(),str(check),'exec'),{'__name__':'__main__','__file__':str(check)})
