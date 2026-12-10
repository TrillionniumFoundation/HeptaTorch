#!/usr/bin/env python3
"""One bounded dependency on the unique1154 cold terminal, then unchanged actual Mish and pure replay."""
import argparse,hashlib,importlib.util,json,pathlib,subprocess,sys,time,traceback
HERE=pathlib.Path(__file__).resolve().parent
BASE=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=BASE/"HeptaTorch"
BINDING="e42ea32e9942a0c00c23df9bc04835760fc5679ddd2c97e9bf3e4fa86cbd46a6"
POOL=BASE/"native-activation-oracle-v1"
COLD=BASE/"integrated-prelu-public-handle1154/cold-v1"
SEALED=BASE/"integrated-prelu-public-handle1154/mish-source-v1"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--expected-cold-job-id",required=True)
 parser.add_argument("--output",required=True,type=pathlib.Path);args=parser.parse_args()
 raw=(HERE/"binding.py").read_bytes();need(sha(raw)==BINDING,"complete frozen qualification binding")
 spec=importlib.util.spec_from_file_location("mish1154_handle_unique_dependency_binding",HERE/"binding.py")
 p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile(raw,str(HERE/"binding.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 watched=p.admit();contract=json.loads(p.read(HERE/"source-contract.json"));processes=[]
 args.output.mkdir(parents=True,exist_ok=False);logs=args.output/"logs";logs.mkdir()
 def unchanged():need(all(p.read(path)==raw for path,raw in watched.items()),"all qualification inputs unchanged")
 def stage(name,argv,timeout):
  unchanged();command=[str(x) for x in argv];out=logs/(name+".stdout");err=logs/(name+".stderr")
  print(json.dumps(dict(stage=name,status="RUNNING",argv=command)),flush=True);started=time.monotonic()
  with out.open("xb") as stdout,err.open("xb") as stderr:
   child=subprocess.run(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=timeout,check=False)
  row=dict(name=name,argv=command,cwd=str(ROOT),exit_code=child.returncode,seconds=time.monotonic()-started,
   stdout_EOF=True,stderr_EOF=True,stdout_bytes=out.stat().st_size,stderr_bytes=err.stat().st_size,
   stdout_sha256=sha(out.read_bytes()),stderr_sha256=sha(err.read_bytes()),timed_out=False,timeout_seconds=timeout)
  processes.append(row);save(logs/(name+".process.json"),row);print(json.dumps(row,sort_keys=True),flush=True)
  need(child.returncode==0,"actual qualification/pure stage failed: "+name);unchanged()
 try:
  source=p.read(SEALED/"source-binding/report.json");source_report=json.loads(source)
  controls=p.read(SEALED/"source-controls.json");control_report=json.loads(controls)
  need(source_report["status"]=="PASS_QUALIFICATION_SOURCE_BINDING_ONLY"
   and source_report["candidate_source_sha256"]==p.SOURCE and source_report["candidate_functions"]==1154
   and source_report["qualification_contract_sha256"]==sha(p.read(HERE/"source-contract.json"))
   and source_report["whole_actual_to_original800_source_chain_verified"],"entire actual qualification source envelope")
  need(control_report["status"]=="PASS_QUALIFICATION_SOURCE_CONTROLS_ONLY" and
   control_report["source_refusals"]==18 and control_report["contract_refusals"]==9 and
   control_report["total_refusals"]==27 and control_report["all_inputs_unchanged"],"all unchanged complete source refusal gates")
  started=time.monotonic();print(json.dumps(dict(stage="waiting-unique1154-cold-terminal",job_id=args.expected_cold_job_id)),flush=True)
  terminal_path=COLD/"authoritative-terminal.json"
  while not terminal_path.exists():
   need(not(COLD/"failure.json").exists(),"unique cold failed; no old-image fallback and no automatic retry")
   need(time.monotonic()-started<21600,"bounded unique-cold dependency timeout")
   time.sleep(15)
  terminal_raw=p.read(terminal_path);terminal=json.loads(terminal_raw)
  need(terminal["job_id"]==args.expected_cold_job_id and terminal["state"]=="succeeded" and terminal["exit_code"]==0
   and terminal["output_complete"] and terminal["output_durable"] and not terminal["timed_out"] and
   not terminal["cancelled"] and terminal["terminal_publication_confirmed"] is True and terminal["log_synced"]=={"stdout":True,"stderr":True},"actual unique cold authoritative terminal")
  chain_raw=p.read(COLD/"chain.json");chain=json.loads(chain_raw)
  pair_raw=p.read(COLD/"two-cold/report.json");pair=json.loads(pair_raw)
  need(chain["status"]=="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY" and
   chain["functions"]==1154 and chain["source_sha256"]==p.SOURCE and chain["source_contract_sha256"]==p.CONTRACT
   and chain["project_sha256"]==p.PROJECT and chain["pair_report_sha256"]==sha(pair_raw)
   and pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and pair["source_sha256"]==p.SOURCE
   and pair["functions"]==1154 and pair["native_sha256"]==chain["native_sha256"]
   and len(pair["build_sha256"])==2 and pair["build_sha256"]==chain["build_sha256"],"one actual complete candidate/pair identity")
  save(args.output/"cold-dependency.json",dict(terminal_sha256=sha(terminal_raw),terminal=terminal,
   chain_sha256=sha(chain_raw),pair_report_sha256=sha(pair_raw),source_binding_report_sha256=sha(source),
   source_controls_report_sha256=sha(controls),source_sha256=p.SOURCE,native_sha256=pair["native_sha256"]))
  first=COLD/"two-cold/native-1";second=COLD/"two-cold/native-2"
  for directory,pin in zip((first,second),pair["build_sha256"]):need(sha(p.read(directory/"build.json"))==pin,"complete actual cold build receipt")
  actual=args.output/"strict2632";reader=args.output/"readback"
  stage("strict2632-lifecycle26-forward-resource",[POOL/"oracle/bin/python","-I","-B",HERE/"qualify_mish.py",
   "--build",first,"--second-build",second,"--expected-first-build-sha256",pair["build_sha256"][0],
   "--expected-second-build-sha256",pair["build_sha256"][1],
   "--expected-qualifier-sha256",contract["local_inputs"]["qualify_mish.py"],
   "--oracle-lock",POOL/"strict-oracle.lock","--output",actual],14400)
  native_raw=p.read(actual/"report.json");native=json.loads(native_raw)
  need(native["status"]=="PASS_STRICT_MATRIX_AND_LIFECYCLE_RESOURCE" and native["source_sha256"]==p.SOURCE
   and native["functions"]==1154 and native["native_sha256"]==pair["native_sha256"]
   and native["cases"]==2632 and native["first_backwards"]==1320 and native["lifecycle_cases"]==26
   and native["native_processes"]==167 and native["actual_forward_allocation_refusal"]["status"]==3,
   "entire fixed matrix/lifecycle/actual forward allocation refusal")
  stage("complete-pure-readback",[POOL/"python-base/bin/python3.12","-I","-S","-B",HERE/"read_mish_record.py",
   "--directory",actual,"--expected-report-sha256",sha(native_raw),"--output",reader],14400)
  pure_raw=p.read(reader/"report.json");pure=json.loads(pure_raw)
  need(pure["status"]=="PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY" and pure["source_sha256"]==p.SOURCE
   and pure["native_sha256"]==pair["native_sha256"] and pure["native_report_sha256"]==sha(native_raw)
   and pure["reader_sha256"]==contract["local_inputs"]["read_mish_record.py"]
   and pure["cases"]==2632 and pure["first_backwards"]==1320 and pure["native_processes"]==167
   and pure["all_original_requests_responses_and_owner_bytes_consumed"] and pure["lifecycle_resource_numerical_predicates_replayed"]
   and pure["complete_numerical_checks"]==native["numerical_checks"],"complete pure source/cold/native/Owner/reference numerical replay")
  unchanged()
  result=dict(status="PASS_FIXED2632_MISH_AND26_LIFECYCLE_RESOURCE_AND_COMPLETE_PURE_REPLAY",
   source_sha256=p.SOURCE,project_sha256=p.PROJECT,source_contract_sha256=p.CONTRACT,functions=1154,
   native_sha256=pair["native_sha256"],native_report_sha256=sha(native_raw),pure_report_sha256=sha(pure_raw),
   cases=2632,first_backwards=1320,lifecycle_cases=26,native_processes=167,
   frames=pure["frames"],physical_owner_files=pure["physical_owner_files"],physical_owner_bytes=pure["physical_owner_bytes"],
   processes=processes,original_numerical_predicates_unchanged=True,automatic_retry=False,
   all_original_requests_responses_and_owner_bytes_consumed=True,historical_qualification_transferred=False,
   full_pytorch_rewrite_complete=False)
  save(args.output/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(args.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,
   no_old_image_fallback=True,automatic_retry=False,partial_run_qualified=False));raise
if __name__=="__main__":main()
