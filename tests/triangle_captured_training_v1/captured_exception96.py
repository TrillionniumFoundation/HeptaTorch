#!/usr/bin/env python3
"""Run the unchanged original captured-exception96 gate on the paired 2305 image."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tarfile
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def support_module(lock):
    for name, expected in lock["support"].items():
        raw = (HERE / name).read_bytes()
        need(dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == expected,
             "complete previously frozen source/build helper: " + name)
    spec = importlib.util.spec_from_file_location("captured2305_frozen_support", HERE / "functional_sgd120.py")
    support = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(support)
    return support


def recover(args, output, lock, helper):
    frozen, reference = output / "original-repository", output / "reference"
    reference.mkdir()
    input_pins = {}
    for label, path in (("native", args.native_archive), ("reference", args.reference_archive)):
        expected = lock["archives"][label]
        pin = helper.identity(path)
        need(pin == {key: expected[key] for key in ("bytes", "sha256")}, "complete original archive: " + label)
        input_pins[str(path.resolve(strict=True))] = pin
        with tarfile.open(path, "r:gz") as bundle:
            members = bundle.getmembers()
            names = [entry.name for entry in members]
            need(len(names) == len(set(names)) == expected["all_members"]
                 and sum(entry.isfile() for entry in members) == expected["regular_files"],
                 "complete unique original archive census: " + label)
            if label == "reference":
                need({entry.name.removeprefix("reference96/") for entry in members
                      if entry.isfile() and entry.name.startswith("reference96/")} == set(lock["reference"]),
                     "complete original actual-reference file census")
                for name, pin in lock["reference"].items():
                    path = reference / name
                    path.write_bytes(bundle.extractfile("reference96/" + name).read())
                    need(helper.identity(path) == pin, "complete original actual-reference bytes: " + name)
            else:
                for name, pin in lock["sources"].items():
                    if name in lock["archived_sources"]:
                        raw = bundle.extractfile("native2299-complete96/producer/" + lock["archived_sources"][name]).read()
                    else:
                        source = (args.original_repository / name).resolve(strict=True)
                        input_pins[str(source)] = helper.identity(source)
                        raw = source.read_bytes()
                    target = frozen / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(raw)
                    need(helper.identity(target) == pin, "unchanged complete original gate source: " + name)
                (output / "original2299-native-report.json").write_bytes(
                    bundle.extractfile("native2299-complete96/report.json").read())
    return frozen, reference, input_pins


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "native-archive", "reference-archive", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--original-repository", type=Path, default=ROOT)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B")
    need(args.timeout > 0, "positive child timeout")
    lock_path = HERE / "captured-exception96-inputs.json"
    lock = json.loads(lock_path.read_text())
    helper = support_module(lock)
    identity, dump = helper.identity, helper.dump
    inherited_lock = json.loads((HERE / "functional-sgd120-inputs.json").read_text())
    need(lock["native_source_sha256"] == inherited_lock["native_source_sha256"], "same exact source binding")
    application = args.application.resolve(strict=True)
    repository = args.repository.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    producer_pins = {str(path): identity(path) for path in
                     (Path(__file__).resolve(), lock_path, *(HERE / name for name in lock["support"]))}
    report = dict(schema="heptatorch.triangle-captured.exception96.v1", status="RUNNING",
        original_archives=lock["archives"], original_snapshot_commit=lock["original_snapshot_commit"],
        original_population_sha256=lock["population_sha256"], original_gate_source_edits=0,
        original_gate_image_admission_edits=0, numerical_owner_rollback_predicates_unchanged=True,
        exception_and_partial_state_predicates_unchanged=True, actual_torch_executed_this_run=False,
        all_parent_training_gates_qualified=False, historical_mode0_state_gaps_closed=False,
        full_pytorch_rewrite_complete=False, qualification_producers=producer_pins, processes=[])

    def run(label, argv):
        directory = output / "processes" / label
        directory.mkdir()
        row = dict(argv=list(map(str, argv)), timed_out=False)
        began = time.monotonic()
        with subprocess.Popen(row["argv"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, start_new_session=True) as child:
            try:
                stdout, stderr = child.communicate(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                stdout, stderr = child.communicate()
                row["timed_out"] = True
            row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
        for name, raw in (("stdout", stdout), ("stderr", stderr)):
            path = directory / (name + ".bin")
            path.write_bytes(raw)
            row[name] = identity(path)
        row["elapsed_seconds"] = time.monotonic() - began
        dump(directory / "process.json", row)
        report["processes"].append(dict(stage=label, **row))
        dump(output / "report.json", report)
        need(row["exit_code"] == 0 and not row["timed_out"] and not stderr,
             "original process failed; complete streams retained: " + label)
        print(label + ": complete", flush=True)

    try:
        before, build = helper.bind_application(application, repository, inherited_lock)
        report["build"] = before
        composer = helper.load(repository / "tools/current_runtime/triangle_captured_training_v1/compose.py",
                               "captured2305_complete_source_recomposition")
        source, admission = composer.compose(Path(build["parent"]["path"]), Path(build["triangle_parent"]["path"]))
        need(admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
             and admission["complete_parent_inverse"] is True
             and admission["triangle_transitive_dependencies_byte_identical"] is True
             and admission["triangle_transitive_dependencies_count"] == 202
             and source == (application / "native-first/runtime.hepta").read_bytes(),
             "fresh complete source inverse and unchanged 202-function triangular dependency closure")
        dump(output / "fresh-source-admission.json", admission)
        frozen, reference, original_inputs = recover(args, output, lock, helper)
        report["original_inputs"] = original_inputs
        dump(output / "report.json", report)
        python = [sys.executable, "-I", "-S", "-B"]
        binary = application / "native-first/heptatorch"
        run("native96", [*python, frozen / "tests/typed_owned_sgd_captured_v1/run.py", "--binary", binary,
             "--repository", frozen, "--reference", reference, "--output", output / "native"])
        run("complete-owner-readback", [*python, frozen / "tests/typed_owned_sgd_captured_v1/owner_replay.py",
             "--records", output / "native", "--repository", frozen, "--output", output / "owner-replay.json",
             "--negative-control", output / "corruption-control"])
        native = json.loads((output / "native/report.json").read_text())
        replay = json.loads((output / "owner-replay.json").read_text())
        counts = lock["counts"]
        need(native["status"] == "PASS_ACTUAL_TORCH_AND_NATIVE_CAPTURED_SGD"
             and native["complete96"] is True and native["cases_executed"] == counts["cases"]
             and native["unexecuted_case_ids"] == [] and native["actual_torch_executed_this_run"] is False
             and native["actual_reference"]["population_sha256"] == lock["population_sha256"]
             and native["actual_reference_compared"] is True
             and native["all_selected_cases_executed"] is True and native["all_selected_cases_reclaimed"] is True
             and native["all_inputs_unchanged"] is True
             and native["binary"]["sha256"] == before["native_sha256"], "complete original captured96 gate")
        for key in ("parameter_updates", "none_gradient_steps", "caught_exceptions", "exact_owner_refusals",
                    "actual_torch_events_compared", "actual_step_effects_compared", "reference_mismatches", "frames"):
            need(native[key] == counts[key], "complete unchanged original denominator: " + key)
        need(len(native["cases"]) == len(set(native["selected_case_ids"])) == counts["cases"]
             and all(row["status"] == "PASS_NATIVE_AND_ACTUAL_CAPTURED_SGD_CASE"
                     and row["all_eight_tables_accounted"] is True and row["complete_reclamation"] is True
                     and row["actual_torch_events_compared"] == 10 and row["actual_step_effects_compared"] == 4
                     and row["reference_mismatches"] == 0 for row in native["cases"]),
             "all original cases, events, step effects and ownership tables completed")
        need(replay["status"] == "PASS_COMPLETE_RECORDED_OWNER_READBACK"
             and replay["cases"] == counts["cases"] and replay["owner_observations"] == counts["owner_observations"]
             and replay["native_report"] == identity(output / "native/report.json")
             and replay["cumulative_raw_bytes"] == native["owner_storage"]["cumulative_raw_bytes"] == counts["cumulative_raw_bytes"]
             and replay["all_selected_case_snapshots_read"] is True and replay["exact_manifest_and_block_census"] is True
             and replay["negative_control"]["original_untouched"] is True
             and replay["negative_control"]["corruption_refused"] is True,
             "complete original Owner reconstruction and independent private-copy corruption refusal")
        need(helper.bind_application(application, repository, inherited_lock)[0] == before
             and {name: identity(frozen / name) for name in lock["sources"]} == lock["sources"]
             and {name: identity(reference / name) for name in lock["reference"]} == lock["reference"]
             and {path: identity(path) for path in producer_pins} == producer_pins
             and {path: identity(path) for path in original_inputs} == original_inputs,
             "all complete original sources, references, archives, paired products and qualification producers unchanged")
        report.update(status="PASS_ORIGINAL_CAPTURED96_ON_TRIANGLE_CAPTURED2305", actual_native_executed=True,
            complete_original96=True, native_sha256=before["native_sha256"], source_sha256=before["source"]["sha256"],
            counts=counts, all_inputs_and_complete_build_unchanged=True, original_sources=lock["sources"],
            native_report=identity(output / "native/report.json"), owner_replay=identity(output / "owner-replay.json"),
            fresh_source_admission=identity(output / "fresh-source-admission.json"),
            original_owner_evidence_unchanged_after_corruption_control=True)
    except BaseException:
        report.update(status="FAIL_ORIGINAL_CAPTURED96_ON_TRIANGLE_CAPTURED2305", failure=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "native_sha256", "source_sha256", "counts",
        "actual_torch_executed_this_run", "all_parent_training_gates_qualified",
        "historical_mode0_state_gaps_closed")}, sort_keys=True))


if __name__ == "__main__":
    main()

