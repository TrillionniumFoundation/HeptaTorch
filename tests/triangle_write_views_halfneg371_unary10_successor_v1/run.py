#!/usr/bin/env python3
"""Run all371 original negation cases with explicit unary and dispatch-control successors on exact2350."""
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
 for name in ("repository","build-report","private-prefix","copied-manifest","original-failure","successor1-failure","output"):
  parser.add_argument("--"+name,type=Path,required=True)
 parser.add_argument("--build-repository",type=Path,required=True)
 args=parser.parse_args()
 base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
  "all original assertions with isolated host imports")
 repo,paired,prefix,manifest=(p.resolve(strict=True) for p in
  (args.repository,args.build_report,args.private_prefix,args.copied_manifest))
 builder=args.build_repository.resolve(strict=True)
 original_failure=args.original_failure.resolve(strict=True)
 successor1_failure=args.successor1_failure.resolve(strict=True)
 out=args.output.absolute()
 base.need(not out.exists() and all(not out.is_relative_to(p) and not p.is_relative_to(out)
  for p in (repo,builder,paired.parent,prefix)),"fresh outputs outside all complete inputs")
 out.mkdir(parents=True,exist_ok=False)
 for name in ("producers","derivations","processes"):(out/name).mkdir()
 binding_path=repo/"tests/current_runtime_original35/binding.py"
 fixed=base.module(base.read(binding_path,BINDING),binding_path,"halfneg371_original_input_custody")
 inputs=fixed.Inputs();stages=[]
 result=dict(schema="heptatorch.exact2350.halfneg371-unary-dispatch-successor.actual-suite.v1",status="FAIL_INCOMPLETE",
  source_sha256=image.SOURCE,native_sha256=image.IMAGE,accepted_parent_mode=image.MODE,
  original_cases=371,native_executed=False,Torch_executed=False,all35_qualified=False,
  default_runtime_promotion_qualified=False,full_pytorch_rewrite_complete=False,
  original_negation_numerical_owner_or_case_predicates_modified=False,
  protocol_control_contract_explicitly_versioned=True,original_failure_reclassified=False,previous_PASS_transferred=False)
 try:
  producers={}
  def producer(path,name,pin=None):
   path=Path(path).resolve(strict=True);raw=inputs.bind(path,pin)
   producers[str(path)]=base.identity(raw);copy=out/"producers"/name
   with copy.open("xb") as stream:stream.write(raw)
   base.need(inputs.bind(copy)==raw,"whole original producer snapshot")
  for name in ("entry.py","read.py","run.py","README.md","source-inverse.json","basis-sqrt2-entry.py","basis-sqrt2-read.py","basis-sqrt2-run.py","unary_reference.py","unary_controls.py"):
   producer(HERE/name,"halfneg371-"+name)
  producer(original_failure,"original-open-failure.json","989b5b23dea8bba53e3604337658596239602afde149853587f4f6c906740809")
  original_open=json.loads(inputs.bind(original_failure))
  base.need(original_open["status"]=="FAIL" and original_open["original_native_status"]=="FAIL"
   and original_open["original_native_failures"]==["case-369","case-370"]
   and original_open["native_executed"] is True and original_open["Torch_executed"] is True
   and original_open["source_sha256"]==image.SOURCE and original_open["native_sha256"]==image.IMAGE,
   "entire actual failed original371 gate remains frozen and is never relabeled")
  result["original_open_failure"]=dict(path=str(original_failure),**base.identity(inputs.bind(original_failure)))
  producer(successor1_failure,"sqrt2-successor-open-failure.json","91abdbba17dd1690f587bcf4908f8633bd11736442ec601a12efde14548d206f")
  successor1_open=json.loads(inputs.bind(successor1_failure))
  base.need(successor1_open["status"]=="FAIL" and successor1_open["original_native_status"]=="FAIL"
   and successor1_open["original_native_failures"]==["case-369","case-370"]
   and successor1_open["native_executed"] is True and successor1_open["Torch_executed"] is True
   and successor1_open["source_sha256"]==image.SOURCE and successor1_open["native_sha256"]==image.IMAGE,
   "entire actual sqrt2-successor failure remains frozen and is never relabeled")
  result["sqrt2_successor_open_failure"]=dict(path=str(successor1_failure),**base.identity(inputs.bind(successor1_failure)))
  producer(entry.IMAGE_PATH,"exact2350-image.py",entry.IMAGE_SHA)
  producer(image.BASE_PATH,"original2322-profile.py",image.BASE_SHA)
  for relative,pin in entry.PINS.items():producer(repo/relative,relative.replace("/","__"),pin)
  producer(binding_path,"original-binding.py",BINDING)
  process_path=repo/"tests/current_runtime_process.py"
  producer(process_path,"original-process.py",PROCESS)
  process=base.module(inputs.bind(process_path,PROCESS),process_path,"halfneg371_original_process")
  custodian=repo/"tests/rankn_float_copysign_v1/reference_environment.py"
  producer(custodian,"original-private-custodian.py",CUSTODIAN)
  inputs.bind(manifest)
  for relative in ("compatibility/upstream-lock.json","build/pytorch-install.json"):
   producer(repo/relative,relative.replace("/","__"))
  def run(label,argv,timeout):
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
   base.need(receipt["started"] is True and receipt["exit_code"]==0
    and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True and receipt["stderr_bytes"]==0
    and not receipt["forced_cleanup"] and not receipt.get("timed_out") and not receipt.get("execution_error")
    and not receipt.get("error") and not receipt["cleanup_errors"]
    and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"],
    "complete process exit and both EOFs: "+label)
  flags=[sys.executable,"-I","-S","-B"]
  checker=builder/"tools/current_runtime/triangle_write_with_views_v1/recheck.py"
  inputs.bind(checker,"cbbf0104cfa9f2474470d5b14d65e82d5c0fb3b382fe89c5ff5d3aa86708b905")
  recheck=flags+[checker,"--build-report",paired,"--source-sha256",image.SOURCE,"--native-sha256",image.IMAGE]
  before_path=out/"complete-build-before.json"
  run("complete-build-before",recheck+["--output",before_path],600)
  before=json.loads(inputs.bind(before_path));contract=image.validate(before,paired,inputs.bind)
  top=json.loads(inputs.bind(paired));build=Path(top["builds"]["native-first"]["path"]).resolve(strict=True)
  derivations={}
  for name,raw in entry.planned(repo).items():
   path=out/"derivations"/name
   with path.open("xb") as stream:stream.write(raw)
   producers[str(path)]=base.identity(inputs.bind(path))
   derivations[name]=dict(path=str(path),**base.identity(raw))
  config=dict(schema=image.CONFIG_SCHEMA,image_admission=image.KIND,original_repository=str(repo),
   build_directory=str(build),derivations_directory=str(out/"derivations"),producers=producers,
   executed_derivations=derivations,paired_build_report=dict(path=str(paired),**base.identity(inputs.bind(paired))),
   complete_build_recheck=dict(path=str(before_path),**base.identity(inputs.bind(before_path))))
  config_path=out/"config.json";save(config_path,config);inputs.bind(config_path)
  admission,profile,driver,evidence,native=entry.install(config_path)
  profile.admit_build(build,inputs.bind)
  old,inverse=profile.restore_800(inputs.bind(build/"runtime.hepta",image.SOURCE),inputs.bind)
  save(out/"complete800-source-inverse.json",inverse);inputs.bind(out/"complete800-source-inverse.json")
  build_sha=base.sha(inputs.bind(build/"build.json"))
  for key,value in dict(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",
   OPENBLAS_NUM_THREADS="1").items():os.environ[key]=value
  python=prefix/"bin/python3.12"
  def custody(phase):
   path=out/("private-"+phase+".json")
   run("private-"+phase,[python,"-I","-B",custodian,"--prefix",prefix,
    "--wheel",prefix/"pytorch-reference-wheel.whl","--copied-manifest",manifest,"--output",path],900)
   value=json.loads(inputs.bind(path))
   base.need(value["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
    and value["wheel_members"]==12567 and value["complete_wheel_member_bytes_and_modes_verified"] is True,
    "every complete private installed and official wheel member")
   return value
  with (prefix/"strict-oracle.lock").open("rb") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   private_before=custody("before")
   try:
    typed_reference=out/"typed-relu-reference"
    typed_execution=out/"processes/typed-relu-reference"
    run("typed-relu-reference",[python,"-B",repo/"tests/typed_relu/reference.py","--output",typed_reference],600)
    typed=driver.relu_controls.read_reference(repo,typed_reference,typed_execution,inputs)
    base.need(typed["report"]["cases"]==776 and len(typed["controls"])==4,
     "fresh complete776 actual typed ReLU reference and four unchanged control recipes")
    result["typed_relu_reference"]=typed["admission"]
    unary_reference=out/"unary-reference"
    unary_execution=out/"processes/unary-reference"
    run("unary-reference",[python,"-B",HERE/"unary_reference.py","--output",unary_reference],600)
    unary=driver.unary_controls.read_reference(unary_reference,unary_execution,inputs)
    base.need(unary["report"]["cases"]==10 and len(unary["controls"])==10,
     "fresh real Torch output for both original inputs and all five unary operations")
    result["unary_reference"]=unary["admission"]
    run("native371",flags+[HERE/"entry.py","--admission-config",config_path,
     "--build-directory",build,"--expected-build-sha256",build_sha,"--torch-python",python,
     "--typed-relu-reference-directory",typed_reference,"--typed-relu-reference-execution",typed_execution,
     "--unary-reference-directory",unary_reference,"--unary-reference-execution",unary_execution,
     "--output",out/"native"],3600)
   finally:
    private_after=custody("after")
    base.need(private_before==private_after,"entire private environment unchanged")
    result["private_environment"]=private_before;result["private_before_after_equal"]=True
  raw=inputs.bind(out/"native/report.json");actual=json.loads(raw)
  population=driver.qualify(actual,repo,build,build_sha,out/"native",inputs)
  base.need(population["cases"]==371 and population["native_sessions"]==371
   and population["actual_allocation_refusals"]==2 and population["protocol_controls"]==46
   and population["unary_control_successors"]["explicit_numerical_successors"]==10
   and population["unknown_suffix_controls"]==4 and population["original_failure_reclassified"] is False
   and population["physical_replay"] is True and population["native_executed_by_qualifier"] is False
   and population["Torch_executed_by_qualifier"] is False
   and population["host_expected_values_computed"] is False,"whole original Half negation bitwise,46 control and2 allocation population")
  run("independent-pure",flags+[HERE/"read.py","--admission-config",config_path,
   "--records",out/"native","--output",out/"pure"],3600)
  pure_raw=inputs.bind(out/"pure/report.json");pure=json.loads(pure_raw)
  base.need(pure["status"]=="PASS_COMPLETE_HALFNEG371_UNARY_DISPATCH_SUCCESSOR_RAW_REPLAY_ON_EXACT2350"
   and pure["original_qualifier_result"]==population and pure["all_original_files_and_modes_unchanged"] is True,
   "separate full original replay and whole physical evidence census")
  after_path=out/"complete-build-after.json"
  run("complete-build-after",recheck+["--output",after_path],600)
  after=json.loads(inputs.bind(after_path))
  base.need(before==after and image.validate(after,paired,inputs.bind)==contract,
   "every whole source product process and build input unchanged")
  base.need(inputs.recheck()==[],"every original bound input unchanged")
  result.update(status="PASS_EXACT2350_HALFNEG371_UNARY_DISPATCH_SUCCESSOR_AND_COMPLETE_PHYSICAL_REPLAY",
   counts=population,native_report=base.identity(raw),pure_report=base.identity(pure_raw),
   complete_files_read=pure["complete_files_read"],complete_file_bytes=pure["complete_file_bytes"],
   complete_captured_Owner_archives=pure["complete_captured_Owner_archives"],
   complete_captured_Owner_logical_bytes=pure["complete_captured_Owner_logical_bytes"],
   original800_complete_source_inverse=True,complete_build_before=base.identity(inputs.bind(before_path)),
   complete_build_after=base.identity(inputs.bind(after_path)),all_inputs_unchanged=True)
 except BaseException as error:
  result.update(status="FAIL",error=repr(error),traceback=traceback.format_exc())
 finally:
  original_report=out/"native/report.json"
  if original_report.exists():
   native_report=json.loads(inputs.bind(original_report))
   result.update(native_executed=native_report["native_executed"],Torch_executed=native_report["Torch_executed"],
    original_native_status=native_report["status"],original_native_failures=native_report.get("failures"),
    original_native_error=native_report.get("error"))
  try:base.need(inputs.recheck()==[],"all complete source and evidence inputs unchanged")
  except BaseException as error:result.update(status="FAIL",input_error=repr(error))
  result.update(stages=stages,inputs=inputs.records)
  save(out/"report.json",result)
 print(json.dumps({k:result.get(k) for k in ("status","native_executed","Torch_executed","counts",
  "complete_files_read","complete_captured_Owner_archives","error")}),flush=True)
 return 0 if result["status"]=="PASS_EXACT2350_HALFNEG371_UNARY_DISPATCH_SUCCESSOR_AND_COMPLETE_PHYSICAL_REPLAY" else 1
if __name__=="__main__":raise SystemExit(main())
