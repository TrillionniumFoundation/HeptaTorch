#!/usr/bin/env python3
"""Read-only source relationships, without tensor/VM execution."""
import hashlib,json,os,re,resource,signal,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def calls(s):return[json.loads(line[line.index('{'):])['function']for line in s.splitlines()if re.search(r' = call\(',line)]
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 t,c=time.monotonic(),time.process_time();B=Path('/workspace/library-files/heptatorch-execution-cp175');D=Path(__file__).parent;O=D/'result-v2';assert not O.exists()
 p=B/'owner/adam-lowprecision-rankn-v1/actual-source-planner-v1/result/package/source82/tools/current_runtime/source/runtime.hepta';raw=p.read_bytes();pr=(D/'PATCH.json').read_bytes();j=json.loads(pr)
 assert pin(raw)==j['parent_runtime']and pin(pr)['git_blob_sha']=='ea8af60c4121e3f2eaf2ce60d9b768d821f3d1ef'
 text=raw.decode();m=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',text,re.M|re.S));old={x.group(1):x.group(0)for x in m};assert len(old)==len(m)==len(re.findall(r'^fn ',text,re.M))==4627;new=dict(old)
 for r in j['relations']:
  n=r['source'];assert n==r['target']and old[n]==r['before']and pin(old[n].encode())==r['before_pin']and len(r['edits'])==1
  e=r['edits'][0];assert e['occurrences']==1 and old[n].count(e['before'])==1
  a=old[n].replace(e['before'],e['after'],1);assert a==r['after']==j['changed'][n]and pin(a.encode())==r['after_pin']and a.count(e['after'])==1 and a.replace(e['after'],e['before'],1)==old[n];new[n]=a
 for n,v in j['additions'].items():assert n not in old;new[n]=v
 assert len(new)==4629 and sum(old[n]==new[n]for n in old)==4625
 assert calls(j['additions']['adam_rankn_lowp_descriptor_fallback_v1'])==['owned_rankn_adam_any','getw','adam_rankn_lowp_plain_v1']
 assert calls(j['additions']['adam_rankn_lowp_dtype_fallback_v1'])==['ranknmmad3128_audit_dtype','adam_rankn_lowp_owner_audit_v1']
 assert calls(new['adam_rankn_lowp_owner_audit_v1'])==['getw','adam_rankn_lowp_any_v1','dptr','getw','rankn_half_binding_census_r54_v1']
 assert 'branch clean geometry(s,node) no()'in new['adam_rankn_lowp_owner_audit_v1']
 done=set();active=set()
 def visit(n):
  assert n in new and n not in active
  if n in done:return
  active.add(n)
  for v in calls(new[n]):visit(v)
  active.remove(n);done.add(n)
 for n in j['additions']:visit(n)
 names=['owned_rankn_adam_any','owned_rankn_adam_previous_rankn_descriptor_valid','adam_rankn_lowp_plain_v1','adam_rankn_lowp_basic_v1','adam_rankn_lowp_counts_v1','adam_rankn_lowp_any_v1','adam_rankn_lowp_owner_audit_v1','owned_rankn_adam_geometry','ranknmmad3128_audit_dtype','rankn_half_binding_census_r54_v1','rankn_descriptor_valid','halfclone2806_global_dtype_audit']
 context=enc(dict(runtime=pin(raw),functions={n:dict(body=old[n],content=pin(old[n].encode()))for n in names},complete_predicate_closure=[dict(name=n,content=pin(new[n].encode()),callees=calls(new[n]))for n in sorted(done)]))
 callers=[n for n,v in old.items()if 'rankn_descriptor_valid'in calls(v)];assert all(old[n]==new[n]for n in callers)
 r=dict(schema='heptatorch.lowp-metadata.scoped-peer-static-review.v2',status='PASS_STATIC_RELATIONS_NO_NEW_MUST_FIX_FOUND',controller=pin(Path(__file__).read_bytes()),patch=pin(pr),runtime=pin(raw),context=pin(context),full_two_one_callee_inverses=True,unchanged_old_bodies=4625,new_helpers=2,complete_predicate_closure=len(done),recursive_or_missing_callees=False,global_descriptor_body_unchanged=old['rankn_descriptor_valid']==new['rankn_descriptor_valid'],unchanged_global_descriptor_callers=callers,native_executed=False,HIA_VM_executed=False,Torch_executed=False,whole_Owner_qualification=False,first_trap_universal_proof=False,prior_inline_reviewer_failure='Earlier stdin reviewer exited1 at calls() ValueError because substring call( included a function header without JSON attributes. No production source/model/native was executed by that failed read.',CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t,limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
 assert r['CPU_seconds']<=10 and r['wall_seconds']<=15 and p.read_bytes()==raw and(D/'PATCH.json').read_bytes()==pr
 O.mkdir();(O/'CONTEXT.json').write_bytes(context);(O/'REPORT.json').write_bytes(enc(r));print(json.dumps(dict(report=pin(enc(r)),context=pin(context),closure=len(done),callers=len(callers),CPU_seconds=r['CPU_seconds'],wall_seconds=r['wall_seconds'])),flush=True)
if __name__=='__main__':main()
