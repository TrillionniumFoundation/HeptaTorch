import base64,hashlib,io,json,os,stat,tarfile
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/'publication-v2'
O.mkdir(exist_ok=False)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644)
 assert p.read_bytes()==b
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
repo=R/'repository';report=O/'reports/f64_factory3485_argument_python_compat_v1/finite-controls-v1'
report.mkdir(parents=True)
inputs=[R/'controls.py',R/'execution-original.json',R/'package.py',R/'packaging-v1-failure.json',*(R/'prepared-v1').rglob('*'),*(R/'controls-v1').rglob('*')]
inputs=sorted([p for p in inputs if p.is_file() or p.is_symlink()],key=lambda p:str(p.relative_to(R)))
manifest=[];archive=report/'complete-originals.tar.xz'
with tarfile.open(archive,'x:xz',format=tarfile.PAX_FORMAT) as t:
 for p in inputs:
  s=p.lstat();name=str(p.relative_to(R));i=tarfile.TarInfo(name);i.mode=stat.S_IMODE(s.st_mode);i.uid=0;i.gid=0;i.mtime=0
  if p.is_symlink():
   i.type=tarfile.SYMTYPE;i.linkname=os.readlink(p);t.addfile(i)
   manifest.append(dict(path=name,type='symlink',target=i.linkname,mode=i.mode))
  else:
   b=p.read_bytes();i.size=len(b);t.addfile(i,io.BytesIO(b))
   assert all(getattr(p.lstat(),k)==getattr(s,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns'))
   manifest.append(dict(path=name,type='file',mode=i.mode,**pin(b)))
archive.chmod(0o644)
actual=[]
with tarfile.open(archive,'r:xz') as t:
 for m in t:
  if m.issym():actual.append(dict(path=m.name,type='symlink',target=m.linkname,mode=m.mode))
  else:
   assert m.isfile();b=t.extractfile(m).read()
   actual.append(dict(path=m.name,type='file',mode=m.mode,**pin(b)))
assert actual==manifest
for p in sorted(repo.rglob('*')):
 if p.is_file():save(O/p.relative_to(repo),p.read_bytes())
for name,source in [('controls.py',R/'controls.py'),('preparation-report.json',R/'prepared-v1/report.json'),('control-report.json',R/'controls-v1/report.json'),('execution-original.json',R/'execution-original.json'),('package.py',Path(__file__))]:save(report/name,source.read_bytes())
save(report/'complete-originals-manifest.json',encoded(dict(schema='heptatorch.argument-python-compatibility.complete-originals.v1',members=manifest,archive=pin(archive.read_bytes()),complete_members_replayed=True,qualification_scope='finite source derivation controls only',Python314_source_CLI_executed=False,original_semantic_controls_executed=False,HIA_executed=False,Torch_executed=False)))
save(report/'README.md',b'# Explicit Python version compatibility\n\nThe fixed argument producer and its original controls retain complete copies of all thirteen original files. Only their entry version predicates are broadened from CPython 3.12 to the explicit pair 3.12 and 3.14. The whole byte and AST inverses are recorded.\n\nActual local source preparation and finite controls passed: 12 positive checks and 18 refusals. These checks do not execute the original complete HIA source gates or the original 18 semantic and 2 whole-parent controls on Python 3.14. Those remain mandatory separate target-interpreter processes before a new cold build. No native, Torch, F64, or original35 qualification is granted.\n\nThe complete original archive preserves the intentional symlink and mode-0600 negative-control objects. They are evidence records, not source deployment inputs. The saved outer execution objects are exact exec_command returns and are not asserted to provide separate stdout/stderr streams.\n')
files=[]
for p in sorted(O.rglob('*')):
 if p.is_file():
  b=p.read_bytes();files.append(dict(path=str(p.relative_to(O)),mode='100644',**pin(b),git_sha1=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest(),base64=base64.b64encode(b).decode()))
save(R/'publication-files-v2.json',encoded(files))
print(json.dumps(dict(files=len(files),bytes=sum(x['bytes'] for x in files),archive=pin(archive.read_bytes()),manifest_files=len(manifest),output=str(O))))
