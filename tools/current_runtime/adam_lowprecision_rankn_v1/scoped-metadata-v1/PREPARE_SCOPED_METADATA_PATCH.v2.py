#!/usr/bin/env python3
"""Extend the preserved metadata patch with one scoped 60014 public lookup clone."""
import argparse,hashlib,json,re,resource,signal,time
from pathlib import Path
RUNTIME=(16095469,'fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80')
PREVIOUS=(42952,'9a6e5414149eb4e0bd913a0264a6418de18a68c2030fdcf8a054165d9d57226e')
NAME='adam_rankn_lowp_strided_lookup_v1'
NEW_BLOCK=b'''block lowp_plain(lp_s:mutbuf,lp_node:u64)
  lp_valid:u64 = call(lp_s,lp_node) {"function":"adam_rankn_lowp_plain_v1"}
  lp_one:u64 = const() {"value":1}
  lp_admitted:bool = compare.eq(lp_valid,lp_one)
  branch lp_admitted geometry(lp_s,lp_node) admit(lp_s,lp_node)
'''
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(q):return(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole write')
 need(p.read_bytes()==b,'whole reread')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('runtime','patch-v1','output'):ap.add_argument('--'+n,required=True)
 a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
 rp=Path(a.runtime);pp=Path(a.patch_v1);raw=rp.read_bytes();prior=pp.read_bytes();need((len(raw),pin(raw)['sha256'])==RUNTIME and(len(prior),pin(prior)['sha256'])==PREVIOUS,'complete fixed runtime and prior patch');out=Path(a.output);need(not out.exists(),'fresh output')
 d={m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n',raw,re.M)};need(len(d)==4627 and NAME not in d,'fixed complete parent');q=json.loads(prior)
 before=d['rankn_expand225_lookup'];after=before;edits=[(b'fn rankn_expand225_lookup(',b'fn '+NAME.encode()+b'('),(b'branch present admit(s,node) failed()',b'branch present lowp_plain(s,node) failed()'),(b'block admit(ad_s:mutbuf,ad_node:u64)\n',NEW_BLOCK+b'block admit(ad_s:mutbuf,ad_node:u64)\n')]
 for x,y in edits:need(after.count(x)==1,'one exact scoped clone edit');after=after.replace(x,y)
 inv=after
 for x,y in reversed(edits):need(inv.count(y)==1,'one exact clone inverse');inv=inv.replace(y,x)
 need(inv==before,'whole cloned lookup inverse');q['additions'][NAME]=after.decode();q['placements'][NAME]='scan3920v1_26.hepta'
 q['clone_relations']=[dict(source='rankn_expand225_lookup',target=NAME,before=before.decode(),after=after.decode(),edits=[dict(before=x.decode(),after=y.decode(),occurrences=1)for x,y in edits],before_pin=pin(before),after_pin=pin(after),original_function_unchanged=True)]
 n='rankn_strided60014_command';old=d[n];x=b'"function":"rankn_expand225_lookup"';y=b'"function":"'+NAME.encode()+b'"';need(old.count(x)==1,'sole60014 lookup call');new=old.replace(x,y);need(new.count(y)==1 and new.replace(y,x)==old,'whole60014 inverse')
 q['changed'][n]=new.decode();q['relations'].append(dict(source=n,target=n,before=old.decode(),after=new.decode(),edits=[dict(before=x.decode(),after=y.decode(),occurrences=1)],before_pin=pin(old),after_pin=pin(new)))
 q.update(schema='heptatorch.lowp-transposed-moment.scoped-source-patch.v2',previous_patch=pin(prior),global_views_admit_unchanged=True,original_expand225_lookup_unchanged=True,only60014_calls_new_clone=True,scope_new_lookup='after unchanged complete public handle resolution, full existing lowp_plain first; otherwise unchanged original rankn_views_admit; common complete descriptor check retained',preserved_actual_v1_failure='session91600: three descriptor/read paths passed, then original rankn_views_admit emitted7 for the valid retained moment; original report retained')
 blob=enc(q);put(out/'PATCH.json',blob);put(out/(NAME+'.hepta'),after);need(rp.read_bytes()==raw and pp.read_bytes()==prior,'whole originals unchanged');used,wall=time.process_time()-cpu,time.monotonic()-start;need(used<=10 and wall<15,'original pure-source budgets')
 report=dict(status='PASS_COMPLETE_SCOPED_60014_CLONE_PREPARATION',patch=pin(blob),runtime=pin(raw),previous_patch=pin(prior),changed_original_functions=3,new_functions=3,clone_whole_inverse=True,old_views_and_expand_lookup_unchanged=True,CPU_seconds=used,wall_seconds=wall,native_VM_Torch_executed=False,limits=dict(CPU=10,wall=15,AS=268435456));put(out/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
