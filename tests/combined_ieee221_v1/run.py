#!/usr/bin/env python3
"""Run the explicit current-domain148 plan, fresh Torch custody and complete original physical replay."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
SUPPORT_SHA = "dc49dcdd092f1a749c9f7a31ebb3bd6fd5f58295415432df792b220210d567c0"
DERIVE_SHA = "dce4fec6ec86ec4f2da4e73717e1e31945f1caa3eeccfc0e3768bf7c07b236ec"
PREPARE_SHA = "bb29bac53dfa5f52bad62374cd3226a6038b2dee8314eb207a643882a275c4d5"
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
ENVIRONMENT_SHA = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"


def helper():
    path = HERE/"support.py"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SUPPORT_SHA
    spec = importlib.util.spec_from_file_location("ieee221_execution_support",path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "prefix", "manifest", "output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    h = helper()
    h.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated asserted current-domain coordinator")
    binding = h.binding()
    inputs = binding.Inputs()
    for name in ("support.py","derive.py","prepare.py","source-edits.json","run.py"):
        inputs.read(HERE/name)
    inputs.read(h.ROOT/h.BINDING_PATH)
    inputs.read(h.ROOT/"tests/combined_legacy221_v1/source-lock.json")
    derive = h.load(HERE/"derive.py","ieee221_execution_full_derivation",DERIVE_SHA)
    preparation = h.load(HERE/"prepare.py","ieee221_execution_full_preparation",PREPARE_SHA)
    derived, admission = derive.derive_sources(inputs)
    application = args.application.resolve(strict=True)
    prefix = args.prefix.resolve(strict=True)
    manifest = args.manifest.resolve(strict=True)
    inputs.read(manifest)
    before, inverse, binary, cold = binding.admit_application(application, inputs)
    h.need(before["functions"] == 2345 and before["source_sha256"] == h.SOURCE_SHA
           and before["native_sha256"] == h.NATIVE_SHA and binary == application/"native/heptatorch",
           "complete identical original2345 source, ELF, all build ancestors and both cold artifacts")
    supervisor = h.ROOT/"tests/current_runtime_process.py"
    verifier = h.ROOT/"tests/rankn_float_copysign_v1/reference_environment.py"
    inputs.read(supervisor,dict(sha256=SUPERVISOR_SHA))
    inputs.read(verifier,dict(sha256=ENVIRONMENT_SHA))
    process = h.load(supervisor,"ieee221_original_complete_supervisor",SUPERVISOR_SHA)
    out = args.output.absolute()
    h.need(out == out.resolve() and not out.exists(),"new canonical current-domain execution directory")
    out.mkdir(parents=True)
    report = dict(schema="heptatorch.current-ieee221.same-image148.v1",status="RUNNING",
        functions=2345,profile=h.PROFILE,source_sha256=h.SOURCE_SHA,native_sha256=h.NATIVE_SHA,
        current_cases=148,current_admitted=136,current_refusals=12,ieee_successor_indices=list(h.MIGRATIONS),
        historical_all148_run=49626333798,historical_all148_status="FAIL",
        historical_artifact=16927911605,
        historical_artifact_sha256="ac6528ecd25812d936c3689b813446da2c0dc7ee78fe6b9edbfd6868965f4bb0",
        historical_failure_requalified=False,original2069_qualification_transferred=False,
        whole_original_native_gate_unchanged=True,whole_actual_reference_unchanged=True,
        full_pytorch_rewrite_complete=False,processes=[],native_execution_attempted=False,native_executed=False)
    expected_files = None
    private_before = None

    def stage(label,command,timeout):
        destination = out/"processes"/label
        destination.mkdir(parents=True)
        receipt = process.execute(command,destination,timeout,cwd=h.ROOT,mirror_stderr=True)
        report["processes"].append(dict(stage=label,receipt=str(destination/"runner.json"),
            receipt_identity=h.identity(h.read(destination/"runner.json")),
            started=receipt["started"],exit_code=receipt["exit_code"],
            stdout_EOF=receipt["stdout_EOF"],stderr_EOF=receipt["stderr_EOF"],
            forced_cleanup=receipt["forced_cleanup"]))
        h.need(receipt["started"] and receipt["exit_code"] == 0 and receipt["stdout_EOF"]
               and receipt["stderr_EOF"] and not receipt.get("timed_out")
               and not receipt.get("execution_error") and not receipt["forced_cleanup"]
               and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"],
               "whole clean supervised "+label)
        for channel in ("stdout","stderr"):
            raw = h.read(destination/("runner."+channel))
            h.need(h.identity(raw) == dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),
                   "complete actual "+label+" "+channel)
        return receipt

    def private(label):
        destination = out/(label+".json")
        command = ["/usr/bin/env","ATEN_CPU_CAPABILITY=avx2","OMP_NUM_THREADS=1",
            "MKL_NUM_THREADS=1","OPENBLAS_NUM_THREADS=1",str(prefix/"bin/python3.12"),
            "-I","-B",str(verifier),"--prefix",str(prefix),"--wheel",
            str(prefix/"pytorch-reference-wheel.whl"),"--copied-manifest",str(manifest),
            "--output",str(destination)]
        with (prefix/"strict-oracle.lock").open("r+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            stage(label,command,900)
        value = json.loads(h.read(destination))
        h.need(value["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
               and value["wheel_members"] == 12567
               and json.loads(h.read(out/"processes"/label/"runner.stdout")) == value,
               "entire actually observed private installation and complete verifier stdout")
        return value

    try:
        private_before = private("private-before")
        stage("prepare-current148",[sys.executable,"-I","-S","-B",str(HERE/"prepare.py"),
            "--application",str(application),"--output",str(out/"prepared")],900)
        prepared = json.loads(h.read(out/"prepared/report.json"))
        gate = out/"prepared/gate"
        expected_files = preparation.expected_files(h,derived,admission,application,before)
        h.need(prepared["status"] == "PASS_CURRENT2345_IEEE221_ALL148_PREPARATION_ONLY"
               and prepared["staged_files"] == 41
               # Frozen case plans contain tuples; the prepared report uses JSON arrays.
               # Compare every field through the exact complete preparation serializer.
               and prepared["complete_source_admission"] == json.loads(preparation.canonical(admission))
               and prepared["source_sha256"] == h.SOURCE_SHA and prepared["native_sha256"] == h.NATIVE_SHA
               and prepared["staged"] == {str(gate/name):h.identity(raw) for name,raw in sorted(expected_files.items())},
               "independently reproduced whole41 producer population and full source inverses")
        h.need({p.relative_to(gate).as_posix() for p in gate.rglob("*") if p.is_file()} == set(expected_files),
               "complete prepared source census")
        for name,raw in expected_files.items():
            h.need(inputs.read(gate/name,h.identity(raw)) == raw,"whole expected current and frozen producer")
        reference = out/"reference"
        stage("collect-fresh148",[sys.executable,"-I","-S","-B",str(gate/"collect.py"),
            "--prefix",str(prefix),"--copied-manifest",str(manifest),"--repository",str(h.ROOT),
            "--output",str(reference)],1800)
        reference_custody = json.loads(h.read(reference/"report.json"))
        actual = json.loads(h.read(reference/"reference/report.json"))
        h.need(reference_custody["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION"
               and reference_custody["reference"] == actual
               and reference_custody["wheel_members"] == 12567
               and reference_custody["complete_installation_verified_before_and_after"]
               and reference_custody["fresh_staged_reference_sources_executed"]
               and reference_custody["private_interpreter_executed"]
               and not reference_custody["native_executed"],
               "complete original private-reference custody on all148 new actual executions")
        h.need(actual["counts"]["cases"] == 148 and actual["counts"]["supported"] == 136
               and actual["counts"]["unsupported"] == 12 and actual["counts"]["torch_success"] == 146
               and actual["counts"]["torch_errors"] == 2 and actual["torch_version"] == "2.15.0+cpu"
               and actual["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
               and actual["actual_tensor_backward"] and actual["actual_multilevel_graph_edges"]
               and actual["implementation_labels_never_filter_Torch_calls"] and not actual["native_executed"],
               "full148 actual Torch population with complete136 accepted plans and12 independent refusal observations")
        stage("verify-fresh148",[sys.executable,"-I","-S","-B",str(gate/"validate_reference.py"),
            "--reference",str(reference),"--output",str(out/"reference-validation.json")],900)
        validation = json.loads(h.read(out/"reference-validation.json"))
        h.need(validation["complete_fresh_reference_custody"] and validation["implementation_supported"] == 136
               and validation["implementation_refusals"] == 12
               and validation["complete_reference_validation"]["ieee_successors"] == list(h.MIGRATIONS)
               and validation["complete_reference_validation"]["all_supported_actual_gradients_match"],
               "independent complete mathematical and lifetime validation of all current actual records")
        report["native_execution_attempted"] = True
        report["native_executed"] = None
        stage("native-and-complete-replay148",[sys.executable,"-I","-S","-B",str(gate/"run.py"),
            "--binary",str(binary),"--build-report",str(application/"native/build.json"),
            "--reference",str(reference),"--original-package",str(h.ROOT/"tests/typed_view_vjp_common_v1"),
            "--supervisor",str(supervisor),"--output",str(out/"native")],10800)
        native = json.loads(h.read(out/"native/native/report.json"))
        replay = json.loads(h.read(out/"native/replay.json"))
        supervised = json.loads(h.read(out/"native/report.json"))
        h.need(native["status"] == "PASS_CURRENT_IEEE221_ALL148_NATIVE"
               and replay["status"] == "PASS_CURRENT_IEEE221_ALL148_RAW_REPLAY"
               and supervised["status"] == "PASS_SUPERVISED_CURRENT_IEEE221_ALL148_WITH_COMPLETE_RAW_REPLAY"
               and native["source_sha256"] == replay["source_sha256"] == supervised["source_sha256"] == h.SOURCE_SHA
               and native["native_sha256"] == replay["native_sha256"] == supervised["native_sha256"] == h.NATIVE_SHA,
               "every actual native case and complete physical replay finished on the exact same image")
        h.need(native["actual_counts"] == replay["actual_counts"] == supervised["actual_counts"]
               and {key:native["actual_counts"][key] for key in h.EXPECTED_COUNTS} == h.EXPECTED_COUNTS,
               "all immutable original denominators plus exactly four complete IEEE success lifetimes")
        h.need(len(native["children"]) == replay["children"] == 148
               and [row["geometry_index"] for row in native["children"]] == list(range(148))
               and all(row["exit_code"] == 0 and row["native_sha256"] == h.NATIVE_SHA for row in native["children"])
               and sum(row["final"]["automatic_backward_executed"] for row in native["children"]) == 136,
               "whole original-slot census and exact current admitted/refused population")
        h.need(all(native[key] == replay[key] == supervised[key]
                   for key in ("frames","owner_observations","ordered_events","fields"))
               and replay["native_record"] == h.identity(h.read(out/"native/native/report.json"))
               and replay["every_original_frame_and_Owner_object_consumed"]
               and replay["all_gradient_math_full17_leaf_binding_accumulation_clear_and_release_reexecuted"]
               and replay["all_full_Owner_rollback_predicates_reexecuted"]
               and not replay["replay_executable_or_Torch_launched"],
               "complete raw frame/Owner census and every original numerical, relationship and lifetime predicate rerun")
        migrated = [native["children"][index]["final"] for index in h.MIGRATIONS]
        h.need([row["index"] for row in migrated] == list(h.MIGRATIONS)
               and all(row["automatic_backward_executed"] and row["real_leaf_grad_binding"]
                   and row["actual_counts"]["backwards"] == row["actual_counts"]["late_rollbacks"] == 5
                   and row["actual_counts"]["private_chain_backwards"] == 1
                   and row["actual_counts"]["private_leaf_backwards"] == 1
                   and row["actual_counts"]["domain_refusals"] == 0
                   and row["actual_counts"]["gradients_created"] == 1
                   and row["actual_counts"]["chain_holds_reclaimed"] == 3 for row in migrated),
               "four complete migrated nonfinite executions include original late rollbacks and both private graph lifetimes")
        report.update(status="PASS_CURRENT2345_IEEE221_ALL148_WITH_COMPLETE_RAW_REPLAY",
            native_executed=True,actual_Torch_executed=True,actual_counts=native["actual_counts"],
            frames=native["frames"],owner_observations=native["owner_observations"],
            ordered_events=native["ordered_events"],fields=native["fields"],
            complete_native148_children=True,complete_raw_replay148=True,
            whole_original_native_predicates_reexecuted=True,complete_fresh_private_reference148=True,
            current_model=validation["complete_reference_validation"],migration_results=migrated,
            source_admission=admission,full_original19_sources_preserved=True,
            complete_physical_predicates_for_all_four_ieee_successors=True,
            native_report=h.identity(h.read(out/"native/native/report.json")),
            replay_report=h.identity(h.read(out/"native/replay.json")),
            supervised_report=h.identity(h.read(out/"native/report.json")),
            reference_validation=h.identity(h.read(out/"reference-validation.json")))
    except BaseException as error:
        report.update(status="FAIL_CURRENT2345_IEEE221_ALL148",error_type=type(error).__name__,
                      error=str(error),traceback=traceback.format_exc())
        raise
    finally:
        attempted_record = out/"native/native/report.json"
        if attempted_record.is_file():
            attempted = json.loads(h.read(attempted_record))
            report["native_executed"] = attempted.get("native_executed")
            report["attempted_native_record"] = h.identity(h.read(attempted_record))
        try:
            private_after = private("private-after")
            h.need(private_before is not None and private_after == private_before,
                   "complete private installation unchanged across all reference and native execution")
            after, inverse_after, _, cold_after = binding.admit_application(application,inputs)
            h.need(after == before and inverse_after == inverse and cold_after == cold,
                   "complete cold artifacts, all source inverses and external build dependencies unchanged")
            again, again_admission = derive.derive_sources(inputs)
            h.need(again == derived and again_admission == admission,"all source inverses unchanged after execution")
            if expected_files is not None:
                gate = out/"prepared/gate"
                h.need({p.relative_to(gate).as_posix() for p in gate.rglob("*") if p.is_file()} == set(expected_files),
                       "all41 staged source names unchanged")
                for name,raw in expected_files.items():
                    h.need(inputs.read(gate/name,h.identity(raw)) == raw,"every complete staged producer unchanged")
            report.update(complete_private_reference_custody_before_and_after=True,
                complete_builds_and_source_inverses_unchanged=True,complete_inputs=inputs.recheck())
        except BaseException as error:
            report.update(status="FAIL_CURRENT2345_IEEE221_ALL148",final_custody_error=str(error),
                          final_custody_traceback=traceback.format_exc())
            raise
        finally:
            h.dump(out/"report.json",report)
    print(json.dumps({key:report[key] for key in ("status","source_sha256","native_sha256",
          "current_cases","current_admitted","current_refusals","actual_counts","frames","owner_observations",
          "ordered_events","fields")},sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
