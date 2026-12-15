from pathlib import Path, PurePosixPath
import hashlib, io, json, stat, sys, tarfile
def need(ok,message):
 if not ok: raise AssertionError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def read(path):
 a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary '+str(path))
 raw=path.read_bytes();b=path.lstat()
 fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
 need(tuple(getattr(a,k) for k in fields)==tuple(getattr(b,k) for k in fields) and len(raw)==a.st_size,'stable '+str(path))
 return raw,[getattr(a,k) for k in fields]
base=Path('/tmp/scope_saved60001_formal_v1/sealed-v1')
expected=json.loads("{\"archive\":{\"bytes\":2403964,\"git_blob_sha1\":\"ba665ce7ae48479edb4d8a1f1271406a85c00bb1\",\"sha256\":\"312972423ee3eda4973fe77d876109c3443d61e8cd7c25a9d8a9cf7cd2b5de7a\"},\"manifest\":{\"bytes\":61690,\"git_blob_sha1\":\"67b7dc16ca83b4681dfadbc55c5af32b1a8b8465\",\"sha256\":\"7c297a1a154a955f82a8a7e766ef16ba976f20faa85229515a09186a5778a6bd\"}}")
manifest_raw,_=read(base/'member-manifest.json')
need(pin(manifest_raw)==expected['manifest'],'actual remote manifest identity')
manifest=json.loads(manifest_raw)
raw,_=read(base/'complete-source-and-local-SOURCE.tar.xz')
need(pin(raw)==expected['archive'],'archive identity independently reconstructed from10 remote carriers')
seen={};total=0
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz') as tar:
 for member in tar:
  name=member.name;p=PurePosixPath(name)
  need(member.isreg() and not p.is_absolute() and not any(x in ('.','..') for x in p.parts) and name not in seen and name in manifest['members'],'single exact regular member')
  want=manifest['members'][name];payload=tar.extractfile(member).read()
  identity=pin(payload);need(identity=={k:want[k] for k in identity} and member.mode==want['mode'] and member.mtime==0 and member.uid==member.gid==0,'full body and original archive metadata '+name)
  current,physical=read(Path(want['path']))
  need(current==payload and physical==want['physical'],'complete original local body and metadata '+name)
  seen[name]=dict(**identity,archive_mode=member.mode,original_physical=physical)
  total+=len(payload)
need(set(seen)==set(manifest['members']) and len(seen)==114 and total==58711302,'all114 exact members')
result=dict(schema='heptatorch.root.saved60001.formal.full-original-archive-review.v623',status='PASS_FULL114_ORIGINAL_FILES',archive=expected['archive'],manifest=expected['manifest'],member_count=len(seen),total_payload_bytes=total,members=seen,archive_extracted=False,original_inodes_claimed_only_for_unmodified_original_paths=True,product_execution=False)
out=Path('/tmp/heptatorch_root_formal60001_archive_v623');out.mkdir(exist_ok=False,mode=0o700)
with (out/'report.json').open('xb') as f:f.write((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(status=result['status'],members=len(seen),bytes=total,report=pin((out/'report.json').read_bytes())),sort_keys=True))
