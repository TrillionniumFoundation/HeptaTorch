#!/usr/bin/env python3
"""Preserve the original insertion order of explicit scheduler group metadata."""
import ast,hashlib,json,resource,signal,time
from pathlib import Path
W=Path(__file__).resolve().parent;P=W/'exponential-lr-v1/client-source-v1';O=W/'exponential-lr-v1/client-source-v2'
BEFORE='''            if "initial_lr" in group:
                normalized["initial_lr"] = group["initial_lr"]
            prepared.append(normalized)'''
AFTER='''            if "initial_lr" in group:
                normalized["initial_lr"] = group["initial_lr"]
                ordered = {key: normalized[key] for key in group if key in normalized}
                ordered.update(normalized)
                normalized = ordered
            prepared.append(normalized)'''
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def bodies(t):
 ls=t.splitlines(keepends=True);return{n.name:''.join(ls[n.lineno-1:n.end_lineno])for n in ast.parse(t).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start,cpu=time.monotonic(),time.process_time();assert not O.exists()
 mb=(P/'MANIFEST.json').read_bytes();assert(len(mb),pin(mb)['sha256'])==(2891,'a3b25a003c97a399f7114f9c4af348574928695c111580e290d818656758ff6b');m=json.loads(mb)
 raw={n:(P/'client/heptatorch'/n).read_bytes()for n in m};assert len(raw)==15 and all(pin(raw[n])==m[n]for n in m)
 before=raw['optim/__init__.py'];assert(len(before),pin(before)['sha256'])==(78466,'ba053534e8078366720e099fc01948b1dbdd6135581ced75d6e19b843d795e3b')
 text=before.decode();assert text.count(BEFORE)==1;after=text.replace(BEFORE,AFTER);assert after.count(AFTER)==1 and after.replace(AFTER,BEFORE)==text
 old_bodies,new_bodies=bodies(text),bodies(after);assert old_bodies.keys()==new_bodies.keys()and all(new_bodies[n]==b for n,b in old_bodies.items()if n!='SGD');assert old_bodies['SGD'].replace(BEFORE,AFTER)==new_bodies['SGD']
 candidate=dict(raw);candidate['optim/__init__.py']=after.encode();newm={}
 for n,b in candidate.items():ast.parse(b.decode());put(O/'client/heptatorch'/n,b);newm[n]=pin(b)
 assert all((P/'client/heptatorch'/n).read_bytes()==b for n,b in raw.items());put(O/'MANIFEST.json',enc(newm))
 report=dict(schema='heptatorch.exponential.explicit-initial-lr-order-repair.v1',status='PASS_SOURCE_ONLY',complete_original_optim=text,complete_candidate_optim=after,edits=[dict(before=BEFORE,after=AFTER,occurrences=1)],whole_forward_inverse_equal=True,parent_manifest=pin(mb),candidate_manifest=pin(enc(newm)),all_14_other_files_unchanged=True,only_SGD_prepare_changed=True,all_other_top_level_optim_bodies_unchanged=True,all_StepLR_ExponentialLR_and_shared_scheduler_bodies_unchanged=True,original_source_and_image_unchanged=True,all_validation_values_and_parameter_update_algorithms_unchanged=True,actual_native_Torch_VM_execution=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,alarm=15,AS=268435456))
 assert report['CPU_seconds']<=10 and report['wall_seconds']<=15;put(O/'COMPLETE_CLIENT_RELATION.json',enc(report));print(json.dumps(dict(status=report['status'],optim=pin(after.encode()),manifest=pin(enc(newm)),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds']),sort_keys=True),flush=True)
if __name__=='__main__':main()
