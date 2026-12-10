#!/usr/bin/env python3
"""Losslessly preserve the failed mixed1052 producer and completed reference preflight."""
from pathlib import Path
import hashlib,io,json,stat,tarfile
ROOT=Path(__file__).resolve().parents[4]
OWN=ROOT/'tools/current_runtime/integrated_activation1052_mixed'
BASE=ROOT.parent
EVIDENCE=OWN/'evidence/failure-v1'
OUT=BASE/'mixed1052/exports-failed-v1'
def sha(data):return hashlib.sha256(data).hexdigest()
def read(path):
 before=path.lstat()
 assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),path
 data=path.read_bytes();after=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 assert fields(before)==fields(after) and len(data)==before.st_size,path
 return data,stat.S_IMODE(before.st_mode)
def tree(path):
 rows={}
 for p in sorted(path.rglob('*')):
  assert not p.is_symlink(),p
  if p.is_file():rows[str(p.relative_to(path))]=p
  else:assert p.is_dir(),p
 return rows
def dump(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with path.open('xb') as f:f.write(raw)
 return raw
def main():
 OUT.mkdir(parents=True,exist_ok=False)
 status=json.loads((EVIDENCE/'authoritative-status.json').read_bytes())
 assert status['state']=='failed' and status['exit_code']==1 and status['output_complete'] and status['output_durable']
 fail=json.loads((BASE/'mixed1052/strict-v1/failure.json').read_bytes())
 assert fail['completed_cases']==8 and fail['index']==8 and fail['status']=='FAIL'
 assert not fail['cleanup_errors']
 roots={'failed-native':BASE/'mixed1052/strict-v1','reference-preflight':BASE/'mixed1052/reference-v1',
        'failure-record':EVIDENCE,'premeasurement-source':OWN/'evidence/premeasurement-v1'}
 populations={prefix:tree(path) for prefix,path in roots.items()}
 sources={prefix+'/'+name:path for prefix,rows in populations.items() for name,path in rows.items()}
 contract=json.loads((OWN/'source-contract.json').read_bytes())
 for name in sorted(set(contract['inputs'])|{'README.md','source-contract.json'}):
  sources['mixed-source/'+name]=OWN/name
 sources['metadata/diagnosis-v1.json']=BASE/'mixed1052/diagnosis-v1.json'
 sources['metadata/pipeline-v1-producer.json']=BASE/'mixed1052/pipeline-v1-producer.json'
 sources['metadata/pack_failed_v1.py']=Path(__file__).resolve()
 manifest={}
 for name,path in sources.items():
  raw,mode=read(path);manifest[name]=dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=mode)
 manifest_raw=dump(OUT/'complete-failed-evidence-manifest.json',manifest)
 archive=OUT/'complete-failed-evidence.tar.xz'
 with tarfile.open(archive,'x:xz',preset=6) as target:
  for name,path in sources.items():
   raw,mode=read(path);row=manifest[name]
   assert len(raw)==row['bytes'] and sha(raw)==row['sha256'] and mode==row['mode']
   member=tarfile.TarInfo(name);member.size=len(raw);member.mode=mode;member.mtime=0
   target.addfile(member,io.BytesIO(raw))
  member=tarfile.TarInfo('complete-failed-evidence-manifest.json')
  member.size=len(manifest_raw);member.mode=0o644;member.mtime=0
  target.addfile(member,io.BytesIO(manifest_raw))
 seen=set()
 with tarfile.open(archive,'r:xz') as check:
  for member in check:
   assert member.isfile() and member.name not in seen
   seen.add(member.name);raw=check.extractfile(member).read()
   if member.name=='complete-failed-evidence-manifest.json':
    assert raw==manifest_raw and member.mode==0o644
   else:
    expected=manifest[member.name]
    assert len(raw)==member.size==expected['bytes'] and sha(raw)==expected['sha256'] and member.mode==expected['mode']
 assert seen==set(manifest)|{'complete-failed-evidence-manifest.json'}
 for prefix,path in roots.items():assert set(tree(path))==set(populations[prefix])
 for name,path in sources.items():
  raw,mode=read(path);row=manifest[name]
  assert len(raw)==row['bytes'] and sha(raw)==row['sha256'] and mode==row['mode']
 packed=archive.read_bytes()
 summary=dict(schema='heptatorch.integrated1052-mixed.failed-execution-archive.v1',
  status='COMPLETE_FAILED_EXECUTION_PRESERVED',native_qualification='FAIL',native_cases_completed=8,
  failing_case=8,failing_field='root.grad.version',expected=2,actual=0,
  original_native_job='1a25f5da513-10ced-2c10',original_native_exit_code=1,
  all_original_files_unchanged=True,complete_archive_bytes_modes_sizes_sha256_roundtrip=True,
  files=len(manifest),original_bytes=sum(row['bytes'] for row in manifest.values()),
  populations={name:len(rows) for name,rows in populations.items()},
  archive=dict(path=str(archive),bytes=len(packed),sha256=sha(packed)),
  manifest=dict(path=str(OUT/'complete-failed-evidence-manifest.json'),bytes=len(manifest_raw),sha256=sha(manifest_raw)),
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 dump(OUT/'bundle.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=='__main__':main()
