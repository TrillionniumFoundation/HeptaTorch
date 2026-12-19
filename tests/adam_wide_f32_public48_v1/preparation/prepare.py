#!/usr/bin/env python3
"""Derive a new 48-case reference while preserving all 33 original files verbatim."""
import argparse,hashlib,importlib.util,json,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL_INDEX=dict(bytes=4785,sha256="984130351ca10b5955e7ccbd0485402182be05d074355bdea6dba0e9f5a88148")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as stream:stream.write(raw)
 path.chmod(0o644)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def derive(raw,edits):
 text=raw.decode();changes=[]
 for before,after in edits:
  count=text.count(before)
  assert count>0 and before!=after,(before,count)
  text=text.replace(before,after);changes.append(dict(before=before,after=after,count=count))
 after=text.encode();back=text
 for row in reversed(changes):
  assert back.count(row["after"])==row["count"]
  back=back.replace(row["after"],row["before"])
 assert back.encode()==raw
 return after,dict(original=pin(raw),derived=pin(after),changes=changes)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--basis",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 assert not a.output.exists()
 basis=a.basis.resolve(strict=True);indexraw=(basis/"source-index.json").read_bytes();assert pin(indexraw)==ORIGINAL_INDEX
 index=json.loads(indexraw);assert {p.relative_to(basis).as_posix() for p in basis.rglob("*") if p.is_file()}==set(index["files"])|{"source-index.json"}
 for name,want in index["files"].items():assert pin((basis/name).read_bytes())==want
 original_gate=module(basis/"check_source.py","wide48_original33_gate").check()
 assert original_gate["status"]=="PASS_ADAM_TRUE_F64_PARAMETER_REFERENCE_SOURCE_ONLY" and original_gate["files"]==33
 a.output.mkdir(parents=True,exist_ok=False)
 for name in ["source-index.json",*index["files"]]:put(a.output/"basis-reference"/name,(basis/name).read_bytes())
 for name in ("environment-identity.json",):put(a.output/name,(basis/name).read_bytes())
 put(a.output/"plan-builder.py",(HERE/"plan-builder.py").read_bytes())
 B=module(a.output/"plan-builder.py","wide48_frozen_input_plan")
 original=json.loads((basis/"cases.json").read_bytes());plan,mapping=B.build(original);planraw=dump(plan)
 put(a.output/"cases.json",planraw)
 put(a.output/"cases-derivation.json",dump(dict(original=pin((basis/"cases.json").read_bytes()),derived=pin(planraw),case_mappings=mapping,old_plan_complete_and_unchanged=True,optimizer_formula_present=False)))
 controllers={
  "driver.py":[("struct.unpack('<I',struct.pack('<f',options[k]))[0]","struct.unpack('<Q',struct.pack('<d',options[k]))[0]")],
  "collect.py":[
   ("adam_true_f64_parameter","adam_wide_f32_48"),
   ("adam-true-f64-parameter-public16","adam-wide-f32-public48"),
   ("ADAM_TRUE_F64_PARAMETER_PUBLIC16","ADAM_WIDE_F32_PUBLIC48"),
   ("adam-true-f64-parameter-report.json","adam-wide-f32-report.json"),
   ('specs["expected_case_count"]==16','specs["expected_case_count"]==48'),
   ('specs["expected_cycle_count"]==128','specs["expected_cycle_count"]==384'),
   ('specs["expected_snapshot_count"]==3104','specs["expected_snapshot_count"]==9312'),
  ],
  "run.py":[
   ("adam_true_f64_parameter","adam_wide_f32_48"),
   ("adam-true-f64-parameter-public16","adam-wide-f32-public48"),
   ("ADAM_TRUE_F64_PARAMETER_PUBLIC16","ADAM_WIDE_F32_PUBLIC48"),
   ("PASS_ADAM_TRUE_F64_PARAMETER_REFERENCE_SOURCE_ONLY","PASS_ADAM_WIDE_F32_REFERENCE_SOURCE_ONLY"),
   ("adam-true-f64-parameter-report.json","adam-wide-f32-report.json"),
   ('plan["expected_case_count"]==16','plan["expected_case_count"]==48'),
   ('plan["expected_cycle_count"]==128','plan["expected_cycle_count"]==384'),
   ('plan["expected_snapshot_count"]==3104','plan["expected_snapshot_count"]==9312'),
   ("cases=16,","cases=48,"),
   ("parameter_dtype=4,original_F32_reference_resampled=False","parameter_dtypes=[0,4],option_protocol='HTOPT066',original_F32_reference_resampled=False"),
  ],
 }
 for name,edits in controllers.items():
  raw,record=derive((basis/name).read_bytes(),edits);put(a.output/name,raw);put(a.output/(name[:-3]+"-inverse.json"),dump(record))
 contract=json.loads((basis/"contract.json").read_bytes())
 contract.update(schema="heptatorch.adam-wide-f32.reference-contract.v1",case_source=pin(planraw),cases=48,cycles=384,planned_snapshots=9312,parameter_dtype="explicit_per_parameter_f32_or_f64",parameter_dtypes=[0,4],option_protocol="HTOPT066",options_scope="five complete IEEE binary64 Python scalars; independent explicit F32/F64 parameter and gradient dtypes",full_python_F64_hyperparameters_qualified=False,nonexact_bias_domains_qualified=False,native_qualified=False,full_PyTorch_rewrite_complete=False,original_reference33=ORIGINAL_INDEX,original_reference33_source_gate_executed=True,old_33_file_reference_resampled=False,coverage_profiles=list(B.PROFILES))
 put(a.output/"contract.json",dump(contract))
 put(a.output/"check_source.py",(HERE/"check_source_template.py").read_bytes())
 readme="""# Fixed Torch full binary64 options with F32 and mixed parameters
This is a distinct 48-case input plan for the original fixed Torch 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, AVX2, one thread.
The complete previous 33-file reference is retained under basis-reference and its entire source gate is executed. The original tensor and execute functions remain byte-identical. Only the first five option inventory words now carry binary64 values; AMSGrad, maximize, reserved retain their original positions.
The inputs cover Adam/AdamW, both AMSGrad and maximize settings, 3/15/16/17-element F32 tensors, one mixed F32/F64 profile, a beta-near-one profile, three groups, eight cycles, lazy state, held gradients/state and step dtype changes. Counts are frozen before any new observation.
run.py retains the original full 17467-file private and 12567-member official custody, existing lock, unchanged eleven provenance predicates, unchanged audit, original 1200-second child budget, same private process and entire output/stream checks. Invoke it only through the original 3600-second outer resource gate.
This package grants no native numeric qualification. The original 16 cases are not resampled. The known platform scalar pow compatibility differences remain unresolved until measured.
"""
 put(a.output/"README.md",readme.encode())
 files={p.relative_to(a.output).as_posix():pin(p.read_bytes()) for p in sorted(a.output.rglob("*")) if p.is_file()}
 put(a.output/"source-index.json",dump(dict(schema="heptatorch.adam-wide-f32.reference-source.v1",files=files)))
 report=module(a.output/"check_source.py","wide48_derived_gate").check()
 put(a.output.parent/(a.output.name+"-source-gate.json"),dump(report))
 print(json.dumps({k:report[k] for k in ("status","files","cases","cycles","planned_snapshots","source_index")}),flush=True)
if __name__=="__main__":main()
