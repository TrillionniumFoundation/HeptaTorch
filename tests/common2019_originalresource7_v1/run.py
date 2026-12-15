#!/usr/bin/env python3
"""Execute every original resource7 predicate on the exact fully bound common2019 image."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types
HERE=Path(__file__).resolve().parent
SOURCE_VERIFIER_SHA="bcfd30c598e6e328b595c93047ffab6c989720a3fd9417c5027a0eaad9223724"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,value):
    with Path(path).open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name,pin=None,bind=None):
    raw=bind(path,pin) if bind else Path(path).read_bytes()
    need(pin is None or sha(raw)==pin,"exact isolated producer")
    mod=types.ModuleType(name);mod.__file__=str(path);sys.modules[name]=mod
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),mod.__dict__)
    return mod
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--build-directory",type=Path,required=True)
    parser.add_argument("--expected-build-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "isolated unoptimized original predicates")
    repository=args.repository.resolve();build=args.build_directory.resolve()
    need(repository==HERE.parents[1],"explicit independent fixed original repository")
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.common2019.originalresource7.qualification.v1",status="FAIL_INCOMPLETE",
                native_executed=False,Torch_executed=False,compiler_executed=False,
                old_PASS_transferred=False,full_project_status="HOLD",full_pytorch_rewrite_complete=False)
    inputs=None;code=1
    try:
        source=load(HERE/"source.py","resource7_frozen_producer_source",SOURCE_VERIFIER_SHA)
        inputs=source.Inputs()
        source_proof=source.verify(inputs,repository)
        save(out/"producer-source-proof.json",source_proof)
        admission=load(HERE/"admission.py","resource7_full2019_admission",bind=inputs.bind)
        process=load(repository/"tests/current_runtime_process.py","resource7_exact_original_process",bind=inputs.bind)
        command=[sys.executable,"-I","-S","-B",str(HERE/"qualify.py"),
                 "--repository",str(repository),"--build-directory",str(build),
                 "--expected-build-sha256",args.expected_build_sha256,"--output",str(out/"original")]
        save(out/"request.json",dict(argv=command,timeout_seconds=5400))
        (out/"process").mkdir(exist_ok=False)
        receipt=process.execute(command,out/"process",5400,cwd=repository,mirror_stderr=True)
        save(out/"process-receipt.json",receipt)
        actual_path=out/"original/report.json"
        if actual_path.exists():
            actual_raw=inputs.bind(actual_path);actual=json.loads(actual_raw)
            report["native_executed"]=actual.get("native_executed")
            report["original_report_sha256"]=sha(actual_raw)
        else:
            actual=None
        need(receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and not receipt["stderr_bytes"] and not receipt.get("timed_out") and not receipt.get("forced_cleanup")
             and not receipt.get("execution_error") and not receipt.get("error")
             and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup"),
             "complete actual original resource supervisor exit and EOF")
        need(actual is not None,"complete original actual report")
        gate=load(HERE/"fixture_gate.py","resource7_entire_original_final_qualifier",bind=inputs.bind)
        gate.ROOT=repository;gate.CURRENT_SOURCE=build/"runtime.hepta"
        gate.RESOURCE_SOURCE_PATHS=admission.paths_module(inputs.bind)
        population=gate.qualify_resource7(actual,args.expected_build_sha256,out/"original",inputs)
        need(population["cases"]==7 and population["native_sessions"]==7
             and population["worker_sessions"]==3 and population["allocation_controls"]==3,"entire original population")
        domains=[]
        for suite in ("r4","backward","r3"):
            proof=json.loads(inputs.bind(out/"original"/suite/"adaptation/source-bindings.json"))
            observations=proof["owner_route_observations"]
            need(observations and proof["original_full_owner_called_before_each_route_check"] is True,
                 "actual complete original Owner and additional source-route domain both executed")
            need(all(row["original_full_owner_verified_first"] is True and row["original_snapshot_mutated"] is False
                     and set(row["graph_operations"]) <= {0,3,44} and set(row["dtypes"]) <= {0,1,2,3}
                     and all(0<=rank<=4 for rank in row["ranks"]) for row in observations),"every observed finite route")
            need(len(proof["complete_current_build_records"])==2,"both original worker admission sites retain full bindings")
            domains.append(dict(suite=suite,original_owner_observations=len(observations),
                                all_original_owner_predicates_first=True,current_source_domain_satisfied=True))
        before_path=out/"original/complete-current-build-bindings/binding-00.json"
        before=json.loads(inputs.bind(before_path))
        bridge=load(HERE/"complete_build.py","resource7_full2019_after_reader",admission.BRIDGE_SHA,inputs.bind)
        after=bridge.admit(build,args.expected_build_sha256,inputs.bind)
        save(out/"complete-build-after.json",after)
        need(before==after,"entire117 native artifacts and all actual source ancestors unchanged after all seven cases")
        checked=inputs.recheck()
        report.update(status="PASS_FULL_ORIGINAL_RESOURCE7_ON_COMMON2019",native_executed=True,
            functions=2019,units=37,source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,
            actual_build_sha256=args.expected_build_sha256,original_qualifier_result=population,
            case_count=7,native_sessions=7,worker_sessions=3,allocation_controls=3,
            complete_current_native_artifacts=117,complete_build_binding_before_and_after_equal=True,
            complete_parent_and_child_ancestry_rechecked=True,all_inputs_unchanged=True,
            original_source_inverse=source_proof,additional_source_route_observations=domains,
            numeric_predicate_edits=[],owner_equation_edits=[],allocation_threshold_edits=[],checked_inputs=checked)
        code=0
    except BaseException as error:
        report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        original=out/"original/report.json"
        if original.exists():
            observed=json.loads(original.read_bytes());report["native_executed"]=observed.get("native_executed")
        if inputs is not None:
            try:report["checked_inputs"]=inputs.recheck()
            except BaseException as failure:report["input_recheck_error"]=repr(failure)
    save(out/"report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k not in ("checked_inputs","original_source_inverse","traceback")},sort_keys=True))
    return code
if __name__=="__main__":raise SystemExit(main())
