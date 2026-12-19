#!/usr/bin/env python3
"""Validate a bounded public F64-step fill matrix without executing Torch."""
import argparse,ast,copy,hashlib,importlib.util,itertools,json,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS_INDEX={"bytes":9435,"sha256":"a428ea0cb690c3724e237335845bed6883275c73939dc82a5e2fa6e5c3c9072a"}
BETA=0.9999999999362398
EXPONENT=3845639951
COMMON=[("adam-beta27-power-f64-public16","adam-large-step-f64-public16"),("adam_beta27_power_f64","adam_large_step_f64"),("ADAM_BETA27_POWER_F64","ADAM_LARGE_STEP_F64"),("adam-beta27-power-f64-report.json","adam-large-step-f64-report.json")]
BEFORE="        before=phase();group_rows=inventory();opt.step();after=phase();default_dtype()\n"
EVENT="        events.append(dict(index=index,action=action,groups=group_rows,before=before,after=after))\n"
INSERT="        state_fills=[]\n        for fill in cycle.get('public_step_fills',[]):\n            need(set(fill)=={'parameter','value'} and type(fill['parameter']) is int and type(fill['value']) is int,\n                 'declared public step fill uses an integer parameter and value')\n            position=fill['parameter'];value=fill['value']\n            need(0<=position<len(params) and 0<=value<2**32 and float(value)==value,\n                 'exact representable public F64 step input')\n            state=opt.state.get(params[position],{})\n            need('step' in state,'public fill requires an already initialized step')\n            step=state['step'];held_key=f'{position}:step'\n            need(step.dtype==torch.float64 and step.device.type=='cpu' and list(step.shape)==[] and\n                 held_key in held_states and held_states[held_key] is step,\n                 'public fill preserves the held scalar F64 state object')\n            fill_before=snapshot(step)\n            with torch.no_grad():returned=step.fill_(value)\n            fill_after=snapshot(step)\n            need(returned is step and opt.state[params[position]]['step'] is step and held_states[held_key] is step,\n                 'public fill retains every state identity')\n            need(fill_after['version']==fill_before['version']+1 and\n                 fill_after['logical_hex']==fill_after['storage_hex']==struct.pack('<d',float(value)).hex() and\n                 {k:v for k,v in fill_after.items() if k not in ('version','logical_hex','storage_hex')}==\n                 {k:v for k,v in fill_before.items() if k not in ('version','logical_hex','storage_hex')},\n                 'one public fill version increment and all other metadata unchanged')\n            state_fills.append(dict(parameter=position,value=value,before=fill_before,after=fill_after))\n"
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
 parts=path[1:].split("/");at=case
 for key in parts[:-1]:at=at[int(key)] if isinstance(at,list) else at[key]
 return at,int(parts[-1]) if isinstance(at,list) else parts[-1]
def case_inverse(original,derived,row):
 beta=row["target"]
 allowed={"/name","/defaults/"+beta,"/default_scalar_dtype","/expected_state_creation_dtypes","/cycles/2/default_scalar_dtype","/cycles/5/default_scalar_dtype","/cycles/2/public_step_fills","/expected_snapshot_count"}
 need(beta in ("beta1","beta2") and len(row["changes"])==8 and {x["path"] for x in row["changes"]}==allowed,"eight exact changed case fields")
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
 pairs=COMMON+([( 'specs["expected_snapshot_count"]==3104','specs["expected_snapshot_count"]==3136')] if name=="collect.py" else [('plan["expected_snapshot_count"]==3104','plan["expected_snapshot_count"]==3136'),('original_wide8_reference_resampled=False)','original_wide8_reference_resampled=False,original_beta27_reference_resampled=False)')])
 text=raw.decode();changes=[]
 for before,after in pairs:
  count=text.count(before);need(count>0 and before!=after,"exact controller edit")
  changes.append(dict(before=before,after=after,count=count));text=text.replace(before,after)
 return text.encode(),changes
def check():
 index_raw=read(HERE/"source-index.json");index=json.loads(index_raw);names=set(index["files"])
 need(index["schema"]=="heptatorch.adam-large-step-f64.reference-source.v1" and len(names)+1==71 and {p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}==names|{"source-index.json"},"closed complete71 source population")
 inputs={}
 for name,want in index["files"].items():
  need(not Path(name).is_absolute() and ".." not in Path(name).parts and "\\" not in name,"normalized source path")
  raw=read(HERE/name);need(pin(raw)==want,"whole source pin "+name);inputs[name]=raw
  if name.endswith(".py"):ast.parse(raw,filename=name)
 need(pin(inputs["basis-reference/source-index.json"])==BASIS_INDEX,"complete frozen beta27 parent58")
 B=load(HERE/"basis-reference/check_source.py","large_step_original58")
 original=B.check()
 need(original["status"]=="PASS_ADAM_BETA27_POWER_F64_REFERENCE_SOURCE_ONLY" and original["files"]==58 and original["cases"]==16 and original["cycles"]==128 and original["planned_snapshots"]==3104,"actual unchanged full58 gate")
 need(original["original_reference_source_gate"]["files"]==46 and original["original_reference_source_gate"]["original_reference_source_gate"]["files"]==33 and original["original_reference_source_gate"]["original_reference_source_gate"]["original_reference_source_gate"]["files"]==20,"all complete original ancestors")
 W=load(HERE/"basis-reference/basis-reference/check_source.py","large_step_original46_helpers")
 C=load(HERE/"basis-reference/basis-reference/basis-reference/basis-reference/check_source.py","large_step_original20_counts")
 driver=json.loads(inputs["driver-inverse.json"]);before=inputs["basis-reference/driver.py"];after=inputs["driver.py"]
 W.inverse(before,after,driver)
 old_function=function(before,"execute");new_function=function(after,"execute")
 need(driver["original_function"]==pin(old_function) and driver["derived_function"]==pin(new_function) and driver["changes"]==[dict(before=old_function.decode(),after=new_function.decode(),count=1)],"entire original execute function is the only whole-file replacement")
 function_changes=[dict(before=BEFORE,after=INSERT+BEFORE,count=1),dict(before=EVENT,after=EVENT.replace("after=after))","after=after,state_fills=state_fills))"),count=1)]
 need(driver["function_changes"]==function_changes and W.transform(old_function,function_changes)==new_function and W.transform(new_function,function_changes,True)==old_function,"only declared public-fill insertion and event capture inside execute")
 for name in ("tensor","option_words","need","pin"):need(function(before,name)==function(after,name),"complete original helper unchanged "+name)
 controllers={}
 for name in ("collect.py","run.py"):
  row=json.loads(inputs[name[:-3]+"-inverse.json"]);old=inputs["basis-reference/"+name];new=inputs[name];W.inverse(old,new,row);expected,changes=intended_controller(name,old)
  need(new==expected and row["changes"]==changes,"only explicit controller namespace/snapshot edits")
  controllers[name]=dict(original=pin(old),derived=pin(new),whole_forward_and_reverse=True,edits=len(changes))
 old=json.loads(inputs["basis-reference/cases.json"]);plan=json.loads(inputs["cases.json"]);derivation=json.loads(inputs["case-derivation.json"])
 need(derivation["original"]==pin(inputs["basis-reference/cases.json"]) and derivation["derived"]==pin(inputs["cases.json"]) and derivation["source_case_indices"]==list(range(16)) and len(derivation["rows"])==16,"whole original/new plan identities")
 changed={"schema","cases","expected_snapshot_count","step_dtypes","power_boundary","known_step_exponent_domain"}
 need(set(plan)==set(old) and {k:v for k,v in plan.items() if k not in changed}=={k:v for k,v in old.items() if k not in changed},"every other original whole-plan field unchanged")
 boundary=dict(beta=BETA,beta_hex="3feffffffff73ca3",numerator=9007199254166691,denominator=9007199254740992,target_exponent=EXPONENT,changed_group="default group0 only",fixed_Torch_required=True,precomputed_power_or_update_values_used_as_expectations=False,public_step_fill=dict(cycle_index=2,parameter=0,value=EXPONENT-1,dtype=4,operation="existing Tensor.fill_",initialization="original first actual gradient step",snapshots_added_per_case=2))
 need(plan["power_boundary"]==boundary and BETA.as_integer_ratio()==(9007199254166691,9007199254740992) and W.normal_binary64_word(BETA)==int("3feffffffff73ca3",16),"exact remaining near-one input only")
 need(float(EXPONENT-1).as_integer_ratio()==(EXPONENT-1,1) and float(EXPONENT).as_integer_ratio()==(EXPONENT,1) and W.normal_binary64_word(float(EXPONENT-1))==int("41eca6f9e1c00000",16),"exact public F64 fill input")
 domain="parameter0: step1 warmup then3845639951..3845639954; other parameters retain original bounded update counts; no broader domain qualification"
 need(plan["schema"]=="heptatorch.adam-large-step-f64.public16-plan.v1" and plan["expected_case_count"]==len(plan["cases"])==16 and plan["expected_cycle_count"]==128 and plan["expected_snapshot_count"]==3136 and plan["step_dtypes"]==[4] and plan["known_step_exponent_domain"]==domain,"frozen bounded16 matrix")
 need(plan["comparison"]==old["comparison"]==dict(policy="exact_complete_finite_words_and_all_public_metadata",f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True) and plan["options_wire"]==old["options_wire"],"all exact comparisons and wide65 wire unchanged")
 need(len(plan["original_tensor_fields"])==14 and len(plan["native_tensor_fields"])==12,"all original fourteen and public twelve fields retained")
 combinations=set();snapshots=0;fills=0
 for i,(case,row) in enumerate(zip(plan["cases"],derivation["rows"],strict=True)):
  previous=old["cases"][i];beta=("beta1","beta2")[i%2]
  need(row["new_index"]==row["source_index"]==i and row["target"]==beta,"unchanged complete matrix projection")
  case_inverse(previous,case,row)
  wanted=copy.deepcopy(previous);wanted["name"]=previous["name"].replace("_one_minus_2pow_neg27","_large_step_3845639951")
  wanted["defaults"][beta]=BETA;wanted["default_scalar_dtype"]=4;wanted["expected_state_creation_dtypes"]=[4,4,4]
  wanted["cycles"][2]["default_scalar_dtype"]=4;wanted["cycles"][5]["default_scalar_dtype"]=4
  wanted["cycles"][2]["public_step_fills"]=[dict(parameter=0,value=EXPONENT-1)];wanted["expected_snapshot_count"]+=2
  need(case==wanted,"only named exact scalar-dtype/fill/input/count changes")
  need(case["cycles"][0]["action"]=="none" and case["cycles"][1]["action"]=="set" and case["cycles"][1]["gradients"][0] is not None and all("public_step_fills" not in c for j,c in enumerate(case["cycles"]) if j!=2),"first actual initialization precedes the sole fill")
  count=C.declared_counts(case);extra=2*sum(len(c.get("public_step_fills",[])) for c in case["cycles"])
  need(extra==2 and (count[0]+extra,count[1],count[2])==(case["expected_snapshot_count"],case["expected_held_gradients"],case["expected_held_states"]),"complete original count plus two actual fill snapshots")
  snapshots+=count[0]+extra;fills+=extra//2;combinations.add((case["optimizer"],case["defaults"]["amsgrad"],case["defaults"]["maximize"],beta))
 need(snapshots==3136 and fills==16 and combinations==set(itertools.product(("Adam","AdamW"),(False,True),(False,True),("beta1","beta2"))),"complete matrix and bounded fill population")
 D=load(HERE/"driver.py","large_step_actual_observer_source");carriers=[]
 for case in plan["cases"]:
  groups=case["initial_groups"]+[g for c in case["cycles"] for g in c.get("add_groups",[])]
  for ci,values in enumerate([case["defaults"]]+[dict(case["defaults"],**g["overrides"]) for g in groups]):
   words=[W.normal_binary64_word(values[n]) for n in W.OPTIONS[:5]]+[int(values["amsgrad"]),int(values["maximize"]),0]
   args=dict(values);args["betas"]=(args.pop("beta1"),args.pop("beta2"));actual=D.option_words(args)
   need(actual==[f"{w:016x}" for w in words] and sum(w=="3feffffffff73ca3" for w in actual[:5])==(1 if ci in (0,1) else 0),"all64 option configurations and only default group0 target")
   carriers.append(dict(case=case["name"],configuration=ci,words=actual))
 need(len(carriers)==64 and D.FIELDS==tuple(plan["original_tensor_fields"]),"complete original option/field protocol")
 contract=json.loads(inputs["contract.json"]);previous=json.loads(inputs["basis-reference/contract.json"])
 changed_contract={"schema","case_source","planned_snapshots","step_dtypes","power_boundary","known_step_exponent_domain","original_beta27_reference","original_beta27_reference_resampled","public_step_fill_protocol"}
 need(set(contract)==set(previous)|{"original_beta27_reference","original_beta27_reference_resampled","public_step_fill_protocol"} and {k:v for k,v in contract.items() if k not in changed_contract}=={k:v for k,v in previous.items() if k not in changed_contract},"all original custody and contract fields unchanged")
 need(contract["case_source"]==pin(inputs["cases.json"]) and contract["cases"]==16 and contract["cycles"]==128 and contract["planned_snapshots"]==3136 and contract["step_dtypes"]==[4] and contract["power_boundary"]==boundary and contract["known_step_exponent_domain"]==domain,"complete explicit new contract")
 need(contract["original_beta27_reference"]==dict(bytes=2359675,sha256="da47d3740d6e13b083dbf1275972d1d1c022758d40ba2830296e421a7067825a") and contract["original_beta27_reference_resampled"] is False and contract["public_step_fill_protocol"]==dict(event_field="state_fills",fields=["parameter","value","before","after"],snapshots_per_fill=2,existing_state_identity_preserved=True,expected_version_increment=1),"old reference preserved and explicit fill protocol")
 need(inputs["environment-identity.json"]==inputs["basis-reference/environment-identity.json"] and pin(inputs["environment-identity.json"])==W.ENV and contract["original_child_timeout_seconds"]==1200 and contract["reference_outer_timeout_seconds"]==3600 and contract["private_files"]==17467 and contract["official_members"]==12567 and contract["original_eleven_predicates_unchanged"] and contract["current_complete_custody_before_and_after_required"] and contract["existing_original_lock_held_across_observation"],"original full provenance/environment/lock/budgets")
 negatives={}
 for label in ("F32_step_creation","wrong_fill_value","wrong_fill_parameter","fill_before_initialization","gradient_changed","group_override_changed","snapshot_omission"):
  bad=copy.deepcopy(plan["cases"][0])
  if label=="F32_step_creation":bad["expected_state_creation_dtypes"][0]=0
  elif label=="wrong_fill_value":bad["cycles"][2]["public_step_fills"][0]["value"]+=1
  elif label=="wrong_fill_parameter":bad["cycles"][2]["public_step_fills"][0]["parameter"]=1
  elif label=="fill_before_initialization":bad["cycles"][0]["public_step_fills"]=bad["cycles"][2].pop("public_step_fills")
  elif label=="gradient_changed":bad["cycles"][1]["gradients"][0][0]+=0.125
  elif label=="group_override_changed":bad["initial_groups"][1]["overrides"]["beta1"]=BETA
  else:bad["expected_snapshot_count"]-=1
  try:case_inverse(old["cases"][0],bad,derivation["rows"][0])
  except ValueError:negatives[label]=True
  else:raise ValueError("negative case accepted: "+label)
 for label,bad in (("wrong_public_mutation",after.replace(b"step.fill_(value)",b"step.zero_()")),("missing_version_increment",after.replace(b"fill_before['version']+1",b"fill_before['version']+0")),("missing_held_identity",after.replace(b"held_states[held_key] is step",b"True"))):
  need(bad!=after,"actual driver negative control")
  try:W.inverse(before,bad,driver)
  except ValueError:negatives[label]=True
  else:raise ValueError("negative driver accepted: "+label)
 for name,raw in inputs.items():need(read(HERE/name)==raw,"entire source reread")
 need(read(HERE/"source-index.json")==index_raw,"entire index reread")
 return dict(schema="heptatorch.adam-large-step-f64.reference-source-validation.v1",status="PASS_ADAM_LARGE_STEP_F64_REFERENCE_SOURCE_ONLY",files=71,source_index=pin(index_raw),inputs={n:pin(r) for n,r in inputs.items()},cases=16,cycles=128,planned_snapshots=3136,case_source=pin(inputs["cases.json"]),original_reference_source_gate=original,complete_execute_inverse=dict(original_function=driver["original_function"],derived_function=driver["derived_function"],whole_function_forward_and_reverse=True,only_two_internal_edits=True),complete_controller_inverses=controllers,power_boundary=boundary,public_step_fills=16,additional_fill_snapshots=32,original_reference_fields=14,public_native_fields=12,parameter_dtype=4,step_dtypes=[4],option_carriers=dict(option_sets=64,checked_f64_words=320,complete_rows=carriers),negative_controls=negatives,environment=W.ENV,original_child_timeout_seconds=1200,reference_outer_timeout_seconds=3600,current_full_custody_before_and_after_still_required=True,all_inputs_unchanged=True,old_references_resampled=False,Torch_executed=False,native_executed=False,numerically_qualified=False,full_PyTorch_rewrite_complete=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only gate")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();r=check()
 with a.output.open("x") as f:f.write(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:r[k] for k in ("status","files","cases","cycles","planned_snapshots")}),flush=True)
if __name__=="__main__":main()
