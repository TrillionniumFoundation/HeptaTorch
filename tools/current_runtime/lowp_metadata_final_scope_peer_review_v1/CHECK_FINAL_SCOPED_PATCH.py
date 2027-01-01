#!/usr/bin/env python3
"""Whole source-only peer checks; no tensor, VM, native, or mutation execution."""
import hashlib,json,os,re,resource,signal,stat,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=Path(__file__).parent
P=B/'owner/adam-lowprecision-rankn-v1/actual-source-planner-v1/result/package/source82/tools/current_runtime/source/runtime.hepta'
N=B/'owner/adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1/actual-source-v4/result/package/source82/tools/current_runtime/source/runtime.hepta'
WATCH={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(x,m):
 if not x:raise ValueError(m)
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p):
 need(not any(q.is_symlink()for q in(p,*p.parents)),'ordinary complete role')
 fd=os.open(p,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb')as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_size<33554432,'bounded regular complete input')
  b=f.read(st.st_size+1);need(len(b)==st.st_size and not f.read(1),'complete input EOF')
  need(version(st)==version(os.fstat(f.fileno()))==version(p.lstat()),'same actual physical input')
 row=dict(path=str(p),content=pin(b),physical=list(version(st)))
 if str(p)in WATCH:need(row==WATCH[str(p)],'original final byte and physical identity')
 WATCH[str(p)]=row;return b
def calls(s):return[json.loads(line[line.index('{'):])['function']for line in s.splitlines()if re.search(r' = call\(',line)]
def bodies(b,count):
 s=b.decode();m=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',s,re.M|re.S));f={x.group(1):x.group(0)for x in m}
 need(len(f)==len(m)==len(re.findall(r'^fn ',s,re.M))==count,'whole unique source function census');return f
def inverse(r):
 v=r['before'];need(pin(v.encode())==r['before_pin'],'complete before function pin')
 for e in r['edits']:
  need(e['occurrences']==1 and v.count(e['before'])==1,'unique forward full edit');v=v.replace(e['before'],e['after'],1)
 need(v==r['after']and pin(v.encode())==r['after_pin'],'complete after function pin')
 for e in reversed(r['edits']):
  need(v.count(e['after'])==1,'unique inverse full edit');v=v.replace(e['after'],e['before'],1)
 need(v==r['before'],'entire inverse function')
def closure(f,roots):
 done=set();active=set()
 def visit(n):
  need(n in f and n not in active,'no missing or recursive callee')
  if n in done:return
  active.add(n)
  for c in calls(f[n]):visit(c)
  active.remove(n);done.add(n)
 for n in roots:visit(n)
 return sorted(done)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();out=D/'result-v1';need(not out.exists(),'fresh static result')
 pr=read(D/'PATCH.json');need(pin(pr)['git_blob_sha']=='4e452b1ef4522c93d3bd9394fa905a5ed34451e0','exact frozen patch');j=json.loads(pr)
 oldraw=read(P);newraw=read(N);need(pin(oldraw)==j['parent_runtime'],'complete actual frozen parent')
 need(pin(newraw)['bytes']==16105630 and pin(newraw)['sha256']=='d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395','actual candidate source')
 old=bodies(oldraw,4627);new=bodies(newraw,4633)
 need(set(j['changed'])=={'scanad3845_previous_descriptor_valid','halfclone2806_global_dtype_audit','rankn_strided60014_command','adam_rankn_lowp_owner_audit_v1'},'only four original bodies')
 need(set(new)-set(old)==set(j['additions'])and len(j['additions'])==6,'exact six additional helpers')
 for n in old:
  want=j['changed'].get(n,old[n]);need(new[n]==want,'all original complete bodies preserved or explicit replacement')
 for n,v in j['additions'].items():need(new[n]==v,'complete added body')
 for r in j['relations']:
  need(r['source']==r['target']and old[r['source']]==r['before']and new[r['target']]==r['after']and len(r['edits'])==1,'exact old one-callee change')
  inverse(r);need(r['before'].splitlines()[0]==r['after'].splitlines()[0],'public ABI unchanged')
 for r in j['clone_relations']:
  need(old[r['source']]==new[r['source']]==r['before']and new[r['target']]==r['after'],'exact unchanged original and full clone');inverse(r)
 need(len(j['clone_relations'])==3 and len(j['relations'])==4,'whole relation census')
 expected={'adam_rankn_lowp_strided_lookup_v1':['rankn_strided60014_command'],'adam_rankn_lowp_binding_census_v1':['adam_rankn_lowp_owner_audit_v1'],'adam_rankn_lowp_binding_count_v1':['adam_rankn_lowp_binding_census_v1'],'adam_rankn_lowp_binding_leaf_v1':['adam_rankn_lowp_binding_count_v1']}
 for callee,want in expected.items():need(sorted(n for n,s in new.items()if callee in calls(s))==want,'scoped exact new helper callers')
 leaf=new['adam_rankn_lowp_binding_leaf_v1']
 need(calls(leaf)==['ranknmmad3128_leaf','getw','adam_rankn_lowp_leaf_v1']and 'branch accepted done(inherited) clean(s,node)'in leaf and 'branch clear leaf(cs,cn) no()'in leaf,'old leaf success direct; only clean old rejection extends')
 lookup=new['adam_rankn_lowp_strided_lookup_v1']
 need(calls(lookup)==['rankn_previous_public_node','adam_rankn_lowp_plain_v1','rankn_views_admit','rankn_descriptor_valid','terror'],'public resolver then full scoped plain, original views and common descriptor')
 unchanged=['rankn_expand225_lookup','rankn_half_binding_count_r54_v1','rankn_half_binding_census_r54_v1','rankn_views_admit','rankn_descriptor_valid','ranknmmad3128_leaf','gradient_leaf_state_r53_v1','scanad3845_binding','scanad3845_gradient','adam_rankn_lowp_leaf_v1','adam_rankn_lowp_plain_v1','adam_rankn_lowp_basic_v1','adam_rankn_lowp_counts_v1']
 need(all(old[n]==new[n]for n in unchanged),'all original predicate providers unchanged')
 count=new['adam_rankn_lowp_binding_count_v1'];census=new['adam_rankn_lowp_binding_census_v1']
 constraints=['flag_ok:bool = compare.eq(flag,flag_one)','uid_ok:bool = compare.eq(bound_uid,vuid)','different:bool = compare.ne(vi,vg)','r54_same_type:bool = compare.eq(r54_owner_type,r54_value_type)','available:bool = compare.lt(ntotal,maximum)','"value":4294967295','r53_owner_state:u64 = call(vs,vi) {"function":"gradient_leaf_state_r53_v1"}']
 need(all(v in count for v in constraints),'all original binding constraints explicitly retained')
 need('equal:bool = compare.eq(expected,ltotal)'in census and '"value":400'in census and 'fully_released:bool = compare.eq(union4,dead_zero)'in census,'saved count and inactive cleanup retained')
 need('branch clean geometry(s,node) no()'in new['adam_rankn_lowp_owner_audit_v1'],'owner audit clean status precondition')
 global_callers=sorted(n for n,s in old.items()if 'rankn_descriptor_valid'in calls(s));need(all(old[n]==new[n]for n in global_callers),'all original global descriptor caller bodies unchanged')
 roots=list(j['additions'])+list(j['changed']);allc=closure(new,roots);plain=closure(new,['adam_rankn_lowp_plain_v1'])
 write_ops=[]
 for n in plain:
  for line in new[n].splitlines():
   if any(token in line for token in('buffer.store','buffer.copy','buffer.fill','buffer.resize','buffer.create','buffer.destroy')):write_ops.append(dict(name=n,line=line))
 need(not write_ops and 'terror'not in plain,'complete extra plain closure has no stores or explicit status error')
 selected=sorted(set(unchanged+roots+[r['source']for r in j['clone_relations']]))
 context=enc(dict(parent=pin(oldraw),candidate=pin(newraw),patch=pin(pr),functions={n:dict(before=old.get(n),after=new[n],content=pin(new[n].encode()),callees=calls(new[n]))for n in selected},whole_callee_closure=[dict(name=n,content=pin(new[n].encode()),callees=calls(new[n]))for n in allc],additional_plain_readonly_closure=[dict(name=n,body=new[n],content=pin(new[n].encode()))for n in plain]))
 for p in list(WATCH):read(Path(p))
 used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=10 and elapsed<=15,'original complete static budget')
 report=dict(schema='heptatorch.lowp-metadata.final-scoped-peer-review.v1',status='PASS_COMPLETE_STATIC_RELATIONS_ONLY',controller=pin(Path(__file__).read_bytes()),patch=pin(pr),parent_runtime=pin(oldraw),candidate_runtime=pin(newraw),changed_original_bodies=4,unchanged_original_bodies=4623,added_helpers=6,full_clone_inverses=3,full_one_callee_inverses=4,original_global_descriptor_callers_unchanged=len(global_callers),exact_new_caller_sets=expected,complete_callee_closure=len(allc),additional_plain_readonly_closure=len(plain),no_missing_or_recursive_callee=True,old_leaf_success_direct=True,leaf_extension_requires_status_zero=True,UID_flag_distinct_dtype_overflow_and_saved_count_full_inverse_preserved=True,count_arithmetic=dict(count_initial=0,accepted_increment_requires_less_than=4294967295,maximum_return_count=4294967295,invalid_sentinel=18446744073709551615,index_increment_guard='index < limit <= UINT64_MAX implies index + 1 <= UINT64_MAX',basic_accepted_sum_bound=17179869180),context=pin(context),complete_inputs=list(WATCH.values()),limits=dict(CPU=10,wall=15,AS=268435456,nice=19),CPU_seconds=used,wall_seconds=elapsed,native_executed=False,HIA_VM_executed=False,Torch_executed=False,Owner_mutation_test_executed=False,whole_Owner_qualification=False,first_trap_universal_proof=False,new_stack_or_performance_qualification=False,scope_note='The additional plain probe is source-read-only without an explicit terror call. Extra buffer reads and calls remain; this check does not prove arbitrary malformed-memory first-trap equivalence or new machine stack safety. The existing original branch bodies and public resolver/descriptor checks remain exact.')
 out.mkdir();(out/'CONTEXT.json').write_bytes(context);(out/'REPORT.json').write_bytes(enc(report));signal.alarm(0)
 print(json.dumps(dict(status=report['status'],report=pin(enc(report)),context=pin(context),CPU_seconds=used,wall_seconds=elapsed,closure=len(allc),plain_closure=len(plain))),flush=True)
if __name__=='__main__':main()
