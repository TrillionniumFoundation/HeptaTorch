#!/usr/bin/env python3
"""Check true F64 parameter reference inputs while retaining the complete original F32 source gate."""
import argparse,ast,copy,hashlib,importlib.util,json,math,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS_INDEX={"bytes":2708,"sha256":"eb90e9fc720ce47840aeb3d936481b146fc5127b2158ba52481c29aef8067821"}
ENV={"bytes":1837,"sha256":"b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241"}
ENV_ROOT="/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1"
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
 need(path.startswith("/") and "~" not in path,"closed exact structured pointer")
 parts=path[1:].split("/");at=obj
 for key in parts[:-1]:at=at[int(key)] if isinstance(at,list) else at[key]
 key=int(parts[-1]) if isinstance(at,list) else parts[-1]
 return at,key
def field_inverse(old,new,changes):
 old_copy=copy.deepcopy(old);new_copy=copy.deepcopy(new)
 for change in changes:
  at,key=pointer(old_copy,change["path"]);need(at[key]==change["before"],"exact previous structured field");at[key]=change["after"]
 for change in reversed(changes):
  at,key=pointer(new_copy,change["path"]);need(at[key]==change["after"],"exact new structured field");at[key]=change["before"]
 need(old_copy==new and new_copy==old,"entire mathematical plan forward and reverse; no other fields change")
def function_bytes(raw,name):
 nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name==name]
 need(len(nodes)==1,"one complete Python function")
 return ast.get_source_segment(raw.decode(),nodes[0]).encode()
def check():
 index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
 need(index["schema"]=="heptatorch.adam-true-f64-parameter.reference-source.v1","new reference source identity")
 names=set(index["files"])
 need({p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}==names|{"source-index.json"},"exact recursive complete source population")
 inputs={}
 for name,want in index["files"].items():
  need(not Path(name).is_absolute() and ".." not in Path(name).parts and "\\" not in name,"normalized source path")
  raw=read(HERE/name);need(pin(raw)==want,"complete source pin "+name);inputs[name]=raw
  if name.endswith(".py"):ast.parse(raw,filename=name)
 need(pin(inputs["basis-reference/source-index.json"])==BASIS_INDEX,"original complete 20-file F32 reference source")
 B=load(HERE/"basis-reference/check_source.py","adam_true_f64_original_reference_source_gate")
 original=B.check()
 need(original["status"]=="PASS_ADAM_DEFAULT_STEP_REFERENCE_SOURCE_ONLY" and original["files"]==20 and original["cases"]==16 and original["cycles"]==128 and original["planned_snapshots"]==3104,"actual unchanged original source gate")
 need(original["complete_original_controller_inverses"]==dict.fromkeys(("run.py","collect.py","driver.py","check_source.py"),True) and original["option_carrier_validation"]["checked_f32_words"]==320,"all original whole inverses and original carrier gate execute")
 controllers={}
 for name in ("run.py","collect.py","driver.py"):
  row=json.loads(inputs[name[:-3]+"-inverse.json"])
  inverse(inputs["basis-reference/"+name],inputs[name],row);controllers[name]=dict(original=row["original"],derived=row["derived"],whole_forward_and_reverse=True,edits=len(row["changes"]))
 row=json.loads(inputs["cases-inverse.json"]);before=inputs["basis-reference/cases.json"];after=inputs["cases.json"]
 inverse(before,after,row)
 old=json.loads(before);plan=json.loads(after);changes=row["field_changes"]
 expected_paths={"/schema","/parameter_dtype"}|{f"/cases/{i}/name" for i in range(16)}|{f"/cases/{i}/parameters/{j}/dtype" for i in range(16) for j in range(3)}
 need(len(changes)==66 and len({c["path"] for c in changes})==66 and {c["path"] for c in changes}==expected_paths,"only the exact 66 declared parameter/name/schema fields")
 field_inverse(old,plan,changes)
 need(plan["schema"]=="heptatorch.adam-true-f64-parameter.public16-plan.v1" and plan["parameter_dtype"]==4,"true F64 parameter plan")
 need(plan["expected_case_count"]==len(plan["cases"])==16 and plan["expected_cycle_count"]==128 and plan["expected_snapshot_count"]==3104,"unchanged complete case population")
 need(plan["comparison"]==dict(policy="exact_complete_finite_words_and_all_public_metadata",f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True),"unchanged zero-tolerance complete words")
 total=0
 for i,(previous,case) in enumerate(zip(old["cases"],plan["cases"],strict=True)):
  need(case["name"]==previous["name"]+"_parameters_f64" and len(case["parameters"])==3,"new named true F64 matrix")
  need(all(p["dtype"]==4 for p in case["parameters"]),"every actual parameter and its later gradient has explicit F64 dtype")
  need(case["default_scalar_dtype"]==previous["default_scalar_dtype"] and case["expected_state_creation_dtypes"]==previous["expected_state_creation_dtypes"] and case["cycles"]==previous["cycles"],"all original ambient dtype transitions and mathematical updates remain unchanged")
  counts=B.declared_counts(case)
  need(counts==(case["expected_snapshot_count"],case["expected_held_gradients"],case["expected_held_states"]),"independent structural snapshot and held-state counts");total+=counts[0]
 need(total==3104,"all actual planned snapshots")
 for name in ("option_words","tensor"):
  need(function_bytes(inputs["driver.py"],name)==function_bytes(inputs["basis-reference/driver.py"],name),"complete original "+name+" function unchanged")
 D=load(HERE/"driver.py","adam_true_f64_predeclared_reference_driver")
 need(D.OPTIONS==B.OPTIONS,"complete unchanged option order")
 option_sets=0
 for case in plan["cases"]:
  groups=case["initial_groups"]+[g for cycle in case["cycles"] for g in cycle.get("add_groups",[])]
  for values in [case["defaults"]]+[dict(case["defaults"],**g["overrides"]) for g in groups]:
   words=[]
   for name in D.OPTIONS[:5]:
    value=values[name];need(value in (0.0,0.0625,0.125,0.25,0.5,0.75) and struct.unpack("<f",struct.pack("<f",value))[0]==value,"initial matrix uses only exact dyadic F32 carriers widened to F64")
    words.append(struct.unpack("<I",struct.pack("<f",value))[0])
   words.extend([int(values["amsgrad"]),int(values["maximize"]),0])
   actual=dict(values);actual["betas"]=(actual.pop("beta1"),actual.pop("beta2"))
   observed=D.option_words(actual)
   need(observed==[f"{v:016x}" for v in words] and all(int(v,16)<=0xffffffff for v in observed[:5]) and [int(v,16) for v in observed[5:]]==words[5:],"all five original carrier words and original flag positions")
   option_sets+=1
 need(option_sets==64,"all 64 complete original configurations and 320 F32 words")
 need(pin(inputs["environment-identity.json"])==ENV,"exact independently restored generation3 environment")
 env=json.loads(inputs["environment-identity.json"])
 need(env["root"]==ENV_ROOT and env["private_prefix"]==ENV_ROOT+"/private" and env["reference_repository"]==ENV_ROOT+"/reference-repository" and env["private_files"]==17467 and env["official_installed_members"]==12567,"entire original generation3 environment population")
 negatives={}
 for name in ("restored_F32_parameter","changed_beta_math"):
  corrupted=copy.deepcopy(plan)
  if name=="restored_F32_parameter":corrupted["cases"][0]["parameters"][0]["dtype"]=0
  else:corrupted["cases"][0]["defaults"]["beta1"]=0.9
  try:field_inverse(old,corrupted,changes)
  except ValueError:negatives[name]=True
  else:raise ValueError("negative control not rejected "+name)
 for name,raw in inputs.items():need(read(HERE/name)==raw,"complete frozen source reread")
 need(read(HERE/"source-index.json")==index_raw,"complete source index reread")
 return dict(schema="heptatorch.adam-true-f64-parameter.reference-source-validation.v1",status="PASS_ADAM_TRUE_F64_PARAMETER_REFERENCE_SOURCE_ONLY",files=len(inputs)+1,source_index=pin(index_raw),inputs={n:pin(raw) for n,raw in inputs.items()},cases=16,cycles=128,planned_snapshots=3104,case_source=pin(after),original_reference_source_gate=original,complete_controller_inverses=controllers,case_inverse=dict(whole_bytes_forward_and_reverse=True,whole_dictionary_forward_and_reverse=True,exact_changed_fields=66),option_carriers=dict(option_sets=64,checked_f32_words=320,exact_dyadic_only=True,serializer_unchanged=True),parameter_dtype=4,step_dtypes=[0,4],original_reference_fields=14,public_native_fields=12,environment=ENV,current_full_custody_before_and_after_still_required=True,original_child_timeout_seconds=1200,reference_outer_timeout_seconds=3600,negative_controls=negatives,all_inputs_unchanged=True,original_F32_reference_resampled=False,Torch_executed=False,native_executed=False,numerically_qualified=False,full_PyTorch_rewrite_complete=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only gate")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 report=check()
 with a.output.open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:report[k] for k in ("status","files","cases","cycles","planned_snapshots")}),flush=True)
if __name__=="__main__":main()
