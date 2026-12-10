#!/usr/bin/env python3
"""Archive every present immutable v1/v2 same-view evidence file, preserving failed runs."""
from pathlib import Path
import hashlib,io,json,stat,tarfile,time
BASE=Path('/home/qq/heptatorch-work/20261210-96be4b2d/same-view-mutation')
OUTPUT=BASE/'exports-actual-v1-v2'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def stable(path):
 a=path.lstat()
 assert stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1
 raw=path.read_bytes();b=path.lstat()
 assert (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns,a.st_mode)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns,b.st_mode)
 assert len(raw)==a.st_size
 return raw,stat.S_IMODE(a.st_mode)
def main():
 started=time.monotonic();OUTPUT.mkdir(exist_ok=False)
 paths=[]
 for label in ('v1','v2'):
  root=BASE/label
  for p in sorted(root.rglob('*')):
   assert not p.is_symlink()
   if p.is_file():paths.append((p,str(p.relative_to(BASE))))
   else:assert p.is_dir()
 for name in ('v1-first-failure-wire-diagnosis.json','v1-first-failure-owner-topology.json',
              'v2-first-failure-history-order.json','v2-case-summary.json'):
  paths.append((BASE/name,'diagnostics/'+name))
 rows={}
 for p,name in paths:
  raw,mode=stable(p);rows[name]=dict(bytes=len(raw),sha256=sha(raw),mode=mode)
 manifest=dict(schema='heptatorch.same-view.complete-v1-v2-original-evidence.v1',files=rows,
 original_files=len(rows),original_bytes=sum(r['bytes'] for r in rows.values()),
 v1_incomplete_observer_failure_preserved=True,v2_actual_cases=24,v2_actual_passed=6,v2_actual_failed=18,
 native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 manifest_raw=data(manifest)
 (OUTPUT/'complete-native-evidence-manifest.json').write_bytes(manifest_raw)
 archive=OUTPUT/'complete-native-evidence.tar.xz'
 print(json.dumps(dict(stage='compressing-complete-evidence',files=len(rows),bytes=manifest['original_bytes'])),flush=True)
 with tarfile.open(archive,'w:xz',format=tarfile.PAX_FORMAT,preset=6) as tar:
  for p,name in paths:
   raw,mode=stable(p);assert rows[name]==dict(bytes=len(raw),sha256=sha(raw),mode=mode)
   info=tarfile.TarInfo(name);info.size=len(raw);info.mode=mode;info.uid=info.gid=0;info.mtime=0
   tar.addfile(info,io.BytesIO(raw))
  info=tarfile.TarInfo('MANIFEST.json');info.size=len(manifest_raw);info.mode=0o644;info.mtime=0
  tar.addfile(info,io.BytesIO(manifest_raw))
 print(json.dumps(dict(stage='verifying-every-complete-member',archive_bytes=archive.stat().st_size)),flush=True)
 seen=set()
 with tarfile.open(archive,'r|xz') as tar:
  for info in tar:
   assert info.isfile() and info.name not in seen
   seen.add(info.name);raw=tar.extractfile(info).read()
   if info.name=='MANIFEST.json':assert raw==manifest_raw and info.mode==0o644
   else:assert rows[info.name]==dict(bytes=len(raw),sha256=sha(raw),mode=info.mode)
 assert seen==set(rows)|{'MANIFEST.json'}
 for p,name in paths:
  raw,mode=stable(p);assert rows[name]==dict(bytes=len(raw),sha256=sha(raw),mode=mode)
 packed,mode=stable(archive)
 receipt=dict(schema='heptatorch.same-view.complete-v1-v2-evidence-bundle.v1',
 status='PASS_COMPLETE_MEMBER_BYTES_MODES_AND_HASHES_ROUNDTRIP',
 archive=str(archive),archive_bytes=len(packed),archive_sha256=sha(packed),
 manifest_sha256=sha(manifest_raw),original_files=len(rows),original_bytes=manifest['original_bytes'],
 all_original_members_rechecked=True,all_archive_members_read_and_compared=True,
 complete_v1_failures_preserved=True,complete_v2_24case_execution_preserved=True,
 no_failed_case_promoted_to_PASS=True,native_executed=False,Torch_executed=False,
 seconds=time.monotonic()-started,native_qualification_transferred=False)
 (OUTPUT/'bundle.json').write_bytes(data(receipt))
 print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=='__main__':main()
