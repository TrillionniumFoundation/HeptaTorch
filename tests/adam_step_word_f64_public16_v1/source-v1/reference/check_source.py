#!/usr/bin/env python3
"""Check the new F64 step-word matrix and every complete frozen ancestor."""
import argparse,ast,copy,hashlib,importlib.util,itertools,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS_INDEX={"bytes":12126,"sha256":"22f47e5c0b939e46023cbc93e48e3e0329c94dfbbe9332683cf71be5dbf30f26"}
BETA=0.9999999999999999
COMMON=[("adam-large-step-f64-public16","adam-step-word-f64-public16"),("adam_large_step_f64","adam_step_word_f64"),("ADAM_LARGE_STEP_F64","ADAM_STEP_WORD_F64"),("adam-large-step-f64-report.json","adam-step-word-f64-report.json")]
BOUND_BEFORE="0<=value<2**32"
BOUND_AFTER="0<=value<2**53"
DOMAIN="parameter0: public fill2^32-2 before cycle2, ordinary cycle3 crosses2^32; public fill2^53-1 before cycle6, ordinary cycle7 records genuine F64 stagnation; other parameters retain original bounded counts; no broader numeric qualification"
def boundary():
 return dict(beta=BETA,beta_hex="3fefffffffffffff",numerator=9007199254740991,denominator=9007199254740992,changed_group="default group0 only",fixed_Torch_required=True,precomputed_power_or_update_values_used_as_expectations=False,public_step_fills=[dict(cycle_index=2,parameter=0,value=4294967294,dtype=4,operation="existing Tensor.fill_"),dict(cycle_index=6,parameter=0,value=9007199254740991,dtype=4,operation="existing Tensor.fill_")],snapshots_added_per_case=4,initialization="original first actual gradient step")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644,"ordinary single-link0644 source")
 raw=p.read_bytes();b=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"complete stable source");return raw
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o);return o
def function(raw,name):
 nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name==name];need(len(nodes)==1,"one whole function")
 return ast.get_source_segment(raw.decode(),nodes[0]).encode()+b"\n"
def pointer(case,path):
 need(path.startswith("/"),"exact case pointer")
 parts=path[1:].split("/");at=case
 for key in parts[:-1]:at=at[int(key)] if isinstance(at,list) else at[key]
 return at,int(parts[-1]) if isinstance(at,list) else parts[-1]
def case_inverse(original,derived,row):
 beta=row["target"];allowed={"/name","/defaults/"+beta,"/cycles/2/public_step_fills","/cycles/6/public_step_fills","/expected_snapshot_count"}
 need(beta in ("beta1","beta2") and len(row["changes"])==5 and {x["path"] for x in row["changes"]}==allowed,"five exact changed case fields")
 forward=copy.deepcopy(original);reverse=copy.deepcopy(derived)
 for change in row["changes"]:
  at,key=pointer(forward,change["path"]);need((key in at)==change["before_present"],"original field presence")
  if change["before_present"]:need(at[key]==change["before"],"whole original field")
  else:need(change["before"] is None,"explicit absent original field")
  at[key]=change["after"]
 for change in reversed(row["changes"]):
  at,key=pointer(reverse,change["path"]);need(key in at and at[key]==change["after"],"whole successor field")
  if change["before_present"]:at[key]=change["before"]
  else:del at[key]
 need(forward==derived and reverse==original,"whole case bidirectional inverse")
def intended_controller(name,raw):
 pairs=COMMON+([('specs["expected_snapshot_count"]==3136','specs["expected_snapshot_count"]==3168')] if name=="collect.py" else [('plan["expected_snapshot_count"]==3136','plan["expected_snapshot_count"]==3168'),('original_beta27_reference_resampled=False)','original_beta27_reference_resampled=False,original_large_step_reference_resampled=False)')])
 text=raw.decode();changes=[]
 for before,after in pairs:
  count=text.count(before);need(count>0 and before!=after,"exact controller edit")
  changes.append(dict(before=before,after=after,count=count));text=text.replace(before,after)
 return text.encode(),changes
def check():
 index_raw=read(HERE/"source-index.json");index=json.loads(index_raw);names=set(index["files"])
 need(index["schema"]=="heptatorch.adam-step-word-f64.reference-source.v1" and len(names)+1==84 and {p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}==names|{"source-index.json"},"closed complete84 source population")
 inputs={}
 for name,want in index["files"].items():
  need(not Path(name).is_absolute() and ".." not in Path(name).parts and "\\" not in name,"normalized source path")
  raw=read(HERE/name);need(pin(raw)==want,"whole source pin "+name);inputs[name]=raw
  if name.endswith(".py"):ast.parse(raw,filename=name)
 need(pin(inputs["basis-reference/source-index.json"])==BASIS_INDEX,"complete frozen large-step parent71")
 B=load(HERE/"basis-reference/check_source.py","step_word_original71")
 original=B.check()
 need(original["status"]=="PASS_ADAM_LARGE_STEP_F64_REFERENCE_SOURCE_ONLY" and original["files"]==71 and original["cases"]==16 and original["cycles"]==128 and original["planned_snapshots"]==3136,"actual unchanged full71 gate")
 chain=original;ancestry=[]
 while "original_reference_source_gate" in chain:
  chain=chain["original_reference_source_gate"];ancestry.append(chain["files"])
 need(ancestry==[58,46,33,20],"all complete original71/58/46/33/20 ancestors")
 W=load(HERE/"basis-reference/basis-reference/basis-reference/check_source.py","step_word_original46_helpers")
 C=load(HERE/("basis-reference/"*5+"check_source.py"),"step_word_original20_counts")
 before=inputs["basis-reference/driver.py"];after=inputs["driver.py"];driver=json.loads(inputs["driver-inverse.json"])
 W.inverse(before,after,driver);old_function=function(before,"execute");new_function=function(after,"execute")
 need(driver["original_function"]==pin(old_function) and driver["derived_function"]==pin(new_function) and driver["changes"]==[dict(before=old_function.decode(),after=new_function.decode(),count=1)],"one complete execute function replacement")
 inner=[dict(before=BOUND_BEFORE,after=BOUND_AFTER,count=1)]
 need(driver["function_changes"]==inner and W.transform(old_function,inner)==new_function and W.transform(new_function,inner,True)==old_function,"only new input-fill range extends to exact integers below2^53")
 for name in ("tensor","option_words","need","pin"):need(function(before,name)==function(after,name),"complete original helper unchanged "+name)
 controllers={}
 for name in ("collect.py","run.py"):
  row=json.loads(inputs[name[:-3]+"-inverse.json"]);old=inputs["basis-reference/"+name];new=inputs[name];W.inverse(old,new,row);expected,changes=intended_controller(name,old)
  need(new==expected and row["changes"]==changes,"only explicit controller namespace/snapshot edits")
  controllers[name]=dict(original=pin(old),derived=pin(new),whole_forward_and_reverse=True,edits=len(changes))
 old=json.loads(inputs["basis-reference/cases.json"]);plan=json.loads(inputs["cases.json"]);derivation=json.loads(inputs["case-derivation.json"])
 need(derivation["original"]==pin(inputs["basis-reference/cases.json"]) and derivation["derived"]==pin(inputs["cases.json"]) and derivation["source_case_indices"]==list(range(16)) and len(derivation["rows"])==16,"whole original/new plan identities")
 changed={"schema","cases","expected_snapshot_count","power_boundary","known_step_exponent_domain","options_wire"}
 need(set(plan)==set(old) and {k:v for k,v in plan.items() if k not in changed}=={k:v for k,v in old.items() if k not in changed},"every other original whole-plan field unchanged")
 need(plan["power_boundary"]==boundary() and BETA.as_integer_ratio()==(9007199254740991,9007199254740992) and W.normal_binary64_word(BETA)==int("3fefffffffffffff",16),"exact largest-below-one input only")
 for value in (4294967294,9007199254740991):need(float(value).as_integer_ratio()==(value,1) and 0<=value<2**53,"exact representable public F64 fill input")
 wanted_wire=copy.deepcopy(old["options_wire"]);wanted_wire["magic"]="HTOPT067"
 need(plan["schema"]=="heptatorch.adam-step-word-f64.public16-plan.v1" and plan["expected_case_count"]==len(plan["cases"])==16 and plan["expected_cycle_count"]==128 and plan["expected_snapshot_count"]==3168 and plan["step_dtypes"]==[4] and plan["known_step_exponent_domain"]==DOMAIN,"frozen bounded16 matrix")
 need(plan["comparison"]==old["comparison"]==dict(policy="exact_complete_finite_words_and_all_public_metadata",f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True) and plan["options_wire"]==wanted_wire,"all exact comparisons and one new explicit protocol")
 need(len(plan["original_tensor_fields"])==14 and len(plan["native_tensor_fields"])==12,"all original fourteen and public twelve fields retained")
 combinations=set();snapshots=0;fills=0
 for i,(case,row) in enumerate(zip(plan["cases"],derivation["rows"],strict=True)):
  previous=old["cases"][i];beta=("beta1","beta2")[i%2]
  need(row["new_index"]==row["source_index"]==i and row["target"]==beta,"unchanged complete matrix projection")
  case_inverse(previous,case,row)
  wanted=copy.deepcopy(previous);wanted["name"]=previous["name"].replace("_large_step_3845639951","_step_word_u32_cross_and_u53_stall")
  wanted["defaults"][beta]=BETA;wanted["cycles"][2]["public_step_fills"]=[dict(parameter=0,value=4294967294)]
  wanted["cycles"][6]["public_step_fills"]=[dict(parameter=0,value=9007199254740991)];wanted["expected_snapshot_count"]+=2
  need(case==wanted,"only named exact beta/fill/count changes")
  need(case["cycles"][0]["action"]=="none" and case["cycles"][1]["action"]=="set" and case["cycles"][1]["gradients"][0] is not None and case["cycles"][3]["action"]=="zero" and case["cycles"][6]["action"]=="set" and case["cycles"][7]["action"]=="reuse" and all("public_step_fills" not in c for j,c in enumerate(case["cycles"]) if j not in (2,6)),"actual initialization and ordinary successor steps")
  count=C.declared_counts(case);extra=2*sum(len(c.get("public_step_fills",[])) for c in case["cycles"])
  need(extra==4 and (count[0]+extra,count[1],count[2])==(case["expected_snapshot_count"],case["expected_held_gradients"],case["expected_held_states"]),"complete original count plus four actual fill snapshots")
  snapshots+=count[0]+extra;fills+=extra//2;combinations.add((case["optimizer"],case["defaults"]["amsgrad"],case["defaults"]["maximize"],beta))
 need(snapshots==3168 and fills==32 and combinations==set(itertools.product(("Adam","AdamW"),(False,True),(False,True),("beta1","beta2"))),"complete matrix and bounded fill population")
 D=load(HERE/"driver.py","step_word_actual_observer_source");carriers=[]
 for case in plan["cases"]:
  groups=case["initial_groups"]+[g for c in case["cycles"] for g in c.get("add_groups",[])]
  for ci,values in enumerate([case["defaults"]]+[dict(case["defaults"],**g["overrides"]) for g in groups]):
   words=[W.normal_binary64_word(values[n]) for n in W.OPTIONS[:5]]+[int(values["amsgrad"]),int(values["maximize"]),0]
   args=dict(values);args["betas"]=(args.pop("beta1"),args.pop("beta2"));actual=D.option_words(args)
   need(actual==[f"{w:016x}" for w in words] and sum(w=="3fefffffffffffff" for w in actual[:5])==(1 if ci in (0,1) else 0),"all64 option configurations and only default group0 target")
   carriers.append(dict(case=case["name"],configuration=ci,words=actual))
 need(len(carriers)==64 and D.FIELDS==tuple(plan["original_tensor_fields"]),"complete original option/field protocol")
 contract=json.loads(inputs["contract.json"]);previous=json.loads(inputs["basis-reference/contract.json"])
 changed_contract={"schema","case_source","planned_snapshots","power_boundary","known_step_exponent_domain","options_wire","original_large_step_reference","original_large_step_reference_resampled"}
 need(set(contract)==set(previous)|{"original_large_step_reference","original_large_step_reference_resampled"} and {k:v for k,v in contract.items() if k not in changed_contract}=={k:v for k,v in previous.items() if k not in changed_contract},"all original custody and contract fields unchanged")
 need(contract["case_source"]==pin(inputs["cases.json"]) and contract["cases"]==16 and contract["cycles"]==128 and contract["planned_snapshots"]==3168 and contract["step_dtypes"]==[4] and contract["power_boundary"]==boundary() and contract["known_step_exponent_domain"]==DOMAIN and contract["options_wire"]==wanted_wire,"complete explicit new contract")
 need(contract["original_large_step_reference"]==dict(bytes=2401073,sha256="77fe082819bbe596f79bd038d4340d0842b01f7efecf4dde5638fc9c4695f08c") and contract["original_large_step_reference_resampled"] is False and contract["public_step_fill_protocol"]==previous["public_step_fill_protocol"],"old reference retained and complete public fill protocol unchanged")
 need(inputs["environment-identity.json"]==inputs["basis-reference/environment-identity.json"] and pin(inputs["environment-identity.json"])==W.ENV and contract["original_child_timeout_seconds"]==1200 and contract["reference_outer_timeout_seconds"]==3600 and contract["private_files"]==17467 and contract["official_members"]==12567 and contract["original_eleven_predicates_unchanged"] and contract["current_complete_custody_before_and_after_required"] and contract["existing_original_lock_held_across_observation"],"original full provenance/environment/lock/budgets")
 negatives={}
 for label in ("F32_step_creation","wrong_first_fill","wrong_second_fill","wrong_fill_parameter","fill_before_initialization","gradient_changed","group_override_changed","snapshot_omission"):
  bad=copy.deepcopy(plan["cases"][0])
  if label=="F32_step_creation":bad["expected_state_creation_dtypes"][0]=0
  elif label=="wrong_first_fill":bad["cycles"][2]["public_step_fills"][0]["value"]+=1
  elif label=="wrong_second_fill":bad["cycles"][6]["public_step_fills"][0]["value"]-=1
  elif label=="wrong_fill_parameter":bad["cycles"][2]["public_step_fills"][0]["parameter"]=1
  elif label=="fill_before_initialization":bad["cycles"][0]["public_step_fills"]=bad["cycles"][2].pop("public_step_fills")
  elif label=="gradient_changed":bad["cycles"][1]["gradients"][0][0]+=0.125
  elif label=="group_override_changed":bad["initial_groups"][1]["overrides"]["beta1"]=BETA
  else:bad["expected_snapshot_count"]-=1
  try:case_inverse(old["cases"][0],bad,derivation["rows"][0])
  except ValueError:negatives[label]=True
  else:raise ValueError("negative case accepted: "+label)
 for label,bad in (("old_fill_range",after.replace(BOUND_AFTER.encode(),BOUND_BEFORE.encode())),("wrong_public_mutation",after.replace(b"step.fill_(value)",b"step.zero_()")),("missing_version_increment",after.replace(b"fill_before['version']+1",b"fill_before['version']+0")),("missing_held_identity",after.replace(b"held_states[held_key] is step",b"True"))):
  need(bad!=after,"actual driver negative control")
  try:W.inverse(before,bad,driver)
  except ValueError:negatives[label]=True
  else:raise ValueError("negative driver accepted: "+label)
 for name,raw in inputs.items():need(read(HERE/name)==raw,"entire source reread")
 need(read(HERE/"source-index.json")==index_raw,"entire index reread")
 return dict(schema="heptatorch.adam-step-word-f64.reference-source-validation.v1",status="PASS_ADAM_STEP_WORD_F64_REFERENCE_SOURCE_ONLY",files=84,source_index=pin(index_raw),inputs={n:pin(r) for n,r in inputs.items()},cases=16,cycles=128,planned_snapshots=3168,case_source=pin(inputs["cases.json"]),original_reference_source_gate=original,complete_execute_inverse=dict(original_function=driver["original_function"],derived_function=driver["derived_function"],whole_function_forward_and_reverse=True,only_one_input_fill_range_edit=True),complete_controller_inverses=controllers,power_boundary=boundary(),public_step_fills=32,fill_snapshots=64,additional_snapshots_vs_parent=32,original_reference_fields=14,public_native_fields=12,parameter_dtype=4,step_dtypes=[4],option_carriers=dict(option_sets=64,checked_f64_words=320,complete_rows=carriers),negative_controls=negatives,environment=W.ENV,original_child_timeout_seconds=1200,reference_outer_timeout_seconds=3600,current_full_custody_before_and_after_still_required=True,all_inputs_unchanged=True,old_references_resampled=False,Torch_executed=False,native_executed=False,numerically_qualified=False,full_PyTorch_rewrite_complete=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only gate")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();r=check()
 with a.output.open("x") as f:f.write(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:r[k] for k in ("status","files","cases","cycles","planned_snapshots")}),flush=True)
if __name__=="__main__":main()
