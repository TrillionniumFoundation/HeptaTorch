#!/usr/bin/env python3
"""Qualify two explicit typed protocol successors while replaying all original1175 sessions."""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback
import types

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import contract
import reference_reader

DRIVER_SHA="bc1342b79326a78643f4161595ffb157e79e2e93629a63c6bc77972aa5e8e2b4"
MANIFEST_SHA="1bc42a8aace60150295862f442593fea47e5d136f2f1023e8a4a96efcf372166"
CUSTODY_SHA="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
SOURCE_SHA="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
NATIVE_SHA="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
require=contract.require
sha=contract.sha

def dump(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")

def module(path,name,expected=None,inputs=None):
    path=Path(path).resolve(strict=True)
    raw=inputs.bind(path,expected) if inputs is not None else path.read_bytes()
    require(expected is None or sha(raw)==expected,"whole fixed executable source: "+str(path))
    value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value

def exact_private(prefix,manifest,stable):
    paths={str(p.relative_to(prefix)):p for p in prefix.rglob("*") if p.is_file() or p.is_symlink()}
    require(set(paths)==set(manifest)|{"strict-oracle.lock"} and len(paths)==17482,"complete17482 private census")
    result={}
    for name,path in sorted(paths.items()):
        row=stable(path)
        pin=manifest[name] if name!="strict-oracle.lock" else dict(bytes=0,sha256=sha(b""),mode=420)
        require({k:row[k] for k in ("bytes","sha256","mode")}=={k:pin[k] for k in ("bytes","sha256","mode")},
                "complete private member: "+name)
        result[name]=row
    return result

def producers(root,stable):
    result={}
    for role in ("tools","tests","compatibility","original800"):
        for path in sorted((root/role).rglob("*")):
            if path.is_file():
                require("__pycache__" not in path.parts and path.suffix!=".pyc","immutable uncached producer")
                result[str(path.relative_to(root))]=stable(path)
    return result

def complete_process(receipt,argv):
    require(receipt["argv"]==argv and receipt["started"] is True and receipt["exit_code"]==0
            and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
            and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
            and not receipt.get("error") and not receipt.get("execution_error")
            and receipt["cleanup_errors"]==[] and receipt["running_descendants_after_cleanup"]==[]
            and receipt["terminated_process_groups"]==[],"whole actual reference process and EOF")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-repository",required=True,type=Path)
    parser.add_argument("--original-execution",required=True,type=Path)
    parser.add_argument("--build-directory",required=True,type=Path)
    parser.add_argument("--expected-build-sha256",required=True)
    parser.add_argument("--private-prefix",required=True,type=Path)
    parser.add_argument("--copy-manifest",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    original_repository=args.original_repository.resolve(strict=True)
    original_execution=args.original_execution.resolve(strict=True)
    original_output=original_execution/"original"
    build=args.build_directory.resolve(strict=True)
    prefix=args.private_prefix.resolve(strict=True)
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    (output/"reference-execution").mkdir()
    (output/"successor-native").mkdir()
    started=time.monotonic()
    report=dict(schema="heptatorch.common2019.f64-noad.two-explicit-typed-control-successors.v1",
        status="FAIL",native_executed=False,Torch_executed=False,
        old_failure_relabelled=False,whole_original1175_reexecuted=False,
        original1124_F64_inputs_unchanged=True,original1175_population_unchanged=True,
        original_protocol_controls=19,unchanged_original_protocol_expectations=17,
        explicit_typed_successor_dtypes=[5,6],no_AD_only=True,rank_capacity=4,
        full_pytorch_rewrite_complete=False,full_project_status="HOLD")
    lock=(prefix/"strict-oracle.lock").open("r+b")
    locked=False;before=None;producer_before=None;D=None;manifest_raw=None;inputs=None
    try:
        require(not sys.flags.optimize and ROOT!=original_repository,"new independent successor source scope")
        require(args.expected_build_sha256==BUILD_SHA,"exact qualified current2019 build identity")
        D=module(original_repository/"tests/common2019_originalf64view_official_numpy_v2/driver.py",
                 "typed_controls_exact_original_driver",DRIVER_SHA)
        original_runner=module(original_repository/"tests/f64_view/run.py",
                 "typed_controls_complete_original_runner",contract.F64_RUNNER_SHA)
        inputs=original_runner.Inputs()
        for path in sorted(HERE.glob("*.py")):
            inputs.bind(path)
        inputs.bind(Path(sys.executable).resolve(strict=True))
        inputs.bind(original_repository/"tests/common2019_originalf64view_official_numpy_v2/driver.py",DRIVER_SHA)
        inputs.bind(original_repository/"tests/f64_view/run.py",contract.F64_RUNNER_SHA)
        producer_before=producers(ROOT,D.stable)
        dump(output/"producer-before.json",producer_before)
        original_outer=json.loads(inputs.bind(original_execution/"report.json"))
        original=json.loads(inputs.bind(original_output/"report.json"))
        require(original_outer["status"]=="ORIGINAL_GATE_FAILED_RETAINED_WITH_COMPLETE_CURRENT_BINDING"
            and original_outer["native_executed"] is True and original_outer["Torch_executed"] is True
            and original_outer["original_result_count"]==original_outer["cases_completed"]==1175
            and original_outer["original_gate_qualified"] is False
            and original_outer["original19_protocol_expectations_unchanged"] is True
            and original_outer["complete_current117_artifacts_and_ancestry_before_after_equal"] is True
            and original_outer["complete_original_source_proof_before_after_equal"] is True
            and original_outer["complete_private_before_after_equal"] is True
            and original_outer["complete_private_files"]==17482
            and original_outer["complete_producers_before_after_equal"] is True,
            "complete actual original1175 execution and full unchanged source/build/private binding")
        require(original["schema"]=="heptatorch.public-f64-view.native.v1"
            and original["status"]=="FAIL" and original["failures"]==["packet-controls"]
            and original["source_sha256"]==SOURCE_SHA and original["native_sha256"]==NATIVE_SHA
            and original["actual_build_sha256"]==BUILD_SHA
            and len(original["results"])==1175 and original["cases"]==1124
            and original["native_executed"] is True and original["Torch_executed"] is True
            and original["strict_reference_qualified"] is True and original["all_inputs_unchanged"] is True
            and "error" not in original,
            "retained full original numerical result has only the explicit historical typed refusal failure")
        for spelling,pin in original["inputs"].items():
            raw=inputs.bind(Path(spelling),pin["sha256"])
            require(inputs.records[str(Path(spelling).absolute())]==pin,"every exact original producer input")
        built,proof=original_runner.profile(original_repository,build,BUILD_SHA,inputs)
        require(proof==original["source_proof"] and built["source_sha256"]==SOURCE_SHA
                and built["native_sha256"]==NATIVE_SHA,"full current117 build and whole source inverse before successor")
        dump(output/"complete-current2019-before.json",built)
        dump(output/"source-proof-before.json",proof)
        original_reference,families,plans=original_runner.references(
            original_output/"reference",original_output/"reference-execution",inputs)
        require(len(plans)==1175 and [row["name"] for row in original["results"]]==[row[0] for row in plans],
                "entire unchanged original native-session order and denominator")
        indices=[i for i,plan in enumerate(plans) if plan[0]=="packet-controls"]
        require(len(indices)==1,"one original nineteen-control session")
        at=indices[0];failed=original["results"][at]
        require(failed["status"]=="FAIL" and all(row["status"]=="PASS" for i,row in enumerate(original["results"]) if i!=at)
                and "original Half/BF16 direct-view refusal retained" in failed.get("error",{}).get("message",""),
                "all1174 unaffected sessions actually passed and exact typed refusal failed")
        wire=original_runner.native.load_wire(original_repository,inputs.bind)
        repeated_failure=original_runner.execute_plan(build,original_output,plans[at],wire,inputs,True)
        require(repeated_failure==failed,"complete original failed session replays unchanged including its real error")
        dump(output/"retained-original-failed-session-replay.json",repeated_failure)

        manifest_raw=args.copy_manifest.read_bytes()
        require(sha(manifest_raw)==MANIFEST_SHA,"whole genuine-official-install private manifest")
        manifest=json.loads(manifest_raw);require(len(manifest)==17481,"complete private member manifest")
        fcntl.flock(lock,fcntl.LOCK_EX);locked=True
        before=exact_private(prefix,manifest,D.stable);dump(output/"private-before-reference.json",before)
        C=module(ROOT/"tests/pinned_reference_custody.py","typed_controls_actual_custody",CUSTODY_SHA,inputs)
        S=module(ROOT/"tests/current_runtime_process.py","typed_controls_exact_supervisor",SUPERVISOR_SHA,inputs)
        argv=[str(prefix/"bin/python3.12"),"-B",str(HERE/"reference.py"),
              "--output",str(output/"reference")]
        execution=output/"reference-execution"
        with (output/"reference-console.stdout").open("x") as outstream,(output/"reference-console.stderr").open("x") as errstream:
            with contextlib.redirect_stdout(outstream),contextlib.redirect_stderr(errstream):
                receipt=C.supervise(S,argv,execution,300,ROOT,inputs.bind)
        dump(execution/"process.json",receipt)
        complete_process(receipt,argv)
        typed=reference_reader.read(ROOT,output/"reference",execution,inputs)
        after=exact_private(prefix,manifest,D.stable);dump(output/"private-after-reference.json",after)
        require(before==after and args.copy_manifest.read_bytes()==manifest_raw,
                "every actual private byte/mode/physical entity survives real typed observations")
        report["Torch_executed"]=True
        fcntl.flock(lock,fcntl.LOCK_UN);locked=False

        live_packet,source_relation=contract.native_adapter(original_runner,typed)
        dump(output/"protocol-source-inverse.json",source_relation)
        live_plan=(plans[at][0],live_packet,plans[at][2],plans[at][3])
        successor=original_runner.execute_plan(build,output/"successor-native",live_plan,wire,inputs,False)
        dump(output/"successor-live-result.json",successor)
        report["native_executed"]=successor["original_native_process_observed"]
        require(successor["status"]=="PASS" and successor["result"]["controls"]==19
                and successor["result"]["Half_BF16_direct_view_successors_verified"]==2
                and successor["result"]["complete_typed84_words_and_all8_tables"] is True
                and successor["result"]["complete_typed_transaction_Owner_and_mappings_rollback"] is True
                and successor["result"]["typed_private_root_after_public_release_checked"] is True
                and successor["result"]["typed_all8_tables_final_reclamation_checked"] is True,
                "complete fresh19-control session including both full typed contracts")

        combined=dict(original)
        combined.update(schema="heptatorch.common2019.f64-view.typed-control-successor.native.v1",
            status="PASS_NATIVE_F64_VIEW_WITH_TWO_EXPLICIT_TYPED_CONTROLS",failures=[],
            results=list(original["results"]))
        combined["results"][at]=successor
        for key in ("frames","owner_reads","mapping_reads"):
            combined[key]=sum(row["finish"][key] for row in combined["results"])
        combined["checks"]=sum(row["checks"] for row in combined["results"])
        inputs.recheck()
        combined["inputs"]=dict(original["inputs"],**inputs.records)
        replay_packet,replay_source_relation=contract.native_adapter(original_runner,typed)
        require(replay_source_relation==source_relation,"identical fresh/replay predicate bodies")
        qualify,qualifier_relation=contract.replay_adapter(original_runner,replay_packet,output/"successor-native")
        dump(output/"qualifier-source-inverse.json",qualifier_relation)
        # The independent schema represents1174 original actual sessions plus one
        # fresh complete19-control session. The original failed report is untouched.
        physical=qualify(combined,original_repository,build,BUILD_SHA,original_output,inputs)
        dump(output/"combined-native-observations.json",combined)
        dump(output/"complete1175-physical-replay.json",physical)
        require(physical["status"]=="PASS_PHYSICAL_F64_VIEW_WITH_TWO_EXPLICIT_TYPED_CONTROLS"
            and physical["native_sessions"]==1175 and physical["compatible_tensor_cases"]==1124
            and physical["actual_Torch_acceptances"]==852 and physical["actual_Torch_geometry_errors"]==272
            and physical["complete_raw_physical_replay"] is True and physical["all84_live_descriptor_words_checked"] is True
            and physical["all8_live_owner_table_inventories_checked"] is True
            and physical["actual_allocation_refusals"]==3 and physical["identical_request_recoveries"]==3,
            "entire original1124 and all1175 current-scope sessions pass unchanged physical predicates")
        after_built,after_proof=original_runner.profile(original_repository,build,BUILD_SHA,inputs)
        require(after_built==built and after_proof==proof,"full current117 build/source/ancestry reread after all sessions")
        dump(output/"complete-current2019-after.json",after_built);dump(output/"source-proof-after.json",after_proof)
        fcntl.flock(lock,fcntl.LOCK_EX);locked=True
        final_private=exact_private(prefix,manifest,D.stable);dump(output/"private-after-all.json",final_private)
        require(final_private==before and args.copy_manifest.read_bytes()==manifest_raw,"whole private state unchanged after native and replay")
        producer_after=producers(ROOT,D.stable);dump(output/"producer-after.json",producer_after)
        require(producer_after==producer_before,"whole new producer population remains physically exact")
        inputs.recheck()
        report.update(status="PASS_CURRENT2019_F64_NOAD_WITH_TWO_EXPLICIT_TYPED_CONTROLS",
            original_report=D.stable(original_output/"report.json"),
            original_outer_report=D.stable(original_execution/"report.json"),
            original_failure_replayed=True,original_successful_sessions_reused=1174,
            fresh_complete_successor_sessions=1,physical_sessions=1175,tensor_cases=1124,
            actual_Torch_acceptances=852,actual_Torch_geometry_errors=272,
            original1124_reference_replaced=False,new_reference_cases=2,
            complete_original1175_physical_replay=True,
            complete_current117_artifacts_and_ancestry_before_after_equal=True,
            complete_original_source_proof_before_after_equal=True,
            complete_private_files=17482,complete_private_before_after_equal=True,
            complete_producers_before_after_equal=True,
            source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,actual_build_sha256=BUILD_SHA,
            frames=physical["frames"],checks=physical["checks"],
            owner_reads=physical["owner_reads"],mapping_reads=physical["mapping_reads"],
            source_relation=source_relation,qualifier_relation=qualifier_relation,
            actual_typed_reference_sha256=typed["report_sha256"],inputs=inputs.records)
    except BaseException as error:
        report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    finally:
        if locked:fcntl.flock(lock,fcntl.LOCK_UN)
        lock.close()
        report["elapsed_seconds"]=time.monotonic()-started
        dump(output/"report.json",report)
    print(json.dumps({key:report.get(key) for key in ("status","tensor_cases","physical_sessions","frames","checks","error")},sort_keys=True),flush=True)
    return 0 if report["status"]=="PASS_CURRENT2019_F64_NOAD_WITH_TWO_EXPLICIT_TYPED_CONTROLS" else 1

if __name__=="__main__":
    raise SystemExit(main())
