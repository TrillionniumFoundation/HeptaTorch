from pathlib import Path
import hashlib,json,stat,types,zipfile

ROOT=Path(__file__).resolve().parent
REPOSITORY=ROOT/'repository'
HERE=REPOSITORY/'tools/current_runtime/f64_factory3485_noalias_resource37_v1'
ARCHIVE=Path('/tmp/heptatorch-entry3485-resource37-complete-readback-v1/actual-v1/complete-originals.zip')
NOALIAS=Path('/tmp/heptatorch-factory3485-noalias-c10d-v1/repository/tools/current_runtime/f64_factory3485_noalias_v1')
ACTUAL=Path('/tmp/heptatorch-factory3485-noalias-c10d-v1/actual-source-controls-v1/source/aggregate.hepta')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return (json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b and p.stat().st_nlink==1,'whole independent copy')
def module(p):
 m=types.ModuleType('_prepare_'+p.parent.name);m.__file__=str(p)
 exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
need(not HERE.exists(),'fresh owned namespace')
rows=[]
with zipfile.ZipFile(ARCHIVE) as z:
 manifest=json.loads(z.read('complete-file-manifest.json'))
 records={r['path']:r for r in manifest['files']}
 def original(p):
  r=records[p];need(r['kind']=='regular','regular archived source')
  b=z.read('tree/'+p);need(pin(b)=={k:r[k] for k in ('bytes','sha256')},'whole archived source pin')
  return b
 # Recreate the fixed BF repository, including its two original aggregate inputs.
 for path,r in records.items():
  if path.startswith('tree/repository/') and r['kind']=='regular':
   write(HERE/'basis/bf/repository'/path.removeprefix('tree/repository/'),original(path))
 old_path=HERE/'basis/bf/repository/tools/current_runtime/f64_factory3485_entry_resource37_v1/resource_headers.py'
 old=module(old_path)
 need(len(old.source_paths())==164,'all164 prior fixed sources')
 for p in old.source_paths():
  b=p.read_bytes();rows.append(dict(path=p.relative_to(HERE).as_posix(),**pin(b),git_blob_sha1=git(b),mode=0o644,role='unchanged_bf_fixed_input'))
 # Preserve the exact successful test producer and both complete generated inverses.
 for name,path in [('full_entry_resource.py','tree/full_entry_resource.py'),('generated-source-inverse.json','tree/generated-source-inverse.json')]:
  p=HERE/'basis/bf'/name;b=original(path);write(p,b)
  rows.append(dict(path=p.relative_to(HERE).as_posix(),**pin(b),git_blob_sha1=git(b),mode=0o644,role='unchanged_bf_test_and_generated_input'))
 p=HERE/'basis/bf/repository/tools/current_runtime/successor_admission/command_routes.py';b=p.read_bytes()
 rows.append(dict(path=p.relative_to(HERE).as_posix(),**pin(b),git_blob_sha1=git(b),mode=0o644,role='unchanged_bf_test_and_generated_input'))
 write(ROOT/'source-inputs/actual-bf3485.hepta',original('tree/source-inputs/actual-bf3485.hepta'))
 noalias=module(NOALIAS/'source.py')
 need(len(noalias.source_paths())==20,'complete noalias20')
 for source in noalias.source_paths():
  before=source.stat();b=source.read_bytes();need(source.stat()==before and source.resolve()==source and before.st_nlink==1,'unchanged source identity')
  p=HERE/'basis/noalias'/source.relative_to(NOALIAS);write(p,b)
  rows.append(dict(path=p.relative_to(HERE).as_posix(),**pin(b),git_blob_sha1=git(b),mode=0o644,role='fixed_noalias_source_input'))
 p=HERE/'basis/noalias/controls.py';b=(NOALIAS/'controls.py').read_bytes();write(p,b)
 rows.append(dict(path=p.relative_to(HERE).as_posix(),**pin(b),git_blob_sha1=git(b),mode=0o644,role='unchanged_noalias_controls'))
 need(len(rows)==len({r['path'] for r in rows})==188,'all188 complete fixed inputs')
 raw=ACTUAL.read_bytes();need(pin(raw)==noalias.SOURCE,'actual E48 source');write(ROOT/'source-inputs/actual-e48.hepta',raw)
 lock=dict(schema='heptatorch.final3485.noalias-resource37-inputs.v1',source=noalias.SOURCE,parent=noalias.PARENT,
  older_parent=old.PARENT,canonical=old.CANONICAL,old_commit='61d9f3b37191dbecc655984f13bdf01e18dd1753',
  noalias_commit='92fb04548cb8d95c6eb9ec708099fff09b948503',fixed_input_count=188,original_noalias_controls_files=1,
  previous_bf_source_paths=164,noalias_source_paths=20,previous_generated_and_test_files=3,
  original149_input_contents_unchanged=True,previous_generated=pin((HERE/'basis/bf/repository/tools/current_runtime/successor_admission/command_routes.py').read_bytes()),
  files=sorted(rows,key=lambda r:r['path']),source_only=True,compiler_executed=False,native_executed=False,Torch_executed=False)
 write(HERE/'inputs.json',enc(lock))
 write(ROOT/'preparation.json',enc(dict(archive=pin(ARCHIVE.read_bytes()),fixed_input_count=188,input_lock=pin(enc(lock)),
  original_bf_driver=pin((HERE/'basis/bf/full_entry_resource.py').read_bytes()),source=noalias.SOURCE,parent=noalias.PARENT,
  source_only=True,no_proof_executed=True,no_native_executed=True)))
 print(json.dumps(dict(root=str(ROOT),lock=pin(enc(lock)),previous_generated=lock['previous_generated'],fixed=188),sort_keys=True))
