#!/usr/bin/env python3
"""Compose all five guarded HIA increments and cold-build both complete applications."""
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
ROOT = RETAIN_BUILD_PROJECT.resolve(strict=True)
CURRENT = ROOT / "tools/current_runtime"
PARENT_SHA = "78da6325064c97f3626aafeb6baf564feae41c0ddfccdd348bf5bf4fd07d1e88"
PARENT_NATIVE_SHA = "1b371bf337195af2ac57256ead6e575e9bacb737518c7e8fc9b28be5a582369b"
TOOLS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
    "linker_image16": "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary file required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, field) == getattr(after, field) for field in fields)
         and len(raw) == before.st_size, "file changed during complete read: " + str(path))
    return raw


def identity(path):
    raw = read(path)
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def dump(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(raw)
    temporary.replace(path)


def inventory(directory):
    result = {}
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "ordinary build product: " + str(path))
        if path.is_file() and path.relative_to(directory).as_posix() != "build.json":
            result[path.relative_to(directory).as_posix()] = identity(path)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("compiler", "linker-image16", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--linker", type=Path, help="Fixed input32 linker, required to reconstruct the parent.")
    parser.add_argument("--parent", type=Path, required=True, help="Exact complete3167 source; complete parameter-NaN donor and all thirteen original union inputs are required separately.")
    for parent_input in ("parameter-nan-source", "parent3152", "strided-source", "binary-source", "parent3150", "parent3147", "parent3146", "parent3143", "parent3131", "parent3125", "chain-parent", "saved-donor", "seed-parent", "base3112"):
        parser.add_argument("--" + parent_input, type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=1800, help="Seconds per source/build stage.")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use python3 -I -S -B with assertions enabled")
    need(args.timeout > 0, "positive stage timeout")
    need(args.parent is not None, "the exact whole3167 repaired-union parent is required")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    started = time.monotonic()
    report = {
        "schema": "heptatorch.f64-training-union3168.paired-build.v2",
        "status": "BUILDING",
        "build_derivation": CLONE_BUILD_DERIVATION,
        "parent_runtime_qualification_transferred": False,
        "inputs": {}, "child_reports": {}, "processes": [],
        "parent_mode": "provided_exact_3167" if args.parent else "reconstructed_and_cold_built_2743",
        "native_toolchain_rebuilt": False,
        "native_application_built": False,
        "native_application_executed": False,
        "torch_executed": False, "runtime_qualified": False,
        "full_pytorch_rewrite_complete": False,
        "timeout_cleanup_scope": "The direct process group; inherited nested sessions are not separately enumerated.",
    }

    def save():
        dump(output / "report.json", report)

    def bind(path, expected=None):
        path = Path(path)
        path = (path if path.is_absolute() else ROOT / path).absolute()
        actual = identity(path)
        if isinstance(expected, str):
            need(actual["sha256"] == expected, "fixed complete input: " + str(path))
        elif expected is not None:
            need(all(actual[key] == expected[key] for key in ("bytes", "sha256")),
                 "child-reported complete input: " + str(path))
        previous = report["inputs"].get(str(path))
        need(previous is None or previous == actual, "previously bound input changed: " + str(path))
        report["inputs"][str(path)] = actual
        return path

    def child(label, path, status):
        value = json.loads(read(path))
        need(value["status"] == status, "successful child report: " + label)
        report["child_reports"][label] = {"path": str(path), **identity(path)}
        for key in ("inputs", "input_files"):
            for filename, expected in value.get(key, {}).items():
                actual_path = expected.get("path", filename) if isinstance(expected, dict) else filename
                bind(actual_path, expected)
        return value

    def run(label, script, arguments):
        script = bind(script)
        directory = output / "processes" / label
        directory.mkdir()
        argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        row = {"stage": label, "argv": argv, "timed_out": False, "stdout_EOF": False, "stderr_EOF": False}
        began = time.monotonic()
        with subprocess.Popen(argv, cwd=ROOT, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              start_new_session=True) as process:
            try:
                stdout, stderr = process.communicate(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                stdout, stderr = process.communicate()
                row["timed_out"] = True
            row.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        (directory / "stdout.bin").write_bytes(stdout)
        (directory / "stderr.bin").write_bytes(stderr)
        row.update(elapsed_seconds=time.monotonic() - began,
                   stdout=identity(directory / "stdout.bin"), stderr=identity(directory / "stderr.bin"))
        dump(directory / "process.json", row)
        report["processes"].append(row)
        save()
        need(not row["timed_out"] and row["exit_code"] == 0 and not stderr,
             "stage failed; original streams retained: " + label)
        print(label + ": complete", flush=True)

    try:
        bind(__file__)
        bind(CLONE_BUILD_ORIGINAL, CLONE_BUILD_ORIGINAL_SHA)
        for filename, expected in UNION_COMPLETE_BUILDER_INPUTS.items():
            bind(filename, expected)
        for path in sorted(HERE.rglob("*")):
            need(not path.is_symlink(), "ordinary extension package")
            if path.is_file() and "__pycache__" not in path.parts:
                bind(path)
        tool_paths = {}
        for name, expected in TOOLS.items():
            path = getattr(args, name)
            if path is not None:
                tool_paths[name] = bind(path, expected)
        if args.parent:
            parent = bind(args.parent, PARENT_SHA)
        else:
            run("parent2743", CURRENT / "triangle_captured_training_v1/build.py", [
                "--compiler", tool_paths["compiler"], "--linker", tool_paths["linker"],
                "--linker-image16", tool_paths["linker_image16"], "--output", output / "parent2743",
                "--timeout", args.timeout])
            previous = child("parent2743", output / "parent2743/report.json",
                             "PASS_TRIANGLE_CAPTURED_PAIRED_COLD_BUILD_ONLY")
            need(previous["all_inputs_unchanged"] and previous["complete_products_identical"]
                 and previous["complete_parent_inverse"] and previous["functions"] == 2743
                 and previous["native_sha256"] == PARENT_NATIVE_SHA,
                 "complete fixed shared-parent paired cold build")
            parent = bind(output / "parent2743/native-first/runtime.hepta", PARENT_SHA)
        parent_raw = read(parent)
        need(len(re.findall(rb"^fn ", parent_raw, re.M)) == 3167, "complete 3167 parent function census")
        report["parent"] = {"path": str(parent), **identity(parent), "functions": 3167}

        run("compose", HERE / "compose.py", ["--parent", parent,
            "--parameter-nan-source", bind(args.parameter_nan_source, {"bytes":10303788,"sha256":"23586dda1812e468f875b2cff0e9face38bb750874d0ea7726cd7db248249063"}),
            "--parent3152", bind(args.parent3152, {"bytes":10305105,"sha256":"281c6a06c73978cab0b4c4bd7c2aebb9495ba66ac76fdeb0337b6ead815152e3"}),
            "--strided-source", bind(args.strided_source, {"bytes":10302617,"sha256":"3093c9717719a0eca3552d2f087e12e606030e7fad6613fd6b2140d2a3548b00"}),
            "--binary-source", bind(args.binary_source, {"bytes":10346908,"sha256":"b67fb776f1e55ed7529b75dd6a83303a006916c324d47f57949f3a417ad693eb"}),
            "--parent3150", bind(args.parent3150, {"bytes":10302012,"sha256":"c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3"}),
            "--parent3147", bind(args.parent3147, {"bytes":10297811,"sha256":"3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0"}),
            "--parent3146", bind(args.parent3146, {"bytes":10296955,"sha256":"f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824"}),
            "--parent3143", bind(args.parent3143, {"bytes":10291637,"sha256":"7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c"}),
            "--parent3131", bind(args.parent3131, {"bytes":10248806,"sha256":"bb9456e4961112ca321fed5d5219b247c34116b58f87bdfcf44dac93eab82b9d"}),
            "--parent3125", bind(args.parent3125, {"bytes":10237090,"sha256":"16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"}),
            "--chain-parent", bind(args.chain_parent, {"bytes":10198862,"sha256":"2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d"}),
            "--saved-donor", bind(args.saved_donor, {"bytes":10020515,"sha256":"c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393"}),
            "--seed-parent", bind(args.seed_parent, {"bytes":9219023,"sha256":"768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b"}),
            "--base3112", bind(args.base3112, {"bytes":10173445,"sha256":"2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17"}),
            "--output", output / "composed"])
        admission = child("compose", output / "composed/source-admission.json",
                          "PASS_COMPLETE_SOURCE_INVERSE")
        aggregate = bind(output / "composed/aggregate.hepta")
        source = identity(aggregate)
        count = len(re.findall(rb"^fn ", read(aggregate), re.M))
        need(admission["graft"]["complete_parent_inverse"] and admission["graft"]["parent"]["sha256"] == PARENT_SHA
             and admission["source"] == source and admission["functions"] == count and count == 3168,
             "complete triangular source and whole fixed parent inverse")
        report.update(source=source, functions=count)

        partition = CURRENT / "integrated_is_set_to1317_v1"
        for path in (partition / "partition_portable.py", partition / "build_portable.py",
                     partition / "rng03.hepta", partition / "owners.hepta",
                     CURRENT / "linker_input32_v1/portable.py",
                     CURRENT / "linker_image16_v1/portable.py",
                     CURRENT / "linker_image16_v1/native-lock.json",
                     ROOT / "tools/stack_budget/inspect_stack.py"):
            bind(path)
        run("partition", partition / "partition_portable.py", [
            "--runtime", aggregate, "--rng", partition / "rng03.hepta",
            "--owners", partition / "owners.hepta", "--name", "f64-training-union3168-v2",
            "--prefix", "hiaf64trainingunion3168", "--output", output / "source"])
        child("partition", output / "source/partition.json", "SOURCE_CHECKED_NATIVE_NOT_RUN")
        builds = {}
        for label in ("native-first", "native-second"):
            directory = output / label
            run(label, CURRENT / "linker_image16_v1/portable.py", [
                "--manifest", output / "source/manifest.json", "--source-root", output / "source",
                "--compiler", tool_paths["compiler"], "--linker", tool_paths["linker_image16"],
                "--output", directory])
            native = child(label, directory / "build.json", "PASS_NATIVE_BUILD_ONLY")
            need(native["functions"] == count and native["source_sha256"] == source["sha256"]
                 and not native["objects_reused"] and native["all_inputs_unchanged"]
                 and native["compiler_sha256"] == TOOLS["compiler"]
                 and native["linker_sha256"] == TOOLS["linker_image16"]
                 and native["native_sha256"] == identity(directory / "heptatorch")["sha256"]
                 and len(native["processes"]) == native["units_planned"] + 1,
                 "all original cold compile, link and input predicates: " + label)
            need(native["limits"]["image_bytes"] == 16777216
                 and native["linker_image16_derivation"]["complete_original_source_inverse"],
                 "separately pinned image16 linker with full portable builder inverse")
            products = inventory(directory)
            required = {"heptatorch", "runtime.hepta", "manifest.json", "link.request.bin", "link.stderr",
                        "toolchain/stack-module-compiler", "toolchain/stack-linker-session"}
            for unit in native["units"]:
                required.update(unit["name"] + suffix for suffix in (".hepta", ".o", ".stderr"))
            need(set(products) == required, "exact complete cold product inventory: " + label)
            builds[label] = {"path": str(directory), "native_sha256": native["native_sha256"],
                             "units": native["units_planned"], "artifacts": products}
            print(json.dumps({"stage": label, "status": native["status"], "functions": count,
                              "units": native["units_planned"], "source_sha256": source["sha256"],
                              "native_sha256": native["native_sha256"],
                              "complete_artifacts": len(products)}, sort_keys=True), flush=True)
        need(builds["native-first"]["artifacts"] == builds["native-second"]["artifacts"],
             "every complete source, object, tool, linker request and native image must reproduce")
        for filename, expected in report["inputs"].items():
            need(identity(filename) == expected, "complete bound input changed after both builds: " + filename)
        for label, expected in report["child_reports"].items():
            need(identity(expected["path"]) == {key: expected[key] for key in ("bytes", "sha256")},
                 "complete child report changed: " + label)
        for label, result in builds.items():
            need(inventory(Path(result["path"])) == result["artifacts"],
                 "complete cold products changed after paired comparison: " + label)
        report.update(status="PASS_F64_TRAINING_UNION3168_PAIRED_COLD_BUILD_ONLY", native_application_built=True,
                      native_sha256=builds["native-first"]["native_sha256"], builds=builds,
                      complete_products_identical=True,
                      paired_artifacts=len(builds["native-first"]["artifacts"]),
                      all_inputs_unchanged=True, complete_parent_inverse=True)
    except BaseException as error:
        report.update(status="FAIL_F64_TRAINING_UNION3168_BUILD", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        save()
    print(json.dumps({key: report[key] for key in ("status", "functions", "native_sha256",
                     "paired_artifacts", "complete_products_identical", "runtime_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
