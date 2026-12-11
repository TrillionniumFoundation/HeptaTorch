#!/usr/bin/env python3
"""Enable actual retained nonleaf gradients for private F32 targeted execution."""
import ast,copy,hashlib,importlib.util,json,re,stat,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime"
P=B/"targeted-grad-execution-errors-draft-v1/source-v2"
O=B/"targeted-grad-retained-intermediate-draft-v1/source-v1"
PARENT="caff4abb69f47397c25aefb282c20825405237261822d2ea79efe329581b474b"
OWNER="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
BUILD="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"
WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def read(p,pin=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat();sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z),"stable regular input "+str(p))
 need(pin is None or sha(raw)==pin,"complete source pin "+str(p));need(p not in WATCH or WATCH[p]==raw,"one input identity");WATCH[p]=raw;return raw
def emit(rel,raw):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 return dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))
def js(rel,x):return emit(rel,(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def module(p,pin,name):
 raw=read(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def rows(raw):
 ms=list(re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S));d={m[1].decode():m[0]for m in ms};need(len(ms)==len(d),"unique functions");return d
def once(raw,before,after):
 need(before!=after and raw.count(before)==1,"one full replacement");return raw.replace(before,after,1)
def retained_apply(F):
 f=F("native_targeted_grad_retained_apply",["mutbuf","u64","u64","u64"]);s,table,node,ctx=f.args
 slot=f.add(table,f.mul(node,f.c(8)));reserved=f.get(s,slot)
 f.br(f.eq(reserved,f.c(0)),"previous",[s,table,node],"enabled",[s,table,node,ctx,reserved])
 s,t,n=f.block("previous",["mutbuf","u64","u64"]);f.ret(f.call("retained_apply",s,t,n))
 s,t,n,c,r=f.block("enabled",["mutbuf","u64","u64","u64","u64"]);enabled=f.call("history_retained_enabled",s,n);errno=f.get(s,f.c(0))
 f.br(f.ne(errno,f.c(0)),"failure",[],"enabled_value",[s,t,n,c,r,enabled])
 s,t,n,c,r,en=f.block("enabled_value",["mutbuf","u64","u64","u64","u64","u64"])
 f.br(f.eq(en,f.c(0)),"previous",[s,t,n],"retained",[s,t,n,c,r,en])
 s,t,n,c,r,en=f.block("retained",["mutbuf","u64","u64","u64","u64","u64"])
 f.br(f.eq(en,f.c(1)),"target",[s,t,n,c,r],"invariant",[s])
 s,t,n,c,r=f.block("target",["mutbuf","u64","u64","u64","u64"]);target=f.call("history_retained_target",s,n);errno=f.get(s,f.c(0))
 f.br(f.ne(errno,f.c(0)),"failure",[],"target_value",[s,t,n,c,r,target])
 s,t,n,c,r,target=f.block("target_value",["mutbuf","u64","u64","u64","u64","u64"])
 f.br(f.eq(target,f.c(0)),"invariant",[s],"before",[s,t,n,c,r,target])
 s,t,n,c,r,target=f.block("before",["mutbuf","u64","u64","u64","u64","u64"]);old=f.call("gradient_binding",s,target);errno=f.get(s,f.c(0))
 f.br(f.ne(errno,f.c(0)),"failure",[],"apply",[s,t,n,c,r,target,old])
 s,t,n,c,r,target,old=f.block("apply",["mutbuf","u64","u64","u64","u64","u64","u64"]);result=f.call("retained_apply",s,t,n);errno=f.get(s,f.c(0))
 ok=f.band(f.eq(result,f.c(1)),f.eq(errno,f.c(0)))
 f.br(ok,"after",[s,c,r,target,old,result],"return",[result])
 s,c,r,target,old,result=f.block("after",["mutbuf","u64","u64","u64","u64","u64"]);new=f.call("gradient_binding",s,target);errno=f.get(s,f.c(0))
 f.br(f.ne(errno,f.c(0)),"failure",[],"assigned",[s,c,r,old,new,result])
 s,c,r,old,new,result=f.block("assigned",["mutbuf","u64","u64","u64","u64","u64"])
 changed=f.band(f.eq(new,r),f.ne(old,new))
 f.br(changed,"prefix",[s,c,result],"invariant",[s])
 s,c,result=f.block("prefix",["mutbuf","u64","u64"]);at=f.add(c,f.c(80));prior=f.get(s,at)
 f.br(f.le(prior,f.c(1)),"remember",[s,at,result],"invariant",[s])
 s,at,result=f.block("remember",["mutbuf","u64","u64"]);f.call("putw",s,at,f.c(1));f.ret(result)
 result,=f.block("return",["u64"]);f.ret(result)
 f.error("invariant",9);f.failure();return f.finish()
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed Python3.12 isolated source")
 O.mkdir(parents=True,exist_ok=False);read(Path(__file__).resolve())
 parent=read(P/"aggregate.hepta",PARENT);old=rows(parent);need(len(old)==1270,"exact parent1270")
 basegen=module(B/"continuation-inputs/derive-targeted-grad-f32-source-v1.py","c75e4e6c74eebe7665ff249f7d653fae84da23b39fd3d9d05f66a1646b768160","retained_original_hia_builder")
 reference=read(B/"targeted-grad-native-draft-v1/reference-study-v1/observations.jsonl","820100aa122ec93e56b44a5b03b5b8dbe80b4357bedddf3e83e48754b18609da");refs=[json.loads(x)for x in reference.splitlines()]
 read(B/"continuation-inputs/reference-targeted-grad-f32-study-v1.py","301d119daa42639c3c1b7e8db8744c5214a226a43da47f0e3da4e7595eae942b")
 need(len(refs)==250 and all(len(r["rounds"])==4 for r in refs),"all original250/1000")
 selected=[r for r in refs if r["specification"]["role"]=="retained-intermediate"];need(len(selected)==50,"actual50 retained cases")
 edits={
 "native_targeted_grad_cone":[(b'  v82:u64 = const() {"value":0}\n  v83:bool = compare.ne(v79,v82)\n',b'  v82:u64 = const() {"value":1}\n  v83:bool = compare.gt(v79,v82)\n')],
 "native_targeted_grad_execute":[(b'  v760:u64 = call(v718,v731,v738) {"function":"retained_apply"}\n',b'  v760:u64 = call(v718,v731,v738,v720) {"function":"native_targeted_grad_retained_apply"}\n')]}
 changed={}
 for name,records in edits.items():
  body=old[name]
  for before,after in records:body=once(body,before,after)
  restored=body
  for before,after in reversed(records):restored=once(restored,after,before)
  need(restored==old[name],"whole original function inverse "+name);changed[name]=body
 added={"native_targeted_grad_retained_apply":retained_apply(basegen.F)}
 candidate=parent
 for name,body in changed.items():candidate=once(candidate,old[name],body)
 suffix=b"".join(added[n]for n in sorted(added));candidate+=suffix;new=rows(candidate);source=sha(candidate)
 need(len(new)==1271 and set(new)==set(old)|set(added),"exact1271 function set")
 need({n for n in old if new[n]!=old[n]}==set(changed)and len(set(old)-set(changed))==1268,"1268 full parent bodies untouched")
 need(all(new[n]==added[n]for n in added),"whole sole new wrapper")
 def inverse(raw):
  need(raw==candidate and sha(raw)==source and raw.endswith(suffix),"entire actual candidate identity")
  inv=raw[:-len(suffix)]
  for name in reversed(list(changed)):inv=once(inv,changed[name],old[name])
  need(inv==parent,"whole exact caff inverse");return inv
 need(inverse(candidate)==parent,"initial full inverse")
 build=module(P/"build.py",BUILD,"retained1271_original_error_owner_build")
 originalbuild=read(T/"build.py","9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d")
 alpha=module(T/"integrated_activation1119_ssa/alpha.py","0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80","retained1271_original_alpha")
 provider=module(T/"integrated_activation1119_ssa/project.py","94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53","retained1271_original_signatures")
 parsed=build.parse_source(candidate);need(parsed["definitions"]==new and parsed["functions"]==1271 and build.LIMITS["parameters"]==16,"entire original parser and parameter bounds")
 support={};sigs=provider.signatures(new,support)
 for p,raw in support.items():need(read(p,sha(raw))==raw,"whole original ABI support")
 owners=read(P/"owners.hepta",OWNER);rng=read(T/"source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
 actualsupport={}
 for supportname,supportraw in (("owners",owners),("rng03",rng)):
  sp=build.parse_source(supportraw,unit=True)
  for name,(params,results,effects)in sp["signatures"].items():
   sig=(tuple(x.decode()for x in params),tuple(x.decode()for x in results))
   need(name not in sigs or sigs[name]==sig,"entire actual support ABI "+name);actualsupport[name]=sig
 need(all(sigs[n]==sig for n,sig in actualsupport.items()if n in sigs),"actual support signatures retained")
 audits=[]
 for n,body in new.items():
  alpha.audit(body,sigs,True);f=alpha.parse(body,sigs);maximum=max(len(b["parameters"])for b in f["blocks"]);need(maximum<=16,"all blocks16 bound")
  audits.append(dict(name=n,bytes=len(body),sha256=sha(body),blocks=len(f["blocks"]),maximum_block_parameters=maximum))
 partition=module(T/"partition.py","72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4","retained1271_original_partition");need(partition.build.LIMITS==build.LIMITS,"unchanged partition limits");partition.build=build
 units=partition.partition(candidate,rng,owners,"targeted_retained1271")
 need(len(units)==25,"original25 physical partition count")
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="targeted-retained1271-source-v1",runtime=dict(path="runtime.hepta",sha256=source,**{k:parsed[k]for k in("functions","blocks","instructions")}),units=[])
 emit("partition/runtime.hepta",candidate)
 for name,raw in units:
  path="units/"+name+".hepta";emit("partition/"+path,raw);manifest["units"].append(dict(name=name,path=path,sha256=sha(raw)))
 js("partition/manifest.json",manifest);_,_,summary=build.check_sources(manifest,O/"partition",build.read_file)
 checkbodies=["gradient_binding","gradient_assign","gradient_unbind","node_retain","node_release","history_retained_target","retained_apply","retained_reserve","retained_reserve_one","retained_release_one","retained_release_reservations","retained_sum_layout"]
 for n in checkbodies:emit("unchanged/"+n+".hepta",old[n])
 changedrows=[]
 for n in sorted(changed):
  before=emit("before/"+n+".hepta",old[n]);after=emit("after/"+n+".hepta",changed[n])
  changedrows.append(dict(name=n,before=before,after=after,edits=[dict(before=a.decode(),after=b.decode(),count=1)for a,b in edits[n]]))
 addedrows=[dict(name=n,**emit("added/"+n+".hepta",added[n]))for n in sorted(added)]
 emit("aggregate.hepta",candidate);emit("complete-parent.hepta",parent);emit("owners.hepta",owners);emit("build.py",read(P/"build.py",BUILD));emit("step_impl.hepta",read(P/"step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"))
 unchanged=[dict(name=n,bytes=len(old[n]),sha256=sha(old[n]))for n in old if n not in changed]
 derivation=dict(parent_path=str(P/"aggregate.hepta"),parent_sha256=PARENT,source_sha256=source,functions=1271,changed_functions=changedrows,added_functions=addedrows,whole_parent_byte_inverse=True,unchanged_complete_functions=1268,unchanged=unchanged,support_files_unchanged=dict(owners=OWNER,build=BUILD),old_saved_error_boundaries_unchanged=True)
 js("whole-source-derivation.json",derivation);js("all-function-ssa.json",dict(source_sha256=source,functions=1271,audits=audits))
 variants=[]
 for name in sorted(changed):
  bad=once(candidate,changed[name],old[name]);variants.append(("restore-"+name,bad))
 wrapper=added["native_targeted_grad_retained_apply"]
 needles=[
 (b'"function":"retained_apply"',b'"function":"gradient_binding"'),
 (b'"function":"history_retained_enabled"',b'"function":"history_retained_target"'),
 (b'"function":"history_retained_target"',b'"function":"history_backward_root"'),
 (b'compare.ne(',b'compare.eq('),
 (b'compare.eq(',b'compare.ne('),
 (b'bool.and(',b'bool.or('),
 (b'"value":80',b'"value":72'),
 (b'"function":"gradient_binding"',b'"function":"history_retained_target"'),
 (b'compare.le(',b'compare.ge('),
 (b'block remember(',b'block altered_remember(')]
 for i,(a,b)in enumerate(needles):
  need(a in wrapper,"actual corruption anchor");badbody=wrapper.replace(a,b,1);variants.append(("wrapper-corruption-%02d"%i,once(candidate,wrapper,badbody)))
 records=[]
 for name,bad in variants:
  rejected=[]
  for role,check in(("whole_inverse",inverse),("whole_construct",lambda v:need(v==candidate,"exact complete declared construction"))):
   try:check(bad)
   except ValueError as e:rejected.append(dict(role=role,error=str(e)))
   else:raise AssertionError("accepted modified source "+name)
  records.append(dict(name=name,sha256=sha(bad),bytes=len(bad),rejections=rejected))
 js("source-controls.json",dict(status="PASS_RETAINED_LAYER_COMPLETE_SOURCE_IDENTITY_REFUSALS_ONLY",variants=len(variants),refusals=2*len(variants),records=records,not_runtime_semantic_tests=True))
 retainedrows=[]
 for row in selected:
  spec=row["specification"]
  retainedrows.append(dict(index=spec["index"],graph=spec["graph"],geometry=spec["geometry"]["name"],rounds=[dict(round=r["round"],status=r["status"],retain_graph=r["retain_graph"],retained_before=r["public_gradients_before"][2],retained_after=r["public_gradients_after"][2],retained_object_identity_preserved=r["public_gradient_identity_preserved"][2])for r in row["rounds"]]))
 js("retained-reference-domain.json",dict(original_reference_sha256=sha(reference),full_cases=250,full_rounds=1000,converted_cases=50,converted_rounds=200,cases=retainedrows))
 js("retained-contract.json",dict(schema="heptatorch.targeted-retained-intermediate.v1",parent_sha256=PARENT,source_sha256=source,functions=1271,public_opcode=142,whole_reference_cases=250,whole_reference_rounds=1000,new_retained_cases=50,new_retained_rounds=200,public_leaf_gradients_unchanged=True,retained_nonleaf_grad_is_real_original_retained_apply=True,original_retained_layout_words_version_and_release_bodies_unchanged=True,hook_runs_before_same_node_saved_check=True,target_stop_routes_unchanged=True,commit_prefix_flag80="one only after actual Saved consumption or verified real retained gradient binding replacement",retained_commit_proof="original retained_apply returns1, errno0, new gradient_binding equals reserved fresh descriptor and differs from previous binding",original_single_request_retain0_semantic6or10_and_full_cleanup_guards_unchanged=True,original_support_owners_and_step_impl_unchanged=True,other_errors_whole_transaction_rollback=True,no_result_or_version_fabrication=True,bounded_F32_only=True,create_graph_supported=False,unreachable_targets_supported=False,native_executed=False,model_qualified=False))
 for p,raw in list(WATCH.items()):need(read(p,sha(raw))==raw,"all complete original inputs unchanged")
 inventory={str(p):dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))for p,raw in WATCH.items()};js("input-inventory.json",inventory)
 report=dict(status="PASS_RETAINED1271_COMPLETE_SOURCE_INVERSE_PARSER_SSA_PARTITION_ONLY",source_sha256=source,parent_sha256=PARENT,functions=1271,blocks=parsed["blocks"],instructions=parsed["instructions"],changed_functions=sorted(changed),added_functions=sorted(added),unchanged_complete_functions=1268,whole_parent_byte_inverse=True,original_support_unchanged=True,physical_units=len(units),maximum_block_parameters=max(x["maximum_block_parameters"]for x in audits),original_source_variants=len(variants),source_refusals=2*len(variants),reference_cases=250,reference_rounds=1000,new_retained_cases=50,new_retained_rounds=200,partition_summary=summary,all_inputs_unchanged=True,native_executed=False,compiler_executed=False,model_executed=False,cold_started=False,old_qualification_transferred=False)
 js("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():js("failure.json",dict(status="FAIL_RETAINED_SOURCE_ONLY",traceback=traceback.format_exc(),parent_sha256=PARENT,native_executed=False))
  raise
