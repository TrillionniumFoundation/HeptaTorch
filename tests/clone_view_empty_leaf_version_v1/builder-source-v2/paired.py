#!/usr/bin/env python3
"""Compose typed clone-to-view HIA chains and cold-build both complete applications."""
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
ROOT = None
CURRENT = None
PARENT_SHA = "2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8"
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
    global ROOT, CURRENT
    verify_source()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project",type=Path,required=True)
    for name in ("compiler", "linker-image16", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--linker", type=Path, help="Fixed input32 linker, required to reconstruct the parent.")
    parser.add_argument("--parent", type=Path, required=True, help="Exact complete frozen typed-retained-view2748 source.")
    parser.add_argument("--timeout", type=int, default=1800, help="Seconds per source/build stage.")
    args = parser.parse_args()
    ROOT=args.project.resolve(strict=True)
    CURRENT=ROOT/"tools/current_runtime"
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use python3 -I -S -B with assertions enabled")
    need(args.timeout > 0, "positive stage timeout")
    need(args.parent is not None, "the exact whole frozen2748 parent is required")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    started = time.monotonic()
    report = {
        "schema": "heptatorch.typed-clone-view2774.paired-build.v1",
        "status": "BUILDING",
        "build_derivation": json.loads(read(HERE/"paired-source-inverse.json")),
        "parent_runtime_qualification_transferred": False,
        "inputs": {}, "child_reports": {}, "processes": [],
        "parent_mode": "provided_exact_2774_v12",
        "new_leaf_gradient_version_successor": True,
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
            row.update(pid=process.pid, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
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
        bind(HERE/"basis-v12-paired-build.py","6dc72f823a9e29af2f203bb121e55c4203940671b8ffe5e649ec712ab268d305")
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
        need(len(re.findall(rb"^fn ", parent_raw, re.M)) == 2774, "complete exact v12 2774 parent function census")
        report["parent"] = {"path": str(parent), **identity(parent), "functions": 2774}

        run("compose", HERE / "compose.py", ["--parent", parent, "--output", output / "composed"])
        admission = child("compose", output / "composed/source-inverse.json",
                          "PASS_COMPLETE_SOURCE_INVERSE_ONLY")
        aggregate = bind(output / "composed/aggregate.hepta")
        source = identity(aggregate)
        count = len(re.findall(rb"^fn ", read(aggregate), re.M))
        need(admission["parent"]["sha256"] == PARENT_SHA and
             {k:admission["derived"][k] for k in ("bytes","sha256")} == source and count == 2774 and
             admission["all2774_function_names_unchanged"] is True and admission["unchanged_function_count"] == 2773 and
             admission["function"] == "cloneview2748_chain_backward",
             "whole exact v12 source inverse and single-function empty-gradient successor")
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
            "--owners", partition / "owners.hepta", "--name", "typed-clone-view2774-v1",
            "--prefix", "hiacview", "--output", output / "source"])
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
        report.update(status="PASS_TYPED_CLONE_VIEW_CHAIN2774_PAIRED_COLD_BUILD_ONLY", native_application_built=True,
                      native_sha256=builds["native-first"]["native_sha256"], builds=builds,
                      complete_products_identical=True,
                      paired_artifacts=len(builds["native-first"]["artifacts"]),
                      all_inputs_unchanged=True, complete_parent_inverse=True)
    except BaseException as error:
        report.update(status="FAIL_TYPED_CLONE_VIEW_CHAIN2774_BUILD", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        save()
    print(json.dumps({key: report[key] for key in ("status", "functions", "native_sha256",
                     "paired_artifacts", "complete_products_identical", "runtime_qualified")}, sort_keys=True))


def verify_source():
    basis=read(HERE/"basis-v12-paired-build.py")
    proof=json.loads(read(HERE/"paired-source-inverse.json"))
    need(dict(bytes=len(basis),sha256=hashlib.sha256(basis).hexdigest())=={k:proof["basis"][k] for k in ("bytes","sha256")},"whole original v12 paired builder")
    new=basis.decode()
    for edit in proof["edits"]:
        need(new.count(edit["before"])==edit["count"],"counted paired forward edit")
        new=new.replace(edit["before"],edit["after"])
    current=read(__file__)
    need(new.encode()==current,"whole current paired source equals explicit derivation")
    back=new
    for edit in reversed(proof["edits"]):
        need(back.count(edit["after"])==edit["count"],"counted paired reverse edit")
        back=back.replace(edit["after"],edit["before"])
    need(back.encode()==basis,"complete prior build predicates recovered")
    expected=json.loads(read(HERE/"producer-manifest.json"))
    actual={p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
    need(actual==set(expected["files"])|{"producer-manifest.json"},"all and only frozen paired producer")
    for name,pin in expected["files"].items():
        b=read(HERE/name)
        need(identity(HERE/name)=={k:pin[k] for k in ("bytes","sha256")} and
             hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()==pin["blob"],"entire frozen paired producer bytes and Git identity")


if __name__ == "__main__":
    main()
