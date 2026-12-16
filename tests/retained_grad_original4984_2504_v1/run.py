#!/usr/bin/env python3
"""Run every unchanged inherited4984 native/pure/negative gate on exact2504; never transfer a parent PASS."""
import concurrent.futures
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback

D=Path("/data/heptatorch-26f138-retained2504-original4984-v1")
R=D/"source"
S=R/"tests/retained_grad_original4984_2504_v1"
B=Path("/data/heptatorch-26f138-recovery/native_gap")
C=Path("/data/heptatorch-26f138-f64-autograd-retained2504-candidate01")
SOURCE="f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b"
NATIVE="f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386"
STAGE="07e2bf72bb17c3c77fc818cdceed08d7dd0e70bf654bfc669634faaad18a7d26"
REFROOT=Path("/data/heptatorch-26f138-build-integration-ci/strided2398-reference-v1/complete-reference/evidence")
REFERENCES={
 "original1692":B/"chain-layout1692-referencefix-v2/actual-reference-v2/reference",
 "legacy1032":B/"actual-reference-v1/reference",
 "original2088":REFROOT/"original2088-reference",
 "layout112":REFROOT/"layout112-reference",
 "version60":REFROOT/"version60-reference",
}
def need(value,label):
 if not value:raise ValueError(label)
def identity(path):
 p=Path(path);s=p.lstat();need(p.is_file() and not p.is_symlink(),"regular complete file")
 raw=p.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=s.st_mode&0o7777)
def dump(path,value):
 with Path(path).open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
def inventory(root):
 rows={}
 for p in sorted(root.rglob("*")):
  need(not p.is_symlink(),"no source/reference symlinks")
  if p.is_file():rows[p.relative_to(root).as_posix()]=identity(p)
 return rows
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path)
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"complete isolated supervision")
 O=D/"evaluation-v1";O.mkdir(exist_ok=False)
 owner=identity(__file__);stage=identity(D/"source-stage.json")
 need(stage["sha256"]==STAGE,"entire frozen source-only actual qualification")
 proof=json.loads((D/"source-stage.json").read_bytes())
 sources=inventory(R);need(sources==proof["source_census"],"every staged original/derived producer byte and mode")
 refs={name:dict(path=str(path),files=inventory(path)) for name,path in REFERENCES.items()}
 need(all(value["files"] for value in refs.values()),"all five complete original actual reference directories")
 native=load(R/"tests/rankn_strided_chained_layout_v1/native.py","retained2504_inherited_full_admission")
 binary=C/"paired-v1/native-first/heptatorch";paired=C/"paired-v1/report.json"
 build=native.bind(binary,paired)
 need(build==proof["admission"]["1692"] and build["functions"]==2504
      and (build["source_sha256"],build["native_sha256"])==(SOURCE,NATIVE),"entire actual same-image build provenance")
 dump(O/"inputs-before.json",dict(producer=owner,source_stage=stage,source_census=sources,references=refs,build=build))
 expected_reports={
  "probe48":D/"probe48-v1/report.json",
  "native1692":D/"native1692-supervision-v1/process.json",
  "native3292":D/"regressions3292-v1/report.json",
  "read1692":D/"readback1692-supervision-v1/report.json",
  "read3292":D/"regressions3292-readback-v1/report.json",
 }
 entries={"probe48":"probe.py","native1692":"native1692.py","native3292":"native3292.py","read1692":"read1692.py","read3292":"read3292.py"}
 plans={label:[sys.executable,"-I","-S","-B",str(S/name)] for label,name in entries.items()}
 dump(O/"plan.json",dict(argv=plans,original_case_counts=[1692,1032,2088,112,60],
  total_original_cases=4984,separate_first_last_probe_cases=48,max_concurrent_coordinators=2,
  original_coordinator_native_concurrency=2,actual_torch_recomputed=False,
  original_math_owner_negative_predicates_changed=False,original2436_pass_transferred=False,
  source_sha256=SOURCE,native_sha256=NATIVE,historical2436_status_labels_retained=True))
 def run(label):
  started=time.monotonic();error=None;code=None
  stdout=O/(label+".stdout.bin");stderr=O/(label+".stderr.bin")
  try:
   with stdout.open("xb") as out,stderr.open("xb") as err:
    p=subprocess.run(plans[label],stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=14400,check=False)
   code=p.returncode
  except BaseException as exception:
   error=dict(type=type(exception).__name__,message=str(exception),traceback=traceback.format_exc())
  result=dict(label=label,argv=plans[label],exit_code=code,elapsed_seconds=time.monotonic()-started,
              stdout_EOF=code is not None,stderr_EOF=code is not None,error=error)
  for key,path in (("stdout",stdout),("stderr",stderr)):
   if path.exists():result[key]=identity(path)
  path=expected_reports[label]
  if path.exists():
   value=json.loads(path.read_bytes());result.update(report_path=str(path),report=identity(path),status=value.get("status"))
  dump(O/(label+".process.json"),result)
  print(json.dumps(result),flush=True)
  need(error is None and code==0 and result["stderr"]["bytes"]==0,"complete original coordinator success: "+label)
  if label=="probe48":
   need(value["status"]=="PASS2436_FIRST_AND_DEEPEST48_ACTUAL_PROBE" and len(value["results"])==48
        and value["build"]==build,"same-image original48 probe, no prior image qualification")
  return result
 def pipeline(labels):
  results=[]
  try:
   for label in labels:results.append(run(label))
   return dict(labels=labels,status="PASS",results=results)
  except BaseException as error:
   return dict(labels=labels,status="FAIL",results=results,error=repr(error),traceback=traceback.format_exc())
 pipelines=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for future in concurrent.futures.as_completed([pool.submit(pipeline,["probe48","native1692","read1692"]),
                                               pool.submit(pipeline,["native3292","read3292"])]):
   result=future.result();pipelines.append(result);dump(O/("pipeline-"+result["labels"][0]+".json"),result)
 all_steps={label:json.loads((O/(label+".process.json")).read_bytes()) for label in plans if (O/(label+".process.json")).exists()}
 source_after=inventory(R);refs_after={name:dict(path=str(path),files=inventory(path)) for name,path in REFERENCES.items()}
 build_after=native.bind(binary,paired)
 same=(identity(__file__)==owner and identity(D/"source-stage.json")==stage and source_after==sources and refs_after==refs and build_after==build)
 dump(O/"inputs-after.json",dict(producer=identity(__file__),source_stage=identity(D/"source-stage.json"),
       source_census=source_after,references=refs_after,build=build_after,entire_inputs_unchanged=same))
 counts={};positive_reports={};pure_reports={};negative_controls={}
 for label,path in (("original1692",D/"native1692-v1/report.json"),
  *((name,D/"regressions3292-v1"/(name+"-native")/"report.json") for name in ("legacy1032","original2088","layout112","version60"))):
  if path.exists():
   value=json.loads(path.read_bytes());counts[label]=value["counts"];positive_reports[label]=dict(path=str(path),identity=identity(path),status=value["status"])
 for label,path in (("original1692",D/"pure1692-v1/report.json"),
  *((name,D/"regressions3292-readback-v1"/(name+"-pure")/"report.json") for name in ("legacy1032","original2088","layout112","version60"))):
  if path.exists():
   value=json.loads(path.read_bytes())
   pure_reports[label]=dict(path=str(path),identity=identity(path),status=value["status"])
   for key in ("complete_original_files","complete_owner_bytes_read","frames","owner_observations","rollback_frames"):
    if key in value:pure_reports[label][key]=value[key]
 for label,path in (("original1692",D/"negative1692-v1/report.json"),
  *((name,D/"regressions3292-readback-v1"/(name+"-negative")/"report.json") for name in ("legacy1032","original2088","layout112","version60"))):
  if path.exists():
   value=json.loads(path.read_bytes());negative_controls[label]=dict(path=str(path),identity=identity(path),status=value["status"],controls=value.get("controls"))
 totals=dict(cases=sum(v.get("cases_attempted",v.get("cases",0)) for v in counts.values()),
             backward_success=sum(v.get("backward_success",0) for v in counts.values()))
 passed=(same and len(all_steps)==5 and all(p["status"]=="PASS" for p in pipelines)
         and len(positive_reports)==len(pure_reports)==len(negative_controls)==5
         and totals==dict(cases=4984,backward_success=19936))
 report=dict(schema="heptatorch.retained2504.original4984.complete-qualification.v1",
  status="PASS_EXACT2504_ORIGINAL4984_NATIVE_PURE_NEGATIVE" if passed else "FAIL_EXACT2504_ORIGINAL4984_NATIVE_PURE_NEGATIVE",
  effective_image_functions=2504,source_sha256=SOURCE,native_sha256=NATIVE,pipelines=pipelines,processes=all_steps,
  totals=totals,counts=counts,positive_reports=positive_reports,pure_reports=pure_reports,negative_reports=negative_controls,
  inputs_before=identity(O/"inputs-before.json"),inputs_after=identity(O/"inputs-after.json"),entire_inputs_unchanged=same,
  original_math_owner_negative_predicates_changed=False,original_population_or_oracle_changed=False,
  actual_reference_recomputed=False,parent_qualification_transferred=False,qualified_other_images=False,
  separate_probe48_not_added_to_original4984=True,full_pytorch_rewrite_complete=False,
  raw_evidence_library_preservation="PENDING",historical2436_status_strings_are_literal_inherited_comparator_labels=True)
 dump(O/"report.json",report)
 print(json.dumps({k:report[k] for k in ("status","totals","entire_inputs_unchanged")}),flush=True)
 need(passed,"all original populations and raw failure evidence preserved")
if __name__=="__main__":main()

