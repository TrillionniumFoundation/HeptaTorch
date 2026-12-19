#!/usr/bin/env python3
"""Validate a new fixed-Torch wide-option F64 matrix without running Torch."""
import argparse,ast,copy,hashlib,importlib.util,itertools,json,math,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS_INDEX={"bytes":4785,"sha256":"984130351ca10b5955e7ccbd0485402182be05d074355bdea6dba0e9f5a88148"}
ENV={"bytes":1837,"sha256":"b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241"}
ENV_ROOT="/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1"
SELECTED=[0,0,4,4,8,8,12,12]
PATHS={"/name","/defaults","/initial_groups/1/overrides","/cycles/5/add_groups/0/overrides"}
OPTIONS=("lr","beta1","beta2","eps","weight_decay","amsgrad","maximize")
BASE_SCALARS={"lr":0.013,"beta1":0.9,"beta2":0.999,"eps":1e-8,"weight_decay":0.01}
SECOND_SCALARS={"lr":0.007,"beta1":0.87,"beta2":0.997,"eps":3e-9,"weight_decay":0.025}
LATER_SCALARS={"lr":0.021,"beta1":0.83,"beta2":0.991,"eps":2e-8,"weight_decay":0.015}
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644,"ordinary single-link 0644 source")
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"complete stable source");return raw
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj
def transform(raw,changes,reverse=False):
 text=raw.decode()
 for edit in (reversed(changes) if reverse else changes):
  before,after=(edit["after"],edit["before"]) if reverse else (edit["before"],edit["after"])
  need(type(edit["count"]) is int and edit["count"]>0 and before!=after and text.count(before)==edit["count"],"exact complete whole-text edit")
  text=text.replace(before,after)
 return text.encode()
def inverse(before,after,row):
 need(pin(before)==row["original"] and pin(after)==row["derived"],"both complete source identities")
 need(transform(before,row["changes"])==after and transform(after,row["changes"],True)==before,"full byte-for-byte bidirectional inverse")
def pointer(obj,path):
 need(path in PATHS,"only the four explicit case fields")
 parts=path[1:].split("/");at=obj
 for key in parts[:-1]:at=at[int(key)] if isinstance(at,list) else at[key]
 return at,int(parts[-1]) if isinstance(at,list) else parts[-1]
def case_inverse(old,new,changes):
 need(len(changes)==4 and {x["path"] for x in changes}==PATHS,"four distinct complete declared case changes")
 forward=copy.deepcopy(old);reverse=copy.deepcopy(new)
 for change in changes:
  at,key=pointer(forward,change["path"]);need(at[key]==change["before"],"exact original field");at[key]=change["after"]
 for change in reversed(changes):
  at,key=pointer(reverse,change["path"]);need(at[key]==change["after"],"exact successor field");at[key]=change["before"]
 need(forward==new and reverse==old,"whole case forward and reverse with no other change")
def function_bytes(raw,name):
 nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name==name]
 need(len(nodes)==1,"one complete Python function")
 return ast.get_source_segment(raw.decode(),nodes[0]).encode()
def normal_binary64_word(value):
 need(type(value) is float and math.isfinite(value) and value>0,"positive finite Python binary64 scalar")
 numerator,denominator=value.as_integer_ratio()
 exponent=numerator.bit_length()-denominator.bit_length()
 if exponent>=0:
  if numerator<denominator<<exponent:exponent-=1
 elif numerator<<(-exponent)<denominator:exponent-=1
 shift=52-exponent
 top=numerator<<shift if shift>=0 else numerator
 bottom=denominator if shift>=0 else denominator<<(-shift)
 significand,remainder=divmod(top,bottom)
 need(remainder==0 and 1<<52<=significand<1<<53 and -1022<=exponent<=1023,"exact independent integer-ratio normal IEEE64 encoding")
 return ((exponent+1023)<<52)|(significand-(1<<52))
def check():
 index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
 need(index["schema"]=="heptatorch.adam-binary64-options-f64.reference-source.v1","new independent reference source index")
 names=set(index["files"])
 need(len(names)+1==46 and {p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}==names|{"source-index.json"},"exact recursive 46-file source population")
 inputs={}
 for name,want in index["files"].items():
  need(not Path(name).is_absolute() and ".." not in Path(name).parts and "\\" not in name,"normalized source path")
  raw=read(HERE/name);need(pin(raw)==want,"complete source pin "+name);inputs[name]=raw
  if name.endswith(".py"):ast.parse(raw,filename=name)
 need(pin(inputs["basis-reference/source-index.json"])==BASIS_INDEX,"complete frozen 33-file F64 reference source")
 B=load(HERE/"basis-reference/check_source.py","wide64_original33_reference_gate")
 original=B.check()
 need(original["status"]=="PASS_ADAM_TRUE_F64_PARAMETER_REFERENCE_SOURCE_ONLY" and original["files"]==33 and original["cases"]==16 and original["cycles"]==128 and original["planned_snapshots"]==3104,"actual unchanged original F64 source gate")
 need(original["original_reference_source_gate"]["status"]=="PASS_ADAM_DEFAULT_STEP_REFERENCE_SOURCE_ONLY" and original["original_reference_source_gate"]["files"]==20 and original["option_carriers"]["checked_f32_words"]==320,"actual complete nested original20 carrier and controller checks")
 C=load(HERE/"basis-reference/basis-reference/check_source.py","wide64_original20_case_counter")
 controllers={}
 for name in ("run.py","collect.py","driver.py"):
  row=json.loads(inputs[name[:-3]+"-inverse.json"])
  inverse(inputs["basis-reference/"+name],inputs[name],row)
  controllers[name]=dict(original=row["original"],derived=row["derived"],whole_forward_and_reverse=True,edits=len(row["changes"]))
 driver_edit=json.loads(inputs["driver-inverse.json"])["changes"]
 need(driver_edit==[{"before":"struct.unpack('<I',struct.pack('<f',options[k]))[0]","after":"struct.unpack('<Q',struct.pack('<d',options[k]))[0]","count":1}],"only one serializer expression changes")
 for name in ("execute","tensor","need","pin"):
  need(function_bytes(inputs["driver.py"],name)==function_bytes(inputs["basis-reference/driver.py"],name),"entire original observation function unchanged: "+name)
 old=json.loads(inputs["basis-reference/cases.json"]);plan=json.loads(inputs["cases.json"]);derivation=json.loads(inputs["case-derivation.json"])
 need(derivation["original"]==pin(inputs["basis-reference/cases.json"]) and derivation["derived"]==pin(inputs["cases.json"]),"whole old and new mathematical plans bound")
 need(derivation["source_case_indices"]==SELECTED and len(derivation["rows"])==8,"explicit eight-case original projection")
 need(plan["schema"]=="heptatorch.adam-binary64-options-f64.public8-plan.v1" and plan["parameter_dtype"]==4 and plan["step_dtypes"]==[0],"explicit parameter F64 and step F32 scope")
 need(plan["expected_case_count"]==len(plan["cases"])==8 and plan["expected_cycle_count"]==64 and plan["expected_snapshot_count"]==1552,"frozen complete matrix population")
 need(plan["comparison"]==old["comparison"]==dict(policy="exact_complete_finite_words_and_all_public_metadata",f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True),"original zero tolerances and exact signed zero")
 need(plan["original_tensor_fields"]==old["original_tensor_fields"] and len(plan["original_tensor_fields"])==14 and plan["public_tensor_fields"]==old["public_tensor_fields"] and plan["native_tensor_fields"]==old["native_tensor_fields"] and len(plan["native_tensor_fields"])==12,"all fourteen original and twelve public fields unchanged")
 need(plan["old_F32_16_and_F64_16_untouched"] is True and plan["known_step_exponent_domain"]=="observed positive integer steps 1 through 5 only; no wider power-domain qualification","limited new scope and original references unchanged")
 wire=plan["options_wire"]
 need(wire=={"magic":"HTOPT065","version":1,"word_order":["lr","beta1","beta2","eps","weight_decay","amsgrad","maximize","reserved"],"scalar_word_bits":64,"boolean_words":[0,1],"reserved":0},"new explicit 065 options wire")
 combinations=set();total=0
 for i,(case,row) in enumerate(zip(plan["cases"],derivation["rows"],strict=True)):
  previous=old["cases"][SELECTED[i]]
  need(row["new_index"]==i and row["source_index"]==SELECTED[i],"each exact projection index")
  case_inverse(previous,case,row["changes"])
  maximize=bool(i%2)
  need(case["name"]==previous["name"]+"_wide_options_"+("maximize" if maximize else "minimize"),"distinct names outside old16")
  need(case["defaults"]==dict(BASE_SCALARS,amsgrad=previous["defaults"]["amsgrad"],maximize=maximize),"exact original Python full64 default values")
  need(case["initial_groups"][1]["overrides"]==dict(SECOND_SCALARS,maximize=not maximize) and case["cycles"][5]["add_groups"][0]["overrides"]==LATER_SCALARS,"separate complete group overrides")
  need(all(p["dtype"]==4 for p in case["parameters"]) and case["default_scalar_dtype"]==0 and case["expected_state_creation_dtypes"]==[0,0,0],"explicit F64 parameters with original lazy F32 step")
  counts=C.declared_counts(case)
  need(counts==(case["expected_snapshot_count"],case["expected_held_gradients"],case["expected_held_states"]),"independent complete counts and lifetimes")
  total+=counts[0];combinations.add((case["optimizer"],case["defaults"]["amsgrad"],maximize))
 need(total==1552 and combinations==set(itertools.product(("Adam","AdamW"),(False,True),(False,True))) and sum(len(c["cycles"]) for c in plan["cases"])==64,"entire 2x2x2 eight-case matrix and all cycles")
 D=load(HERE/"driver.py","wide64_independent_torch_observer")
 oldD=load(HERE/"basis-reference/driver.py","wide64_original_observer")
 need(D.OPTIONS==oldD.OPTIONS==OPTIONS and D.STATES==oldD.STATES and D.FIELDS==oldD.FIELDS,"entire original option order, state names, and fields")
 carriers=[]
 for case in plan["cases"]:
  groups=case["initial_groups"]+[g for cycle in case["cycles"] for g in cycle.get("add_groups",[])]
  for config_index,values in enumerate([case["defaults"]]+[dict(case["defaults"],**g["overrides"]) for g in groups]):
   expected=[normal_binary64_word(values[name]) for name in OPTIONS[:5]]
   need(all(struct.unpack("<f",struct.pack("<f",values[name]))[0]!=values[name] for name in OPTIONS[:5]),"all five chosen inputs distinguish full64 from F32 rounding")
   expected.extend([int(values["amsgrad"]),int(values["maximize"]),0])
   actual=dict(values);actual["betas"]=(actual.pop("beta1"),actual.pop("beta2"))
   observed=D.option_words(actual)
   need(observed==[f"{word:016x}" for word in expected] and all(int(word,16)>0xffffffff for word in observed[:5]) and [int(word,16) for word in observed[5:]]==expected[5:],"all complete64 carriers and unchanged flags/reserved")
   need(oldD.option_words(actual)!=observed,"original F32 serializer must differ on every new configuration")
   carriers.append(dict(case=case["name"],configuration=config_index,values=values,words=observed))
 need(len(carriers)==32,"all32 configurations and160 full64 words")
 need(pin(inputs["environment-identity.json"])==ENV and inputs["environment-identity.json"]==inputs["basis-reference/environment-identity.json"],"unchanged complete generation3 identity")
 env=json.loads(inputs["environment-identity.json"])
 need(env["root"]==ENV_ROOT and env["private_prefix"]==ENV_ROOT+"/private" and env["reference_repository"]==ENV_ROOT+"/reference-repository" and env["private_files"]==17467 and env["official_installed_members"]==12567,"original full environment population")
 contract=json.loads(inputs["contract.json"])
 need(contract["case_source"]==pin(inputs["cases.json"]) and contract["cases"]==8 and contract["cycles"]==64 and contract["planned_snapshots"]==1552 and contract["comparison"]==plan["comparison"] and contract["options_wire"]==wire,"complete new contract bound to plan")
 need(contract["environment"]==ENV and contract["original_child_timeout_seconds"]==1200 and contract["reference_outer_timeout_seconds"]==3600 and contract["private_files"]==17467 and contract["official_members"]==12567 and contract["original_eleven_predicates_unchanged"] and contract["current_complete_custody_before_and_after_required"] and contract["existing_original_lock_held_across_observation"],"original budgets and full custody unchanged")
 need(not contract["original_F32_reference_resampled"] and not contract["original_F64_reference16_resampled"] and not contract["native_qualified"],"no old resampling or inherited numeric qualification")
 negatives={}
 for label in ("changed_parameter_value","changed_gradient","changed_action","changed_step_dtype","changed_snapshot_count"):
  corrupted=copy.deepcopy(plan["cases"][0])
  if label=="changed_parameter_value":corrupted["parameters"][0]["values"][0]+=0.125
  elif label=="changed_gradient":corrupted["cycles"][1]["gradients"][0][0]+=0.125
  elif label=="changed_action":corrupted["cycles"][3]["action"]="none"
  elif label=="changed_step_dtype":corrupted["expected_state_creation_dtypes"][0]=4
  else:corrupted["expected_snapshot_count"]+=1
  try:case_inverse(old["cases"][0],corrupted,derivation["rows"][0]["changes"])
  except ValueError:negatives[label]=True
  else:raise ValueError("negative control accepted: "+label)
 for name,raw in inputs.items():need(read(HERE/name)==raw,"complete source reread")
 need(read(HERE/"source-index.json")==index_raw,"complete source-index reread")
 return dict(schema="heptatorch.adam-binary64-options-f64.reference-source-validation.v1",status="PASS_ADAM_BINARY64_OPTIONS_F64_REFERENCE_SOURCE_ONLY",files=len(inputs)+1,source_index=pin(index_raw),inputs={name:pin(raw) for name,raw in inputs.items()},cases=8,cycles=64,planned_snapshots=1552,case_source=pin(inputs["cases.json"]),original_reference_source_gate=original,complete_controller_inverses=controllers,case_projection=dict(original_indices=SELECTED,whole_case_forward_and_reverse=True,exact_changed_fields_per_case=4,all_other_case_fields_unchanged=True),option_carriers=dict(option_sets=32,checked_f64_words=160,integer_ratio_independent_encoding=True,all_first_five_differ_from_F32=True,complete_rows=carriers),original_reference_fields=14,public_native_fields=12,parameter_dtype=4,step_dtypes=[0],environment=ENV,original_child_timeout_seconds=1200,reference_outer_timeout_seconds=3600,current_full_custody_before_and_after_still_required=True,negative_controls=negatives,all_inputs_unchanged=True,original_F32_reference_resampled=False,original_F64_reference16_resampled=False,Torch_executed=False,native_executed=False,numerically_qualified=False,full_PyTorch_rewrite_complete=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only gate")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 report=check()
 with a.output.open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:report[k] for k in ("status","files","cases","cycles","planned_snapshots")}),flush=True)
if __name__=="__main__":main()
