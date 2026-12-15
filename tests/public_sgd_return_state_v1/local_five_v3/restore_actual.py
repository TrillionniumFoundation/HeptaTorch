import ast,base64,hashlib,json,os,stat,tarfile
from pathlib import Path,PurePosixPath

ROOT=Path(__file__).resolve().parent
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def need_pin(b,p):assert pin(b)=={k:p[k] for k in ('bytes','sha256','git_blob_sha1')}
index=json.loads((ROOT/'restored-source-pins.json').read_bytes());source=[]
for group,base in [('package',ROOT/'repository/tests/public_sgd_owned_state_v1'),('extra',ROOT),('stream',ROOT)]:
 for name,p in index[group].items():
  path=base/name;b=path.read_bytes()
  if len(b)==p['bytes']+1 and b.endswith(b'\n') and pin(b[:-1])['sha256']==p['sha256']:
   path.write_bytes(b[:-1]);b=path.read_bytes()
  need_pin(b,p)
  if name.endswith('.py'):ast.parse(b.decode(),filename=str(path));source.append(str(path))
plan=json.loads((ROOT/'carrier-plan.json').read_bytes());payload=[]
for row in plan:
 raw=(ROOT/'carriers'/('carrier-'+str(row['index'])+'.json')).read_bytes();need_pin(raw,row['carrier'])
 obj=json.loads(raw);part=base64.b64decode(obj['base64'],validate=True);need_pin(part,row['payload'])
 assert obj['offset']==row['offset']==sum(map(len,payload));payload.append(part)
archive=b''.join(payload)
manifest_raw=(ROOT/'archive-manifest.json').read_bytes()
assert pin(manifest_raw)==dict(bytes=786075,sha256='a9c51d232bc0afe6f8a285c424d4aaa380a7edd2e4e370ce593882a6b327d15a',git_blob_sha1='eb4c54b4fc963f9200370f1e065d9fc71d234ea5')
manifest=json.loads(manifest_raw);need_pin(archive,manifest['archive'])
archive_path=ROOT/'all-original-files.tar.xz'
with archive_path.open('xb') as f:f.write(archive)
destination=ROOT/'restored-original-actual';assert not destination.exists();destination.mkdir()
seen=set();total=0
with tarfile.open(archive_path,'r|xz')as tar:
 for item in tar:
  assert item.isfile() and item.name not in seen and item.name in manifest['files']
  name=PurePosixPath(item.name);assert not name.is_absolute() and '..'not in name.parts
  expected=manifest['files'][item.name];assert item.size==expected['bytes']and item.mode==expected['mode']
  path=destination/item.name;path.parent.mkdir(parents=True,exist_ok=True)
  source_file=tar.extractfile(item);digest=hashlib.sha256();count=0
  with path.open('xb')as out:
   os.fchmod(out.fileno(),item.mode)
   while True:
    block=source_file.read(1<<20)
    if not block:break
    out.write(block);digest.update(block);count+=len(block)
  assert count==expected['bytes']and digest.hexdigest()==expected['sha256']
  seen.add(item.name);total+=count
assert seen==set(manifest['files']) and len(seen)==2032 and total==288044777
report=dict(schema='heptatorch.public-state-migration.complete-archive-restoration.v1',status='PASS_FULL_ORIGINAL_BYTES_AND_MODES',files=len(seen),bytes=total,original_full_manifest=pin(manifest_raw),archive=pin(archive),restored_root=str(destination),original_metadata_preserved_in_manifest=True,current_inode_and_times_not_original=True,source_files_AST=len(source),native_or_Torch_executed=False)
(ROOT/'restoration-report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(report),flush=True)
