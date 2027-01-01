#!/usr/bin/env python3
"""Freeze the exact completed high-rank low-precision Adam e157e693 native/machine custody scope, read-only."""
from pathlib import Path
import hashlib,json,os,stat,time
R=Path('/workspace/library-files/heptatorch-execution-cp175/source/adam-lowp-rankn-e157e693-native65-machine64-v1')
P=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/actual-source-v1/result')
T=Path('/workspace/library-files/heptatorch-execution-cp175/integration38b5-mov32-v1/toolchain')
F=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def read(p):
 assert not any(q.is_symlink() for q in (p,*p.parents))
 with p.open('rb') as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode);b=f.read();z=os.fstat(f.fileno())
 fields=lambda s:[getattr(s,k) for k in F]
 assert fields(a)==fields(z)==fields(p.lstat()) and len(b)==a.st_size
 return b,fields(a)
def main():
 chosen={}
 for p in R.rglob('*'):
  if p.is_dir():continue
  assert not p.is_symlink()
  n=p.relative_to(R).as_posix()
  if n.startswith(('custody-controls-v1/','custody-v1/','restored-custody-v1/','custody-process-v1/','restore-process-v1/')):continue
  chosen['actual/'+n]=p
 package=[p for p in (P/'package').rglob('*') if p.is_file()]
 assert len(package)==113
 for p in package:chosen['input/package/'+p.relative_to(P/'package').as_posix()]=p
 for n in ('stack-module-compiler','stack-linker-session'):chosen['input/toolchain/'+n]=T/n
 for n in ('REPORT.json','ENTRY.py','SOURCE_REPORT.json','PARENT_SOURCE_REPORT.json','ALL64_CENSUS.json','COMPLETE_SOURCE_RELATION.json.zlib','COMPLETE_BODY_RELATIONS.json'):chosen['input/source-gate/'+n]=P/n
 for n in ('REQUEST.json','TERMINAL.json','stdout.bin','stderr.bin'):chosen['input/source-gate-process/'+n]=P.parent/n
 native=json.loads(read(R/'nativee157e693-lowp-adam-rankn-local-v1/REPORT.json')[0])
 machine=json.loads(read(R/'machine-v1/controls/result/REPORT.json')[0])
 reverse={str(p):n for n,p in chosen.items()}
 extras=[]
 for path,w in sorted(machine['watched_inputs'].items()):
  if path not in reverse:
   n='input/machine-extra/'+str(len(extras)).zfill(4)+'/'+Path(path).name
   chosen[n]=Path(path);reverse[path]=n;extras.append(n)
 rows=[]
 for n,p in sorted(chosen.items()):
  b,fields=read(p);rows.append({'name':n,'original_path':str(p),'original_nine_fields':fields,'mode':stat.S_IMODE(fields[2]),**pin(b)})
 bypath={r['original_path']:r for r in rows}
 native_links=[]
 for path,w in native['whole_inputs_before'].items():
  row=bypath[path];assert row['bytes']==w['bytes'] and row['sha256']==w['sha256'] and row['original_nine_fields']==w['physical_fields']
  native_links.append({'original_path':path,'member':row['name'],'original':w,'all_original_nine_fields_equal_at_snapshot':True})
 machine_links=[]
 for path,w in machine['watched_inputs'].items():
  row=bypath[path];assert row['bytes']==w['bytes'] and row['sha256']==w['sha256']
  machine_links.append({'original_path':path,'member':row['name'],'original':w})
 assert len(native_links)==116 and len(machine_links)==326
 native_rows=[r for r in rows if r['name'].startswith('actual/nativee157e693-lowp-adam-rankn-local-v1/')]
 assert len(native_rows)==204
 report={'schema':'heptatorch.adam-lowp-rankn-e157e693.complete-fixed-original-snapshot.v1','status':'PASS_FIXED_NATIVE_MACHINE_AND_COMPLETE_INPUT_SCOPE','files':rows,'file_count':len(rows),'decoded_bytes':sum(r['bytes'] for r in rows),'root_actual_path':str(R),'native_files':204,'package_files':113,'toolchain_files':2,'source_gate_files':7,'source_gate_process_files':4,'machine_external_members':extras,'native116_original_inputs':native_links,'machine326_original_inputs':machine_links,'native_session':8726,'machine_session':93987,'native_status':native['status'],'machine_status':machine['status'],'source_counts':machine['expected_source_counts'],'image':machine['native'],'stack':machine['stack'],'proof':machine['complete_machine_proof'],'original14_limits':native['original14_limits'],'complete_original_JSON_bytes_preserved':True,'new_custody_is_not_historical_physical_identity':True,'native_model_reexecuted':False,'aggregate_cgroup_qualification':False,'runtime_qualified':False,'full_SOURCE_admission':None}
 raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();out=R/'custody-controls-v1/FIXED_SNAPSHOT.json'
 with out.open('xb') as f:assert f.write(raw)==len(raw);f.flush();os.fsync(f.fileno())
 assert out.read_bytes()==raw
 print(json.dumps({'status':report['status'],'snapshot':pin(raw),'files':len(rows),'decoded_bytes':report['decoded_bytes'],'native_files':204,'input_roles':[len(native_links),len(machine_links)],'extra_members':extras},sort_keys=True))
if __name__=='__main__':main()
