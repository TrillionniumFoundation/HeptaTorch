#!/usr/bin/env python3
"""Actual source/admission mutation controls; no source profile, Torch, native or compiler is executed."""
import argparse,copy,hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
GUARD_SHA="fe57bae4491b1bf50b8e749500c9b66492f82edc3f661ad2996e25a968fb53dd"
def main(a):
 raw=(HERE/"admission.py").read_bytes()
 if hashlib.sha256(raw).hexdigest()!=GUARD_SHA:raise ValueError("whole admission bytes")
 g=types.ModuleType("postreader1257_source_controls");g.__file__=str(HERE/"admission.py");sys.modules[g.__name__]=g
 exec(compile(raw,g.__file__,"exec",dont_inherit=True,optimize=0),g.__dict__)
 g.need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and not sys.flags.optimize and Path.cwd()==g.ROOT,"actual isolated pure source-control process")
 out=a.output.absolute();g.need(not out.exists(),"fresh source controls");out.mkdir(parents=True)
 watched=g.Bound();watched.bind(Path(__file__).resolve(),a.expected_self_sha256)
 c,original=g.framework(watched.bind,a.expected_contract_sha256)
 report=g.evidence(watched.bind)
 process=json.loads(watched.bind(g.OLD/"actual-process.json",g.PROCESS_SHA))
 failed=json.loads(watched.bind(g.NATIVE/"physical-qualification.json",g.FAILURE_SHA))
 master=json.loads(watched.bind(g.OLD/"report.json",g.MASTER_SHA))
 diag=json.loads(watched.bind(g.DIAG/"report.json",g.DIAG_SHA))
 olda=json.loads(watched.bind(g.OLD/"actual-terminal-and-output.json",g.OLD_AUTHORITY_SHA))
 reader=watched.bind(HERE/"read_record.py",c["local_inputs"]["read_record.py"])
 tree=g.ast.parse(reader)
 calls=[n for n in g.ast.walk(tree)if isinstance(n,g.ast.Call)and isinstance(n.func,g.ast.Attribute)and isinstance(n.func.value,g.ast.Name)and n.func.value.id=="frozen"]
 g.need([g.ast.unparse(n)for n in calls if n.func.attr=="qualify"]==["frozen.qualify(report, frozen.ROOT, guard.BUILD, guard.BUILD_SHA, guard.NATIVE, inputs, False)"]
  and len(calls)==2 and {n.func.attr for n in calls}=={"Inputs","qualify"},
  "the one complete original qualify call with original serialized report")
 g.need(b"report=guard.evidence(watched.bind)"in reader and b"frozen=guard.original_module(original)"in reader
  and b"inputs=frozen.Inputs()"in reader and b"inputs.finish()"in reader
  and b"guard.encode(report)==watched.bind(guard.NATIVE/"in reader,"actual disk report, unchanged module and complete physical finish")
 g.need(not any(isinstance(n,g.ast.Call)and isinstance(n.func,g.ast.Attribute)and n.func.attr in("main","Popen","supervise","execute")
  for n in g.ast.walk(tree)),"new pure entry never calls native or Torch")
 rejected=[]
 def refuse(label,call):
  try:call()
  except (ValueError,AssertionError,KeyError,TypeError):rejected.append(label)
  else:raise AssertionError("accepted corrupt source/admission: "+label)
 def bad(x):
  if type(x)is bool:return not x
  if type(x)is int:return x+1
  if type(x)is str:return x+"-corrupt"
  if type(x)is list:return x+[None]
  if type(x)is dict:return dict(x,unknown=True)
  raise TypeError(type(x))
 for k,v in c.items():
  if k=="local_inputs":continue
  changed=copy.deepcopy(c);changed[k]=bad(v);refuse("contract-value-"+k,lambda x=changed:g.exact_contract(x))
  changed=copy.deepcopy(c);del changed[k];refuse("contract-missing-"+k,lambda x=changed:g.exact_contract(x))
 changed=copy.deepcopy(c);changed["unknown"]=True;refuse("contract-unknown-field",lambda:g.exact_contract(changed))
 changed=copy.deepcopy(c);changed["local_inputs"]["unknown.py"]="0"*64;refuse("contract-unknown-local",lambda:g.exact_contract(changed))
 for k in("schema","group","status","source_sha256","native_sha256","actual_build_sha256","runtime_source_contract_sha256",
  "cases","expected_cases","native_executed","Torch_executed","compiler_executed","all_inputs_unchanged","host_expected_values_computed",
  "original_reference_modified","allow_unverified_local","production_oracle_qualified","full_installation_provenance_verified",
  "frames","owner_reads","mapping_reads","checks"):
  changed=dict(report);changed[k]=bad(report[k]);refuse("actual-native-"+k,lambda x=changed:g.native_admission(x))
 changed=dict(report);changed["results"]=report["results"][:-1];refuse("actual-native-session-missing",lambda:g.native_admission(changed))
 changed=dict(report);changed["results"]=list(report["results"]);changed["results"][0]=dict(report["results"][0],status="FAIL")
 refuse("actual-native-session-failure",lambda:g.native_admission(changed))
 changed=dict(report);changed["failures"]=["actual"];refuse("actual-native-failures",lambda:g.native_admission(changed))
 for k in("argv","started","exit_code","timeout_seconds","stdout_EOF","stderr_EOF","forced_cleanup","cleanup_errors",
  "terminated_process_groups","running_descendants_after_cleanup","stdout_bytes","stdout_sha256","stderr_bytes","stderr_sha256"):
  changed=copy.deepcopy(process);changed[k]=bad(process[k]);refuse("actual-process-"+k,lambda x=changed:g.process_admission(x))
 for k in("state","exit_code","job_id","output_complete","output_durable","terminal_publication_confirmed","timed_out","cancelled","automatic_retry"):
  changed=copy.deepcopy(olda);terminal=g.unpack(changed["terminal"]);terminal[k]=bad(terminal[k])
  changed["terminal"]["content"][0]["text"]=json.dumps(terminal)
  refuse("actual-authority-"+k,lambda x=changed:g.authority(x,g.OLD_JOB,"failed",1))
 for k in("status","error"):
  changed=copy.deepcopy(failed);changed[k]=bad(changed[k]);refuse("original-pure-failure-"+k,lambda x=changed:g.failure_admission(x,master))
 for k in("status","runtime_command_started","new_cold_started","stage"):
  changed=copy.deepcopy(master);changed[k]=bad(changed[k]);refuse("original-master-"+k,lambda x=changed:g.failure_admission(failed,x))
 for k in("status","source_sha256","native_sha256","original_native_report_sha256","actual_native_cases","actual_native_sessions",
  "actual_autograd_cases","actual_protocol_controls","actual_allocation_recoveries","actual_tuple_identity_count","physical_inputs",
  "complete_original_report_canonical_bytes_equal","entire_original_session_observations_equal",
  "whole_original_native_report_other_fields_equal","source_input_transaction_read_function_executed","physical_inputs_unchanged",
  "actual_old_physical_replay_failed","old_failure_reclassified","full800_reexecuted","native_executed","Torch_executed","tuple_to_array_only_path"):
  changed=copy.deepcopy(diag);changed[k]=bad(changed[k]);refuse("diagnosis-"+k,lambda x=changed:g.diagnosis_admission(x))
 corrupt=out/"corruptions";corrupt.mkdir()
 for ordinal,(name,pin)in enumerate(c["local_inputs"].items()):
  payload=watched.bind(HERE/name,pin)+b"\n"
  path=corrupt/("%02d.bin"%ordinal);path.write_bytes(payload)
  refuse("whole-file-"+name,lambda q=path,pin=pin:g.Bound().bind(q,pin))
 g.need(len(rejected)==len(set(rejected))and len(rejected)>=60,"distinct actual refusal roles")
 watched.finish()
 (out/"inputs.json").write_bytes(g.encode(watched.files))
 result=dict(schema="heptatorch.logsoftmax1257.post-reader-source-controls.v1",
  status="PASS_FROZEN_QUALIFIER_SERIALIZED_POST_READBACK_SOURCE_ONLY",contract_sha256=a.expected_contract_sha256,
  reader_sha256=c["local_inputs"]["read_record.py"],original_run_sha256=g.RUN_SHA,
  original_native_report_sha256=g.REPORT_SHA,original_failed_controller_job_id=g.OLD_JOB,
  original_integrated_1800_gate_pass_claimed=False,original_failure_reclassified=False,
  whole_original_qualifier_unchanged=True,all_inputs_unchanged=True,physical_inputs=len(watched.files),
  native_executed=False,Torch_executed=False,compiler_executed=False,complete800_reexecuted=False,
  negative_controls=len(rejected),refusals=rejected,inputs_sha256=g.sha((out/"inputs.json").read_bytes()))
 (out/"report.json").write_bytes(g.encode(result))
 print(json.dumps(dict(status=result["status"],negative_controls=len(rejected),report_sha256=g.sha((out/"report.json").read_bytes())),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True)
 ap.add_argument("--expected-self-sha256",required=True);ap.add_argument("--expected-contract-sha256",required=True)
 raise SystemExit(main(ap.parse_args()))
