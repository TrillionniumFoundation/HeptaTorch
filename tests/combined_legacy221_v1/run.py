#!/usr/bin/env python3
"""Run every original legacy221 case and complete physical replay on the current2345 image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
SUPPORT_SHA = "9fde9342e5a4d8f3ba60618bd59b8a0a0333f0ec20dd6cb644007a60a19b1e0d"
PREPARE_SHA = "2871bb90a6f3297f0ad9455190b14a986b853f97e8ef64c9e2e32dcfa11398d4"
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def helper():
    path = HERE / "support.py"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SUPPORT_SHA
    spec = importlib.util.spec_from_file_location("combined_legacy221_execution_support", path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "prepared", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    h = helper()
    h.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated asserted Python -I -S -B")
    binding = h.binding()
    inputs = binding.Inputs()
    for path in (Path(__file__).resolve(), HERE / "support.py", HERE / "prepare.py",
                 HERE / "build_bridge.py", HERE / "source-lock.json", h.ROOT / h.BINDING_PATH):
        inputs.read(path)
    lock, originals = h.original_sources(inputs)
    preparation = h.load(HERE / "prepare.py", "combined_legacy221_whole_preparation", PREPARE_SHA)
    derived, proofs = preparation.derive_sources(originals)
    application = args.application.resolve(strict=True)
    baseline, inverse, binary, cold = binding.admit_application(application, inputs)
    h.need(baseline["functions"] == 2345 and binary == application / "native/heptatorch",
           "whole exact receiving image")
    prepared = args.prepared.resolve(strict=True)
    gate = prepared / "gate"
    prepared_report = json.loads(inputs.read(prepared / "report.json"))
    h.need(prepared_report["status"] == "PASS_CURRENT2345_COMPLETE_LEGACY148_GATE_PREPARATION_ONLY"
           and prepared_report["application"] == str(application) and prepared_report["gate"] == str(gate)
           and prepared_report["functions"] == 2345 and prepared_report["profile"] == h.PROFILE
           and prepared_report["source_sha256"] == baseline["source_sha256"]
           and prepared_report["native_sha256"] == baseline["native_sha256"]
           and prepared_report["original_files"] == 19 and prepared_report["staged_files"] == 25
           and prepared_report["source_adapters"] == 3 and prepared_report["complete_original_source_inverses"]
           and prepared_report["original_numerical_predicates_unchanged"]
           and prepared_report["original_reference_unchanged"]
           and not prepared_report["native_executed"] and not prepared_report["actual_Torch_executed"],
           "complete explicit original148 source preparation")
    context = dict(schema="heptatorch.combined-legacy221.current-context.v1",
        repository=str(h.ROOT), application=str(application), binary=str(binary),
        binding_path=h.BINDING_PATH, binding_sha256=h.BINDING_SHA,
        functions=h.FUNCTIONS, profile=h.PROFILE, source_sha256=baseline["source_sha256"],
        native_sha256=baseline["native_sha256"], units=baseline["units"],
        original2069_runtime_qualification_transferred=False)
    admission = dict(schema="heptatorch.combined-legacy221.source-admission.v1",
        status="PASS_COMPLETE_ORIGINAL148_SOURCE_INVERSES_ONLY",
        original_files=lock["files"], original_source_commit=lock["source_commit"],
        source_adapters=proofs, complete_original_source_inverses=True,
        original_numerical_graph_IEEE_input_owner_lifetime_and_rollback_predicates_unchanged=True,
        all_original148_cases_retained=True, expected_static_counts=lock["expected_static_counts"],
        original2069_runtime_qualification_transferred=False, native_executed=False,
        full_pytorch_rewrite_complete=False)
    h.need(prepared_report["original_source_admission"] == admission,
           "recomputed complete original source inverses equal preparation")
    derived.update({"current-context.json": canonical(context),
                    "original-source-lock.json": h.read(HERE / "source-lock.json"),
                    "source-admission.json": canonical(admission)})
    expected_staged = {str(gate / relative): h.identity(raw) for relative, raw in sorted(derived.items())}
    h.need(prepared_report["staged"] == expected_staged and len(derived) == 25,
           "all25 exact staged producers and complete context")
    h.need({p.relative_to(gate).as_posix() for p in gate.rglob("*") if p.is_file()} == set(derived)
           and not any(p.is_symlink() for p in gate.rglob("*")), "whole staged source census")
    for relative, raw in derived.items():
        h.need(inputs.read(gate / relative, expected_staged[str(gate / relative)]) == raw,
               "complete original or explicit inverse producer byte equality")
    reference = args.reference.resolve(strict=True)
    reference_report = json.loads(inputs.read(reference / "report.json"))
    actual = json.loads(inputs.read(reference / "reference/report.json"))
    h.need(reference_report["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION"
           and reference_report["reference"] == actual and reference_report["wheel_members"] == 12567
           and reference_report["complete_installation_verified_before_and_after"]
           and reference_report["fresh_staged_reference_sources_executed"]
           and reference_report["private_interpreter_executed"] and not reference_report["native_executed"],
           "entire fresh independent actual148 custody")
    h.need(actual["status"] == "PASS_REFERENCE_CAPTURE_TYPED_CHAIN"
           and actual["counts"]["cases"] == 148 and actual["counts"]["supported"] == 132
           and actual["counts"]["unsupported"] == 16 and actual["counts"]["torch_success"] == 146
           and actual["counts"]["torch_errors"] == 2 and actual["torch_version"] == "2.15.0+cpu"
           and actual["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and actual["actual_tensor_backward"] and actual["actual_multilevel_graph_edges"]
           and actual["all_ranks_5_through_64_in_both_dtypes"]
           and actual["implementation_labels_never_filter_Torch_calls"] and not actual["native_executed"],
           "all148 actual calls including separately reported native-domain differences")
    for name, wanted in reference_report["source_files"].items():
        h.need(name in originals and wanted == h.identity(originals[name])
               and inputs.read(reference / "producer" / name, wanted) == originals[name],
               "fresh actual reference executes the entire unchanged source")
    supervisor = h.ROOT / "tests/current_runtime_process.py"
    inputs.read(supervisor, dict(sha256=SUPERVISOR_SHA))
    process = h.load(supervisor, "combined_legacy221_original_supervisor", SUPERVISOR_SHA)
    out = args.output.absolute()
    h.need(out == out.resolve() and not out.exists(), "fresh canonical legacy148 execution output")
    out.mkdir(parents=True)
    (out / "execution").mkdir()
    command = [sys.executable, "-I", "-S", "-B", str(gate / "run.py"),
        "--binary", str(binary), "--build-report", str(application / "native/build.json"),
        "--reference", str(reference), "--original-package", str(h.ROOT / "tests/typed_view_vjp_common_v1"),
        "--supervisor", str(supervisor), "--output", str(out / "gate")]
    report = dict(schema="heptatorch.combined-legacy221.same-image.v1", status="RUNNING",
        source_sha256=baseline["source_sha256"], native_sha256=baseline["native_sha256"],
        functions=2345, profile=h.PROFILE, native_execution_attempted=False, native_executed=None,
        all148_numerical_and_raw_gates_admitted=False, original2069_runtime_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    try:
        receipt = process.execute(command, out / "execution", 10800, cwd=gate, mirror_stderr=True)
        report["execution"] = receipt
        report["native_execution_attempted"] = receipt["started"]
        native_report_path = out / "gate/native/report.json"
        if native_report_path.is_file():
            child = json.loads(inputs.read(native_report_path))
            report["native_executed"] = child.get("native_executed")
        h.need(receipt["started"] and receipt["exit_code"] == 0 and receipt["stdout_EOF"]
               and receipt["stderr_EOF"] and not receipt.get("timed_out")
               and not receipt.get("execution_error") and not receipt["forced_cleanup"]
               and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"],
               "whole original148 native and pure replay process completed cleanly")
        for channel in ("stdout", "stderr"):
            raw = inputs.read(out / "execution" / ("runner." + channel))
            h.need(h.identity(raw) == dict(bytes=receipt[channel + "_bytes"],
                                          sha256=receipt[channel + "_sha256"]),
                   "complete original148 execution stream")
        h.need(receipt["stderr_bytes"] == 0, "no successful child stderr is hidden")
        native = json.loads(inputs.read(native_report_path))
        pure = json.loads(inputs.read(out / "gate/replay.json"))
        outer = json.loads(inputs.read(out / "gate/report.json"))
        h.need(native["status"] == "PASS_COMPLETE_TYPED_BACKWARD148_NATIVE"
               and pure["status"] == "PASS_COMPLETE_TYPED_BACKWARD148_RAW_REPLAY"
               and outer["status"] == "PASS_SUPERVISED_TYPED_BACKWARD148_WITH_COMPLETE_RAW_REPLAY",
               "all original native, physical replay and outer148 verdicts")
        h.need(native["actual_counts"] == pure["actual_counts"] == outer["actual_counts"]
               == native["expected_counts"], "complete independently counted original148 population")
        for key, value in lock["expected_static_counts"].items():
            h.need(native["actual_counts"][key] == value, "entire original static denominator " + key)
        for key in ("frames", "owner_observations", "ordered_events", "fields"):
            h.need(native[key] == pure[key] == outer[key] and native[key] > 0,
                   "every original native/replay denominator agrees " + key)
        h.need(len(native["children"]) == pure["children"] == outer["original_reference_cases"] == 148
               and [row["geometry_index"] for row in native["children"]] == list(range(148))
               and sum(row["final"]["automatic_backward_executed"] for row in native["children"]) == 132,
               "all132 accepted and16 refused cases retain every complete event")
        h.need(pure["files_consumed"] == len(native["files"])
               and pure["every_original_frame_and_Owner_object_consumed"]
               and pure["all_gradient_math_full17_leaf_binding_accumulation_clear_and_release_reexecuted"]
               and pure["all_full_Owner_rollback_predicates_reexecuted"]
               and not pure["replay_executable_or_Torch_launched"],
               "every complete physical transport/CAS file reexecutes every original predicate")
        wanted_producers = {name: h.identity(raw) for name, raw in derived.items()}
        h.need(native["producers"] == outer["producer_files"] == wanted_producers,
               "native148 and replay capture all25 exact immutable producers")
        h.need(native["source_sha256"] == pure["source_sha256"] == outer["source_sha256"]
               == baseline["source_sha256"]
               and native["native_sha256"] == pure["native_sha256"] == outer["native_sha256"]
               == baseline["native_sha256"] and native["native_executed"] and outer["native_executed"],
               "actual148 belongs to the same complete receiving source and ELF")
        for relative, raw in derived.items():
            h.need(inputs.read(gate / relative) == inputs.read(out / "gate/producer" / relative) == raw,
                   "all whole staged and executed source bytes unchanged")
        after, inverse_after, _, cold_after = binding.admit_application(application, inputs)
        h.need(after == baseline and inverse_after == inverse and cold_after == cold,
               "entire receiving source ancestry and both cold artifacts unchanged after all148")
        complete = inputs.recheck()
        report.update(status="PASS_CURRENT2345_ORIGINAL_LEGACY221_ALL148_AND_COMPLETE_RAW_REPLAY",
            native_executed=True, all148_numerical_and_raw_gates_admitted=True,
            original_reference_cases=148, actual_supported_cases=132, domain_refusals=16,
            actual_Torch_successes=146, actual_Torch_errors=2, actual_counts=native["actual_counts"],
            frames=native["frames"], owner_observations=native["owner_observations"],
            ordered_events=native["ordered_events"], fields=native["fields"],
            files_consumed=pure["files_consumed"], complete_original_source_inverses=proofs,
            native_report=h.identity(h.read(native_report_path)),
            pure_report=h.identity(h.read(out / "gate/replay.json")),
            supervised_report=h.identity(h.read(out / "gate/report.json")),
            complete_current_build=baseline, complete_source_inverse=inverse, cold_pair=cold,
            complete_inputs=complete, original_gate_bytes_unchanged=True,
            original_reference_bytes_unchanged=True, complete_physical_raw_replay=True,
            legacy_depths=lock["legacy_depths"], legacy_depth65_refusal_preserved=True,
            numerical_qualification_inferred_from_original_run=False,
            general_autograd_qualified=False, multi_parent_Add_qualified=False)
    except BaseException as error:
        report.update(status="FAIL_CURRENT2345_ORIGINAL_LEGACY221_ALL148",
            error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        for path in sorted(out.rglob("runner.stderr")):
            raw = h.read(path)
            for number, line in enumerate(raw.decode("utf-8", errors="backslashreplace").splitlines(), 1):
                print(json.dumps(dict(diagnostic="legacy148-child-stderr", path=str(path),
                                      line=number, text=line)), file=sys.stderr, flush=True)
        raise
    finally:
        h.dump(out / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "functions", "original_reference_cases",
        "actual_supported_cases", "domain_refusals", "actual_counts", "frames", "owner_observations",
        "ordered_events", "fields", "files_consumed")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
