#!/usr/bin/env python3
"""Recover exact prior D5 bytes from the complete b7 capsule and its full inverse."""
import hashlib,json,os,resource,signal,time,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
REC=Path('/tmp/heptatorch-owner-mean-d5-recovery-v1/restored-composition')
SRC=REC/'restored/source-recovery-v2/result'
OUT=Path('/tmp/heptatorch-owner-mean-d5-recovery-v1/exact-d5')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def small(b):return{k:pin(b)[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(90);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 assert not OUT.exists()
 packed=(SRC/'COMPLETE_SOURCE_RELATION.json.zlib').read_bytes()
 assert small(packed)==dict(bytes=121040,sha256='32409f15d389a593cc11bf91872830a42b46d57c791324c991cd3b818837448a')
 dz=zlib.decompressobj();raw=dz.decompress(packed)+dz.flush();assert dz.eof and not dz.unused_data and not dz.unconsumed_tail
 assert small(raw)==dict(bytes=778208,sha256='aa727e5449600b8756ac0083c77bd41ec7d1e5e77bafdcfcaaacf84abc1a9f73');rel=json.loads(raw)
 after={r['path']:{k:r[k]for k in('bytes','sha256')}for r in rel['all113_after']};before={r['path']:{k:r[k]for k in('bytes','sha256')}for r in rel['all113_before']}
 assert set(after)==set(before)and len(after)==113
 assert{p.relative_to(SRC/'package').as_posix()for p in(SRC/'package').rglob('*')if p.is_file()}==set(after)
 data={n:(SRC/'package'/n).read_bytes()for n in after}
 for n,b in data.items():assert small(b)==after[n]
 runtime='source82/tools/current_runtime/source/runtime.hepta';manifest='source82/tools/current_runtime/source/manifest.json'
 transformed=data[runtime]
 for name,row in reversed(list(rel['complete_patch']['changed'].items())):
  a,b=row['before'].encode(),row['after'].encode();assert transformed.count(b)==1;transformed=transformed.replace(b,a)
 data[runtime]=transformed
 assert len(rel['unit_relations'])==1
 ur=rel['unit_relations'][0];up='source82/tools/current_runtime/source/units/'+ur['unit'];assert data[up]==ur['after'].encode();data[up]=ur['before'].encode()
 for key,name in [('PROFILE','PROFILE.json'),('MANIFEST',manifest)]:
  assert data[name]==rel[key+'_after'].encode();data[name]=rel[key+'_before'].encode()
 entry=(SRC/'ENTRY.py').read_bytes();assert entry==rel['ENTRY_after'].encode();original_entry=rel['ENTRY_before'].encode()
 assert small(transformed)==dict(bytes=16212284,sha256='e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2')
 assert small(original_entry)==dict(bytes=11421,sha256='9854f5444f7fb3a213892d24676b6158e1833f593efef376f834f6c821a9d52e')
 for n,b in data.items():assert small(b)==before[n];put(OUT/'package'/n,b)
 put(OUT/'ENTRY.py',original_entry)
 rows=[]
 for n,b in sorted(data.items()):
  p=OUT/'package'/n;assert p.read_bytes()==b;s=p.stat();rows.append(dict(path=n,content=pin(b),new_physical_decimal_strings={k:str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}))
 used,wall=time.process_time()-cpu,time.monotonic()-start;assert used<=60 and wall<=90
 report=dict(schema='heptatorch.mean-gradient.exact-D5-recovery.v1',status='PASS_COMPLETE113_EXACT_REVERSE_RECOVERY',source_capsule_ledger='742f516ee1c9ca857c29fdf42dfa2756efdc5f89',readback_report=pin((REC/'REPORT.json').read_bytes()),complete_relation_encoded=pin(packed),complete_relation_decoded=pin(raw),runtime=pin(transformed),ENTRY=pin(original_entry),PROFILE=pin(data['PROFILE.json']),files=rows,all113_prior_bytes_equal=True,old_physical_identity_inherited=False,source_gate_or_VM_or_native_or_Torch_executed=False,CPU_seconds=used,wall_seconds=wall,limits=dict(CPU=60,wall=90,AS=512<<20))
 rb=enc(report);put(OUT/'REPORT.json',rb);put(HERE/'EXACT_D5_RECOVERY_REPORT.json',rb);put(HERE/'B7_COMPLETE_READBACK_REPORT.json',(REC/'REPORT.json').read_bytes());print(json.dumps(dict(status=report['status'],files=len(rows),runtime=report['runtime'],CPU_seconds=used,wall_seconds=wall),sort_keys=True))
if __name__=='__main__':main()
