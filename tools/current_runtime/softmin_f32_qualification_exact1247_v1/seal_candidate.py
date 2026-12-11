#!/usr/bin/env python3
"""Seal fixed Softmin original1576/40/110 inputs after actual source controls and actual241f SOURCE."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def need(ok,message):
 if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def module(path,name,pin):
 raw=path.read_bytes();need(sha(raw)==pin,"complete module "+str(path))
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
 sys.modules[name]=value;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);return value
def authority(bind,terminal_path,output_path,terminal_sha,output_sha):
 terminal=json.loads(bind(terminal_path,terminal_sha));output=json.loads(bind(output_path,output_sha))
 need(terminal["job_id"]==output["job_id"]and terminal["state"]=="succeeded"and terminal["exit_code"]==0,
  "one actual successful source-control job")
 for name in("output_complete","output_durable","terminal_publication_confirmed"):
  need(terminal[name]is True,"complete actual "+name)
 need(terminal["timed_out"]is False and terminal["cancelled"]is False and
  terminal["log_errors"]=={"stdout":None,"stderr":None}and terminal["log_synced"]=={"stdout":True,"stderr":True}and
  terminal["log_truncated"]=={"stdout":False,"stderr":False},"full successful source-control authority")
 for role in("stdout","stderr"):
  row=output[role];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["size"]==row["next_offset"]==len(raw)and
   row["text"].encode()==raw and terminal["log_bytes"][role]=={"seen":len(raw),"stored":len(raw)},
   "complete actual raw source-control "+role)
 need(output["stderr"]["size"]==0,"source-control stderr empty")
 rows=[]
 for line in output["stdout"]["text"].splitlines():
  try:value=json.loads(line)
  except ValueError:continue
  if type(value)is dict and value.get("status")=="PASS_COMPLETE_ORIGINAL_REFERENCES_WHOLE_SOURCE_INVERSES_AND_OBSERVER_REFUSALS_ONLY":
   rows.append(value)
 need(len(rows)==1,"one actual emitted source-control result")
 return terminal,rows[0]
def run(args):
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
  not sys.flags.optimize and"torch"not in sys.modules and Path.cwd().resolve()==ROOT,"pure isolated source sealer")
 need(sha(Path(__file__).read_bytes())==args.expected_sealer_sha256,"externally pinned whole sealer")
 args.output.mkdir(parents=True,exist_ok=False);sys.pycache_prefix=str(args.output/"NO_BYTECODE_CACHE")
 common=module(HERE/"common.py","softmin_seal_common","555cd3bfce60f885b751c67f6e47582743e1b4f2f462b3de0f5edf1923c20bb0")
 bind,inputs=common.source_capture(args.output)
 protocol=module(HERE/"source_protocol.py","softmin_seal_protocol",args.expected_protocol_sha256)
 actual=set()
 for p in HERE.rglob("*"):
  need(not p.is_symlink(),"no source symlinks")
  if p.is_file():actual.add(p.relative_to(HERE).as_posix())
  else:need(p.is_dir(),"no special source member")
 need(actual==protocol.REQUIRED,"all and only full unsealed qualification files")
 local={name:sha(bind(HERE/name))for name in sorted(protocol.REQUIRED)}
 need(local["seal_candidate.py"]==args.expected_sealer_sha256 and
  local["source_protocol.py"]==args.expected_protocol_sha256,"whole local sealer/protocol identities")
 controls=module(HERE/"source_controls.py","softmin_seal_source_controls",local["source_controls.py"])
 controls.verify_derivation()
 control_report=json.loads(bind(args.source_controls_report,args.expected_source_controls_report_sha256))
 terminal,emitted=authority(bind,args.source_controls_terminal,args.source_controls_output,
  args.expected_source_controls_terminal_sha256,args.expected_source_controls_output_sha256)
 need(control_report["schema"]=="heptatorch.softmin1247.native-observer-source-controls.v1"and
  control_report["status"]=="PASS_COMPLETE_ORIGINAL_REFERENCES_WHOLE_SOURCE_INVERSES_AND_OBSERVER_REFUSALS_ONLY"and
  (control_report["main_cases"],control_report["saved_cases"],control_report["lifecycle_cases"])==(1576,40,110)and
  control_report["checker_sha256"]==local["source_controls.py"]and
  control_report["Torch_executed"]is control_report["native_executed"]is control_report["numerical_qualification"]is False and
  control_report["complete_original_references_re_read"]is control_report["whole_case_loops_retained"]is
  control_report["complete_reference_custody_and_authorities_verified"]is control_report["all_inputs_unchanged"]is True,
  "actual complete original source controls, never numerical qualification")
 need(emitted=={key:control_report[key]for key in("status","main_cases","saved_cases","lifecycle_cases",
  "positive_controls","actual_refusals","source_inputs")},"actual emitted source-control report equals frozen report")
 need(len(control_report["refused"])==len(set(control_report["refused"]))==control_report["actual_refusals"]and
  len(control_report["positive"])==len(set(control_report["positive"]))==control_report["positive_controls"],
  "all actual distinct observer/control results")
 control_inputs=json.loads(bind(args.source_controls_report.parent/"source-input-manifest.json",
  control_report["source_input_manifest_sha256"]))
 need(len(control_inputs)==control_report["source_inputs"],"entire source-control input map")
 for spelling,row in control_inputs.items():
  raw=bind(Path(spelling),row["sha256"])
  need(len(raw)==row["bytes"]and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],"entire actual control input bytes/mode")
 for name,pin in local.items():need(control_inputs[str(HERE/name)]["sha256"]==pin,"all sealed files in actual source controls")
 bridge=args.bridge.resolve(strict=True)
 need(bridge.parent==ROOT/"tools/current_runtime"and
  re.fullmatch("softmax_exact1247_source_protocol_bridge_v[1-9][0-9]*",bridge.name)is not None,
  "one explicit independent actual-source bridge")
 bind(bridge/"source-contract.json",args.expected_bridge_contract_sha256)
 project=module(bridge/"project.py","softmin_seal_actual_source_bridge",args.expected_bridge_project_sha256)
 for path,body in project.verify_inputs().items():
  need(bind(path,sha(body))==body,"full actual bridge/candidate source closure")
 candidate=bind(args.source,protocol.SOURCE)
 original,source_proof=project.verify_source(candidate,bind)
 need(type(original)is bytes and source_proof["whole_actual_to_original800_source_chain_verified"]is True and
  source_proof["native_execution_performed"]is False and source_proof["native_qualification_transferred"]is False,
  "complete original800 inverse and explicitly bound absence of transferred native qualification")
 original_dir=ROOT/"tools/current_runtime/softmin_f32"
 reference_contract=json.loads(bind(original_dir/"reference-input-contract.json",protocol.REFERENCE))
 for name,pin in reference_contract["local_inputs"].items():bind(original_dir/name,pin)
 cases=module(original_dir/"reference_cases.py","softmin_seal_original_cases",reference_contract["local_inputs"]["reference_cases.py"])
 frozen=module(HERE/"frozen_reference.py","softmin_seal_frozen_references",local["frozen_reference.py"])
 fixed=frozen.read(bind,cases)
 for path,pin in common.FIXED.items():bind(ROOT/path,pin)
 contract=dict(schema="heptatorch.softmin1247.native-and-pure-inputs.v1",
  candidate_source_sha256=protocol.SOURCE,candidate_project_sha256=protocol.PROJECT,
  candidate_source_contract_sha256=protocol.CONTRACT,candidate_functions=1247,
  native_sha256=None,external_native_sha256_required=True,bridge_directory=bridge.name,
  bridge_project_sha256=args.expected_bridge_project_sha256,bridge_contract_sha256=args.expected_bridge_contract_sha256,
  local_inputs=local,shared_sources=common.FIXED,reference_contract_sha256=protocol.REFERENCE,
  cases_sha256=cases.digest(cases.specifications()),lifecycle_sha256=cases.digest(cases.lifecycle_specifications()),
  alias_specifications_sha256=cases.digest([row["specification"]for row in fixed["aliases"]]),
  scope=protocol.SCOPE,native_executed=False,qualification_of_other_candidates_transferred=False)
 protocol.verify(contract,lambda name:bind(HERE/name),common.FIXED);protocol.verify_cases(contract,cases,fixed["aliases"])
 for spelling,row in inputs.items():
  raw=Path(spelling).read_bytes()
  need(sha(raw)==row["sha256"]and len(raw)==row["bytes"]and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],
   "all complete source/reference/control/bridge bytes and modes unchanged")
 need(not Path(sys.pycache_prefix).exists()and"torch"not in sys.modules,"no bytecode cache or Torch")
 contract_raw=(json.dumps(contract,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with(HERE/"source-contract.json").open("xb")as stream:stream.write(contract_raw)
 (HERE/"source-contract.json").chmod(0o444)
 common.dump(args.output/"source-proof.json",source_proof)
 common.dump(args.output/"source-input-manifest.json",inputs)
 result=dict(schema="heptatorch.softmin1247.native-observer-source-seal.v1",
  status="PASS_COMPLETE_SOURCE_REFERENCES_ACTUAL_CONTROLS_AND_FULL800_ONLY",
  source_sha256=protocol.SOURCE,functions=1247,candidate_project_sha256=protocol.PROJECT,
  candidate_source_contract_sha256=protocol.CONTRACT,source_contract_sha256=sha(contract_raw),
  original800_sha256=sha(original),source_proof_sha256=sha((args.output/"source-proof.json").read_bytes()),
  source_inputs=len(inputs),source_input_manifest_sha256=sha((args.output/"source-input-manifest.json").read_bytes()),
  source_controls_job_id=terminal["job_id"],source_controls_report_sha256=args.expected_source_controls_report_sha256,
  source_controls_terminal_sha256=args.expected_source_controls_terminal_sha256,
  source_controls_output_sha256=args.expected_source_controls_output_sha256,
  source_controls_refusals=control_report["actual_refusals"],scope=contract["scope"],
  all_original_reference_objects_unchanged=True,all_complete_inputs_unchanged=True,
  native_executed=False,Torch_executed=False,native_qualification_transferred=False)
 common.dump(args.output/"report.json",result)
 print(json.dumps({key:result[key]for key in("status","source_sha256","functions","source_contract_sha256","source_inputs")},sort_keys=True),flush=True)
 return result
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 for name in("source","bridge","source-controls-report","source-controls-terminal","source-controls-output","output"):
  p.add_argument("--"+name,type=lambda x:Path(x).absolute(),required=True)
 for name in("expected-sealer-sha256","expected-protocol-sha256","expected-bridge-project-sha256",
  "expected-bridge-contract-sha256","expected-source-controls-report-sha256",
  "expected-source-controls-terminal-sha256","expected-source-controls-output-sha256"):
  p.add_argument("--"+name,required=True)
 run(p.parse_args())
