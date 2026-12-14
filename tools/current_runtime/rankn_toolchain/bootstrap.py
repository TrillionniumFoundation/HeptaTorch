#!/usr/bin/env python3
"""Reproduce the fixed HIA tools used by the standalone rank-N candidates.

The host Python assembler and GNU ld create B0. Every later compiler generation,
module compiler, linker and packer is produced by native HIA execution. This
entry point does not build or qualify a HeptaTorch application.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import platform
import shutil
import stat
import subprocess
import sys
import time
import traceback


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
UPSTREAM_COMMIT = "f33d8da316de8fdf27b504371f1a5310997ff548"
COMPILER_SOURCE = "388b182e42675f11435867dd99520e9452a4ff48e23c0766a3952b662acc7627"
INITIAL_COMPILER = "87c247e4d1c3c9a449d2947fd4227fdc186d519bffd203a04cafce7861a4ed54"
EXPANDED_COMPILER = "c5a9c2b95a3061e080a21298f5b26000936ed9dac519690d845b0699a15744c6"
MODULE_COMPILER = "e250d93bc0b2a5ff878d2188c95780abf7e7ebaf186e4531b136fa2735b2af59"
MODULE_LINKER = "1ba40ffe025abfcc2edd8d69f1ad689817598571138c11806af7aa60047fc7b8"
STACK_COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
ENTROPY_LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_json(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(raw)
    temporary.replace(path)


def identity(path):
    need(path.is_file() and not path.is_symlink(), "regular file required: " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    need((before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns, before.st_mode)
         == (after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns, after.st_mode),
         "input changed while reading: " + str(path))
    return {"sha256": sha(raw), "bytes": len(raw), "mode": stat.S_IMODE(after.st_mode)}


def fixed_upstream(upstream):
    need((upstream / "pyproject.toml").is_file(), "fixed Hepta source-root marker missing")
    head = subprocess.check_output(["git", "-C", str(upstream), "rev-parse", "HEAD"], text=True).strip()
    need(head == UPSTREAM_COMMIT, "exact fixed Hepta commit required")
    source = upstream / "examples/hia_bootstrap/selfhost.hepta"
    need(identity(source)["sha256"] == COMPILER_SOURCE, "fixed Hepta compiler source changed")
    return source


def bootstrap_seed(upstream, output):
    """Run the original seed/generation sequence in a separate isolated process."""
    source_path = fixed_upstream(upstream)
    output.mkdir(parents=True, exist_ok=False)
    source = source_path.read_bytes()
    sys.path.insert(0, str(upstream))
    from tools.qualify_hia_selfhost import build_seed, compile_stage

    image, _ = build_seed(output, source)
    generations = []
    for label in ("B1", "B2", "B3"):
        image, receipt = compile_stage(output, label, image, source,
                                      image_format="seed-shared" if label == "B1" else "flat-x86-64")
        generations.append(receipt["produced_sha256"])
    need(len(set(generations)) == 1, "B1/B2/B3 native compiler images differ")
    old = b"hia-asm.v1 hepta.hia.program.v8 selfhost\n"
    new = b"hia-asm.v1 hepta.hia.program.v8 selfhost_exec\n"
    need(source.startswith(old), "unexpected fixed compiler module header")
    executable_source = new + source[len(old):]
    compiler, _ = compile_stage(output, "native-compiler", image, executable_source,
                                output_extension="")
    compiler.chmod(0o755)
    expected = compiler.read_bytes()
    need(sha(expected) == INITIAL_COMPILER, "initial native compiler digest differs")
    (output / "standalone-source.hepta").write_bytes(executable_source)
    previous = compiler
    rows = []
    for generation in (1, 2):
        started = time.monotonic_ns()
        result = subprocess.run([str(previous)], input=executable_source, capture_output=True,
                                timeout=20, env={"PATH": ""})
        label = "standalone-" + str(generation)
        (output / (label + ".stdout.bin")).write_bytes(result.stdout)
        (output / (label + ".stderr.bin")).write_bytes(result.stderr)
        row = {"argv": [str(previous)], "returncode": result.returncode,
               "stdout_sha256": sha(result.stdout), "stderr_sha256": sha(result.stderr),
               "stdin_sha256": sha(executable_source), "both_stream_eof": True,
               "elapsed_ns": time.monotonic_ns() - started}
        rows.append(row)
        write_json(output / (label + ".process.json"), row)
        need(result.returncode == 0 and not result.stderr and result.stdout == expected,
             "native compiler failed its standalone fixed-point generation")
        previous = output / ("native-compiler-rebuilt-" + str(generation))
        previous.write_bytes(result.stdout)
        previous.chmod(0o755)
    fixed_upstream(upstream)
    report = {"status": "PASS_NATIVE_INITIAL_COMPILER_BUILD_ONLY", "upstream_commit": UPSTREAM_COMMIT,
              "compiler_source_sha256": COMPILER_SOURCE, "B1_B2_B3_sha256": generations,
              "native_compiler_sha256": INITIAL_COMPILER, "standalone_generations": rows,
              "B0_requires_Python_and_GNU_ld": True, "full_upstream_cold_qualification": False}
    write_json(output / "seed-build.json", report)
    print(json.dumps(report, sort_keys=True))


def bootstrap(upstream, output, phase_timeout):
    output.mkdir(parents=True, exist_ok=False)
    logs = output / "processes"
    logs.mkdir()
    inputs = {}
    report = {"schema": "heptatorch.rankn-toolchain-bootstrap.v1", "status": "FAIL_NATIVE_TOOLCHAIN_BUILD",
              "upstream_commit": UPSTREAM_COMMIT, "upstream": str(upstream), "inputs": inputs,
              "processes": [], "tools": {}, "all_inputs_unchanged": False,
              "host_seed_requires_Python_and_GNU_ld": True,
              "native_application_built": False, "native_application_executed": False,
              "runtime_qualified": False, "full_upstream_cold_qualification": False,
              "historical_application_witness_compared": False}

    def save():
        write_json(output / "build.json", report)

    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        row = identity(path)
        need(expected is None or row["sha256"] == expected, "input digest differs: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == row, "input changed: " + str(path))
        inputs[str(path)] = row
        return path

    def package(manifest, directory):
        bind(manifest)
        for line in manifest.read_text().splitlines():
            if line and not line.startswith("#"):
                expected, relative = line.split("  ", 1)
                bind(directory / relative, expected)

    def run(label, argv):
        print("rankn-toolchain: " + label, flush=True)
        row = {"label": label, "argv": list(map(str, argv)), "cwd": str(ROOT),
               "both_stream_eof": False, "timeout_seconds": phase_timeout}
        started = time.monotonic_ns()
        try:
            result = subprocess.run(row["argv"], cwd=ROOT, capture_output=True, timeout=phase_timeout)
            stdout, stderr = result.stdout, result.stderr
            row.update(returncode=result.returncode, both_stream_eof=True, timed_out=False)
        except subprocess.TimeoutExpired as error:
            stdout, stderr = error.stdout or b"", error.stderr or b""
            row.update(returncode=None, timed_out=True)
        row.update(elapsed_ns=time.monotonic_ns() - started, stdout_sha256=sha(stdout),
                   stderr_sha256=sha(stderr), stdout_bytes=len(stdout), stderr_bytes=len(stderr))
        (logs / (label + ".stdout.bin")).write_bytes(stdout)
        (logs / (label + ".stderr.bin")).write_bytes(stderr)
        write_json(logs / (label + ".json"), row)
        report["processes"].append(row)
        save()
        need(row["returncode"] == 0 and row["both_stream_eof"], label + " failed; original process logs retained")
        need(not stderr, label + " emitted stderr; original process logs retained")

    def python(label, relative, *arguments):
        script = bind(ROOT / relative)
        run(label, [sys.executable, "-I", "-S", "-B", script, *arguments])

    try:
        need(__debug__, "run without Python optimization")
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
             "fixed bootstrap requires CPython 3.12")
        need(sys.platform == "linux" and platform.machine() == "x86_64", "Linux x86-64 is required")
        bind(Path(__file__))
        bind(Path(sys.executable).resolve())
        for command in ("git", "ld", "bash", "sha256sum", "cmp"):
            found = shutil.which(command)
            need(found is not None, "required host build tool missing: " + command)
            bind(Path(found).resolve())
        bind(fixed_upstream(upstream), COMPILER_SOURCE)
        module_record_path = bind(ROOT / "validation/native-modules.json")
        module_record = json.loads(module_record_path.read_text())
        need(module_record["status"] == "PASS", "fixed module authoring record required")
        for relative, expected in module_record["packaged_tools_sha256"].items():
            bind(ROOT / relative, expected)
        for relative in ("validation/owned-module-package.sha256", "validation/owned-session-package.sha256",
                         "validation/stack-budget-package.sha256"):
            package(ROOT / relative, ROOT)
        package(ROOT / "tools/current_runtime/entropy_linker/source-pins.sha256", ROOT)

        seed = output / "hepta-compiler"
        profile = output / "hepta-profile-sources"
        expanded = output / "hepta-expanded"
        module_sources = output / "hepta-modules-sources"
        module_native = output / "hepta-modules-native"
        owned = output / "hepta-owned-modules"
        sessions = output / "hepta-owned-session-tools"
        stack = output / "hepta-stack-budget"
        entropy = output / "hepta-current-entropy"
        python("seed", str(HERE.relative_to(ROOT) / "bootstrap.py"), "--upstream", upstream,
               "--output", seed, "--seed-only")
        bind(seed / "native-compiler", INITIAL_COMPILER)
        python("capacity-source", "tools/compiler-profile/adapt.py", "--source-root", upstream, "--output", profile)
        python("capacity-packer", "tools/compiler-profile/generate_packer.py", "--source-root", upstream,
               "--output", profile)
        run("capacity-native", ["bash", bind(ROOT / "tools/compiler-profile/rebuild.sh"),
                                seed / "native-compiler", profile, expanded])
        bind(expanded / "hia-native-compiler", EXPANDED_COMPILER)
        python("capacity-controls", "tools/compiler-profile/check_capacity.py", "--compiler",
               expanded / "hia-native-compiler", "--output", output / "hepta-capacity-review")
        capacity = json.loads((output / "hepta-capacity-review/summary.json").read_text())
        need(capacity["pass"] is True and capacity["passed"] == capacity["total"] == 16,
             "all sixteen original capacity controls must pass")
        common = ["--source-root", upstream, "--capacity-adaptation", profile / "adaptation.json"]
        python("module-compiler-source", "tools/modules/build_module_compiler.py", *common,
               "--output", module_sources)
        python("module-linker-source", "tools/modules/build_module_linker.py", *common,
               "--output", module_sources)
        shutil.copyfile(profile / "compiler-packer.hepta", module_sources / "compiler-packer.hepta")
        run("modules-native", ["bash", bind(ROOT / "tools/modules/rebuild.sh"),
                               expanded / "hia-native-compiler", module_sources, module_native])
        bind(module_native / "module-compiler", MODULE_COMPILER)
        bind(module_native / "module-linker", MODULE_LINKER)
        need(json.loads((module_sources / "compiler-adaptation.json").read_text())
             == module_record["compiler_authoring"], "fixed module compiler authoring differs")
        need(json.loads((module_sources / "linker-authoring.json").read_text())
             == module_record["linker_authoring"], "fixed module linker authoring differs")
        python("owned-native", "tools/owned_modules/rebuild.py", *common, "--borrowed-tools", module_native,
               "--output", owned)
        python("sessions-native", "tools/owned_sessions/rebuild.py", "--source-root", upstream,
               "--owned-build", owned, "--owned-profile", ROOT / "tools/owned_modules/profile.json",
               "--borrowed-tools", module_native, "--output", sessions)
        python("stack-native", "tools/stack_budget/rebuild.py", "--source-root", upstream,
               "--owned-build", owned, "--session-build", sessions, "--borrowed-tools", module_native,
               "--output", stack)
        compiler = bind(stack / "native/stack-module-compiler", STACK_COMPILER)
        python("entropy-native", "tools/current_runtime/entropy_linker/build_tool.py", "--upstream", upstream,
               "--stack-build", stack, "--output", entropy)
        linker = bind(entropy / "generator-session-linker", ENTROPY_LINKER)
        entropy_report = json.loads((entropy / "build.json").read_text())
        need(entropy_report["status"] == "PASS_NATIVE_ENTROPY_LINKER_BUILD_ONLY"
             and entropy_report["all_inputs_unchanged"] is True, "actual entropy-linker build did not pass")
        for name in ("linker.hepta", "linker-authoring.txt", "startup-authoring.txt"):
            need((ROOT / "tools/current_runtime/entropy_linker/source" / name).read_bytes()
                 == (entropy / name).read_bytes(), "fixed entropy-linker source differs: " + name)
        fixed_upstream(upstream)
        for path, row in inputs.items():
            need(identity(Path(path)) == row, "input changed during bootstrap: " + path)
        report["tools"] = {"compiler": {"path": str(compiler), **identity(compiler)},
                           "linker": {"path": str(linker), **identity(linker)}}
        report.update(status="PASS_NATIVE_TOOLCHAIN_BUILD_ONLY", all_inputs_unchanged=True,
                      original_capacity_controls=16)
        save()
        print(json.dumps({"status": report["status"], "tools": report["tools"],
                          "report": str(output / "build.json"), "runtime_qualified": False}, sort_keys=True))
    except Exception as error:
        report["error"] = type(error).__name__ + ": " + str(error)
        (output / "failure.txt").write_text(traceback.format_exc())
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True, help="existing exact fixed Hepta checkout")
    parser.add_argument("--output", type=Path, required=True, help="new directory; prior receipts are never reused")
    parser.add_argument("--phase-timeout", type=int, default=600)
    parser.add_argument("--seed-only", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        need(args.phase_timeout > 0, "phase timeout must be positive")
        upstream = args.upstream.resolve(strict=True)
        output = args.output.resolve()
        if args.seed_only:
            bootstrap_seed(upstream, output)
        else:
            bootstrap(upstream, output, args.phase_timeout)
        return 0
    except Exception as error:
        print("rankn-toolchain: " + type(error).__name__ + ": " + str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
