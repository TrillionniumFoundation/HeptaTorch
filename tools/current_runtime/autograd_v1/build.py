#!/usr/bin/env python3
"""Build the complete HIA typed-backward runtime from reproducible source stages."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = ROOT / "tools/current_runtime"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
SOURCE_PINS = {
    "source2019": (2019, "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"),
    "common1988": (1988, "c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9"),
    "leaf2012": (2012, "0c9f0dc73461d262c95a0536d33f54f3ca4d325b00567161d1053e5c9b5359e5"),
    "combined2043": (2043, "d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"),
    "chain2069": (2069, "3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296"),
    "ieee2071": (2071, "0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f"),
}
TOOL_PINS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), "ordinary input file required: " + str(path))
    return path.read_bytes()


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def source_identity(path, stage):
    raw = read(path)
    functions, expected = SOURCE_PINS[stage]
    require(sha(raw) == expected and len(re.findall(rb"^fn ", raw, re.M)) == functions,
            "complete fixed source required: " + stage)
    return dict(path=str(path), bytes=len(raw), sha256=expected, functions=functions)


def recover_common(source, destination):
    """Restore the exact 1988 source using its preserved full command body."""
    raw = read(source)
    require(sha(raw) == SOURCE_PINS["source2019"][1], "complete fixed 2019 source")
    functions = list(FUNCTION.finditer(raw))
    bodies = {match[1]: match[0] for match in functions}
    require(len(functions) == len(bodies) == 2019, "every complete 2019 function")
    restored_command = bodies[b"tvjp216_previous_command"].replace(
        b"fn tvjp216_previous_command(", b"fn command(", 1)
    prefix, tail = raw[:functions[1988].start()], raw[functions[1988].start():]
    require(prefix.count(bodies[b"command"]) == 1, "one original command replacement")
    common = prefix.replace(bodies[b"command"], restored_command, 1)
    require(sha(common) == SOURCE_PINS["common1988"][1], "entire recovered 1988 source")
    require(common.replace(restored_command, bodies[b"command"], 1) + tail == raw,
            "complete 2019 inverse of source recovery")
    destination.mkdir()
    path = destination / "aggregate.hepta"
    path.write_bytes(common)
    report = dict(status="PASS_COMPLETE_1988_SOURCE_RECOVERY",
                  source=source_identity(path, "common1988"),
                  input_sha256=sha(raw), alias="tvjp216_previous_command",
                  complete_2019_inverse=True, native_executed=False)
    write_json(destination / "source-admission.json", report)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source2019", type=Path,
                        help="Use an existing exact pinned 2019 source; otherwise reconstruct it.")
    parser.add_argument("--timeout", type=int, default=900, help="Seconds per build stage.")
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        parser.error("run with python3 -I -S -B, without optimization")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    stages, processes = output / "stages", output / "processes"
    stages.mkdir()
    processes.mkdir()
    report = dict(schema="heptatorch.autograd-build.v1", status="BUILDING",
                  repository=str(ROOT), sources={}, inputs={}, processes=[],
                  source2019_mode="provided_exact_source" if args.source2019 else "reconstructed",
                  native_toolchain_rebuilt=False, native_application_built=False,
                  native_application_executed=False, historical_ancestor_gates_executed=False,
                  runtime_qualified=False, full_pytorch_rewrite_complete=False)

    def save():
        write_json(output / "report.json", report)

    def bind(path):
        path = path.resolve(strict=True)
        actual = identity(path)
        require(str(path) not in report["inputs"] or report["inputs"][str(path)] == actual,
                "input changed: " + str(path))
        report["inputs"][str(path)] = actual
        return path

    def run(label, script, arguments):
        script = bind(script)
        directory = processes / label
        directory.mkdir()
        command = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        started = time.monotonic()
        receipt = dict(stage=label, argv=command, timed_out=False)
        with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              start_new_session=True) as process:
            try:
                stdout, stderr = process.communicate(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                stdout, stderr = process.communicate()
                receipt["timed_out"] = True
            receipt.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        (directory / "stdout.bin").write_bytes(stdout)
        (directory / "stderr.bin").write_bytes(stderr)
        receipt.update(elapsed_seconds=time.monotonic() - started,
                       stdout_bytes=len(stdout), stderr_bytes=len(stderr),
                       stdout_sha256=sha(stdout), stderr_sha256=sha(stderr))
        write_json(directory / "process.json", receipt)
        report["processes"].append(receipt)
        save()
        require(not receipt["timed_out"] and receipt["exit_code"] == 0 and not stderr,
                "build stage failed; raw streams retained: " + label)
        print(label + ": complete", flush=True)

    def admit(stage, source):
        report["sources"][stage] = source_identity(source, stage)
        save()
        return source

    def compose(stage, package, arguments):
        directory = CURRENT / package
        for path in directory.iterdir():
            if path.is_file() and path.suffix in (".py", ".hepta", ".json"):
                bind(path)
        run(stage, directory / "compose.py", [*arguments, "--output", stages / stage])
        return admit(stage, stages / stage / "aggregate.hepta")

    try:
        bind(Path(__file__))
        native_tools = {}
        for name, expected in TOOL_PINS.items():
            path = bind(getattr(args, name))
            require(identity(path)["sha256"] == expected, "fixed native tool required: " + name)
            native_tools[name] = path
        if args.source2019:
            source = bind(args.source2019)
            source_identity(source, "source2019")
            (stages / "source2019").mkdir()
            (stages / "source2019/aggregate.hepta").write_bytes(read(source))
        else:
            run("source2019", CURRENT / "source2019_v1/build.py",
                ["--output", stages / "source2019", "--timeout", args.timeout])
        source2019 = admit("source2019", stages / "source2019/aggregate.hepta")
        common = admit("common1988", recover_common(source2019, stages / "common1988"))
        leaf = compose("leaf2012", "typed_backward_leaf_v1", ["--parent", common])
        combined = compose("combined2043", "typed_backward_combined_v1",
                           ["--parent", source2019, "--common-parent", common, "--backward", leaf])
        chain = compose("chain2069", "typed_backward_chain_v1", ["--parent", combined])
        final = compose("ieee2071", "typed_backward_ieee_v1", ["--parent", chain])
        partition = CURRENT / "integrated_is_set_to1317_v1"
        for path in (partition / "partition_portable.py", partition / "build_portable.py",
                     partition / "rng03.hepta", partition / "owners.hepta",
                     CURRENT / "linker_input32_v1/portable.py", ROOT / "tools/stack_budget/inspect_stack.py"):
            bind(path)
        run("partition", partition / "partition_portable.py",
            ["--runtime", final, "--rng", partition / "rng03.hepta",
             "--owners", partition / "owners.hepta", "--name", "typed-backward-ieee2071-v1",
             "--prefix", "hiatback_ieee", "--output", output / "source"])
        run("native", CURRENT / "linker_input32_v1/portable.py",
            ["--manifest", output / "source/manifest.json", "--source-root", output / "source",
             "--compiler", native_tools["compiler"], "--linker", native_tools["linker"],
             "--output", output / "native"])
        build = json.loads(read(output / "native/build.json"))
        require(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 2071
                and build["source_sha256"] == SOURCE_PINS["ieee2071"][1]
                and build["units_planned"] == 38 and build["objects_reused"] is False
                and build["all_inputs_unchanged"] is True, "complete fresh 38-unit native build")
        require(identity(output / "native/heptatorch")["sha256"] == build["native_sha256"],
                "whole final executable identity")
        for path, expected in report["inputs"].items():
            require(identity(Path(path)) == expected, "build input changed: " + path)
        for stage, record in report["sources"].items():
            require(source_identity(Path(record["path"]), stage) == record, "source stage changed: " + stage)
        report.update(status="PASS_NATIVE_BUILD_ONLY", native_application_built=True,
                      native_sha256=build["native_sha256"], native_build=identity(output / "native/build.json"),
                      native_directory=str(output / "native"), functions=2071, units=38,
                      all_inputs_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL_BUILD", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        save()
    print(json.dumps({key: report[key] for key in (
        "status", "functions", "units", "native_sha256", "source2019_mode",
        "native_application_executed", "historical_ancestor_gates_executed", "runtime_qualified")},
        sort_keys=True))


if __name__ == "__main__":
    main()

