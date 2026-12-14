#!/usr/bin/env python3
"""Cold-build raw-Bool flip and materialized typed view VJP in one HIA image."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
BASE_SHA = "d6da1dcf40c35c5999602da0bfdc67e467f000932d00b2de11cecf32d21737dc"


def identity(path):
    with path.open("rb") as stream:
        return dict(bytes=path.stat().st_size, sha256=hashlib.file_digest(stream, "sha256").hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    parent = args.parent.resolve(strict=True)
    assert identity(parent)["sha256"] == BASE_SHA, "fixed complete integrated1907 source required"
    directories = [ROOT / "tools/current_runtime" / name
                   for name in ("native_extensions_v2", "rankn_flip_rawbool_v2", "rankn_as_strided_vjp_v1")]
    selected = sorted(p for directory in directories for p in directory.rglob("*")
                      if p.suffix in (".py", ".hepta") and p.is_file())
    inputs = {str(p.relative_to(ROOT)): identity(p) for p in selected}
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    processes = []

    def run(label, program, arguments):
        command = [sys.executable, "-I", "-S", "-B", str(program), *map(str, arguments)]
        started = time.monotonic()
        result = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=900)
        (output / (label + ".stdout")).write_bytes(result.stdout)
        (output / (label + ".stderr")).write_bytes(result.stderr)
        receipt = dict(argv=command, exit_code=result.returncode, stdout_EOF=True, stderr_EOF=True,
                       elapsed_seconds=time.monotonic() - started,
                       stdout_sha256=hashlib.sha256(result.stdout).hexdigest(),
                       stderr_sha256=hashlib.sha256(result.stderr).hexdigest())
        processes.append(receipt)
        (output / (label + ".process.json")).write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
        if result.returncode:
            sys.stderr.buffer.write(result.stderr)
            raise RuntimeError(label + " failed")

    run("rawbool-source", directories[1] / "compose.py", ["--parent", parent, "--output", output / "rawbool-source"])
    run("combined-native", directories[2] / "build.py", ["--parent", output / "rawbool-source/aggregate.hepta",
        "--baseline", parent, "--compiler", args.compiler.resolve(strict=True),
        "--linker", args.linker.resolve(strict=True), "--output", output / "combined"])
    native = output / "combined/native"
    report = json.loads((native / "build.json").read_bytes())
    assert report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["functions"] == 1923
    assert not report["objects_reused"] and report["all_inputs_unchanged"]
    assert inputs == {str(p.relative_to(ROOT)): identity(p) for p in selected}
    result = dict(schema="heptatorch.native-extensions.cold-build.v2", status="PASS_NATIVE_BUILD_ONLY",
                  baseline_source_sha256=BASE_SHA, functions=report["functions"],
                  units=report["units_planned"], source_sha256=report["source_sha256"],
                  native_sha256=report["native_sha256"], native_directory=str(native),
                  inputs=inputs, processes=processes, parent_acceptance_inherited=False,
                  runtime_qualified=False, full_pytorch_rewrite_complete=False)
    (output / "candidate.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("inputs", "processes")}, sort_keys=True))


if __name__ == "__main__":
    main()
