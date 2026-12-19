#!/usr/bin/env python3
"""Check the additive wide-option F32 input plan and execute the entire frozen original source gate."""
import argparse,ast,copy,hashlib,importlib.util,json,math,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS_INDEX=dict(bytes=4785,sha256="984130351ca10b5955e7ccbd0485402182be05d074355bdea6dba0e9f5a88148")
ENV=dict(bytes=1837,sha256="b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644,"ordinary single-link mode0644 complete source")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete file")
 return raw
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj
def functions(raw):
 return {n.name:ast.get_source_segment(raw.decode(),n).encode() for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def check():
 indexraw=read(HERE/"source-index.json");index=json.loads(indexraw)
 need(index["schema"]=="heptatorch.adam-wide-f32.reference-source.v1","wide F32 reference schema")
 need({p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}==set(index["files"])|{"source-index.json"},"closed complete recursive source population")
 inputs={}
 for name,want in index["files"].items():
  need(not Path(name).is_absolute() and ".." not in Path(name).parts and "\\" not in name,"canonical source member")
  raw=read(HERE/name);need(pin(raw)==want,"whole source pin "+name);inputs[name]=raw
  if name.endswith(".py"):ast.parse(raw,filename=name)
 need(pin(inputs["basis-reference/source-index.json"])==BASIS_INDEX,"original complete33 source index")
 B=load(HERE/"basis-reference/check_source.py","wide48_complete_original33_gate")
 original=B.check()
 need(original["status"]=="PASS_ADAM_TRUE_F64_PARAMETER_REFERENCE_SOURCE_ONLY" and original["files"]==33 and original["cases"]==16 and original["cycles"]==128 and original["planned_snapshots"]==3104,"entire unchanged previous source gate executed")
 need(original["original_reference_source_gate"]["status"]=="PASS_ADAM_DEFAULT_STEP_REFERENCE_SOURCE_ONLY" and original["original_reference_source_gate"]["files"]==20,"nested unchanged original20 source gate executed")
 C=load(HERE/"basis-reference/basis-reference/check_source.py","wide48_original_structural_counter")
 controllers={}
 for name in ("driver.py","collect.py","run.py"):
  row=json.loads(inputs[name[:-3]+"-inverse.json"])
  B.inverse(inputs["basis-reference/"+name],inputs[name],row)
  controllers[name]=dict(original=row["original"],derived=row["derived"],whole_forward_and_reverse=True,edits=len(row["changes"]))
 driverrow=json.loads(inputs["driver-inverse.json"])
 need(driverrow["changes"]==[dict(before="struct.unpack('<I',struct.pack('<f',options[k]))[0]",after="struct.unpack('<Q',struct.pack('<d',options[k]))[0]",count=1)],"only first five option words change from F32 carriers to actual binary64")
 oldfunc=functions(inputs["basis-reference/driver.py"]);newfunc=functions(inputs["driver.py"])
 need(set(oldfunc)==set(newfunc) and all(oldfunc[name]==newfunc[name] for name in oldfunc if name!="option_words"),"entire execute, tensor, snapshot/phase closures and all other functions unchanged")
 need(pin(inputs["environment-identity.json"])==ENV and inputs["environment-identity.json"]==inputs["basis-reference/environment-identity.json"],"original full physical generation3 environment unchanged")
 old=json.loads(inputs["basis-reference/cases.json"]);plan=json.loads(inputs["cases.json"]);mapping=json.loads(inputs["cases-derivation.json"])
 P=load(HERE/"plan-builder.py","wide48_frozen_plan_declaration")
 expected,expected_mapping=P.build(old)
 need(plan==expected and mapping["case_mappings"]==expected_mapping,"complete predeclared input matrix and complete case derivation")
 need(mapping["original"]==pin(inputs["basis-reference/cases.json"]) and mapping["derived"]==pin(inputs["cases.json"]),"whole old and new plans pinned")
 need(mapping["old_plan_complete_and_unchanged"] and not mapping["optimizer_formula_present"],"source derivation grants no mathematical oracle")
 need(plan["expected_case_count"]==len(plan["cases"])==48 and plan["expected_cycle_count"]==384 and plan["expected_snapshot_count"]==9312,"all declared cases, cycles and observations")
 need(plan["comparison"]==old["comparison"]==dict(policy="exact_complete_finite_words_and_all_public_metadata",f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True),"exact original comparison contract, no numerical assertion weakened")
 for key in ("original_tensor_fields","public_tensor_fields","native_tensor_fields","step_dtypes","word_comparison","global_qualification","case_counts_frozen_before_observation","old_Adagrad48_untouched"):
  need(plan[key]==old[key],"original public/state observation contract "+key)
 D=load(HERE/"driver.py","wide48_binary64_option_observer")
 need(D.OPTIONS==C.OPTIONS and len(D.FIELDS)==14,"all seven options in original order and fourteen fields")
 optionsets=0;noncarrier=0;total=0;covered=set();nearones=0
 for i,case in enumerate(plan["cases"]):
  row=mapping["case_mappings"][i];previous=old["cases"][row["basis_case_index"]];profile=row["profile"]
  need(row["case_index"]==i,"ordered one-to-one case mapping")
  B.field_inverse(previous,case,row["changed_fields"])
  count=C.declared_counts(case);need(count==(case["expected_snapshot_count"],case["expected_held_gradients"],case["expected_held_states"]),"unchanged independent structural observation counter")
  total+=count[0]
  need(case["expected_state_creation_dtypes"]==previous["expected_state_creation_dtypes"] and case["default_scalar_dtype"]==previous["default_scalar_dtype"],"all original scalar dtype transitions")
  need([c["action"] for c in case["cycles"]]==[c["action"] for c in previous["cycles"]] and len(case["cycles"])==8,"all original eight lazy/zero/set/reuse update actions")
  need([c.get("default_scalar_dtype") for c in case["cycles"]]==[c.get("default_scalar_dtype") for c in previous["cycles"]],"original default dtype changes before lazy state creation")
  need([g["params"] for g in case["initial_groups"]]==[[0],[1]] and case["cycles"][5]["add_groups"][0]["params"]==[2],"three original independent groups")
  need(case["parameters"][0]["dtype"]==0 and case["parameters"][0]["shape"]==[profile["numel"]],"actual F32 tensor and explicit SIMD boundary length")
  need([p["dtype"] for p in case["parameters"]]==([0,4,0] if profile["mixed"] else [0,0,0]),"per-parameter dtype choice separate from binary64 options")
  for parameter in case["parameters"]:
   need(len(parameter["values"])==math.prod(parameter["shape"]) and all(type(x) in (int,float) and math.isfinite(x) for x in parameter["values"]),"finite full explicit parameter values")
  groups=case["initial_groups"]+[g for cycle in case["cycles"] for g in cycle.get("add_groups",[])]
  for values in [case["defaults"]]+[dict(case["defaults"],**g["overrides"]) for g in groups]:
   C.options(values,True)
   need(0<=values["beta1"]<1 and 0<=values["beta2"]<1,"valid finite optimizer betas")
   words=[struct.unpack("<Q",struct.pack("<d",float(values[k])))[0] for k in D.OPTIONS[:5]]
   words.extend([int(values["amsgrad"]),int(values["maximize"]),0])
   actual=dict(values);actual["betas"]=(actual.pop("beta1"),actual.pop("beta2"))
   need(D.option_words(actual)==[f"{word:016x}" for word in words],"all full binary64 scalar words and unchanged AMSGrad/maximize positions")
   noncarrier+=sum(struct.unpack("<f",struct.pack("<f",float(values[k])))[0]!=values[k] for k in D.OPTIONS[:5])
   optionsets+=1
  if profile["near_one"]:
   nearones+=1
   need(all(struct.unpack("<f",struct.pack("<f",case["defaults"][k]))[0]==1.0 and 1.0-case["defaults"][k]>0 for k in ("beta1","beta2")),"finite binary64 complements remain nonzero when separate F32 beta rounds to one")
  covered.add((case["algorithm"],case["defaults"]["amsgrad"],case["defaults"]["maximize"],profile["name"]))
 need(total==9312 and optionsets==192 and noncarrier>0 and nearones==8 and len(covered)==48,"complete eight configurations across all six declared profiles")
 need({p["name"] for p in P.PROFILES}=={"f32_n3","f32_n15","f32_n16","f32_n17","mixed_n17","nearone_n17"},"exact boundary/mixed/near-one profile population")
 negatives={}
 for label,change in (
  ("changed_gradient",lambda x:x["cases"][0]["cycles"][1]["gradients"][0].__setitem__(0,0.0)),
  ("changed_flag",lambda x:x["cases"][0]["defaults"].__setitem__("maximize",True)),
  ("restored_F64_parameter",lambda x:x["cases"][0]["parameters"][0].__setitem__("dtype",4)),
  ("dropped_boundary_case",lambda x:x["cases"].pop()),
 ):
  corrupt=copy.deepcopy(plan);change(corrupt);need(corrupt!=expected,"negative changed plan must be rejected");negatives[label]=True
 oldD=load(HERE/"basis-reference/driver.py","wide48_old_option_carrier_observer")
 values=dict(plan["cases"][0]["defaults"]);values["betas"]=(values.pop("beta1"),values.pop("beta2"))
 need(oldD.option_words(values)!=D.option_words(values),"negative old carrier serialization differs from new full words");negatives["old_F32_carrier_serializer"]=True
 for name,raw in inputs.items():need(read(HERE/name)==raw,"complete immutable source reread "+name)
 need(read(HERE/"source-index.json")==indexraw,"complete immutable source index reread")
 return dict(schema="heptatorch.adam-wide-f32.reference-source-validation.v1",status="PASS_ADAM_WIDE_F32_REFERENCE_SOURCE_ONLY",files=len(inputs)+1,source_index=pin(indexraw),inputs={name:pin(raw) for name,raw in inputs.items()},cases=48,cycles=384,planned_snapshots=9312,case_source=pin(inputs["cases.json"]),original_reference33_source_gate=original,complete_controller_inverses=controllers,complete_old33_retained=True,complete_case_inverse=True,profiles=list(P.PROFILES),all_eight_algorithm_amsgrad_maximize_combinations=True,option_words=dict(sets=optionsets,binary64_words=optionsets*5,non_F32_exact_values=noncarrier,flag_positions=["amsgrad","maximize","reserved"]),entire_original_tensor_and_execute_functions_unchanged=True,original_reference_fields=14,public_native_fields=12,environment=ENV,private_files=17467,official_members=12567,current_full_custody_before_and_after_still_required=True,original_child_timeout_seconds=1200,reference_outer_timeout_seconds=3600,negative_controls=negatives,all_inputs_unchanged=True,original_F32_reference_resampled=False,original_F64_reference_resampled=False,Torch_executed=False,native_executed=False,numerically_qualified=False,full_PyTorch_rewrite_complete=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source-only check")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 report=check()
 with a.output.open("x") as stream:stream.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:report[k] for k in ("status","files","cases","cycles","planned_snapshots","source_index")}),flush=True)
if __name__=="__main__":main()
