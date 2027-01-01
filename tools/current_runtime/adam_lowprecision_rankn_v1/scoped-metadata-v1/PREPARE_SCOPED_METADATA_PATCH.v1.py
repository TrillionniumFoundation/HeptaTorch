#!/usr/bin/env python3
"""Two complete-source fallbacks for legitimate rank-N lowprecision plain moments."""
import argparse, hashlib, json, re, resource, signal, time, zlib
from pathlib import Path
PARENT=(16095469,'fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80')
DEFINITIONS=rb'^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n'
DESCRIPTOR=b'''fn adam_rankn_lowp_descriptor_fallback_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  inherited:u64 = call(s,node) {"function":"owned_rankn_adam_any"}
  one:u64 = const() {"value":1}
  accepted:bool = compare.eq(inherited,one)
  branch accepted done(inherited) clean(s,node)
block clean(cs:mutbuf,cn:u64)
  zero:u64 = const() {"value":0}
  status:u64 = call(cs,zero) {"function":"getw"}
  clear:bool = compare.eq(status,zero)
  branch clear plain(cs,cn) no()
block plain(ps:mutbuf,pn:u64)
  valid:u64 = call(ps,pn) {"function":"adam_rankn_lowp_plain_v1"}
  ret(valid)
block done(value:u64)
  ret(value)
block no()
  rejected:u64 = const() {"value":0}
  ret(rejected)
end
'''
AUDIT=b'''fn adam_rankn_lowp_dtype_fallback_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  inherited:u64 = call(s,node) {"function":"ranknmmad3128_audit_dtype"}
  one:u64 = const() {"value":1}
  accepted:bool = compare.eq(inherited,one)
  branch accepted done(inherited) lowp(s,node)
block lowp(ls:mutbuf,ln:u64)
  valid:u64 = call(ls,ln) {"function":"adam_rankn_lowp_owner_audit_v1"}
  ret(valid)
block done(value:u64)
  ret(value)
end
'''
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete write')
 need(p.read_bytes()==b,'whole reread')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--runtime',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('15-second pure-source preparation')));signal.alarm(15)
 start,cpu=time.monotonic(),time.process_time();p=Path(a.runtime);raw=p.read_bytes();need((len(raw),pin(raw)['sha256'])==PARENT,'complete fixed fb49 runtime');out=Path(a.output);need(not out.exists(),'independent fresh output')
 d={m[1].decode():m[0]for m in re.finditer(DEFINITIONS,raw,re.M)};need(len(d)==4627,'complete parent population')
 new={'adam_rankn_lowp_descriptor_fallback_v1':DESCRIPTOR,'adam_rankn_lowp_dtype_fallback_v1':AUDIT};need(not(set(new)&set(d)),'fresh private helper names')
 specs=[('scanad3845_previous_descriptor_valid','owned_rankn_adam_any','adam_rankn_lowp_descriptor_fallback_v1'),('halfclone2806_global_dtype_audit','ranknmmad3128_audit_dtype','adam_rankn_lowp_dtype_fallback_v1')]
 relations=[];changed={}
 for name,old,newname in specs:
  before=d[name];x=b'"function":"'+old.encode()+b'"';y=b'"function":"'+newname.encode()+b'"';need(before.count(x)==1,'one exact scoped call')
  after=before.replace(x,y);need(after.count(y)==1 and after.replace(y,x)==before,'whole exact inverse');changed[name]=after.decode()
  relations.append(dict(source=name,target=name,before=before.decode(),after=after.decode(),edits=[dict(before=x.decode(),after=y.decode(),occurrences=1)],before_pin=pin(before),after_pin=pin(after)))
 graph={n:set(x.decode()for x in re.findall(rb'"function":"([^"]+)"',b))for n,b in d.items()}
 roots=['adam_rankn_lowp_plain_v1','adam_rankn_lowp_owner_audit_v1'];closures={}
 for root in roots:
  done=set();pending=[root]
  while pending:
   n=pending.pop()
   if n in done:continue
   done.add(n);pending.extend(graph.get(n,set())-done)
  need(not({'rankn_descriptor_valid','scanad3845_previous_descriptor_valid','halfclone2806_global_dtype_audit'}&done),'no new fallback recursion')
  need(all(n in d for n in done),'complete source closure');closures[root]=sorted(done)
 callers=sorted(n for n,v in graph.items()if 'rankn_descriptor_valid'in v);need(len(callers)==134,'whole original descriptor caller population')
 patch=dict(schema='heptatorch.lowp-transposed-moment.scoped-source-patch.v1',parent_runtime=pin(raw),changed=changed,additions={n:b.decode()for n,b in new.items()},relations=relations,placements={'adam_rankn_lowp_descriptor_fallback_v1':'scan3920v1_03.hepta','adam_rankn_lowp_dtype_fallback_v1':'scan3920v1_11.hepta'},global_descriptor_body_unchanged=True,all_original_dtype_width_and_numerical_bodies_unchanged=True,descriptor_new_domain='existing complete adam_rankn_lowp_plain_v1 only after old rejection and status==0; rank5..64 dtype5/6 kind0 requires_grad0 with complete geometry, initialized Storage, live Version, header and all reference-count equalities',old_dtype_census_and_cleanup_unchanged=True,whole_Owner_qualification=False,native_or_VM_or_Torch_executed=False)
 context=dict(schema='heptatorch.lowp-transposed-moment.complete-readonly-call-context.v1',parent_runtime=pin(raw),all134_direct_descriptor_callers={n:d[n].decode()for n in callers},complete_fallback_closures={r:{n:d[n].decode()for n in ns}for r,ns in closures.items()},old_aggregate_body=d['halfclone2806_global_dtype_audit'].decode(),old_descriptor_dispatch_body=d['rankn_descriptor_valid'].decode(),public_paths={n:d[n].decode()for n in ['rankn_lookup','publicmetadata3604_node','publicinspect_lookup_v1','rankn_command','rankn_read_values','rankn_drop_tensor','rankn_views_admit','rankn_expand225_lookup','rankn_strided60014_command','rankn_strided60014_make','adam_rankn_lowp_private_release_v1']},scope='complete source observation; no universal semantic or first-trap qualification')
 put(out/'PATCH.json',enc(patch));body=enc(context);packed=zlib.compress(body,6);need(zlib.decompress(packed)==body,'complete context inverse');put(out/'COMPLETE_CALL_CONTEXT.json.zlib',packed)
 for name,b in new.items():put(out/(name+'.hepta'),b)
 need(p.read_bytes()==raw,'whole original input unchanged');elapsed=time.monotonic()-start;used=time.process_time()-cpu;need(elapsed<=15 and used<=10,'original preparation resource envelope')
 report=dict(status='PASS_COMPLETE_SCOPED_SOURCE_PATCH_PREPARATION',source_only=True,parent_runtime=pin(raw),patch=pin(enc(patch)),context_encoded=pin(packed),context_decoded=pin(body),changed_original_bodies=2,added_functions=2,descriptor_direct_callers=134,complete_closure_counts={n:len(v)for n,v in closures.items()},actual_CPU_seconds=used,actual_wall_seconds=elapsed,limits=dict(CPU=10,wall=15,AS=268435456))
 put(out/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
