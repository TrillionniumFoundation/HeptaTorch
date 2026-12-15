#!/usr/bin/env python3
"""Run original momentum168, maximize96 and genuine-views12 on paired 2305."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def support_module(lock):
    for name, expected in lock["support"].items():
        raw = (HERE / name).read_bytes()
        need(dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == expected,
             "complete frozen source/build helper: " + name)
    spec = importlib.util.spec_from_file_location("owned2305_frozen_support", HERE / "functional_sgd120.py")
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    return helper


def recover(args, output, lock, helper):
    archive = args.ancestor_archive.resolve(strict=True)
    pin = helper.identity(archive)
    need(pin == {key: lock["archive"][key] for key in ("bytes", "sha256")}, "entire official Training2269 archive")
    original_inputs = {str(archive): pin}
    frozen = output / "original-repository"
    references = {}
    with zipfile.ZipFile(archive) as bundle:
        names = bundle.namelist()
        need(len(names) == len(set(names)) == lock["archive"]["members"], "complete unique original archive census")
        for name, expected in lock["sources"].items():
            if name in lock["archived_sources"]:
                originals = [bundle.read(member) for member in lock["archived_sources"][name]]
                need(all(raw == originals[0] for raw in originals), "identical shared archived producer copies")
                raw = originals[0]
            else:
                path = (args.original_repository / name).resolve(strict=True)
                original_inputs[str(path)] = helper.identity(path)
                raw = path.read_bytes()
            target = frozen / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            need(helper.identity(target) == expected, "unchanged complete original source: " + name)
        for label, gate in lock["gates"].items():
            if "reference" not in gate:
                continue
            directory = output / (label + "-reference")
            directory.mkdir()
            prefix = gate["reference_prefix"]
            need({name.removeprefix(prefix) for name in names if name.startswith(prefix)} == set(gate["reference"]),
                 "whole original actual-reference file census: " + label)
            for name, expected in gate["reference"].items():
                target = directory / name
                target.write_bytes(bundle.read(prefix + name))
                need(helper.identity(target) == expected, "whole actual-reference bytes: " + label + "/" + name)
            references[label] = directory
    return frozen, references, original_inputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "ancestor-archive", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--original-repository", type=Path, default=ROOT)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B")
    need(args.timeout > 0, "positive child timeout")
    lock_path = HERE / "owned-momentum276-inputs.json"
    lock = json.loads(lock_path.read_text())
    helper = support_module(lock)
    identity, dump = helper.identity, helper.dump
    inherited_lock = json.loads((HERE / "functional-sgd120-inputs.json").read_text())
    application = args.application.resolve(strict=True)
    repository = args.repository.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    producer_pins = {str(path): identity(path) for path in
                     (Path(__file__).resolve(), lock_path, *(HERE / name for name in lock["support"]))}
    report = dict(schema="heptatorch.triangle-captured.owned276.v1", status="RUNNING",
        original_ci_run=lock["original_ci_run"], original_archive=lock["archive"],
        original_gate_source_edits=0, original_gate_image_admission_edits=0,
        numerical_owner_rollback_predicates_unchanged=True, actual_torch_executed_this_run=False,
        original_keep_going_preserves_failure=True, all_parent_training_gates_qualified=False,
        historical_mode0_state_gaps_closed=False, full_pytorch_rewrite_complete=False,
        qualification_producers=producer_pins, processes=[], gates={})

    def run(label, argv):
        directory = output / "processes" / label
        directory.mkdir()
        row = dict(stage=label, argv=list(map(str, argv)), timed_out=False)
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
        return row

    def run_group(commands):
        with ThreadPoolExecutor(max_workers=len(commands)) as pool:
            futures = [pool.submit(run, label, argv) for label, argv in commands]
            for future in as_completed(futures):
                row = future.result()
                report["processes"].append(row)
                dump(output / "report.json", report)
                print(row["stage"] + ": exit " + str(row["exit_code"]), flush=True)

    try:
        before, build = helper.bind_application(application, repository, inherited_lock)
        report["build"] = before
        composer = helper.load(repository / "tools/current_runtime/triangle_captured_training_v1/compose.py",
                               "owned2305_complete_source_recomposition")
        source, admission = composer.compose(Path(build["parent"]["path"]), Path(build["triangle_parent"]["path"]))
        need(admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
             and admission["complete_parent_inverse"] is True
             and admission["triangle_transitive_dependencies_byte_identical"] is True
             and admission["triangle_transitive_dependencies_count"] == 202
             and source == (application / "native-first/runtime.hepta").read_bytes(),
             "fresh complete source inverse and unchanged 202-function triangular dependency closure")
        dump(output / "fresh-source-admission.json", admission)
        report["fresh_source_admission"] = identity(output / "fresh-source-admission.json")
        frozen, references, original_inputs = recover(args, output, lock, helper)
        report["original_inputs"] = original_inputs
        dump(output / "report.json", report)
        python = [sys.executable, "-I", "-S", "-B"]
        binary = application / "native-first/heptatorch"
        commands = []
        for label in ("momentum168", "maximize96", "views12"):
            gate = lock["gates"][label]
            argv = [*python, frozen / gate["source"], "--binary", binary,
                    "--repository", frozen, "--output", output / (label + "-native")]
            if label in references:
                argv += ["--reference", references[label], "--keep-going"]
            commands.append((label, argv))
        run_group(commands)
        natives, commands = {}, []
        for label, gate in lock["gates"].items():
            path = output / (label + "-native/report.json")
            native = json.loads(path.read_text())
            natives[label] = native
            report["gates"][label] = dict(native_report=identity(path), status=native["status"],
                cases_executed=native.get("cases_executed", len(native["cases"])),
                reference_mismatches=native.get("reference_mismatches"))
            if "replay" in gate and native["status"] == gate["native_status"]:
                commands.append((label + "-owner-replay", [*python, frozen / gate["replay"],
                    "--records", output / (label + "-native"), "--repository", frozen,
                    "--output", output / (label + "-owner-replay.json")]))
            elif "replay" in gate:
                report["gates"][label]["original_replay_not_admitted"] = True
        dump(output / "report.json", report)
        if commands:
            run_group(commands)
        need(helper.bind_application(application, repository, inherited_lock)[0] == before
             and {name: identity(frozen / name) for name in lock["sources"]} == lock["sources"]
             and {path: identity(path) for path in producer_pins} == producer_pins
             and {path: identity(path) for path in original_inputs} == original_inputs,
             "all complete sources, archives, paired products and qualification producers unchanged")
        for label, directory in references.items():
            need({name: identity(directory / name) for name in lock["gates"][label]["reference"]}
                 == lock["gates"][label]["reference"], "whole original actual reference unchanged: " + label)
        report.update(all_inputs_and_complete_build_unchanged=True, original_sources=lock["sources"])
        need(all(row["exit_code"] == 0 and not row["timed_out"] and row["stdout_EOF"] is True
                 and row["stderr_EOF"] is True and row["stderr"]["bytes"] == 0 for row in report["processes"]),
             "one or more unchanged original gates failed; original results and complete streams retained")
        for label, gate in lock["gates"].items():
            native, counts = natives[label], gate["counts"]
            need(native["status"] == gate["native_status"] and native["all_inputs_unchanged"] is True
                 and native["binary"]["sha256"] == before["native_sha256"], "same image and original gate PASS: " + label)
            for key, expected in counts.items():
                observed = (native["owner_storage"]["actual_observations"] if key == "owner_observations"
                            else native["owner_storage"][key] if key == "cumulative_raw_bytes" else native[key])
                need(observed == expected, "complete original denominator: " + label + "/" + key)
            if "replay" in gate:
                need(native[gate["complete_field"]] is True and native["unexecuted_case_ids"] == []
                     and native["actual_reference"]["population_sha256"] == gate["population_sha256"]
                     and native["actual_reference_compared"] is True
                     and native["all_selected_cases_executed"] is True and native["all_selected_cases_reclaimed"] is True
                     and native["actual_torch_executed_this_run"] is False, "complete original reference population: " + label)
                path = output / (label + "-owner-replay.json")
                replay = json.loads(path.read_text())
                need(replay["status"] == "PASS_COMPLETE_RECORDED_OWNER_READBACK"
                     and replay["cases"] == counts["cases_executed"]
                     and replay["owner_observations"] == counts["owner_observations"]
                     and replay["cumulative_raw_bytes"] == counts["cumulative_raw_bytes"]
                     and replay["native_report"] == report["gates"][label]["native_report"]
                     and replay["all_selected_case_snapshots_read"] is True
                     and replay["exact_manifest_and_block_census"] is True, "every original Owner read back: " + label)
                report["gates"][label]["owner_replay"] = identity(path)
            else:
                need(native["all_raw_owner_observations_read_back"] == counts["owner_observations"]
                     and len(native["cases"]) == 12
                     and all(row["all_eight_tables_reclaimed"] is True
                             and row["flattened_views"] is True and row["private_root_outlives_optimizer"] is True
                             and row["last_view_reclaims_private_root"] is True for row in native["cases"]),
                     "complete original genuine-view lifetimes and built-in complete Owner readback")
            report["gates"][label]["counts"] = counts
        report.update(status="PASS_ORIGINAL_OWNED276_ON_TRIANGLE_CAPTURED2305", actual_native_executed=True,
            complete_original276=True, native_sha256=before["native_sha256"], source_sha256=before["source"]["sha256"],
            cases=276, complete_owner_observations=sum(g["counts"]["owner_observations"] for g in lock["gates"].values()),
            complete_owner_bytes_read=sum(g["counts"]["cumulative_raw_bytes"] for g in lock["gates"].values()))
    except BaseException:
        report.update(status="FAIL_ORIGINAL_OWNED276_ON_TRIANGLE_CAPTURED2305", failure=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "native_sha256", "source_sha256", "cases",
        "complete_owner_observations", "complete_owner_bytes_read", "actual_torch_executed_this_run",
        "historical_mode0_state_gaps_closed")}, sort_keys=True))


if __name__ == "__main__":
    main()

