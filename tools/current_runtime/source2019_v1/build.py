#!/usr/bin/env python3
"""Reconstruct fixed HIA2019 with original constructors; optionally cold-build ELF."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = ROOT / "tools/current_runtime"
SOURCE_SHA256 = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
COMPILER_SHA256 = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER_SHA256 = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"


def identity(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("ordinary complete input required: " + str(path))
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def write_json(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        parser.error("use python3 -I -S -B without optimization")
    if bool(args.compiler) != bool(args.linker):
        parser.error("--compiler and --linker must be supplied together")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    stages = output / "stages"
    stages.mkdir()
    report = dict(schema="heptatorch.source2019-build.v1", status="RUNNING",
        expected_source_sha256=SOURCE_SHA256, repository=str(ROOT),
        source_constructors_modified=False, inherited_native_artifacts_used=False,
        processes=[], source_stages=[], inputs={}, native_toolchain_rebuilt=False,
        native_application_built=False, native_application_executed=False,
        torch_executed=False, runtime_qualified=False,
        original_ancestor_cold_build_gates_executed=False, full_pytorch_rewrite_complete=False)

    def save():
        write_json(output / "report.json", report)

    def run(label, script, arguments):
        script = script.resolve(strict=True)
        before = identity(script)
        report["inputs"][str(script)] = before
        command = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        destination = output / "processes" / label
        destination.mkdir()
        started = time.monotonic()
        try:
            result = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=args.timeout)
            stdout, stderr = result.stdout, result.stderr
            receipt = dict(argv=command, exit_code=result.returncode, timed_out=False,
                           stdout_EOF=True, stderr_EOF=True)
        except subprocess.TimeoutExpired as error:
            stdout, stderr = error.stdout or b"", error.stderr or b""
            receipt = dict(argv=command, exit_code=None, timed_out=True,
                           stdout_EOF=False, stderr_EOF=False)
        (destination / "stdout.bin").write_bytes(stdout)
        (destination / "stderr.bin").write_bytes(stderr)
        receipt.update(elapsed_seconds=time.monotonic() - started, stdout_bytes=len(stdout),
            stderr_bytes=len(stderr), stdout_sha256=hashlib.sha256(stdout).hexdigest(),
            stderr_sha256=hashlib.sha256(stderr).hexdigest(), script=before)
        write_json(destination / "process.json", receipt)
        report["processes"].append(dict(stage=label, **receipt))
        save()
        if receipt["exit_code"] != 0 or receipt["timed_out"] or stderr:
            sys.stderr.buffer.write(stderr)
            raise ValueError("stage failed; original available streams retained: " + label)
        if identity(script) != before:
            raise ValueError("stage script changed: " + label)
        print(label + ": complete", flush=True)

    def compose(label, package, arguments):
        target = stages / label
        run(label, CURRENT / package / "compose.py", [*arguments, "--output", target])
        aggregate, admission = target / "aggregate.hepta", target / "source-admission.json"
        report["source_stages"].append(dict(stage=label, source=identity(aggregate),
            admission=identity(admission), source_path=str(aggregate), admission_path=str(admission)))
        save()
        return aggregate

    try:
        run("float1660", CURRENT / "rankn_source_pipeline_v1/build.py", ["--output", stages / "float1660"])
        source = compose("common1877", "rankn_combined_v1", ["--float-source", stages / "float1660/aggregate.hepta"])
        source = compose("clone1888", "rankn_clone_common_v1", ["--parent", source])
        scalar = compose("scalar1893", "scalar_i64_decimal_v1", ["--parent", source])
        source = compose("flip1901", "rankn_flip_v1", ["--parent", scalar])
        baseline1907 = compose("integrated1907", "scalar_float_fill_v1", ["--parent", source, "--baseline", scalar])
        source = compose("rawbool", "rankn_flip_rawbool_v2", ["--parent", baseline1907])
        baseline1923 = compose("integrated1923", "rankn_as_strided_vjp_v1", ["--parent", source, "--baseline", baseline1907])
        source = baseline1923
        for label, package in (("overlap1933", "rankn_as_strided_vjp_overlap_v1"),
                               ("geometry1941", "rankn_as_strided_vjp_geometry_v1"),
                               ("base1952", "rankn_as_strided_vjp_base_overlap_v1")):
            source = compose(label, package, ["--parent", source, "--baseline", baseline1923])
        source = compose("adview1972", "rankn_adview_common_v1", ["--parent", source])
        parent1988 = compose("typed1988", "typed_view_vjp_common_v1", ["--parent", source])
        children = {}
        for opcode, family in (("213", "geometry_common"), ("214", "empty_alias"), ("215", "zero_stride")):
            children[opcode] = compose("child" + opcode, "typed_view_vjp_" + family + "_v1", ["--parent", parent1988])
        arguments = ["--parent", parent1988]
        for opcode, source in children.items():
            arguments.extend(["--child" + opcode, source])
        final = compose("combined2019", "typed_view_vjp_combined_v1", arguments)
        actual = identity(final)
        functions = len(re.findall(rb"^fn ", final.read_bytes(), re.M))
        if actual["sha256"] != SOURCE_SHA256 or functions != 2019:
            raise ValueError("complete fixed 2019-function source identity required")
        shutil.copyfile(final, output / "aggregate.hepta")
        if identity(output / "aggregate.hepta") != actual:
            raise ValueError("complete aggregate readback differs")
        report.update(status="PASS_COMPLETE_SOURCE_BUILD_ONLY", source=actual,
                      functions=functions, source_path=str(output / "aggregate.hepta"))
        if args.compiler:
            compiler, linker = args.compiler.resolve(strict=True), args.linker.resolve(strict=True)
            for path, expected in ((compiler, COMPILER_SHA256), (linker, LINKER_SHA256)):
                if identity(path)["sha256"] != expected:
                    raise ValueError("fixed native tool identity required: " + str(path))
                report["inputs"][str(path)] = identity(path)
            partition = CURRENT / "integrated_is_set_to1317_v1"
            run("partition", partition / "partition_portable.py", [
                "--runtime", output / "aggregate.hepta", "--rng", partition / "rng03.hepta",
                "--owners", partition / "owners.hepta", "--name", "common-typed-view-combined216-v1",
                "--prefix", "hiatvjp216", "--output", output / "source"])
            run("native", CURRENT / "linker_input32_v1/portable.py", [
                "--manifest", output / "source/manifest.json", "--source-root", output / "source",
                "--compiler", compiler, "--linker", linker, "--output", output / "native"])
            build = json.loads((output / "native/build.json").read_bytes())
            if not (build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 2019
                    and build["source_sha256"] == SOURCE_SHA256 and build["units_planned"] == 37
                    and build["objects_reused"] is False and build["all_inputs_unchanged"] is True):
                raise ValueError("complete fresh 37-unit native build required")
            report.update(status="PASS_NATIVE_BUILD_ONLY", native_application_built=True,
                native_sha256=build["native_sha256"], units=37,
                native_build=identity(output / "native/build.json"), native_directory=str(output / "native"))
        for path, expected in report["inputs"].items():
            if identity(Path(path)) != expected:
                raise ValueError("build input changed: " + path)
        for row in report["source_stages"]:
            if identity(Path(row["source_path"])) != row["source"] or identity(Path(row["admission_path"])) != row["admission"]:
                raise ValueError("source stage changed: " + row["stage"])
        report["all_inputs_unchanged"] = True
    except BaseException as error:
        report.update(status="FAIL_BUILD", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        save()
    print(json.dumps({key: report[key] for key in (
        "status", "functions", "source", "native_application_built", "runtime_qualified",
        "original_ancestor_cold_build_gates_executed", "full_pytorch_rewrite_complete")}, sort_keys=True))


if __name__ == "__main__":
    main()

