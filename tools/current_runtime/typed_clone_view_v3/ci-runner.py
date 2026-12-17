#!/usr/bin/env python3
"""Run a new complete2743 source admission and paired native cold build in CI.

The separately restored2732 capsule is an immutable source/toolchain input.
No previous runtime numerical qualification is transferred to this candidate.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
SOURCE_PINS = dict(bytes=2911, sha256="5b20e2c496d8d39296f79a15d1aa7be965cc34deec1a9cf0166ad6ab6627f835")
CAPSULE_MANIFEST = dict(bytes=102503, sha256="39c5149ae06e4cd2dc4d8f3fd845ce13b9f6be5e567183d132362f2c19eab90d")
PARENT_SOURCE = dict(bytes=9043306, sha256="42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea")
SUPERVISOR = dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary whole source input " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, name) == getattr(after, name) for name in fields) and len(raw) == before.st_size,
         "stable whole input " + str(path))
    return raw

def save(path, value):
    with path.open("xb") as stream:
        stream.write(encoded(value))

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--capsule", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "python3 -I -S -B required")
    need(sys.version_info[:2] == (3, 12) and platform.system() == "Linux" and
         platform.machine() == "x86_64", "actual Linux x86_64 Python3.12 runner")
    capsule = args.capsule.resolve(strict=True)
    output = args.output.absolute()
    need(not output.exists() and not output.is_relative_to(capsule) and
         not capsule.is_relative_to(output), "separate fresh output")
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    report = dict(
        schema="heptatorch.typed-clone-of-view2743.independent-ci.recovery-v3",
        status="FAIL_INCOMPLETE", commit=os.environ.get("GITHUB_SHA"),
        run_id=os.environ.get("GITHUB_RUN_ID"), run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT"),
        python=sys.version, platform=platform.platform(), machine=platform.machine(),
        source_pin_manifest=SOURCE_PINS, parent_capsule_manifest=CAPSULE_MANIFEST,
        parent_source=PARENT_SOURCE, process_receipts=[], tensor_runtime_qualified=False,
        native_application_executed=False, Torch_executed=False, default_image_promoted=False,
        previous_numerical_qualifications_transferred=False, full_pytorch_rewrite_complete=False,
        old_unavailable_terminal_bytes_claimed=False,
    )
    try:
        manifest_raw = read(capsule / "capsule-manifest.json")
        need(pin(manifest_raw) == CAPSULE_MANIFEST, "whole original244-member capsule manifest")
        manifest = json.loads(manifest_raw)
        need(len(manifest["members"]) == 244 and manifest["source"] == PARENT_SOURCE,
             "exact original2732 input capsule")
        pins_raw = read(HERE / "source-pins.json")
        need(pin(pins_raw) == SOURCE_PINS, "whole new source-pins manifest")
        pins = json.loads(pins_raw)
        need(len(pins["files"]) == 10 and len({row["path"] for row in pins["files"]}) == 10,
             "ten unique new source files")
        new_inputs = {}
        for row in pins["files"]:
            name = row["path"]
            need(Path(name).name == name and row["mode"] == "100644", "single regular source component")
            raw = read(HERE / name)
            need(pin(raw) == {key:row[key] for key in ("bytes", "sha256")}, "whole new source " + name)
            git = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            need(git == row["blob"], "whole Git blob identity " + name)
            new_inputs[name] = raw
        def snapshot():
            observed = {}
            for name, row in manifest["members"].items():
                path = capsule / name
                raw = read(path)
                observed[name] = dict(**pin(raw), mode=path.stat().st_mode & 0o777)
                need(observed[name] == {key:row[key] for key in ("bytes", "sha256", "mode")},
                     "whole immutable capsule member " + name)
            return observed
        capsule_before = snapshot()
        need(pin(read(capsule / "runtime/aggregate.hepta")) == PARENT_SOURCE,
             "whole parent source used by actual compiler")
        project = output / "project"
        project.mkdir()
        copied = {}
        for name, row in manifest["members"].items():
            if not name.startswith("source/"):
                continue
            relative = name[len("source/"):]
            target = project / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            body = read(capsule / name)
            with target.open("xb") as stream:
                stream.write(body)
            target.chmod(row["mode"])
            need(pin(read(target)) == {key:row[key] for key in ("bytes", "sha256")}, "whole staged dependency")
            copied[relative] = row
        package = project / "tools/current_runtime/typed_clone_view_v3"
        package.mkdir(parents=True, exist_ok=False)
        for name, raw in new_inputs.items():
            with (package / name).open("xb") as stream:
                stream.write(raw)
            (package / name).chmod(0o644)
        supervisor_path = capsule / "source/tests/current_runtime_process.py"
        need(pin(read(supervisor_path)) == SUPERVISOR, "whole original process supervisor")
        spec = importlib.util.spec_from_file_location("typed_view2743_original_process_supervisor", supervisor_path)
        supervisor = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(supervisor)

        def execute(label, argv):
            directory = output / "processes" / label
            directory.mkdir()
            argv = [str(value) for value in argv]
            save(directory / "request.json", dict(argv=argv, cwd=str(project), timeout_seconds=1800))
            receipt = supervisor.execute(argv, directory, 1800, cwd=project)
            report["process_receipts"].append(dict(stage=label, receipt=receipt))
            need(json.loads(read(directory / "runner.json")) == receipt, "complete actual process receipt")
            for channel in ("stdout", "stderr"):
                need(pin(read(directory / ("runner." + channel))) ==
                     dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
                     "complete actual process stream " + channel)
            need(receipt["started"] and receipt["exit_code"] == 0 and
                 receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"] == 0,
                 "actual child exit0 and both complete streams")
            need(not receipt["forced_cleanup"] and not receipt.get("timed_out") and
                 not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"] and
                 not receipt["terminated_process_groups"], "no leftover actual descendants")
            return receipt

        execute("paired-cold", [
            sys.executable, "-I", "-S", "-B", package / "build.py",
            "--parent", capsule / "runtime/aggregate.hepta",
            "--compiler", capsule / "native/toolchain/stack-module-compiler",
            "--linker-image16", capsule / "native/toolchain/stack-linker-session",
            "--output", output / "paired",
        ])
        paired_raw = read(output / "paired/report.json")
        paired = json.loads(paired_raw)
        need(paired["status"] == "PASS_TYPED_CLONE_OF_VIEW2743_PAIRED_COLD_BUILD_ONLY" and
             paired["functions"] == 2743 and paired["parent"]["sha256"] == PARENT_SOURCE["sha256"] and
             paired["complete_products_identical"] and paired["all_inputs_unchanged"] and
             paired["complete_parent_inverse"] and not paired["runtime_qualified"],
             "complete actual new2743 paired cold result")
        admission_raw = read(output / "paired/composed/source-admission.json")
        admission = json.loads(admission_raw)
        need(admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE" and
             admission["complete_parent_inverse"] and admission["functions"] == 2743 and
             admission["unchanged_parent_functions"] == 2724 and
             admission["whole_native_callgraph_acyclic"] and admission["all_new_blocks_reachable"],
             "complete actual source and all call graph/block predicates")
        products = {}
        native_processes = 0
        for label in ("native-first", "native-second"):
            expected = paired["builds"][label]
            actual = {}
            for path in sorted((output / "paired" / label).rglob("*")):
                need(not path.is_symlink(), "no linked native products")
                if path.is_file() and path.relative_to(output / "paired" / label).as_posix() != "build.json":
                    actual[path.relative_to(output / "paired" / label).as_posix()] = pin(read(path))
            need(actual == expected["artifacts"], "every whole actual native product " + label)
            native = json.loads(read(output / "paired" / label / "build.json"))
            need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["functions"] == 2743 and
                 native["source_sha256"] == admission["source"]["sha256"] and
                 len(actual) == 3 * native["units_planned"] + 7, "all new native units/products")
            need(not native["objects_reused"] and native["all_inputs_unchanged"], "actual cold inputs")
            for row in native["processes"]:
                need(row["started"] and row["exit_code"] == 0 and row["stdout_EOF"] and
                     row["stderr_EOF"] and row["stderr_bytes"] == 0 and not row.get("timed_out"),
                     "every actual native process succeeded")
            native_processes += len(native["processes"])
            products[label] = actual
        need(products["native-first"] == products["native-second"], "every cold byte equal")
        need(snapshot() == capsule_before and read(capsule / "capsule-manifest.json") == manifest_raw,
             "all244 original capsule inputs unchanged")
        for name, raw in new_inputs.items():
            need(read(HERE / name) == read(package / name) == raw, "new complete source unchanged")
        need(read(HERE / "source-pins.json") == pins_raw, "source pins unchanged")
        report.update(
            status="PASS_TYPED_CLONE_OF_VIEW2743_SOURCE_AND_PAIRED_COLD_ONLY",
            functions=2743, parent_functions=2732, whole_parent_inverse=True,
            unchanged_parent_functions=2724, native_units=paired["builds"]["native-first"]["units"],
            native_processes=native_processes, products_each=len(products["native-first"]),
            complete_product_inventories=products, all_capsule_files_unchanged=True,
            source=admission["source"], native=products["native-first"]["heptatorch"],
            complete_source_admission=pin(admission_raw), complete_paired_report=pin(paired_raw),
            all_actual_cold_products_byte_identical=True, staged_original_source_files=len(copied),
            staged_original_sources=copied, exact_new_source_files=pins["files"],
        )
    except BaseException as error:
        report.update(status="FAIL_TYPED_CLONE_OF_VIEW2743_SOURCE_OR_COLD",
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    save(output / "report.json", report)
    print(json.dumps({key:report.get(key) for key in (
        "status", "functions", "native_units", "native_processes", "products_each",
        "source", "native", "error")}, sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_TYPED_CLONE_OF_VIEW2743_SOURCE_AND_PAIRED_COLD_ONLY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
