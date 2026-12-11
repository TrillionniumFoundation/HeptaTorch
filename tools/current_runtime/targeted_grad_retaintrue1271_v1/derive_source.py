#!/usr/bin/env python3
"""Narrow retained-hook Saved-error commit eligibility for retain_graph=True."""
import ast,hashlib,importlib.util,json,re,stat,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";C=B/"continuation-inputs"
E=B/"targeted-grad-retaintrue-saved-errors-draft-v1";P=B/"targeted-grad-retained-intermediate-draft-v1/source-v1";O=E/"source-v1"
PARENT="bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c"
FRAMEWORK=C/"derive-targeted-retained1271-source-v1.py";FRAMEWORK_SHA="8d584282d7146f3adef591c7650d7f3ed5d9550478b64f9474c6449fe7befec1"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
raw=FRAMEWORK.read_bytes();need(sha(raw)==FRAMEWORK_SHA,"whole original source framework")
spec=importlib.util.spec_from_file_location("frozen_retained_source_framework",FRAMEWORK);g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;exec(compile(raw,str(FRAMEWORK),"exec",dont_inherit=True,optimize=0),g.__dict__);g.O=O
read,emit,js,module,rows,once=g.read,g.emit,g.js,g.module,g.rows,g.once
def authority(path,pin,job):
 r=json.loads(read(path,pin));s=json.loads(r["status"]["content"][0]["text"]);o=json.loads(r["output"]["content"][0]["text"])
 need(s["job_id"]==o["job_id"]==job and s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]is True and s["output_durable"]is True and s["timed_out"]is False,"whole actual authority")
 for key in("stdout","stderr"):
  q=o[key];b=bytes.fromhex(q["bytes_hex"]);need(q["offset"]==0 and q["eof"]is True and q["size"]==q["next_offset"]==len(b)and b==q["text"].encode()and s["log_bytes"][key]["seen"]==s["log_bytes"][key]["stored"]==len(b),"complete authority stream")
 need(o["stderr"]["size"]==0,"actual empty stderr");return o["stdout"]["text"]
def retention_guard_proof(body):
 text=body.decode();blocks={m[1]:[x.split(":")[0]for x in m[2].split(",")if x]for m in re.finditer(r"^block (\w+)\(([^)]*)\)",text,re.M)};incoming={}
 for line in text.splitlines():
  if line.strip().startswith(("branch ","jump ")):
   for m in re.finditer(r"(\w+)\(([^)]*)\)",line):
    need(m[1]in blocks,"actual branch target");args=m[2].split(",")if m[2]else[];need(len(args)==len(blocks[m[1]]),"whole edge arity")
    for formal,actual in zip(blocks[m[1]],args):incoming.setdefault(formal,set()).add(actual)
 def origins(v,seen=frozenset()):
  if v in seen:return set()
  if v not in incoming:return {v}
  result=set()
  for u in incoming[v]:result|=origins(u,seen|{v})
  return result
 need(origins("v926")=={"v5"},"release guard is exact original retain argument")
 anchors=[
  'v965:u64 = const() {"value":0}',
  'v966:bool = compare.eq(v926,v965)',
  'jump b52(v921,v923,v926,v927,v928,v929,v931,v932,v933,v934,v938,v939,v940,v941,v966)',
  'branch v964 b53(v943,v945,v948,v949,v950,v951,v953,v954,v955,v956,v960,v961,v962,v963) b55(v943,v945,v948,v949,v950,v951,v953,v954,v955,v956,v960,v961,v962,v963)',
  'v1009:u64 = call(v967,v987,v969) {"function":"native_targeted_grad_release_saved"}']
 need(all(text.count(x)==1 for x in anchors)and text.count('"function":"native_targeted_grad_release_saved"')==1,"complete original release Saved gate")
 return dict(whole_execute_sha256=sha(body),retain_entry_parameter="v5",release_guard_value="v926",actual_parameter_origins=sorted(origins("v926")),exact_anchors=anchors,retained_apply_precedes_saved_check=text.index('"function":"native_targeted_grad_retained_apply"')<text.index('"function":"native_targeted_grad_check_node"'),body_unchanged=True,scope="actual retained marker is independent of Saved release; Saved release guarded by retain == 0")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed isolated source tools")
 O.mkdir(exist_ok=False);read(Path(__file__).resolve());read(FRAMEWORK,FRAMEWORK_SHA)
 parent=read(P/"aggregate.hepta",PARENT);old=rows(parent);need(len(old)==1271,"whole1271 parent")
 oldreport=json.loads(read(P/"report.json","205a52ef5d622f64436cf8ac418c6b088000ef02b50c76a7d9d87501b44dd914"));need(oldreport["source_sha256"]==PARENT and oldreport["whole_parent_byte_inverse"]is True,"original parent source")
 read(P/"whole-source-derivation.json","2a1d3d0522e8835bd7fa384be7a03c68b9c65437fcf92b5ff743bbe0c7bec0d6")
 oldrefs=read(B/"targeted-grad-native-draft-v1/reference-study-v1/observations.jsonl","820100aa122ec93e56b44a5b03b5b8dbe80b4357bedddf3e83e48754b18609da")
 need(len(oldrefs.splitlines())==250 and sum(len(json.loads(x)["rounds"])for x in oldrefs.splitlines())==1000,"all original250/1000 untouched")
 ref=json.loads(read(E/"reference-v1/report.json","2f97851fc40767fe387528338c37db2a78f21cd5c6a9de749373a88d44c5c327"))
 observations=read(E/"reference-v1/observations.jsonl","fbd96777472d872ae0b4e9b46bfc8a8713e20ee29c936189b85d5e28e16837f1")
 need(ref["cases"]==60 and ref["rounds"]==160 and all(ref["original_eleven_checks"].values())and ref["installed_before_members"]==ref["installed_after_members"]==12567,"complete official fixed new60 reference")
 authority(E/"reference-v1/actual-authority-raw-v1.json","1b0b27635235d20d2061bfbdb40838f8000d9340402e2862fea494c987755d48","1a26699fe79-10ced-a719")
 baseline=json.loads(read(E/"native-baseline-v3/report.json","3ab2bf13e19330f032737e5cbf6812e281c06b2a19a48670874422b4731d3ed4"))
 authority(E/"native-baseline-v3/actual-authority-raw-v1.json","e17456c37489fa7861fd07b8a6ff465313940d3c010bdd615bb3caeee60998b8","1a266b6bc89-10ced-a864")
 census=json.loads(read(E/"actual-baseline-difference-census-v2/report.json","f97d80c2461af5ae1f7030406b39a3f2e12d766dacb95155d6be7f3f63d03fdf"))
 authority(E/"actual-baseline-difference-census-v2/actual-authority-raw-v1.json","ba7a0a4324368d5638527cdb69c6576890f955f9d1313216f60f90a8c78cb5bc","1a266ba0b71-10ced-a88a")
 need(baseline["source_sha256"]==PARENT and census["cases"]==60 and census["exact_status_matches"]==160 and census["different_cases"]==29 and census["retained_gradient_difference_rounds"]==58,"actual complete baseline before repair")
 fn="native_targeted_grad_error_single_request";before=old[fn];need(sha(before)=="0ddbd93fa9abe94b5f4c97a9c1b58d9d6f68238bf4a00573aa7f0a6848c6b91b","full original eligibility body")
 a=b'  v31:u64 = const() {"value":0}\n  v32:bool = compare.eq(v30,v31)\n';b=b'  v31:u64 = const() {"value":1}\n  v32:bool = compare.le(v30,v31)\n'
 after=once(before,a,b);need(once(after,b,a)==before,"whole function inverse")
 candidate=once(parent,before,after);source=sha(candidate);new=rows(candidate)
 need(len(new)==1271 and set(new)==set(old)and {n for n in old if old[n]!=new[n]}=={fn},"exact one changed body")
 def inverse(raw):
  need(raw==candidate and sha(raw)==source,"entire actual candidate identity")
  inv=once(raw,after,before);need(inv==parent,"entire1271 parent inverse");return inv
 need(inverse(candidate)==parent,"full original parent restored")
 unchanged_names=["native_targeted_grad_execute","native_targeted_grad_retained_apply","native_targeted_grad_error_eligible","native_targeted_grad_commit_error","native_targeted_grad_release_saved","native_targeted_grad_error_dispose","native_targeted_grad_error_clear_reply","native_targeted_grad_context_alloc","native_targeted_grad_command","retained_apply","retained_reserve","retained_release_reservations","gradient_binding"]
 for n in unchanged_names:emit("unchanged/"+n+".hepta",old[n])
 proof=retention_guard_proof(old["native_targeted_grad_execute"]);js("actual-retention-release-gate-proof.json",proof)
 build=module(P/"build.py",g.BUILD,"retaintrue1271_fixed_build")
 originalbuild=read(T/"build.py","9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d")
 alpha=module(T/"integrated_activation1119_ssa/alpha.py","0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80","retaintrue1271_fixed_alpha")
 provider=module(T/"integrated_activation1119_ssa/project.py","94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53","retaintrue1271_fixed_signatures")
 parsed=build.parse_source(candidate);need(parsed["definitions"]==new and parsed["functions"]==1271 and build.LIMITS["parameters"]==16,"whole original parser")
 support={};sigs=provider.signatures(new,support)
 for p,raw in support.items():need(read(p,sha(raw))==raw,"whole ABI source")
 owners=read(P/"owners.hepta",g.OWNER);rng=read(T/"source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
 for supportname,supportraw in(("owners",owners),("rng03",rng)):
  sp=build.parse_source(supportraw,unit=True)
  for name,(params,results,effects)in sp["signatures"].items():
   sig=(tuple(x.decode()for x in params),tuple(x.decode()for x in results));need(name not in sigs or sigs[name]==sig,"actual support ABI");sigs[name]=sig
 audits=[]
 for n,body in new.items():
  alpha.audit(body,sigs,True);f=alpha.parse(body,sigs);maximum=max(len(q["parameters"])for q in f["blocks"]);need(maximum<=16,"original16 parameter cap")
  audits.append(dict(name=n,bytes=len(body),sha256=sha(body),blocks=len(f["blocks"]),maximum_block_parameters=maximum))
 partition=module(T/"partition.py","72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4","retaintrue1271_fixed_partition");need(partition.build.LIMITS==build.LIMITS,"original partition limits");partition.build=build
 units=partition.partition(candidate,rng,owners,"targeted_retaintrue1271");need(len(units)==25,"original25 physical units")
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="targeted-retaintrue1271-source-v1",runtime=dict(path="runtime.hepta",sha256=source,**{k:parsed[k]for k in("functions","blocks","instructions")}),units=[])
 emit("partition/runtime.hepta",candidate)
 for n,raw in units:
  path="units/"+n+".hepta";emit("partition/"+path,raw);manifest["units"].append(dict(name=n,path=path,sha256=sha(raw)))
 js("partition/manifest.json",manifest);_,_,summary=build.check_sources(manifest,O/"partition",build.read_file)
 first=emit("before/"+fn+".hepta",before);last=emit("after/"+fn+".hepta",after)
 emit("aggregate.hepta",candidate);emit("complete-parent.hepta",parent);emit("owners.hepta",owners);emit("build.py",read(P/"build.py",g.BUILD));emit("step_impl.hepta",read(P/"step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"))
 js("whole-source-derivation.json",dict(parent_path=str(P/"aggregate.hepta"),parent_sha256=PARENT,source_sha256=source,functions=1271,changed_functions=[dict(name=fn,before=first,after=last,edits=[dict(before=a.decode(),after=b.decode(),count=1)])],added_functions=[],whole_parent_byte_inverse=True,unchanged_complete_functions=1270,unchanged=[dict(name=n,bytes=len(old[n]),sha256=sha(old[n]))for n in old if n!=fn],support_files_unchanged=dict(owners=g.OWNER,build=g.BUILD),no_changes_to_release_cleanup_word_math_version_or_tensor_ownership=True))
 js("all-function-ssa.json",dict(source_sha256=source,functions=1271,audits=audits))
 variants=[("restore-original-retain0",parent)]
 for label,x,y in [
  ("allow-retain2",b'v31:u64 = const() {"value":1}',b'v31:u64 = const() {"value":2}'),
  ("reverse-retain-bound",b'compare.le(v30,v31)',b'compare.ge(v30,v31)'),
  ("exclude-retain1",b'compare.le(v30,v31)',b'compare.lt(v30,v31)'),
  ("unchecked-boolean-or",b'bool.and(v28,v32)',b'bool.or(v28,v32)'),
  ("allow-nonzero-flags",b'compare.eq(v35,v36)',b'compare.ne(v35,v36)'),
  ("allow-request-count2",b'v11:u64 = const() {"value":1}',b'v11:u64 = const() {"value":2}'),
  ("incorrect-target-count",b'v43:u64 = const() {"value":2}',b'v43:u64 = const() {"value":3}'),
  ("wrong-opcode",b'v26:u64 = const() {"value":142}',b'v26:u64 = const() {"value":141}')]:
  variants.append((label,once(candidate,after,once(after,x,y))))
 records=[]
 for label,bad in variants:
  rejection=[]
  for role,check in(("whole_inverse",inverse),("whole_construct",lambda v:need(v==candidate,"full exact construction"))):
   try:check(bad)
   except ValueError as e:rejection.append(dict(role=role,error=str(e)))
   else:raise AssertionError("accepted "+label)
  records.append(dict(name=label,bytes=len(bad),sha256=sha(bad),rejections=rejection))
 js("source-controls.json",dict(status="PASS_COMPLETE_SOURCE_IDENTITY_REFUSALS_ONLY",variants=len(variants),refusals=2*len(variants),records=records,not_runtime_semantic_tests=True))
 js("retained-retaintrue-contract.json",dict(schema="heptatorch.targeted-retained-saved-error.v1",source_sha256=source,parent_sha256=PARENT,functions=1271,changed_function=fn,public_opcode=142,whole_original_cases=250,whole_original_rounds=1000,new_reference_cases=60,new_reference_calls=160,actual_baseline_different_cases=29,actual_baseline_different_rounds=58,retention_mode_domain=[0,1],single96byte_request_only=True,flags_zero_required=True,targets_one_or_two=True,actual_saved_error6or10_required=True,actual_prefix_effect_flag_required=True,retained_effect_flag_proves_real_new_binding_equals_reserved_and_differs_from_old=True,retention_true_does_not_release_saved=True,all_cleanup_and_state_header_guards_unchanged=True,other_errors_and_multicommand_whole_owner_rollback=True,old_inputs_and_reference_unchanged=True,source_only=True,native_qualification_transferred=False))
 for p,raw in list(g.WATCH.items()):need(read(p,sha(raw))==raw,"every complete original input unchanged")
 js("input-inventory.json",{str(p):dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))for p,raw in g.WATCH.items()})
 report=dict(status="PASS_RETAINTRUE1271_COMPLETE_SOURCE_INVERSE_PARSER_SSA_PARTITION_ONLY",source_sha256=source,parent_sha256=PARENT,functions=1271,blocks=parsed["blocks"],instructions=parsed["instructions"],changed_functions=[fn],added_functions=[],unchanged_complete_functions=1270,whole_parent_byte_inverse=True,original_support_unchanged=True,physical_units=len(units),maximum_block_parameters=max(x["maximum_block_parameters"]for x in audits),source_variants=len(variants),source_refusals=2*len(variants),all_inputs_unchanged=True,native_executed=False,compiler_executed=False,model_executed=False,cold_started=False,old_qualification_transferred=False,partition_summary=summary)
 js("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():js("failure.json",dict(status="FAIL_RETAINTRUE_SOURCE_ONLY",traceback=traceback.format_exc(),parent_sha256=PARENT,native_executed=False))
  raise
