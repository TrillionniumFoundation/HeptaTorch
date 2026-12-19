#!/usr/bin/env python3
"""Check the frozen default-dtype Adam-family reference inputs without importing Torch or executing native code."""
import argparse,ast,hashlib,itertools,json,math,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
OPTIONS=("lr","beta1","beta2","eps","weight_decay","amsgrad","maximize")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary single-link source")
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"complete stable source");return raw
def replace_at(text,offset,before,after):
 need(text[offset:offset+len(before)]==before,"exact complete derivation span")
 return text[:offset]+after+text[offset+len(before):]
def options(row,full=False):
 need(set(row)<=set(OPTIONS) and (not full or set(row)==set(OPTIONS)),"complete ordinary option contract")
 for k,v in row.items():
  need(type(v) is bool if k in ("amsgrad","maximize") else type(v) in (int,float) and math.isfinite(v) and v>=0,"finite nonnegative optimizer options")
def declared_counts(case):
 n=len(case["parameters"]);registered=set();initialized=set();gradients=[None]*n;next_gradient=0;held=set();snapshots=0
 def group(g):
  need(set(g)=={"params","overrides"} and g["params"] and len(set(g["params"]))==len(g["params"]),"normal group")
  options(g["overrides"])
  need(g["overrides"].get("amsgrad",case["defaults"]["amsgrad"])==case["defaults"]["amsgrad"],"frozen same AMSGrad flag within each matrix case")
  for i in g["params"]:
   need(type(i) is int and 0<=i<n and i not in registered,"unique ordinary parameter registration");registered.add(i)
 for g in case["initial_groups"]:group(g)
 state_width=3+int(case["defaults"]["amsgrad"])
 def phase():
  nonlocal snapshots
  snapshots+=n+sum(x is not None for x in gradients)+state_width*len(initialized)
  held.update(x for x in gradients if x is not None)
 phase()
 for cycle in case["cycles"]:
  need(cycle["action"] in ("none","zero","set","reuse"),"normal update actions")
  if "default_scalar_dtype" in cycle:need(cycle["default_scalar_dtype"] in (0,4),"actual scalar dtype selection")
  for g in cycle.get("add_groups",[]):group(g)
  if cycle["action"]=="none":
   for i in registered:gradients[i]=None
  elif cycle["action"]=="set":
   need(len(cycle["gradients"])==n,"all declared parameter gradient slots")
   for i,values in enumerate(cycle["gradients"]):
    if values is None:gradients[i]=None
    else:
     need(len(values)==math.prod(case["parameters"][i]["shape"]) and all(type(x) in (int,float) and math.isfinite(x) for x in values),"finite complete dense gradient")
     gradients[i]=next_gradient;next_gradient+=1
  phase()
  initialized.update(i for i in registered if gradients[i] is not None)
  phase()
 snapshots+=len(held)+state_width*len(initialized)
 return snapshots,len(held),state_width*len(initialized)
def carrier_contract(inputs,plan):
 need(pin(inputs["option-carrier-validation.json"])==dict(bytes=44737,sha256="9f4586e20daa1d412c539f56f14dfdb5e147526e212c58a6d88c6afb28d16e5e"),"complete actual independent carrier validation")
 actual=json.loads(inputs["option-carrier-validation.json"])
 need(actual["status"]=="PASS_OPTION_CARRIER_SOURCE_ONLY" and actual["option_sets"]==64 and actual["checked_f32_words"]==320 and actual["prepared_v1_rejected_sets"]==64 and actual["whole_prepared_v1_inverse"] and actual["all_inputs_unchanged"] and not actual["Torch_executed"] and not actual["native_executed"],"complete actual source-only carrier proof")
 need(actual["inputs"]["driver.py"]==pin(inputs["driver.py"]) and actual["inputs"]["prepared-v1-driver.py"]==pin(inputs["prepared-v1-driver.py"]) and actual["case_source"]==pin(inputs["cases.json"]),"same complete corrected driver and unchanged new16 matrix")
 inverse=json.loads(inputs["carrier-inverse.json"]);text=inputs["prepared-v1-driver.py"].decode()
 need(pin(text.encode())==inverse["original"] and pin(inputs["driver.py"])==inverse["derived"] and len(inverse["changes"])==1,"complete exact one-expression representation correction")
 for edit in inverse["changes"]:
  need(text.count(edit["before"])==edit["count"]==1,"one complete carrier edit");text=text.replace(edit["before"],edit["after"])
 need(text.encode()==inputs["driver.py"],"whole corrected driver after one representation edit")
 for edit in reversed(inverse["changes"]):
  need(text.count(edit["after"])==edit["count"],"one complete carrier inverse");text=text.replace(edit["after"],edit["before"])
 need(text.encode()==inputs["prepared-v1-driver.py"],"whole prepared-v1 driver recovered")
 tree=ast.parse(inputs["driver.py"]);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="option_words"]
 need(len(nodes)==1,"whole option serializer function")
 scope=dict(OPTIONS=OPTIONS,struct=struct)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),"<actual-option-serializer>","exec"),scope)
 literals={0.0:0,0.0625:0x3d800000,0.125:0x3e000000,0.25:0x3e800000,0.5:0x3f000000,0.75:0x3f400000}
 ordinal=0
 for case in plan["cases"]:
  groups=list(case["initial_groups"])+[g for c in case["cycles"] for g in c.get("add_groups",[])]
  configurations=[case["defaults"]]+[dict(case["defaults"],**g["overrides"]) for g in groups]
  for position,values in enumerate(configurations):
   expected=[]
   for name in OPTIONS[:5]:
    value=values[name];need(value in literals and struct.unpack("<f",struct.pack("<f",value))[0]==value,"unchanged exact F32 hyperparameter value");expected.append(literals[value])
   expected.extend([int(values["amsgrad"]),int(values["maximize"]),0])
   options=dict(values);options["betas"]=(options.pop("beta1"),options.pop("beta2"))
   observed=scope["option_words"](options)
   need(len(observed)==8 and observed==[f"{v:016x}" for v in expected] and all(int(word,16)<=0xffffffff for word in observed[:5]) and [int(word,16) for word in observed[5:]]==expected[5:],"all five F32 carriers and every flag position")
   row=actual["rows"][ordinal];need(row["case"]==case["name"] and row["option_ordinal"]==position and row["corrected_words"]==observed and row["prepared_v1_rejected"],"same independently observed carrier validation row");ordinal+=1
 need(ordinal==64==len(actual["rows"]),"all actual option sets")
 return dict(option_sets=64,checked_f32_words=320,first_five_within_uint32=True,original_flags_in_original_positions=True,complete_prepared_v1_inverse=True,actual_source_validation=pin(inputs["option-carrier-validation.json"]))

def check():
 source_raw=read(HERE/"source-index.json");source=json.loads(source_raw)
 need(source["schema"]=="heptatorch.adam-default-step3695.fixed-reference-source.v2","new source schema")
 need({p.name for p in HERE.iterdir()}==set(source["files"])|{"source-index.json"},"exact whole reference file population")
 inputs={}
 for name,want in source["files"].items():
  need(Path(name).name==name,"flat normalized source name");inputs[name]=read(HERE/name);need(pin(inputs[name])==want,"whole source pin "+name)
  if name.endswith(".py"):ast.parse(inputs[name],filename=name)
 inverses={}
 for name in ("run.py","collect.py","driver.py","check_source.py"):
  basis="basis-"+name;row=json.loads(inputs[name[:-3]+"-inverse.json"])
  need(pin(inputs[basis])==row["original"] and pin(inputs[name])==row["derived"],"full parent and current controller pins")
  forward=inputs[basis].decode()
  for edit in row["changes"]:
   need(forward.count(edit["before"])==edit["count"],"complete forward edit inventory")
   forward=forward.replace(edit["before"],edit["after"])
  need(forward.encode()==inputs[name],"entire controller forward")
  for edit in reversed(row["changes"]):
   need(forward.count(edit["after"])==edit["count"],"complete reverse edit inventory")
   forward=forward.replace(edit["after"],edit["before"])
  need(forward.encode()==inputs[basis],"entire original controller inverse");inverses[name]=True
 plan=json.loads(inputs["cases.json"])
 need(plan["expected_case_count"]==len(plan["cases"])==16 and len({c["name"] for c in plan["cases"]})==16,"all sixteen unique cases")
 need(plan["expected_cycle_count"]==sum(len(c["cycles"]) for c in plan["cases"])==128,"all eight normal cycles per case")
 need(plan["comparison"]==dict(policy="exact_complete_finite_words_and_all_public_metadata",f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True),"unrelaxed complete-word comparison")
 need(len(plan["original_tensor_fields"])==14 and len(plan["public_tensor_fields"])==12 and set(plan["original_tensor_fields"])-set(plan["public_tensor_fields"])=={"is_view","storage_hex"},"original fourteen reference fields and twelve public fields")
 core=set();snapshots=0
 for case in plan["cases"]:
  options(case["defaults"],True);need(case["default_scalar_dtype"] in (0,4) and len(case["cycles"])==8,"ordinary scalar dtype and cycle plan")
  for p in case["parameters"]:
   need(p["dtype"]==0 and type(p["requires"]) is bool and len(p["shape"])<=4 and all(type(x) is int and x>=0 for x in p["shape"]),"finite dense CPU parameter contract")
   need(len(p["values"])==math.prod(p["shape"]) and all(type(x) in (int,float) and math.isfinite(x) for x in p["values"]),"all finite dense parameter words")
  counts=declared_counts(case);need(counts==(case["expected_snapshot_count"],case["expected_held_gradients"],case["expected_held_states"]),"independent structural state and retained-observation count")
  snapshots+=counts[0]
  trace=tuple(case["expected_state_creation_dtypes"])
  need(trace==(case["default_scalar_dtype"],case["cycles"][2]["default_scalar_dtype"],case["cycles"][5]["default_scalar_dtype"]),
       "frozen dtype at each actual first participating update")
  need(case["optimizer"] in ("Adam","AdamW") and case["algorithm"]=={"Adam":1,"AdamW":2}[case["optimizer"]],
       "actual declared Adam/AdamW algorithm")
  need(case["cycles"][0]["action"]=="none" and case["cycles"][1]["gradients"][1:] == [None,None] and
       case["cycles"][2]["gradients"][2] is None and case["cycles"][3]["action"]=="zero" and
       case["cycles"][4]["action"]=="none" and case["cycles"][5]["gradients"][:2]==[None,None] and
       case["cycles"][5]["add_groups"][0]["params"]==[2] and case["cycles"][7]["action"]=="reuse",
       "all lazy/default-switch/defined-zero/None/add-group/reuse branches remain active")
  core.add((case["optimizer"],case["defaults"]["amsgrad"],trace))
 need(core==set(itertools.product(("Adam","AdamW"),(False,True),((0,0,0),(4,4,4),(4,0,4),(0,4,0)))),
      "all sixteen optimizer, AMSGrad, and ambient default traces")
 need(snapshots==plan["expected_snapshot_count"]==3104,"complete frozen snapshot census")
 carrier_checks=carrier_contract(inputs,plan)
 tree=ast.parse(inputs["driver.py"])
 need(not any(isinstance(n,ast.Import) and any(a.name=="torch" for a in n.names) for n in tree.body),"new driver does not import Torch before original provenance")
 for name,raw in inputs.items():need(read(HERE/name)==raw,"whole source reread")
 need(read(HERE/"source-index.json")==source_raw,"whole index reread")
 return dict(status="PASS_ADAM_DEFAULT_STEP_REFERENCE_SOURCE_ONLY",files=len(inputs)+1,source_index=pin(source_raw),cases=16,cycles=128,planned_snapshots=3104,case_source=pin(inputs["cases.json"]),
             complete_original_controller_inverses=inverses,option_carrier_validation=carrier_checks,original_reference_fields=14,public_native_fields=12,all_inputs_unchanged=True,Torch_executed=False,native_executed=False,numerically_qualified=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked isolated source-only gate")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 report=check()
 with a.output.open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(report),flush=True)
if __name__=="__main__":main()
