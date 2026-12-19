#!/usr/bin/env python3
"""Validate the independent near-one beta matrix; never import or execute Torch."""
import argparse,ast,copy,hashlib,importlib.util,itertools,json,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS_INDEX={"bytes":7079,"sha256":"ae5259280e62a0675dca7176d2cfe8941383394a03ada0a80eea2c8f79240152"}
TARGET=(2**27-1)/2**27
TARGET_WORD="3feffffffc000000"
SELECTED=[i for i in range(8) for _ in range(2)]
COMMON=[
 ("adam-binary64-options-f64-public8","adam-beta27-power-f64-public16"),
 ("adam_binary64_options_f64","adam_beta27_power_f64"),
 ("ADAM_BINARY64_OPTIONS_F64","ADAM_BETA27_POWER_F64"),
 ("PUBLIC8","PUBLIC16"),
 ("adam-binary64-options-f64-report.json","adam-beta27-power-f64-report.json")]
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644,"ordinary single-link 0644 source")
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"complete stable source");return raw
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj
def intended_controller_changes(name,raw):
 pairs=COMMON+([(f'specs["expected_{k}"]=={old}',f'specs["expected_{k}"]=={new}') for k,old,new in (("case_count",8,16),("cycle_count",64,128),("snapshot_count",1552,3104))] if name=="collect.py" else [(f'plan["expected_{k}"]=={old}',f'plan["expected_{k}"]=={new}') for k,old,new in (("case_count",8,16),("cycle_count",64,128),("snapshot_count",1552,3104))]+[("cases=8","cases=16"),("option_scalar_dtype=4)","option_scalar_dtype=4,original_wide8_reference_resampled=False)")])
 text=raw.decode();changes=[]
 for before,after in pairs:
  count=text.count(before);need(count>0 and before!=after,"declared exact controller edit")
  changes.append(dict(before=before,after=after,count=count));text=text.replace(before,after)
 return text.encode(),changes
def pointer(case,path):
 need(path in ("/name","/defaults/beta1","/defaults/beta2"),"only name or one default beta")
 if path=="/name":return case,"name"
 return case["defaults"],path.rsplit("/",1)[1]
def case_inverse(original,derived,row):
 beta=row["target"]
 need(beta in ("beta1","beta2") and len(row["changes"])==2 and {c["path"] for c in row["changes"]}=={"/name","/defaults/"+beta},"two exact case fields")
 forward=copy.deepcopy(original);reverse=copy.deepcopy(derived)
 for change in row["changes"]:
  at,key=pointer(forward,change["path"]);need(at[key]==change["before"],"complete original field");at[key]=change["after"]
 for change in reversed(row["changes"]):
  at,key=pointer(reverse,change["path"]);need(at[key]==change["after"],"complete new field");at[key]=change["before"]
 need(forward==derived and reverse==original,"full case forward/reverse, no other differences")
def check():
 index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
 need(index["schema"]=="heptatorch.adam-beta27-power-f64.reference-source.v1","new independent source namespace")
 names=set(index["files"])
 need(len(names)+1==58 and {p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}==names|{"source-index.json"},"exact recursive 58-file population")
 inputs={}
 for name,want in index["files"].items():
  need(not Path(name).is_absolute() and ".." not in Path(name).parts and "\\" not in name,"normalized complete source path")
  raw=read(HERE/name);need(pin(raw)==want,"whole source pin "+name);inputs[name]=raw
  if name.endswith(".py"):ast.parse(raw,filename=name)
 need(pin(inputs["basis-reference/source-index.json"])==BASIS_INDEX,"complete frozen original46")
 B=load(HERE/"basis-reference/check_source.py","beta27_complete_wide8_source_gate")
 original=B.check()
 need(original["status"]=="PASS_ADAM_BINARY64_OPTIONS_F64_REFERENCE_SOURCE_ONLY" and original["files"]==46 and original["cases"]==8 and original["cycles"]==64 and original["planned_snapshots"]==1552,"actual original wide8 source gate")
 old33=original["original_reference_source_gate"]
 need(old33["files"]==33 and old33["cases"]==16 and old33["cycles"]==128 and old33["planned_snapshots"]==3104 and old33["status"]=="PASS_ADAM_TRUE_F64_PARAMETER_REFERENCE_SOURCE_ONLY","actual unchanged original33")
 need(old33["original_reference_source_gate"]["files"]==20 and old33["original_reference_source_gate"]["status"]=="PASS_ADAM_DEFAULT_STEP_REFERENCE_SOURCE_ONLY","actual unchanged original20")
 C=load(HERE/"basis-reference/basis-reference/basis-reference/check_source.py","beta27_original20_counts")
 controllers={}
 for name in ("run.py","collect.py"):
  row=json.loads(inputs[name[:-3]+"-inverse.json"]);before=inputs["basis-reference/"+name];after=inputs[name]
  B.inverse(before,after,row)
  expected,changes=intended_controller_changes(name,before)
  need(after==expected and row["changes"]==changes,"only fixed namespace/population controller changes")
  controllers[name]=dict(original=pin(before),derived=pin(after),edits=len(changes),whole_forward_and_reverse=True)
 need(inputs["driver.py"]==inputs["basis-reference/driver.py"],"entire existing wide64 observer unchanged")
 for name in ("execute","tensor","need","pin"):
  need(B.function_bytes(inputs["driver.py"],name)==B.function_bytes(inputs["basis-reference/basis-reference/driver.py"],name),"complete original F64 observation body "+name)
 old=json.loads(inputs["basis-reference/cases.json"]);plan=json.loads(inputs["cases.json"]);derivation=json.loads(inputs["case-derivation.json"])
 need(derivation["original"]==pin(inputs["basis-reference/cases.json"]) and derivation["derived"]==pin(inputs["cases.json"]) and derivation["source_case_indices"]==SELECTED and len(derivation["rows"])==16,"fixed full-plan projection")
 changed={"schema","cases","expected_case_count","expected_cycle_count","expected_snapshot_count","power_boundary"}
 need(set(plan)==set(old)|{"power_boundary"} and {k:v for k,v in plan.items() if k not in changed}=={k:v for k,v in old.items() if k not in changed},"all other whole-plan fields unchanged")
 need(plan["schema"]=="heptatorch.adam-beta27-power-f64.public16-plan.v1" and plan["expected_case_count"]==len(plan["cases"])==16 and plan["expected_cycle_count"]==128 and plan["expected_snapshot_count"]==3104,"new frozen population")
 boundary=dict(beta=TARGET,beta_hex=TARGET_WORD,numerator=2**27-1,denominator=2**27,target_exponent=3,changed_group="default group0 only",fixed_Torch_required=True,precomputed_power_or_update_values_used_as_expectations=False)
 need(plan["power_boundary"]==boundary and TARGET.as_integer_ratio()==(2**27-1,2**27),"exact near-one beta input")
 need(B.normal_binary64_word(TARGET)==int(TARGET_WORD,16) and struct.unpack("<f",struct.pack("<f",TARGET))[0]==1.0,"full64 target differs from F32 rounded one")
 need(plan["comparison"]==dict(policy="exact_complete_finite_words_and_all_public_metadata",f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True),"zero tolerances remain")
 need(plan["options_wire"]==old["options_wire"] and plan["options_wire"]["magic"]=="HTOPT065" and plan["options_wire"]["version"]==1,"same wide65 wire")
 need(plan["original_tensor_fields"]==old["original_tensor_fields"] and len(plan["original_tensor_fields"])==14 and plan["native_tensor_fields"]==old["native_tensor_fields"] and len(plan["native_tensor_fields"])==12,"original fields unchanged")
 combinations=set();total=0
 for i,(case,row) in enumerate(zip(plan["cases"],derivation["rows"],strict=True)):
  before=old["cases"][i//2];beta=("beta1","beta2")[i%2]
  need(row["new_index"]==i and row["source_index"]==i//2 and row["target"]==beta,"explicit original projection and beta position")
  case_inverse(before,case,row)
  wanted=copy.deepcopy(before);wanted["name"]+="_"+beta+"_one_minus_2pow_neg27";wanted["defaults"][beta]=TARGET
  need(case==wanted,"only requested exact default beta and distinct case name")
  need(case["initial_groups"][0]=={"overrides":{},"params":[0]} and case["initial_groups"][1]==before["initial_groups"][1] and case["cycles"][5]["add_groups"]==before["cycles"][5]["add_groups"],"both other group overrides and group0 unchanged")
  counts=C.declared_counts(case);need(counts==(case["expected_snapshot_count"],case["expected_held_gradients"],case["expected_held_states"]),"complete independent snapshot and held-state counts")
  total+=counts[0];combinations.add((case["optimizer"],case["defaults"]["amsgrad"],case["defaults"]["maximize"],beta))
 need(total==3104 and sum(len(c["cycles"]) for c in plan["cases"])==128 and combinations==set(itertools.product(("Adam","AdamW"),(False,True),(False,True),("beta1","beta2"))),"complete16 matrix")
 D=load(HERE/"driver.py","beta27_unchanged_reference_observer");carriers=[];target_positions=0
 for case in plan["cases"]:
  groups=case["initial_groups"]+[g for cycle in case["cycles"] for g in cycle.get("add_groups",[])]
  for ci,values in enumerate([case["defaults"]]+[dict(case["defaults"],**g["overrides"]) for g in groups]):
   expected=[B.normal_binary64_word(values[name]) for name in B.OPTIONS[:5]]+[int(values["amsgrad"]),int(values["maximize"]),0]
   args=dict(values);args["betas"]=(args.pop("beta1"),args.pop("beta2"));words=D.option_words(args)
   need(words==[f"{w:016x}" for w in expected],"every full64 word and unchanged boolean/reserved position")
   hits=sum(w==TARGET_WORD for w in words[:5])
   need(hits==(1 if ci in (0,1) else 0),"near-one beta affects only defaults and group0")
   target_positions+=hits;carriers.append(dict(case=case["name"],configuration=ci,values=values,words=words))
 need(len(carriers)==64 and target_positions==32,"complete64 configurations,320 scalar words and32 target occurrences")
 contract=json.loads(inputs["contract.json"]);base_contract=json.loads(inputs["basis-reference/contract.json"])
 changed_contract={"schema","case_source","cases","cycles","planned_snapshots","power_boundary","original_wide8_reference","original_wide8_reference_resampled"}
 need(set(contract)==set(base_contract)|{"power_boundary","original_wide8_reference","original_wide8_reference_resampled"} and {k:v for k,v in contract.items() if k not in changed_contract}=={k:v for k,v in base_contract.items() if k not in changed_contract},"all other original contract fields unchanged")
 need(contract["case_source"]==pin(inputs["cases.json"]) and contract["cases"]==16 and contract["cycles"]==128 and contract["planned_snapshots"]==3104 and contract["power_boundary"]==boundary,"new exact contract")
 need(contract["original_wide8_reference"]==dict(bytes=1190549,sha256="e1ce9aff8448712bd1fd7690b2049d91a1c6423c4baddd84e17efcaf318353eb") and contract["original_wide8_reference_resampled"] is False,"old wide8 reference retained")
 need(inputs["environment-identity.json"]==inputs["basis-reference/environment-identity.json"] and pin(inputs["environment-identity.json"])==B.ENV and contract["environment"]==B.ENV and contract["original_child_timeout_seconds"]==1200 and contract["reference_outer_timeout_seconds"]==3600 and contract["private_files"]==17467 and contract["official_members"]==12567 and contract["original_eleven_predicates_unchanged"] and contract["current_complete_custody_before_and_after_required"] and contract["existing_original_lock_held_across_observation"],"complete unchanged environment/custody/budgets")
 negatives={}
 for label in ("parameter_value","gradient","action","step_dtype","snapshot_count","other_default_beta","group1_beta","late_group_beta","target_rounded_to_one"):
  bad=copy.deepcopy(plan["cases"][0])
  if label=="parameter_value":bad["parameters"][0]["values"][0]+=0.125
  elif label=="gradient":bad["cycles"][1]["gradients"][0][0]+=0.125
  elif label=="action":bad["cycles"][3]["action"]="none"
  elif label=="step_dtype":bad["expected_state_creation_dtypes"][0]=4
  elif label=="snapshot_count":bad["expected_snapshot_count"]+=1
  elif label=="other_default_beta":bad["defaults"]["beta2"]=TARGET
  elif label=="group1_beta":bad["initial_groups"][1]["overrides"]["beta1"]=TARGET
  elif label=="late_group_beta":bad["cycles"][5]["add_groups"][0]["overrides"]["beta2"]=TARGET
  else:bad["defaults"]["beta1"]=1.0
  try:case_inverse(old["cases"][0],bad,derivation["rows"][0])
  except ValueError:negatives[label]=True
  else:raise ValueError("negative control accepted: "+label)
 for name,raw in inputs.items():need(read(HERE/name)==raw,"complete final source reread")
 need(read(HERE/"source-index.json")==index_raw,"complete final index reread")
 return dict(schema="heptatorch.adam-beta27-power-f64.reference-source-validation.v1",status="PASS_ADAM_BETA27_POWER_F64_REFERENCE_SOURCE_ONLY",files=58,source_index=pin(index_raw),inputs={n:pin(r) for n,r in inputs.items()},cases=16,cycles=128,planned_snapshots=3104,case_source=pin(inputs["cases.json"]),original_reference_source_gate=original,complete_controller_inverses=controllers,complete_driver_unchanged=pin(inputs["driver.py"]),case_projection=dict(original_indices=SELECTED,exact_changed_fields_per_case=2,whole_case_forward_and_reverse=True,all_other_case_fields_unchanged=True),power_boundary=boundary,option_carriers=dict(option_sets=64,checked_f64_words=320,target_occurrences=32,integer_ratio_independent_encoding=True,complete_rows=carriers),negative_controls=negatives,original_reference_fields=14,public_native_fields=12,parameter_dtype=4,step_dtypes=[0],environment=B.ENV,original_child_timeout_seconds=1200,reference_outer_timeout_seconds=3600,current_full_custody_before_and_after_still_required=True,all_inputs_unchanged=True,old_references_resampled=False,Torch_executed=False,native_executed=False,numerically_qualified=False,full_PyTorch_rewrite_complete=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only gate")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 report=check()
 with a.output.open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:report[k] for k in ("status","files","cases","cycles","planned_snapshots")}),flush=True)
if __name__=="__main__":main()
