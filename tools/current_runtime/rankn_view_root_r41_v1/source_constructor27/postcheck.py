#!/usr/bin/env python3
"""Independent full33, constructor-body inverse, and physical-input postcheck."""
import argparse,hashlib,itertools,json,re,stat
from pathlib import Path
def sha(r):return hashlib.sha256(r).hexdigest()
def pin(r):return dict(bytes=len(r),sha256=sha(r))
def nine(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,v):
 with p.open("x")as f:json.dump(v,f,indent=2,sort_keys=True);f.write("\n")
def literal_inverse(actual,row):
 assert pin(actual)==row["after"]
 for edit in reversed(row["edits"]):
  old,new=edit["before"].encode(),edit["after"].encode()
  assert edit["count"]==1 and actual.count(new)==1
  actual=actual.replace(new,old,1)
 assert pin(actual)==row["before"];return actual
def body_inverse(old,current,row):
 assert row["before_sha256"]==sha(old) and row["after_sha256"]==sha(current)
 fwd=old
 for e in reversed(row["edits"]):
  assert fwd[e["before_start"]:e["before_end"]]==e["before"].encode()
  fwd=fwd[:e["before_start"]]+e["after"].encode()+fwd[e["before_end"]:]
 rev=current
 for e in reversed(row["edits"]):
  assert rev[e["after_start"]:e["after_end"]]==e["after"].encode()
  rev=rev[:e["after_start"]]+e["before"].encode()+rev[e["after_end"]:]
 assert fwd==current and rev==old
def main():
 p=argparse.ArgumentParser()
 for n in ("evidence","controls","output"):p.add_argument("--"+n,type=Path,required=True)
 args=p.parse_args();assert not args.output.exists();args.output.mkdir(parents=True)
 rr=(args.evidence/"report.json").read_bytes();r=json.loads(rr)
 raw=(args.evidence/"source33/report.json").read_bytes();full=json.loads(raw)
 assert r["status"]=="PASS_CONSTRUCTOR27_SOURCE_BINDING_OTHER14_HELD"
 assert pin(raw)==r["after"]["report"] and (r["before"]["passed"],r["before"]["failed"])==(18,15)
 assert (r["after"]["passed"],r["after"]["failed"])==(19,14)
 baseline_raw=Path(r["baseline"]).read_bytes();baseline=json.loads(baseline_raw)
 assert pin(baseline_raw)==r["before"]["report"]
 assert full["status"]=="FAIL_SOURCE_PREFLIGHT" and len(full["stages"])==33 and len(full["failures"])==14
 assert sum(x["status"]=="PASS_SOURCE_ADMISSION_ONLY" for x in full["stages"])==19
 assert [x["name"]for x in baseline["stages"]]==[x["name"]for x in full["stages"]]
 assert full["failures"]==[n for n in baseline["failures"] if n!="actual-original35-constructor-observer-configure"]
 assert (full["original_group_count"],full["original_case_count"],full["mandatory_f64_cases"],full["mandatory_f64_sessions"])==(35,16365,1124,1175)
 assert not full["native_executable_executed"] and not full["numerical_execution_performed"]
 pre=(args.evidence/"preflight-parameter-metadata-unary12.py").read_bytes()
 cb=json.loads((args.evidence/"preflight-constructor27-binding.json").read_bytes())
 unary=literal_inverse(pre,cb)
 ub=json.loads((args.evidence/"preflight-unary12-binding.json").read_bytes())
 assert pin(unary)==ub["derived"]
 original=unary
 for e in reversed(ub["changes"]):
  x,y=e["before"].encode(),e["after"].encode();assert original.count(y)==1;original=original.replace(y,x,1)
 assert original==(args.evidence/"preflight-parameter-and-metadata.py").read_bytes() and pin(original)==ub["original"]
 assert len(cb["edits"])==4 and ub["changed_stage_assertions"]==0
 stage_name="actual-original35-constructor-observer-configure"
 stage=next(x for x in full["stages"]if x["name"]==stage_name)
 raw_stage=(args.evidence/"source33"/(stage_name+".json")).read_bytes()
 assert stage["result_bytes"]==len(raw_stage) and stage["result_sha256"]==sha(raw_stage)
 result=json.loads(raw_stage);ad=result["adaptation"];proof=ad["owner800_constructor_transition"];domain=proof["actual_constructor_domain"]
 assert result["actual_observer_configure_executed"] and ad["general_snapshot_and_transition_predicates_unchanged"] and ad["full_84_word_snapshots"]
 assert not ad["reference_or_numeric_assertions_changed"]
 assert proof["selected_whole_bodies"]==domain["selected_whole_bodies"]==27 and domain["unchanged_whole_bodies"]==21
 assert domain["changed_functions"]==["graph_reset","to_view_base_node","to_view_base_release","cross_entropy_probs","linear","to_view_root_retain"]
 assert proof["physical_observation_still_required"]==dict(journals=35,frames=6344,linear_commands=48,layernorm_commands=0,batchnorm_eval_commands=0,normalization_allocation_qualified=False)
 assert not proof["native_execution_performed"] and not proof["numerical_qualification_transferred"]
 native=Path(r["native"]);consumer=Path(r["consumer"])
 source=(native/"runtime.hepta").read_bytes();canonical=(consumer/"tools/current_runtime/source/runtime.hepta").read_bytes()
 assert sha(source)==full["source_sha256"]==r["actual_source_sha256"]==proof["actual_source_sha256"]
 assert sha((native/"heptatorch").read_bytes())==full["native_sha256"]==proof["actual_native_sha256"]
 def funcs(b):return {re.match(rb"fn (\w+)\(",x).group(1).decode():x for x in re.findall(rb"(?m)^fn [^\n]+\n.*?^end\n",b,re.S)}
 a,h=funcs(source),funcs(canonical);assert len(a)==3965 and len(h)==800
 for name,value in domain["actual_body_sha256"].items():
  assert sha(a[name])==value and sha(h[name])==domain["historical_body_sha256"][name]
  if name not in domain["changed_functions"]:assert a[name]==h[name]
 v=domain["complete_constructor27_domains"]["ViewInfo"]
 for name,key in (("to_view_root_retain","root_retain"),("to_view_base_node","base_node"),("to_view_base_release","base_release")):
  body_inverse(h[name],a[name],v[key]["inverse"])
 assert v["root_retain"]["required_source_flags"]==[0,1,3] and v["root_retain"]["required_grad_mode_word4080"]==0
 assert v["root_retain"]["extra_success_writes"]==0 and v["complete_release_caller_domain"]["all_original_domain_calls_pass_zero"]
 assert len(v["complete_release_caller_domain"]["prefix_partitions"])==540
 cdom=domain["complete_constructor27_domains"];census=cdom["original35_sources"]
 assert census["loop_steps"]==24 and census["normal_completion_linear_commands"]==48
 assert len(census["original35"]["original35_complete_plan"])==35
 assert census["mode_setter_opcode60130_absent"] and census["ID_relocation_excludes_opcode"]
 linear=cdom["linear"];assert linear["whole_body_inverse_exact"] and linear["whole_forward_roundtrip_exact"]
 inv=linear["inverse"];cur=a["linear"]
 prefix=inv["current_header_and_f64_prefix"].encode();vector=inv["removed_rank1_extension"].encode()
 before=inv["renamed_block_before"].encode();after=inv["renamed_block_after"].encode()
 assert cur.startswith(prefix) and cur.count(vector)==cur.count(before)==1
 recovered=inv["canonical_header"].encode()+cur[len(prefix):]
 recovered=recovered.replace(vector,b"",1).replace(before,after,1);assert recovered==h["linear"]
 private=domain["private_base_domain"]
 assert private["unfinished_branches"]==private["discarded_branches"]==0
 pure=private["additional_scanad_guard"];assert pure["function_count"]==len(pure["complete_functions"])==32
 assert pure["source_bytes"]==138128 and pure["state_writes"]==pure["allocation"]==pure["external_calls"]==0
 assert pure["complete_abstract_result"]==[0,1] and pure["call_graph_acyclic"]
 for n,row in pure["complete_functions"].items():assert pin(a[n])=={"bytes":row["bytes"],"sha256":row["sha256"]}
 products=args.evidence/"constructor27-current";binding=json.loads((products/"binding.json").read_bytes())
 original_paths={"domain":"constructor_domain.py","probability":"probability_domain.py","constructor":"constructor.py",
                 "viewinfo_binding":"remaining33_domains_v1/viewinfo_binding.py","observer":"remaining33_domains_v1/observer.py"}
 roundtrips=[]
 for name,relative in original_paths.items():
  executed=Path(binding["physical_modules"][name]).read_bytes()
  previous=literal_inverse(executed,binding["derivations"][name])
  assert previous==(consumer/"tools/current_runtime/successor_admission"/relative).read_bytes()
  roundtrips.append(dict(name=name,before=pin(previous),after=pin(executed),whole_inverse_exact=True))
 identity=products/"identity-runtime";ib=json.loads((identity/"binding.json").read_bytes())
 assert ib["entire_original_inverse_reader_code_unchanged"] and ib["every_original_derivation_and_source_registration_unchanged"]
 old_config,new_config=ib["config_before"],ib["config_after"]
 assert {k for k in old_config if old_config[k]!=new_config[k]}=={"derivations_sha256"}
 new_raw=(identity/"derivations.json").read_bytes();assert sha(new_raw)==new_config["derivations_sha256"]
 old_raw=(consumer/"tools/current_runtime/successor_admission/derivations.json").read_bytes()
 assert sha(old_raw)==old_config["derivations_sha256"]
 old_d,new_d=json.loads(old_raw),json.loads(new_raw);relative="tests/current_runtime_original35/observer.py"
 assert relative not in old_d["files"] and {k:v for k,v in new_d["files"].items() if k!=relative}==old_d["files"]
 row=new_d["files"][relative];observer=Path(binding["physical_modules"]["observer"]).read_bytes()
 assert sha(observer)==row["derived_sha256"]
 for st in reversed(row["stages"]):
  assert sha(observer)==st["derived_sha256"]
  for e in reversed(st["replacements"]):
   x,y=e["before"].encode(),e["after"].encode();assert observer.count(y)==e["count"]==1
   observer=observer.replace(y,x,1)
  assert sha(observer)==st["original_sha256"]
 assert observer==(consumer/relative).read_bytes() and sha(observer)==row["original_sha256"]
 controls_raw=(args.controls/"report.json").read_bytes();controls=json.loads(controls_raw)
 assert controls["status"]=="PASS" and controls["positive_controls"]==6 and controls["mutation_controls"]==12
 assert controls["passed"]==len(controls["controls"])==18
 assert all(x["status"]=="PASS"for x in controls["controls"])
 assert sum(x["expected"]=="reject"for x in controls["controls"])==12
 assert not controls["actual_native_or_Torch_executed"] and controls["all_inputs_unchanged"]
 bound=json.loads((args.evidence/"inputs-after.json").read_bytes())
 for name,row in controls["inputs"].items():
  assert name not in bound or bound[name]==row;bound[name]=row
 for name,row in bound.items():
  path=Path(name);first=path.lstat();assert path.resolve(strict=True)==path and stat.S_ISREG(first.st_mode) and first.st_nlink==1
  digest,size=hashlib.sha256(),0
  with path.open("rb")as f:
   while chunk:=f.read(1024*1024):digest.update(chunk);size+=len(chunk)
  last=path.lstat();assert nine(first)==nine(last)==row["physical9"],name
  assert stat.S_IMODE(last.st_mode)==row["mode"] and (size,digest.hexdigest())==(row["bytes"],row["sha256"]),name
 result=dict(schema="heptatorch.root64.constructor27.independent-postcheck.v1",status="PASS_SOURCE_BINDING_POSTCHECK",
  wrapper_report=pin(rr),original_source33_report=pin(raw),constructor_stage_report=pin(raw_stage),controls_report=pin(controls_raw),
  actual_source33_passed=19,actual_source33_held=14,original_stages=33,original_groups=35,original_cases=16365,
  mandatory_f64_cases=1124,mandatory_f64_sessions=1175,constructor_whole_bodies=27,changed_bodies=6,unchanged_bodies=21,
  all_original35_registration_AST_and_source_geometries_checked=True,complete_readonly_closure_functions=32,
  original_owner_and_snapshot_predicates_preserved=True,all_three_ViewInfo_body_inverses_exact=True,
  all_540_release_caller_partitions_present=True,linear_whole_body_inverse_exact=True,
  original_identity_reader_bytecode_unchanged=True,versioned_observer_entire_original_inverse_exact=True,
  previous_identity_registry_unchanged=True,adapter_roundtrips=roundtrips,preflight_complete_inverse_exact=True,
  unique_inputs_rehashed_with_complete_physical9=len(bound),all_recorded_inputs_unchanged=True,
  native_execution_performed=False,numerical_qualification_transferred=False,default_promotion_qualified=False,
  full_pytorch_rewrite_complete=False)
 save(args.output/"report.json",result);print(json.dumps(result,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
