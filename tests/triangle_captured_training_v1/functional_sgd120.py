#!/usr/bin/env python3
"""Run the complete unchanged original SGD120 gate on captured2299 plus triangle."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import stat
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


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary file: " + str(path))
    state, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for raw in iter(lambda: stream.read(1 << 20), b""):
            size += len(raw)
            state.update(raw)
    after = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) for key in
             ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns"))
         and size == before.st_size, "file changed during complete read: " + str(path))
    return dict(bytes=size, sha256=state.hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def bind_application(application, repository, lock):
    """Use the original complete build helpers after their checked whole inverse."""
    report_path = application / "report.json"
    report_pin = identity(report_path)
    report = json.loads(report_path.read_text())
    need(report["status"] == "PASS_TRIANGLE_CAPTURED_PAIRED_COLD_BUILD_ONLY"
         and report["functions"] == 2305 and report["complete_products_identical"] is True
         and report["complete_parent_inverse"] is True and report["all_inputs_unchanged"] is True,
         "complete paired captured2305 build")
    need(report["source"]["sha256"] == lock["native_source_sha256"]
         and report["parent"]["sha256"] == lock["captured_parent_sha256"]
         and report["triangle_parent"]["sha256"] == lock["triangle_parent_sha256"],
         "exact complete two-parent successor")
    for filename, expected in report["inputs"].items():
        need(identity(filename) == expected, "complete build input: " + filename)
    package = repository / "tools/current_runtime/triangle_captured_training_v1"
    for path in (package / "derive.py", package / "build.py", package / "compose.py"):
        need(identity(path) == report["inputs"][str(path)], "fixed current complete producer: " + str(path))
    derivation = load(package / "derive.py", "sgd2305_original_build_derivation")
    body, proof = derivation.derive()
    need(proof == report["coordinator_derivation"] and proof["complete_original_inverse"] is True,
         "complete original build inverse, including unchanged full-file helpers")
    scope = dict(__file__=str(package / "build.py"), __name__="sgd2305_original_build_helpers",
                 COORDINATOR_DERIVATION=proof)
    exec(compile(body, str(package / "build.py"), "exec", dont_inherit=True, optimize=0), scope)
    for label, expected in report["child_reports"].items():
        need(identity(expected["path"]) == {key: expected[key] for key in ("bytes", "sha256")},
             "whole child report: " + label)
    for row in report["processes"]:
        directory = application / "processes" / row["stage"]
        need(json.loads((directory / "process.json").read_text()) == row,
             "complete original source/build process receipt")
        need(row["exit_code"] == 0 and row["timed_out"] is False
             and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and row["stderr"]["bytes"] == 0, "all source/build children completed")
        for stream in ("stdout", "stderr"):
            need(identity(directory / (stream + ".bin")) == row[stream], "whole original build stream")
    products = {}
    for label in ("native-first", "native-second"):
        selected = report["builds"][label]
        directory = application / label
        need(Path(selected["path"]) == directory, "original paired build location")
        products[label] = scope["inventory"](directory)
        need(products[label] == selected["artifacts"], "every original cold product: " + label)
        native = json.loads((directory / "build.json").read_text())
        need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["functions"] == 2305
             and native["objects_reused"] is False and native["all_inputs_unchanged"] is True
             and native["native_sha256"] == report["native_sha256"]
             and native["source_sha256"] == report["source"]["sha256"]
             and identity(directory / "runtime.hepta") == report["source"]
             and identity(directory / "heptatorch")["sha256"] == report["native_sha256"],
             "same full source and actual executed native image")
    need(products["native-first"] == products["native-second"]
         and identity(report_path) == report_pin, "whole paired products and original report unchanged")
    return dict(report=report_pin, native_sha256=report["native_sha256"], source=report["source"],
                functions=2305, paired_artifacts=len(products["native-first"]),
                inputs=report["inputs"], child_reports=report["child_reports"], products=products), report


def recover(archive, repository, output, lock):
    need(identity(archive) == {key: lock["archive"][key] for key in ("bytes", "sha256")},
         "entire official original Training2269 archive")
    frozen, reference = output / "original-repository", output / "reference"
    reference.mkdir()
    with zipfile.ZipFile(archive) as bundle:
        names = bundle.namelist()
        need(len(names) == len(set(names)) == lock["archive"]["members"], "exact unique original archive census")
        need({name.removeprefix("evidence/sgd-reference/") for name in names
              if name.startswith("evidence/sgd-reference/")} == set(lock["reference"]),
             "complete original reference file census")
        for name, expected in lock["reference"].items():
            path = reference / name
            path.write_bytes(bundle.read("evidence/sgd-reference/" + name))
            need(identity(path) == expected, "entire fixed actual observation: " + name)
        for relative, expected in lock["sources"].items():
            raw = (bundle.read("evidence/sgd/producer/" + lock["archived_sources"][relative])
                   if relative in lock["archived_sources"] else (repository / relative).read_bytes())
            target = frozen / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            need(identity(target) == expected, "unchanged complete original gate: " + relative)
        (output / "original2269-native-report.json").write_bytes(bundle.read("evidence/sgd/report.json"))
    return frozen, reference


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
    application, repository = args.application.resolve(strict=True), args.repository.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    lock_path = HERE / "functional-sgd120-inputs.json"
    lock = json.loads(lock_path.read_text())
    producer_pins = {str(path): identity(path) for path in (Path(__file__).resolve(), lock_path)}
    report = dict(schema="heptatorch.triangle-captured.functional-sgd120.v1", status="RUNNING",
        original_ci_run=lock["original_ci_run"], original_ci_head=lock["original_ci_head"],
        original_archive=lock["archive"], original_population_sha256=lock["population_sha256"],
        original_gate_source_edits=0, original_gate_image_admission_edits=0,
        numerical_owner_rollback_predicates_unchanged=True, actual_torch_executed_this_run=False,
        all_parent_training_gates_qualified=False, full_original35_qualified=False,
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
        before, build = bind_application(application, repository, lock)
        report["build"] = before
        composer = load(repository / "tools/current_runtime/triangle_captured_training_v1/compose.py",
                        "sgd2305_complete_source_recomposition")
        source, admission = composer.compose(Path(build["parent"]["path"]), Path(build["triangle_parent"]["path"]))
        need(admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
             and admission["complete_parent_inverse"] is True
             and admission["triangle_transitive_dependencies_byte_identical"] is True
             and admission["triangle_transitive_dependencies_count"] == 202
             and source == (application / "native-first/runtime.hepta").read_bytes(),
             "fresh whole source inverse and unchanged 202-function triangular dependency closure")
        dump(output / "fresh-source-admission.json", admission)
        frozen, reference = recover(args.ancestor_archive, args.original_repository, output, lock)
        python = [sys.executable, "-I", "-S", "-B"]
        binary = application / "native-first/heptatorch"
        run("native120", [*python, frozen / "tests/typed_sgd_v1/run.py", "--binary", binary,
             "--repository", frozen, "--reference", reference, "--output", output / "native"])
        run("complete-owner-readback", [*python, frozen / "tests/typed_sgd_v1/owner_replay.py",
             "--records", output / "native", "--repository", frozen, "--output", output / "owner-replay.json"])
        native = json.loads((output / "native/report.json").read_text())
        replay = json.loads((output / "owner-replay.json").read_text())
        need(native["status"] == "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_FUNCTIONAL_SGD"
             and native["complete120"] is True and native["cases_executed"] == 120
             and native["parameter_updates"] == native["exact_mutation_footprints"] == 480
             and native["none_gradient_steps"] == 240 and native["exact_owner_refusals"] == 1440
             and native["frames"] == 7680 and native["unexecuted_case_ids"] == []
             and native["actual_torch_executed_this_run"] is False
             and native["actual_reference"]["population_sha256"] == lock["population_sha256"]
             and native["binary"]["sha256"] == before["native_sha256"], "entire original SGD120 gate")
        need(replay["status"] == "PASS_COMPLETE_RECORDED_OWNER_READBACK"
             and replay["cases"] == 120 and replay["owner_observations"] == 9720
             and replay["native_report"] == identity(output / "native/report.json")
             and replay["cumulative_raw_bytes"] == native["owner_storage"]["cumulative_raw_bytes"],
             "all original complete Owner observations reconstructed")
        need(bind_application(application, repository, lock)[0] == before
             and {name: identity(frozen / name) for name in lock["sources"]} == lock["sources"]
             and {name: identity(reference / name) for name in lock["reference"]} == lock["reference"]
             and {path: identity(path) for path in producer_pins} == producer_pins
             and identity(args.ancestor_archive) == {key: lock["archive"][key] for key in ("bytes", "sha256")},
             "complete sources, references, paired products and original archive unchanged after execution")
        report.update(status="PASS_ORIGINAL_SGD120_ON_TRIANGLE_CAPTURED2305", actual_native_executed=True,
            complete_original120=True, native_sha256=before["native_sha256"], source_sha256=before["source"]["sha256"],
            cases=120, parameter_updates=480, none_gradient_steps=240, exact_owner_rollbacks=1440,
            frames=7680, owner_observations=9720, complete_owner_bytes_read=replay["cumulative_raw_bytes"],
            all_inputs_and_complete_build_unchanged=True, original_sources=lock["sources"],
            native_report=identity(output / "native/report.json"), owner_replay=identity(output / "owner-replay.json"),
            fresh_source_admission=identity(output / "fresh-source-admission.json"))
    except BaseException:
        report.update(status="FAIL_ORIGINAL_SGD120_ON_TRIANGLE_CAPTURED2305", failure=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "native_sha256", "source_sha256", "cases",
        "parameter_updates", "none_gradient_steps", "exact_owner_rollbacks", "frames", "owner_observations",
        "complete_owner_bytes_read", "actual_torch_executed_this_run", "all_parent_training_gates_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
