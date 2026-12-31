"""List every complete source, inverse and actual check in this preparation."""
import base64,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def stable(p):
 before=p.stat();b=p.read_bytes();after=p.stat()
 assert all(getattr(before,k)==getattr(after,k)for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns'))
 return b
a=json.loads(stable(R/'custody/H_binder_info.raw.json'))
b=json.loads(stable(R/'custody/H_binder_read.raw.json'))
c=json.loads(stable(R/'custody/H_binder_after.raw.json'))
raw=base64.b64decode(b['data_base64'],validate=True)
assert a==c and a['version']==b['version']and b['offset']==0 and b['next_offset']==b['size']==56755 and b['eof']is True
assert a['path']==b['path']and a['sha256']==b['chunk_sha256']==hashlib.sha256(raw).hexdigest()
assert raw==stable(R/'original/SOURCE_COLD_BINDING.original.py')
files=[]
for group in ('original','current-controls','prepared-v2','review','custody','process','machine-archive-replay-v1','original30-exact-machine-actual-v1'):
 files.extend((R/group).rglob('*'))
files.extend(R/n for n in ('CI_MACHINE_BINDING.body.py','DERIVE_CURRENT_ORIGINAL32.py','RUN_MACHINE_ARCHIVE_REPLAY.py',
 'VERIFY_PREPARED.py','PREPARED_CHECKS.actual.json','DERIVE_EXACT_MACHINE_CONTROL_TEST.py','RUN_EXACT_ORIGINAL30_MACHINE.py',
 'RUN_EXACT_ORIGINAL30_MACHINE.inverse.json','FREEZE_REVIEW.py','REVIEW.json','ASSEMBLE_DELIVERY.py',
 'history/draft1/CI_MACHINE_BINDING.body.py','history/draft1/DERIVE_CURRENT_ORIGINAL32.py'))
rows=[]
for p in sorted(set(files)):
 if p.is_file():rows.append(dict(name=p.relative_to(R).as_posix(),path=str(p),**pin(stable(p))))
meta=R.parent/'heptatorch-source32-current147-integration-v1/query147/metadata'
for name in ('SOURCE_INDEX.json','ORIGIN_SOURCE_INDEX.json','MEMBER_PATH_MAP.json','PROFILE.json'):
 p=meta/name;rows.append(dict(name='fixed-current-source-metadata/'+name,path=str(p),**pin(stable(p))))
assert len(rows)==len({r['name']for r in rows})
result=dict(schema='heptatorch.current110.source147.original32.local-complete-delivery.v1',
 count=len(rows),total_bytes=sum(r['bytes']for r in rows),files=rows,
 status='PREPARED_ONLY_WITH_ACTUAL_COMPLETE_MACHINE_AND_ORIGINAL30_REGRESSIONS',
 original32_and_full_SOURCE_qualification=None,
 external_actual_archive=dict(path='/workspace/heptatorch-precision-capacity-repaired-run-52901716347/durable-recovery/complete.zip',
  bytes=73749709,sha256='aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd',run_id=52901716347,artifact_id=18303779201),
 original_unknown_job=dict(job_id='1a2ca9f61c9-13a23-1bda',request_digest='699fd8da0201392ae73537ccfce1223d9ec9de538ab64e4c134fa3e78f9a2ded',
  launch_status='unknown',retirement_status='unknown',authoritative_fence=False,original_replayed=False))
out=R/'DELIVERY.local.json';value=enc(result)
if out.exists():assert out.read_bytes()==value
else:out.write_bytes(value)
print(json.dumps(dict(count=result['count'],total_bytes=result['total_bytes'],ledger=pin(value))))
