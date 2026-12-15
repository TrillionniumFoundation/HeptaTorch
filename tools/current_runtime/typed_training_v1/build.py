#!/usr/bin/env python3
"""Compose fixed typed SGD stages and cold-build their complete native application."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = ROOT / "tools/current_runtime"
BASE = (2191, "e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d")
STAGES = (
    ("sgd229", "typed_sgd229_v1", 2198,
     "9dc36c233e1b10a5775e94b2226223469756e2159bf48687c36954d5c96289da"),
    ("ieee", "typed_sgd_ieee_v1", 2201,
     "0218f6e081281abd2a3c8401e12d775fa2d84140395a68192ba128658af3a901"),
    ("readonly", "typed_view_readonly_v1", 2203,
     "527eb76939c166d30f565ebe4144742f6f0559e1f0d1780783b4533ce1b9437a"),
    ("empty", "typed_empty_backward_v1", 2210,
     "d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58"),
)
TOOLS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
    "linker_image16": "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda item: (item.st_dev, item.st_ino, item.st_mode, item.st_size,
                           item.st_mtime_ns, item.st_ctime_ns)
    need(fields(before) == fields(after) and len(raw) == before.st_size,
         "input changed during complete read: " + str(path))
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def source_identity(path, expected):
    raw = read(path)
    functions = len(re.findall(rb"^fn ", raw, re.M))
    digest = hashlib.sha256(raw).hexdigest()
    need((functions, digest) == expected, "complete fixed source required: " + str(path))
    return dict(path=str(path), bytes=len(raw), sha256=digest, functions=functions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("compiler", "linker", "linker-image16", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--unified-source", type=Path,
                        help="Use the exact guarded2191 whole source; otherwise reconstruct it.")
    parser.add_argument("--source2019", type=Path)
    old = parser.add_mutually_exclusive_group()
    old.add_argument("--source2077", type=Path)
    old.add_argument("--original1572", type=Path)
    parser.add_argument("--ca-bundle", type=Path)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    need(args.timeout > 0, "positive stage timeout")
    need(not args.unified_source or not any((args.source2019, args.source2077, args.original1572,
                                            args.ca_bundle)),
         "provided guarded source and reconstruction options are mutually exclusive")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    started = time.monotonic()
    report = dict(schema="heptatorch.typed-training-build.v1", status="BUILDING",
                  inputs={}, child_reports={}, sources={}, processes=[],
                  parent_mode="provided_exact_guarded2191" if args.unified_source else "reconstructed",
                  native_application_built=False, native_application_executed=False,
                  native_toolchain_rebuilt=False, runtime_qualified=False, tests_executed=False,
                  torch_executed=False, full_pytorch_rewrite_complete=False,
                  all_transitive_constructor_inputs_discovered=False,
                  input_scope="Coordinator inputs and complete input maps reported by admitted child stages.")

    def save():
        dump(output / "report.json", report)

    def bind(path, expected=None):
        path = Path(path)
        path = (path if path.is_absolute() else ROOT / path).absolute()
        actual = identity(path)
        if isinstance(expected, str):
            need(actual["sha256"] == expected, "child-reported full input hash: " + str(path))
            expected = actual
        if expected is not None:
            need(actual == {key: expected[key] for key in ("bytes", "sha256")},
                 "child-reported complete input changed: " + str(path))
            if "git_blob_sha1" in expected:
                raw = read(path)
                value = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
                need(value == expected["git_blob_sha1"], "child-reported Git blob changed: " + str(path))
        previous = report["inputs"].get(str(path))
        need(previous is None or previous == actual, "previously bound input changed: " + str(path))
        report["inputs"][str(path)] = actual
        return path

    def bind_package(package):
        for path in sorted((CURRENT / package).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                if path.suffix in (".py", ".js", ".hepta", ".h", ".hpp") or path.name in (
                        "LICENSE", "upstream-source-lock.json"):
                    bind(path)

    def child_report(label, path, status):
        value = json.loads(read(path))
        need(value["status"] == status, "complete successful child report: " + label)
        report["child_reports"][label] = dict(path=str(path), **identity(path))
        for key in ("inputs", "input_files"):
            for filename, expected in value.get(key, {}).items():
                declared_path = expected.get("path", filename) if isinstance(expected, dict) else filename
                bind(declared_path, expected)
        return value

    def run(label, script, arguments):
        script = bind(script)
        directory = output / "processes" / label
        directory.mkdir()
        argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        row = dict(stage=label, argv=argv, timed_out=False)
        before = time.monotonic()
        with (directory / "stdout.bin").open("wb") as stdout, (directory / "stderr.bin").open("wb") as stderr:
            with subprocess.Popen(argv, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=stdout,
                                  stderr=stderr, start_new_session=True) as process:
                try:
                    process.wait(timeout=args.timeout)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                    row["timed_out"] = True
                row["exit_code"] = process.returncode
        row.update(stdout=identity(directory / "stdout.bin"), stderr=identity(directory / "stderr.bin"),
                   elapsed_seconds=time.monotonic() - before)
        dump(directory / "process.json", row)
        report["processes"].append(row)
        save()
        need(not row["timed_out"] and row["exit_code"] == 0 and row["stderr"]["bytes"] == 0,
             "stage failed; complete outputs retained: " + label)
        print(label + ": complete", flush=True)

    try:
        bind(__file__)
        native_tools = {name: bind(getattr(args, name)) for name in TOOLS}
        for name, digest in TOOLS.items():
            need(identity(native_tools[name])["sha256"] == digest, "fixed native tool: " + name)
        if args.unified_source:
            parent = bind(args.unified_source)
        else:
            command = ["--compiler", native_tools["compiler"], "--linker", native_tools["linker"],
                       "--timeout", args.timeout, "--output", output / "unified"]
            for name in ("source2019", "source2077", "original1572", "ca_bundle"):
                path = getattr(args, name)
                if path is not None:
                    command += ["--" + name.replace("_", "-"), bind(path)]
            run("unified", CURRENT / "unified_autograd_v1/build.py", command)
            base_report = child_report("unified", output / "unified/report.json", "PASS_UNIFIED_NATIVE_BUILD_ONLY")
            need(base_report["all_inputs_unchanged"] and base_report["functions"] == BASE[0],
                 "fixed complete unified parent build")
            for label, item in base_report["child_reports"].items():
                nested_path = Path(item["path"])
                need(identity(nested_path) == {key: item[key] for key in ("bytes", "sha256")},
                     "bound unified child report")
                nested_status = json.loads(read(nested_path))["status"]
                child_report("unified/" + label, nested_path, nested_status)
            parent = output / "unified/native/runtime.hepta"
        report["sources"]["guarded2191"] = source_identity(parent, BASE)
        for label, package, count, digest in STAGES:
            bind_package(package)
            run(label, CURRENT / package / "compose.py", ["--parent", parent, "--output", output / label])
            admission = child_report(label, output / label / "source-admission.json", "PASS_COMPLETE_SOURCE_INVERSE")
            need(admission["complete_parent_inverse"] and admission["functions"] == count,
                 "complete source inverse: " + label)
            parent = output / label / "aggregate.hepta"
            report["sources"][label] = source_identity(parent, (count, digest))
            need(admission["source"] == identity(parent), "source admission matches whole emitted source")
            save()

        registry = ROOT / "tools/protocol_extensions_v1"
        bind(registry / "registry.json")
        run("protocol-registry", registry / "check.py", ["--runtime", parent, "--require", "225,226,227,229",
                                                        "--output", output / "protocol-registry.json"])
        child_report("protocol-registry", output / "protocol-registry.json",
                     "PASS_REGISTERED_EXTENSION_RUNTIME_SOURCE_CONSISTENCY")
        partition = CURRENT / "integrated_is_set_to1317_v1"
        bind_package("linker_image16_v1")
        bind(CURRENT / "linker_image16_v1/native-lock.json")
        for path in (partition / "partition_portable.py", partition / "build_portable.py", partition / "rng03.hepta",
                     partition / "owners.hepta", CURRENT / "linker_input32_v1/portable.py",
                     ROOT / "tools/stack_budget/inspect_stack.py"):
            bind(path)
        run("partition", partition / "partition_portable.py",
            ["--runtime", parent, "--rng", partition / "rng03.hepta", "--owners", partition / "owners.hepta",
             "--name", "typed-empty-backward2210-v1", "--prefix", "hiatempty", "--output", output / "source"])
        child_report("partition", output / "source/partition.json", "SOURCE_CHECKED_NATIVE_NOT_RUN")
        run("native", CURRENT / "linker_image16_v1/portable.py",
            ["--manifest", output / "source/manifest.json", "--source-root", output / "source",
             "--compiler", native_tools["compiler"], "--linker", native_tools["linker_image16"], "--output", output / "native"])
        native_report = child_report("native", output / "native/build.json", "PASS_NATIVE_BUILD_ONLY")
        native = identity(output / "native/heptatorch")
        final_label, _, count, digest = STAGES[-1]
        need(native_report["functions"] == count and native_report["units_planned"] == 40
             and native_report["source_sha256"] == digest and not native_report["objects_reused"]
             and native_report["all_inputs_unchanged"] and native_report["native_sha256"] == native["sha256"]
             and len(native_report["processes"]) == 41, "complete fresh forty-unit native application")
        need(native_report["linker_sha256"] == TOOLS["linker_image16"]
             and native_report["limits"]["image_bytes"] == 16777216
             and native_report["linker_image16_derivation"]["complete_original_source_inverse"],
             "separately pinned image16 linker and unchanged original build predicates")
        for filename, expected in report["inputs"].items():
            need(identity(filename) == expected, "input changed after final native build: " + filename)
        for label, expected in report["sources"].items():
            need(source_identity(Path(expected["path"]), (expected["functions"], expected["sha256"])) == expected,
                 "complete source stage changed: " + label)
        for label, expected in report["child_reports"].items():
            need(identity(expected["path"]) == {key: expected[key] for key in ("bytes", "sha256")},
                 "complete child report changed: " + label)
        report.update(status="PASS_TYPED_TRAINING_NATIVE_BUILD_ONLY", native_application_built=True,
                      functions=count, units=40, final_compile_link_processes=41, final_source_stage=final_label,
                      native_path=str(output / "native/heptatorch"), native=native,
                      all_reported_inputs_rechecked_after_final_build=True,
                      all_declared_source_inverses_passed=True)
    except BaseException as error:
        report.update(status="FAIL_TYPED_TRAINING_BUILD", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        save()
    print(json.dumps({key: report[key] for key in ("status", "functions", "units", "native", "parent_mode",
                      "all_reported_inputs_rechecked_after_final_build", "runtime_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
