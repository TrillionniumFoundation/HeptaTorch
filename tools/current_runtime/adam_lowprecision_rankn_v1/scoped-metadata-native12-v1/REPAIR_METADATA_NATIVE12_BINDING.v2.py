#!/usr/bin/env python3
"""Repair only a stale strict runtime pin; preserve the complete failed v1 identity."""
import ast,hashlib,json,resource,signal,time
from pathlib import Path
H=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1');OLD=H/'native12-active-metadata-v1';OUT=H/'native12-active-metadata-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();wall=time.monotonic()
 rr=(OLD/'REPORT.json').read_bytes();assert(len(rr),pin(rr)['sha256'])==(7236,'38072d536638adf7d85682524454cf93e5974013be62c099566b7fed5d07c73b');r=json.loads(rr);old={}
 for row in r['files']:
  n=row['path'];assert Path(n).name==n and n not in old;old[n]=(OLD/n).read_bytes();assert pin(old[n])=={k:row[k]for k in('bytes','sha256','git_blob_sha')}
 data=dict(old);rels=[]
 def change(name,a,b):
  before=data[name].decode();assert before.count(a)==1;after=before.replace(a,b);assert after.count(b)==1 and after.replace(b,a)==before;ast.parse(after);data[name]=after.encode();rels.append(dict(path=name,before=before,after=after,edits=[dict(before=a,after=b,occurrences=1)],whole_inverse=True))
 w='CHECK_NATIVE_ADAM_LOWP_RANKN12.v1.py';rd='READ_COMPLETE_RANKN_NATIVE_BINDING.v1.py'
 a='binding["runtime"]["content"]["sha256"]=="fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80" and binding["runtime"]["content"]["bytes"]==16095469'
 b='binding["runtime"]["content"]["sha256"]=="d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395" and binding["runtime"]["content"]["bytes"]==16105630'
 change(w,a,b);change(rd,'WORKER=(25227,"'+pin(old[w])['sha256']+'")','WORKER=('+str(len(data[w]))+',"'+pin(data[w])['sha256']+'")')
 def funcs(x):return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(x).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 prior=funcs(old[w]);after=funcs(data[w]);assert {k:v for k,v in prior.items()if k!='main'}=={k:v for k,v in after.items()if k!='main'}
 assert funcs(data[w].decode().replace(b,a))==prior
 data['COMPLETE_CONTROL_RELATIONS.json']=enc(dict(schema='heptatorch.metadata-native12.strict-pin-repair.v2',parent_complete_relations=old['COMPLETE_CONTROL_RELATIONS.json'].decode(),parent_complete_relations_pin=pin(old['COMPLETE_CONTROL_RELATIONS.json']),relations=rels,all_nonmain_functions_unchanged=True,main_only_exact_runtime_pin_changed=True,reader_only_worker_pin_changed=True,oracle_client_limits_lifecycle_comparisons_unchanged=True,native_execution=False))
 OUT.mkdir(exist_ok=False)
 for n,v in data.items():put(OUT/n,v)
 r['files']=[dict(path=n,**pin(v))for n,v in data.items()];r['control_repair']='strict full runtime SHA/bytes and dependent worker pin only';r['original_pre_native_failure_preserved']='actual-native12-metadata-v1';r['CPU_seconds']=time.process_time()-cpu;r['wall_seconds']=time.monotonic()-wall
 assert r['CPU_seconds']<=10 and r['wall_seconds']<=15
 for n,v in old.items():assert(OLD/n).read_bytes()==v
 assert(OLD/'REPORT.json').read_bytes()==rr;put(OUT/'REPORT.json',enc(r));print(json.dumps(dict(status='PREPARED_FIXED_STRICT_IDENTITY_NOT_EXECUTED',worker=pin(data[w]),reader=pin(data[rd]),CPU_seconds=r['CPU_seconds'],wall_seconds=r['wall_seconds']),sort_keys=True))
if __name__=='__main__':main()
