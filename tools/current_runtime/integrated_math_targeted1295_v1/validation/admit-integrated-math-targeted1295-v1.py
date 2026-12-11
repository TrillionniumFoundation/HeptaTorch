#!/usr/bin/env python3
"""Strict complete three-parent admission for the independent integrated1295 validation."""
import hashlib, importlib.util, json, stat, sys
from pathlib import Path
BASE=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
TOOLS=BASE/"HeptaTorch/tools/current_runtime"
SOURCE_DIR=BASE/"integrated-math-targeted1295-draft-v1/source-v1"
SOURCE="aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78"
BUILD="66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
OWNER="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
STEP="1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"
RNG="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
PARENTS={
 "canonical1233":(BASE/"softmin-protocol-canonical-source-v1/sealed/aggregate.hepta","7c743e8df6d17fcf199548970967e9d0af1bf9a88d0cf5960efb170a9af923d9",1233),
 "logsoftmax1257":(BASE/"logsoftmax-private-nan1257-native-v2/full-native-build/runtime.hepta","7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e",1257),
 "retained1271":(BASE/"targeted-grad-retained-intermediate-draft-v1/source-v1/aggregate.hepta","bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c",1271)}
MATH={"back_softmax_group","native_softmin_protocol_nograd_softmax","softmax","softmax_forward_group","softmax_group"}
GRAD={"command","scalar_previous_incoming_mark_preserve_targets","to_original_incoming_describe","unary"}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,why):
 if not ok:raise AssertionError(why)
def admit(reader,expected_target=None):
 """Use the caller's complete-byte custody recorder; execute no compiler, model, or reference."""
 def read(path,pin):
  path=Path(path);before=path.lstat();sig=lambda st:(st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
  need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)and before.st_nlink==1,"regular unaliased exact input "+str(path))
  raw=reader(path,pin);after=path.lstat()
  need(isinstance(raw,bytes)and sig(before)==sig(after)and len(raw)==before.st_size and sha(raw)==pin,"entire stable pinned input "+str(path))
  return raw
 def module(path,pin,name):
  raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),mod.__dict__);return mod
 build=module(SOURCE_DIR/"build.py",BUILD,"integrated1295_admission_original_build")
 partition=module(SOURCE_DIR/"partition.py",PARTITION,"integrated1295_admission_original_partition")
 original=module(TOOLS/"build.py","9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d","integrated1295_admission_global_build")
 need(build.LIMITS==original.LIMITS==partition.build.LIMITS and build.COMPILER==original.COMPILER and build.LINKER==original.LINKER and build.INSPECTOR==original.INSPECTOR,"all original build tools and limits")
 need(build.SUPPORT["owners"]==OWNER and build.SUPPORT["rng03"]==RNG,"whole unchanged support identities")
 partition.build=build
 report=json.loads(read(SOURCE_DIR/"report.json","04383e60894d03d64a7b3da39da662aba67fba65fff67a4ecb9c06aeb39368b5"))
 need(report["status"]=="PASS_MATH_TARGETED1295_COMPLETE_COMPOSITION_PARSER_SSA_PARTITIONS_ONLY"and report["source_sha256"]==SOURCE and report["functions"]==1295 and report["blocks"]==17077 and report["instructions"]==60356 and report["physical_units"]==26,"exact actual source composition identity")
 need(report["original_limits"]==build.LIMITS and report["all_inputs_unchanged"]is True and report["whole_two_parent_and_common_byte_inverses"]is True and report["shared_identical_complete_functions"]==1224 and report["all_parent_ABI_and_effects_preserved"]is True,"all source composition predicates")
 need(all(report[k]is False for k in("compiler_executed","interpreter_executed","native_executed","reference_executed","whole800_source_seal","parent_native_results_transferred","original_sources_modified")),"source-only actual boundary")
 authority=json.loads(read(SOURCE_DIR/"actual-authority-raw-v1.json","ff4861f5b51b4de990f07f1bf61c9a55841f6cd2e25eb8e87ac6ade984adccff"))
 def actual(key):
  obj=authority[key];need(obj.get("isError")is False,"original successful tool call")
  texts=[r["text"]for r in obj["content"]if r["type"]=="text"];need(len(texts)==1,"one original raw H object");return json.loads(texts[0])
 terminal=actual("status_raw_call_tool_result");output=actual("output_raw_call_tool_result")
 need(terminal["job_id"]==output["job_id"]=="1a266b1a8de-10ced-a831"and terminal["state"]=="succeeded"and terminal["exit_code"]==0,"same actually successful source task")
 need(all(terminal[k]is True for k in("output_complete","output_durable","terminal_publication_confirmed"))and terminal["timed_out"]is False and terminal["cancelled"]is False,"actual complete durable authority")
 for name in("stdout","stderr"):
  item=output[name];raw=bytes.fromhex(item["bytes_hex"])
  need(raw==item["text"].encode()and item["offset"]==0 and item["eof"]is True and item["size"]==item["next_offset"]==len(raw)and terminal["log_bytes"][name]==dict(seen=len(raw),stored=len(raw))and terminal["log_synced"][name]is True and terminal["log_truncated"][name]is False and terminal["log_errors"][name]is None,"whole actual source raw log "+name)
 emitted={k:report[k]for k in("status","source_sha256","functions","blocks","physical_units","whole_two_parent_and_common_byte_inverses","compiler_executed","native_executed")}
 need(output["stderr"]["text"]==""and json.loads(output["stdout"]["text"])==emitted,"all fields of exact actual emitted report")
 raw=read(SOURCE_DIR/"aggregate.hepta",SOURCE);parsed=build.parse_source(raw);defs=parsed["definitions"]
 need(len(raw)==4278959 and parsed["functions"]==1295 and parsed["blocks"]==17077 and parsed["instructions"]==60356 and len(defs)==1295,"complete original parser")
 proofraw=read(SOURCE_DIR/"whole-parent-inverses.json","48c9eafca02e1f09d0cc4a4964f5581c35f940163fd68a8f493d798ee9b72bce");proof=json.loads(proofraw)
 need(proof["source_sha256"]==SOURCE and proof["functions"]==1295 and proof["source_bytes"]==len(raw)and proof["whole_parent_byte_inverses"]is True and proof["all_three_physical_parent_restorations_equal"]is True and proof["native_qualification_transferred"]is False and proof["unresolved_conflicts"]==[],"complete explicit three-parent inverse proof")
 parents={};parent_parsed={};restorations=[]
 need(len(proof["parents"])==3 and {r["name"]for r in proof["parents"]}==set(PARENTS),"all three original sources")
 for recipe in proof["parents"]:
  name=recipe["name"];path,pin,count=PARENTS[name]
  need(recipe["source_path"]==str(path)and recipe["sha256"]==pin,"exact parent physical source")
  parent=read(path,pin);pd=build.parse_source(parent);old=pd["definitions"]
  need(pd["functions"]==count and recipe["function_order"]==list(old)and len(parent)==recipe["bytes"],"complete parent ordering and extent")
  overrides={}
  for row in recipe["overrides"]:
   n=row["name"];body=row["original_body"].encode()
   need(n in old and n not in overrides and body==old[n]and sha(body)==row["original_sha256"]and sha(defs[n])==row["candidate_sha256"],"complete physical override body")
   overrides[n]=body
  need(set(overrides)=={n for n in old if old[n]!=defs[n]},"no omitted or spurious whole-body changes")
  recovered=recipe["header"].encode()+b"".join(overrides.get(n,defs[n])for n in recipe["function_order"])
  need(recovered==parent==read(SOURCE_DIR/"restored-parents"/(name+".hepta"),pin),"entire physical parent inverse "+name)
  parents[name]=parent;parent_parsed[name]=pd;restorations.append(dict(name=name,bytes=len(parent),sha256=pin,functions=count,complete_bytes_equal=True))
 common=parent_parsed["canonical1233"]["definitions"];math=parent_parsed["logsoftmax1257"]["definitions"];target=parent_parsed["retained1271"]["definitions"]
 if expected_target is not None:need(expected_target==parents["retained1271"],"exact already-admitted V11 parent bytes")
 ma=set(math)-set(common);ta=set(target)-set(common);shared={n for n in common if math[n]==target[n]}
 need(set(common)==set(math)&set(target)and len(ma)==24 and len(ta)==38 and not ma&ta and set(defs)==set(math)|set(target),"exact full1295 function union")
 need(len(shared)==1224 and all(defs[n]==math[n]for n in shared)and all(defs[n]==math[n]for n in MATH|ma)and all(defs[n]==target[n]for n in GRAD|ta),"entire real selected function bodies")
 need({n for n in target if target[n]!=defs[n]}==MATH and {n for n in math if math[n]!=defs[n]}==GRAD,"exact five mathematical and four graph/dispatch differences")
 for name in common:
  need(parent_parsed["canonical1233"]["signatures"][name]==parent_parsed["logsoftmax1257"]["signatures"][name]==parent_parsed["retained1271"]["signatures"][name]==parsed["signatures"][name],"whole ABI/effects preserved "+name)
 need(len(proof["changed_complete_functions"])==5 and {r["name"]for r in proof["changed_complete_functions"]}==MATH,"all five physical before/after body records")
 for row in proof["changed_complete_functions"]:
  name=row["name"]
  for role,expected in(("before",target[name]),("after",math[name])):
   meta=row[role];need(meta["path"]==str(SOURCE_DIR/role/(name+".hepta")),"exact changed body path")
   actual_body=read(Path(meta["path"]),meta["sha256"]);need(len(actual_body)==meta["bytes"]and actual_body==expected,"complete changed body bytes")
 need(len(proof["added_complete_functions"])==24 and {r["name"]for r in proof["added_complete_functions"]}==ma,"complete24 actual added mathematical functions")
 for row in proof["added_complete_functions"]:
  name=row["name"];need(row["path"]==str(SOURCE_DIR/"added"/(name+".hepta")),"exact added body path")
  added=read(Path(row["path"]),row["sha256"]);need(len(added)==row["bytes"]and added==math[name]==defs[name],"complete added function bytes")
 need(len(proof["function_provenance"])==1295 and [r["name"]for r in proof["function_provenance"]]==list(defs),"all1295 provenance rows")
 for row in proof["function_provenance"]:
  need(row["bytes"]==len(defs[row["name"]])and row["sha256"]==sha(defs[row["name"]]),"complete provenance bytes")
 target_dir=PARENTS["retained1271"][0].parent
 for name,pin in(("build.py",BUILD),("owners.hepta",OWNER),("step_impl.hepta",STEP)):
  need(read(SOURCE_DIR/name,pin)==read(target_dir/name,pin),"unchanged whole BB support "+name)
 rng=read(TOOLS/"source/units/rng03.hepta",RNG);owners=read(SOURCE_DIR/"owners.hepta",OWNER)
 alpha=module(TOOLS/"integrated_activation1119_ssa/alpha.py","0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80","integrated1295_admission_alpha")
 provider=module(TOOLS/"integrated_activation1119_ssa/project.py","94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53","integrated1295_admission_signatures")
 support={};sigs=provider.signatures(defs,support)
 for path,contents in support.items():need(read(path,sha(contents))==contents,"complete original support signature bytes")
 for body in defs.values():
  alpha.audit(body,sigs,True);need(max(len(b["parameters"])for b in alpha.parse(body,sigs)["blocks"])<=16,"original whole-function SSA and16 parameter bound")
 manifest=json.loads(read(SOURCE_DIR/"partition/manifest.json","66596d83f8dc6a4ecd07dd648bfb99bc371d5757fc33ad985d853d1f9ae3cf94"))
 need(read(SOURCE_DIR/"partition/runtime.hepta",SOURCE)==raw and len(manifest["units"])==26,"all physical actual26 partitions")
 for entry in manifest["units"]:
  need(entry["path"]=="units/"+entry["name"]+".hepta","exact physical unit filename")
  read(SOURCE_DIR/"partition"/entry["path"],entry["sha256"])
 current,validated,summary=build.check_sources(manifest,SOURCE_DIR/"partition",read)
 need(current==raw and len(validated)==26 and summary==report["partition_summary"],"complete original actual partition admission")
 regenerated=partition.partition(raw,rng,owners,"math_targeted1295")
 need([(name,unit)for name,unit in regenerated]==[(entry["name"],unit)for entry,unit,_ in validated],"original partition algorithm exactly reproduces all26 complete physical units")
 inventory=json.loads(read(SOURCE_DIR/"input-inventory.json","aaf39f4b3fc0e52a53f25188e9ac6b44e4b1e6a51b848822d134756522f8eeb2"))
 for path,meta in inventory.items():need(len(read(Path(path),meta["sha256"]))==meta["bytes"],"complete source generation input")
 read(BASE/"continuation-inputs/derive-integrated-math-targeted1295-v1.py","f2efa47d5b386724977ce381fd3e80f049062ab97de64be024c364660faa2e5f")
 brief=dict(status="PASS_COMPLETE1295_ORIGINAL_PARSER_SSA_THREE_PARENT_INVERSES_AND_ACTUAL_A831_ONLY",source_sha256=SOURCE,functions=1295,physical_units=26,source_job=terminal["job_id"],whole_parent_restorations=restorations,shared_unchanged_functions=1224,original_limits=build.LIMITS,owners_sha256=OWNER,step_impl_sha256=STEP,source_generation_inputs=len(inventory),compiler_executed=False,model_executed=False,native_executed=False,previous_qualification_transferred=False)
 return raw,parsed,report,brief
