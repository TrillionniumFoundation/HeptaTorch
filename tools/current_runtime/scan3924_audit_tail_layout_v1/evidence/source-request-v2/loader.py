import sys,json,hashlib,os,pathlib,stat
raw=sys.stdin.buffer.read(1048577)
assert len(raw)<=1048576 and hashlib.sha256(raw).hexdigest()=="6b166070fa86b5e3d9084b36afb785f40adaf1ee540a6d6e3c703fb32b08f2c2"
d=json.loads(raw);assert d['schema']=='heptatorch.audit-layout-source-materialization.v1' and len(d['files'])==12
root=pathlib.Path('/tmp/HeptaTorch-scan3924-audit-tail-layout-source-H-v2');assert not root.exists() and not root.is_symlink()
os.umask(0o022);root.mkdir();package=root/'package';package.mkdir()
for row in d['files']:
 name=row['name'];assert pathlib.PurePosixPath(name).name==name and name not in ('','.','..')
 b=row['content'].encode();assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
 p=package/name
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
assert {p.name for p in package.iterdir()}=={r['name'] for r in d['files']}
parent=pathlib.Path('/tmp/HeptaTorch-scanad3924-common-graph-H-v2/generated/aggregate.hepta')
def ident(s):return [s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
s=parent.lstat();assert stat.S_ISREG(s.st_mode) and not parent.is_symlink() and stat.S_IMODE(s.st_mode)==420 and s.st_nlink==1
old=parent.read_bytes();assert ident(s)==ident(parent.lstat())
assert len(old)==12852747 and hashlib.sha256(old).hexdigest()=='e622bfcd33c68df0b267171cfff85cd134d3d3bd808f8c0880fd690184c46f69'
before=(package/'before.hepta').read_bytes();after=(package/'after.hepta').read_bytes();assert old.count(before)==1 and old.count(after)==0
new=old.replace(before,after,1);assert len(new)==12853780 and hashlib.sha256(new).hexdigest()=='66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863' and new.replace(after,before,1)==old
candidate=root/'input-candidate';candidate.mkdir();f=candidate/'aggregate.hepta';f.write_bytes(new);f.chmod(0o644);assert f.read_bytes()==new
(root/'materialization.json').write_text(json.dumps(dict(parent=str(parent),parent_pin=dict(bytes=len(old),sha256=hashlib.sha256(old).hexdigest()),parent_physical=ident(s),candidate=str(f),candidate_pin=dict(bytes=len(new),sha256=hashlib.sha256(new).hexdigest()),source_files=12,native_executed=False),indent=2,sort_keys=True)+'\n')
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(package/'relocate.py'),'--basis-partition','/tmp/HeptaTorch-scan3924-complete31-carry-H-v1/actual/partition','--full-source',str(f),'--output',str(root/'actual')])
