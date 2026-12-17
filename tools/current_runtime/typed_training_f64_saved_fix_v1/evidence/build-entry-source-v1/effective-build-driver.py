#!/usr/bin/env python3
"""Compose unified3061 Saved accumulation correction and cold-build every native unit with the fixed image16 linker."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = _BUILD_REPOSITORY
CURRENT = ROOT / "tools/current_runtime"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"


def identity(path):
    raw = Path(path).read_bytes()
    return dict(path=str(Path(path).resolve()), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default="7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker-image16", type=Path)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        parser.error("use Python -I -S -B with assertions enabled")
    if args.timeout <= 0:
        parser.error("positive process timeout required")
    if args.source_only and (args.compiler is not None or args.linker_image16 is not None):
        parser.error("source-only does not accept native tools")
    if not args.source_only and (args.compiler is None or args.linker_image16 is None):
        parser.error("native build requires compiler and image16 linker")
    spec = importlib.util.spec_from_file_location("logical_not_builder_compose", HERE / "compose.py")
    composer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(composer)
    source, admission = composer.compose(args.parent, args.expected_parent_sha256, ROOT, _BUILD_DONOR, _BUILD_PARENT_PACKAGE)
    tools = {}
    if not args.source_only:
        for name, path, expected in (("compiler", args.compiler, COMPILER), ("linker_image16", args.linker_image16, LINKER)):
            record = identity(path)
            _BUILD_NEED(record["sha256"] == expected, "exact native tool " + name)
            tools[name] = record
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    aggregate = output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (output / "source-admission.json").write_text(json.dumps(admission, sort_keys=True, indent=2) + "\n")
    report = dict(schema="heptatorch.f64-saved-unified3061.build.v1", status="RUNNING", parent=identity(args.parent),
                  source=identity(aggregate), functions=admission["functions"], tools=tools, processes=[],
                  builder=identity(Path(__file__)), source_admission=identity(output / "source-admission.json"),
                  whole_original_driver_inverse=_BUILD_DERIVATION,
                  original_driver=identity(_BUILD_ORIGINAL),
                  parent_build_driver=identity(_BUILD_PARENT_DRIVER),
                  native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    started = time.monotonic()

    def run(name, script, options):
        argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, options)]
        began, timed_out = time.monotonic(), False
        try:
            process = subprocess.run(argv, cwd=ROOT, capture_output=True, timeout=args.timeout)
            stdout, stderr, code = process.stdout, process.stderr, process.returncode
        except subprocess.TimeoutExpired as error:
            stdout, stderr, code = error.stdout or b"", error.stderr or b"", None
            timed_out = True
        (output / (name + ".stdout")).write_bytes(stdout)
        (output / (name + ".stderr")).write_bytes(stderr)
        record = dict(name=name, argv=argv, exit_code=code, timed_out=timed_out,
                      stdout_EOF=not timed_out, stderr_EOF=not timed_out, elapsed_seconds=time.monotonic() - began,
                      stdout=identity(output / (name + ".stdout")), stderr=identity(output / (name + ".stderr")))
        report["processes"].append(record)
        _BUILD_NEED(code == 0 and stderr == b"", "successful actual process " + name)

    try:
        if args.source_only:
            report["status"] = "PASS_COMPLETE_SOURCE_ONLY"
        else:
            partition = CURRENT / "integrated_is_set_to1317_v1"
            run("partition", partition / "partition_portable.py", [
                "--runtime", aggregate, "--rng", partition / "rng03.hepta", "--owners", partition / "owners.hepta",
                "--name", "f64-saved-unified3061-v1", "--prefix", "hiaunified3061", "--output", output / "source"])
            run("native", CURRENT / "linker_image16_v1/portable.py", [
                "--manifest", output / "source/manifest.json", "--source-root", output / "source",
                "--compiler", args.compiler.resolve(), "--linker", args.linker_image16.resolve(), "--output", output / "native"])
            native = json.loads((output / "native/build.json").read_bytes())
            _BUILD_NEED(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["objects_reused"] is False
                          and native["source_sha256"] == report["source"]["sha256"]
                          and native["functions"] == report["functions"], "entire fresh native build of composed source")
            report.update(status="PASS_COMPLETE_NATIVE_BUILD_ONLY", native_build=identity(output / "native/build.json"),
                          native=identity(output / "native/heptatorch"), units=native["units_planned"])
        current_source, current_admission = composer.compose(args.parent, args.expected_parent_sha256, ROOT, _BUILD_DONOR, _BUILD_PARENT_PACKAGE)
        _BUILD_NEED(current_source == source and current_admission == admission, "complete composition inputs unchanged")
        for name, record in tools.items():
            _BUILD_NEED(identity(record["path"]) == record, "actual native tool unchanged " + name)
        _BUILD_NEED(identity(Path(__file__)) == report["builder"], "whole builder source unchanged")
        _BUILD_NEED(identity(_BUILD_ORIGINAL) == report["original_driver"],
                    "whole original native driver unchanged")
        _BUILD_NEED(identity(_BUILD_PARENT_DRIVER) == report["parent_build_driver"],
                    "whole original unified3056 driver unchanged")
    except BaseException:
        report.update(status="FAIL_BUILD_ATTEMPT_RETAINED", traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        (output / "build.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
