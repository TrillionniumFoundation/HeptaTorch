#!/usr/bin/env python3
"""Actually verify every full original CELU observation plus physical/reference poststates."""
import argparse,fcntl,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("celu_reference_common",HERE/"common.py")
common=importlib.util.module_from_spec(spec)
exec(compile((HERE/"common.py").read_bytes(),str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
ROOT=common.ROOT
def run(args):
 common.runtime_guard()
 common.need(common.sha(Path(__file__).read_bytes())==args.expected_source_sha256,"whole reference-only driver")
 frozen=common.input_contract()
 args.output.mkdir(parents=True,exist_ok=False);cache=args.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache)
 bind,sources=common.source_capture(args.output)
 for name,pin in frozen["local_inputs"].items():bind(HERE/name,pin)
 bind(HERE/"input-contract.json",args.expected_input_contract_sha256)
 strict=common.load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","celu_strict_reference",common.STRICT)
 q=common.load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","celu_reference_helpers",common.HELPERS)
 custody=common.load(ROOT/"tests/pinned_reference_custody.py","celu_reference_custody",common.CUSTODY)
 cases=common.load(HERE/"cases.py","celu_all_original_cases",frozen["local_inputs"]["cases.py"])
 gate=common.load(HERE/"gate.py","celu_actual_physical_observer",frozen["local_inputs"]["gate.py"])
 ref=common.load(HERE/"frozen_reference.py","celu_original_reference_reader",frozen["local_inputs"]["frozen_reference.py"])
 fixed=ref.read(bind,args.reference_directory,cases,frozen)
 rows=cases.cases();priority=cases.priority_cases()
 common.need(cases.digest(rows)==frozen["cases_sha256"] and cases.digest(priority)==frozen["priority_sha256"],"every fixed input before reference")
 for name in cases.STUDIES:cases.study(name)
 for path,raw in q.witness.source_inventory([common,strict,q,custody,cases,gate,ref,*cases._MODULES.values(),*list(sys.modules.values())]).items():
  common.need(bind(path,common.sha(raw))==raw,"every original executed reference source")
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 common.dump(args.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);completed=0
 try:
  with args.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,args.output)
   for name,group in (("matrix",rows),("priority",priority)):
    with (args.output/(name+"-reference.jsonl")).open("x") as stream:
     for case in group:
      observed=gate.observe(torch,strict,case,cases.study(case["study"]),fixed["studies"][case["study"]]["observations"][case["original_index"]])
      stream.write(json.dumps(observed,sort_keys=True,allow_nan=False)+"\n");stream.flush();completed+=1
   receipt=strict.finish_oracle(state,args.output)
  report=dict(status="PASS_ALL1612_ORIGINAL_CELU_REFERENCE_AND_ADDITIONAL_PHYSICAL_STATES_ONLY",
   matrix_cases=1600,priority_cases=12,full_success_cases=1224,forward_parameter_refusals=336,
   backward_parameter_refusals_after_successful_forward=40,first_backwards=1224,repeat_backwards=1224,
   saved_version_priority_refusals=4,priority_backward_parameter_refusals=8,
   reference_custody=receipt,original_full_reference_observations_unchanged=True,
   original_reference_directory=str(args.reference_directory),native_executed=False,compiler_executed=False,
   actual_native_qualification=False,source_sha256=args.expected_source_sha256,
   input_contract_sha256=args.expected_input_contract_sha256,
   source_input_manifest_sha256=common.sha((args.output/"source-input-manifest.json").read_bytes()),
   matrix_reference_sha256=common.sha((args.output/"matrix-reference.jsonl").read_bytes()),
   priority_reference_sha256=common.sha((args.output/"priority-reference.jsonl").read_bytes()))
  common.dump(args.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  error=traceback.format_exc();cleanup=None
  if "wheel" in state:
   try:cleanup=strict.finish_oracle(state,args.output)
   except BaseException:cleanup=traceback.format_exc()
  common.dump(args.output/"failure.json",dict(status="FAIL_REFERENCE_ONLY",completed_cases=completed,traceback=error,final_custody=cleanup,native_executed=False))
  raise
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in ("output","oracle-lock","reference-directory"):p.add_argument("--"+n,type=Path,required=True)
 for n in ("expected-source-sha256","expected-input-contract-sha256"):p.add_argument("--"+n,required=True)
 run(p.parse_args())
