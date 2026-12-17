#!/usr/bin/env python3
"""Run all2514 original arithmetic recipes with the explicit current65535 control contract."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry
base,image=entry.base,entry.image
PROCESS="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
BINDING="29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a"
CUSTODIAN="04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
def save(path,value):
 with Path(path).open("xb") as stream:stream.write(image.json_bytes(value))
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in ("repository","build-report","private-prefix","reference-cohort","output"):
  parser.add_argument("--"+name,type=Path,required=True)
 parser.add_argument("--complete-build-recheck",type=Path,required=True)
 args=parser.parse_args()
 base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
  "all original assertions with isolated host imports")
 repo,paired,prefix,cohort_path=(p.resolve(strict=True) for p in
  (args.repository,args.build_report,args.private_prefix,args.reference_cohort))
 builder=args.complete_build_recheck.resolve(strict=True).parent
 entry.verify_successor.verify()
 out=args.output.absolute()
 base.need(not out.exists() and all(not out.is_relative_to(p) and not p.is_relative_to(out)
  for p in (repo,builder,paired.parent,prefix)),"fresh outputs outside all complete inputs")
 out.mkdir(parents=True,exist_ok=False)
 for name in ("producers","derivations","processes","native","pure","references"):(out/name).mkdir()
 binding_path=repo/"tests/current_runtime_original35/binding.py"
 fixed=base.module(base.read(binding_path,BINDING),binding_path,"half2514_original_input_custody")
 inputs=fixed.Inputs();stages=[]
 result=dict(schema="heptatorch.exact2662.original-half2514.actual-suite.v1",status="FAIL_INCOMPLETE",
  source_sha256=image.SOURCE,native_sha256=image.IMAGE,accepted_parent_mode=image.MODE,
  original_cases=2514,original_family_counts=dict(entry.FAMILIES),native_executed=False,Torch_executed=False,all35_qualified=False,
  default_runtime_promotion_qualified=False,full_pytorch_rewrite_complete=False,
  original_numerical_owner_error_or_case_predicates_modified=False,previous_PASS_transferred=False,
  versioned_unknown_opcode=65535,historical_unknown_opcode=125,
  versioned_unknown_request_sites=dict(entry.UNKNOWN_SITES),
  historical_unknown125_executed_in_this_qualification=False,
  old_original125_contract_PASS_claimed=False,failures=[],family_results={})
 try:
  producers={}
  def producer(path,name,pin=None):
   path=Path(path).resolve(strict=True);raw=inputs.bind(path,pin)
   producers[str(path)]=base.identity(raw);copy=out/"producers"/name
   with copy.open("xb") as stream:stream.write(raw)
   base.need(inputs.bind(copy)==raw,"whole original producer snapshot")
  for name in ("entry.py","read.py","run.py","README.md","source-inverse.json","basis-bf16-entry.py","basis-bf16-read.py","basis-bf16-run.py","basis-common2019-derive.py","shared_reference.py","build_read.py",
   "verify_successor.py","successor-inverse.json","basis-original-gate.json.gz","SUCCESSOR.md"):
   producer(HERE/name,"half2514-"+name)
  producer(entry.IMAGE_PATH,"exact2662-image.py",entry.IMAGE_SHA)
  producer(image.BASE_PATH,"original2322-profile.py",image.BASE_SHA)
  for image_path in sorted(entry.IMAGE_PATH.parent.iterdir()):
   if image_path.is_file() and image_path not in (entry.IMAGE_PATH,image.BASE_PATH):
    producer(image_path,"common2662-image-"+image_path.name)
  for relative,pin in entry.PINS.items():producer(repo/relative,relative.replace("/","__"),pin)
  producer(binding_path,"original-binding.py",BINDING)
  process_path=repo/"tests/current_runtime_process.py"
  producer(process_path,"original-process.py",PROCESS)
  process=base.module(inputs.bind(process_path,PROCESS),process_path,"half2514_original_process")
  shared=base.load(HERE/"shared_reference.py","half2514_actual_shared_reference")
  cohort=shared.bind_actual(cohort_path,repo,prefix,inputs)
  inputs.bind(args.complete_build_recheck.resolve(strict=True))
  for relative in ("compatibility/upstream-lock.json","build/pytorch-install.json"):
   producer(repo/relative,relative.replace("/","__"))
  def run(label,argv,timeout,allow_failure=False):
   directory=out/"processes"/label;directory.mkdir()
   argv=[str(x) for x in argv];save(directory/"request.json",dict(argv=argv,cwd=str(repo),timeout_seconds=timeout))
   receipt=process.execute(argv,directory,timeout,cwd=repo)
   save(directory/"process.json",receipt);stages.append(dict(stage=label,receipt=receipt))
   base.need(json.loads(inputs.bind(directory/"runner.json"))==receipt
    and json.loads(inputs.bind(directory/"process.json"))==receipt,"entire original process receipts")
   inputs.bind(directory/"request.json")
   for channel in ("stdout","stderr"):
    raw=inputs.bind(directory/("runner."+channel),receipt[channel+"_sha256"])
    base.need(len(raw)==receipt[channel+"_bytes"],"whole actual process streams")
   base.need(receipt["started"] is True and (allow_failure or receipt["exit_code"]==0)
    and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True and receipt["stderr_bytes"]==0
    and not receipt["forced_cleanup"] and not receipt.get("timed_out") and not receipt.get("execution_error")
    and not receipt.get("error") and not receipt["cleanup_errors"]
    and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"],
    "complete process exit and both EOFs: "+label)
   return receipt
  flags=[sys.executable,"-I","-S","-B"]
  checker=HERE/"build_read.py"
  inputs.bind(checker)
  recheck=flags+[checker]
  before_path=out/"complete-build-before.json"
  run("complete-build-before",recheck+["--output",before_path],1800)
  before=json.loads(inputs.bind(before_path));contract=image.validate(before,paired,inputs.bind)
  top=json.loads(inputs.bind(paired));build=Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
  derivations={}
  for name,raw in entry.planned(repo).items():
   path=out/"derivations"/name
   with path.open("xb") as stream:stream.write(raw)
   producers[str(path)]=base.identity(inputs.bind(path))
   derivations[name]=dict(path=str(path),**base.identity(raw))
  references={family:dict(directory=cohort["cohorts"][family]["reference"],
   execution=cohort["cohorts"][family]["execution"]) for family in entry.ORDER}
  config=dict(schema=image.CONFIG_SCHEMA,image_admission=image.KIND,original_repository=str(repo),
   original_arithmetic_references=references,
   build_directory=str(build),derivations_directory=str(out/"derivations"),producers=producers,
   executed_derivations=derivations,paired_build_report=dict(path=str(paired),**base.identity(inputs.bind(paired))),
   complete_build_recheck=dict(path=str(before_path),**base.identity(inputs.bind(before_path))))
  config_path=out/"config.json";save(config_path,config);inputs.bind(config_path)
  admission,profile,driver,evidence,native=entry.install(config_path,"half_div")
  profile.admit_build(build,inputs.bind)
  old,inverse=profile.restore_800(inputs.bind(build/"runtime.hepta",image.SOURCE),inputs.bind)
  save(out/"complete800-source-inverse.json",inverse);inputs.bind(out/"complete800-source-inverse.json")
  build_sha=base.sha(inputs.bind(build/"build.json"))
  for key,value in dict(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",
   OPENBLAS_NUM_THREADS="1").items():os.environ[key]=value
  python=prefix/"bin/python3.12"
  def custody(phase):
   path=out/("private-"+phase+".json")
   value=shared.custody(cohort,inputs)
   save(path,value);inputs.bind(path)
   base.need(value["status"]=="PASS_COMPLETE_FIXED_PRIVATE17481_AND_OFFICIAL_WHEEL12567"
    and value["official_member_count"]==12567 and value["environment"]["files"]==17481,
    "every complete original actual private installed and independent official ZIP member")
   return value
  with (prefix/"strict-oracle.lock").open("rb") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   private_before=custody("before")
   try:
    fixed_references={}
    for family in entry.ORDER:
     reference_path=repo/"tests"/family/"reference.py"
     inputs.bind(reference_path,entry.PINS["tests/"+family+"/reference.py"])
     base.need(cohort["cohorts"][family]["repository"]==str(repo),"unchanged actual shared arithmetic producer root")
     original_path=repo/"tests"/family/"run.py"
     reader=base.module(base.read(original_path,entry.PINS["tests/"+family+"/run.py"]),
      original_path,"half2514_actual_original_reference_"+family,dict(__package__=family))
     fixed_references[family]=reader.read_reference(Path(references[family]["directory"]),
      Path(references[family]["execution"]),inputs)
     base.need(fixed_references[family]["report"]["cases"]==entry.FAMILIES[family],
      "complete unchanged actual shared arithmetic reference population")
    result.update(Torch_executed=False,fresh_Torch_execution=False,reference_collection_executed_in_this_suite=False,
     complete_bound_actual_reference_cases=sum(entry.FAMILIES.values()),shared_actual_cohort=base.identity(inputs.bind(cohort_path)),
     original_actual_reference_sha256={family:value["report_sha256"] for family,value in fixed_references.items()})
    for family in entry.ORDER:
     argv=flags+[HERE/"entry.py","--admission-config",config_path,"--family",family,
      "--build-directory",build,"--expected-build-sha256",build_sha,"--torch-python",python,
      "--reference-directory",references[family]["directory"],
      "--reference-execution",references[family]["execution"],"--output",out/"native"/family]
     if family in ("half_mul","half_addsub"):
      argv+=["--half-div-reference-directory",references["half_div"]["directory"],
       "--half-div-reference-execution",references["half_div"]["execution"]]
     if family=="half_mul":
      argv+=["--addsub-reference-directory",references["half_addsub"]["directory"],
       "--addsub-reference-execution",references["half_addsub"]["execution"]]
     receipt=run("native-"+family,argv,7200,allow_failure=True)
     actual=json.loads(inputs.bind(out/"native"/family/"report.json"))
     base.need(actual["group"]==family and actual["cases"]==entry.FAMILIES[family],
      "whole original selected native population retained")
     result["family_results"][family]=dict(native_exit_code=receipt["exit_code"],
      native_status=actual["status"],native_failures=actual.get("failures"),
      native_error=actual.get("error"),original_native_report=base.identity(inputs.bind(out/"native"/family/"report.json")))
     if receipt["exit_code"]!=0 or actual["status"]!="PASS":
      result["failures"].append(dict(family=family,stage="original-native-and-physical-qualify",
       exit_code=receipt["exit_code"],status=actual["status"],failures=actual.get("failures"),
       error=actual.get("error")))
   finally:
    private_after=custody("after")
    base.need(private_before==private_after,"entire private environment unchanged")
    result["private_environment"]=private_before;result["private_before_after_equal"]=True
  populations,pure_reports={},{}
  for family in entry.ORDER:
   row=result["family_results"][family]
   if row["native_exit_code"]!=0 or row["native_status"]!="PASS":continue
   unused,family_profile,driver,evidence,native=entry.install(config_path,family)
   records=out/"native"/family;raw=inputs.bind(records/"report.json");actual=json.loads(raw)
   try:
    population=driver.qualify(actual,repo,build,build_sha,records,inputs)
    base.need(population["cases"]==entry.FAMILIES[family]
     and population["native_sessions"]==entry.FAMILIES[family]
     and population["physical_replay"] is True and population["native_executed_by_qualifier"] is False
     and population["Torch_executed_by_qualifier"] is False
     and population["host_expected_values_computed"] is False,"whole original arithmetic population and predicates")
    row["original_qualifier_result"]=population;populations[family]=population
    receipt=run("independent-pure-"+family,flags+[HERE/"read.py","--admission-config",config_path,
     "--family",family,"--records",records,"--output",out/"pure"/family],7200,allow_failure=True)
    pure_raw=inputs.bind(out/"pure"/family/"report.json");pure=json.loads(pure_raw)
    row.update(pure_exit_code=receipt["exit_code"],pure_status=pure["status"],
     independent_pure_report=base.identity(pure_raw))
    base.need(receipt["exit_code"]==0
     and pure["status"]=="PASS_COMPLETE_ORIGINAL_HALF2514_RAW_NUMERICAL_OWNER_REPLAY_ON_EXACT2662"
     and pure["original_qualifier_result"]==population and pure["all_original_files_and_modes_unchanged"] is True,
     "separate full original replay and whole physical evidence census")
    pure_reports[family]=pure
   except BaseException as error:
    failure=dict(family=family,stage="complete-independent-physical-replay",
     error=repr(error),traceback=traceback.format_exc())
    result["failures"].append(failure);row["replay_failure"]=failure
  after_path=out/"complete-build-after.json"
  run("complete-build-after",recheck+["--output",after_path],1800)
  after=json.loads(inputs.bind(after_path))
  base.need(before==after and image.validate(after,paired,inputs.bind)==contract,
   "every whole source product process and build input unchanged")
  base.need(inputs.recheck()==[],"every original bound input unchanged")
  base.need(not result["failures"] and set(populations)==set(entry.FAMILIES)
   and set(pure_reports)==set(entry.FAMILIES),"all2514 original arithmetic cases and complete replay passed")
  reference_inventory=pure_reports["half_div"]["complete_reference_file_inventory"]
  base.need(all(value["complete_reference_file_inventory"]==reference_inventory for value in pure_reports.values()),
   "all three independent readers bind exactly the same complete actual shared reference population")
  reference_files=sum(len(rows) for rows in reference_inventory.values())
  reference_bytes=sum(row["bytes"] for rows in reference_inventory.values() for row in rows.values())
  result.update(status="PASS_EXACT2662_ORIGINAL_HALF2514_AND_COMPLETE_PHYSICAL_REPLAY",
   counts=dict(cases=sum(row["cases"] for row in populations.values()),
    native_sessions=sum(row["native_sessions"] for row in populations.values()),
    frames=sum(row["frames"] for row in populations.values()),
    assertions=sum(row["assertions"] for row in populations.values()),
    owner_snapshots=sum(row["owner_snapshots"] for row in populations.values()),
    bitwise_elements=sum(row["bitwise_elements"] for row in populations.values())),
   original_family_qualifications=populations,
   complete_files_read=sum(value["complete_native_files_rechecked"] for value in pure_reports.values())+reference_files,
   complete_file_bytes=sum(sum(row["bytes"] for row in value["complete_native_file_inventory"].values())
    for value in pure_reports.values())+reference_bytes,
   complete_shared_reference_files=reference_files,complete_shared_reference_bytes=reference_bytes,
   complete_captured_Owner_archives=sum(value["complete_captured_Owner_archives"] for value in pure_reports.values()),
   complete_captured_Owner_logical_bytes=sum(value["complete_captured_Owner_logical_bytes"] for value in pure_reports.values()),
   original800_complete_source_inverse=True,complete_build_before=base.identity(inputs.bind(before_path)),
   complete_build_after=base.identity(inputs.bind(after_path)),all_inputs_unchanged=True)
 except BaseException as error:
  result.update(status="FAIL",error=repr(error),traceback=traceback.format_exc())
 finally:
  native_reports={}
  for family in entry.ORDER:
   original_report=out/"native"/family/"report.json"
   if original_report.exists():
    native_report=json.loads(inputs.bind(original_report))
    native_reports[family]=dict(status=native_report["status"],native_executed=native_report["native_executed"],
     Torch_executed=native_report["Torch_executed"],failures=native_report.get("failures"),
     error=native_report.get("error"),completed_native_cases=len(native_report.get("results",[])),
     original_report=base.identity(inputs.bind(original_report)))
  result["native_executed"]=any(row["native_executed"] for row in native_reports.values())
  result["Torch_executed"]=result["Torch_executed"] or any(row["Torch_executed"] for row in native_reports.values())
  result["original_native_reports"]=native_reports
  try:base.need(inputs.recheck()==[],"all complete source and evidence inputs unchanged")
  except BaseException as error:result.update(status="FAIL",input_error=repr(error))
  result.update(stages=stages,inputs=inputs.records)
  save(out/"report.json",result)
 print(json.dumps({k:result.get(k) for k in ("status","native_executed","Torch_executed","counts",
  "complete_files_read","complete_captured_Owner_archives","error")}),flush=True)
 return 0 if result["status"]=="PASS_EXACT2662_ORIGINAL_HALF2514_AND_COMPLETE_PHYSICAL_REPLAY" else 1
if __name__=="__main__":raise SystemExit(main())
