#!/usr/bin/env python3
"""Compile one sealed LogSigmoid image for diagnosis; the full cold-pair gate is separate."""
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
ROOT = HERE.parents[2]
PROJECT = "09b799588944625382d0559aeca705d316bd15ae82f032dbbf85a7dbadddb25a"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    records = []
    def dump(name, value):
        (args.output / name).write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")
    try:
        if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
                and not sys.flags.optimize):
            raise ValueError("isolated source-only diagnostic build")
        path = HERE / "project.py"
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != PROJECT:
            raise ValueError("entire fixed source extension constructor")
        spec = importlib.util.spec_from_file_location("diagnostic_logsigmoid_source", path)
        project = importlib.util.module_from_spec(spec)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), project.__dict__)
        parent = project.read(args.parent_source.resolve(strict=True), project.PARENT)
        source = project.apply_extension(parent)
        project.need(project.recover_parent(source) == parent,
                     "complete original1020 parent byte inverse")
        aggregate = args.output / "aggregate.hepta"
        aggregate.write_bytes(source)
        def stage(name, argv):
            command = [str(value) for value in argv]
            start = time.monotonic()
            stdout, stderr = [args.output / (name + suffix) for suffix in (".stdout", ".stderr")]
            with stdout.open("xb") as out, stderr.open("xb") as err:
                result = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                    stdout=out, stderr=err, timeout=1800, check=False)
            row = dict(name=name, argv=command, cwd=str(ROOT), exit_code=result.returncode,
                seconds=time.monotonic() - start, timeout_seconds=1800, timed_out=False,
                stdout_EOF=True, stderr_EOF=True,
                stdout_bytes=stdout.stat().st_size, stderr_bytes=stderr.stat().st_size,
                stdout_sha256=project.sha(stdout.read_bytes()), stderr_sha256=project.sha(stderr.read_bytes()))
            records.append(row)
            dump(name + ".process.json", row)
            project.need(result.returncode == 0, "actual diagnostic stage failed: " + name)
        core = [sys.executable, "-I", "-S", "-B"]
        stage("partition", core + [HERE.parent / "partition.py", "--runtime", aggregate,
            "--name", "native-logsigmoid-f32", "--prefix", "logsigmoid1029", "--output", args.output / "source"])
        stage("native-build", core + [HERE.parent / "build.py", "--manifest", args.output / "source/manifest.json",
            "--source-root", args.output / "source", "--compiler", args.compiler.resolve(strict=True),
            "--linker", args.linker.resolve(strict=True), "--output", args.output / "native"])
        built = json.loads((args.output / "native/build.json").read_bytes())
        report = dict(schema="heptatorch.logsigmoid-f32.early-diagnostic-build.v1",
            status="PASS_DIAGNOSTIC_NATIVE_BUILD_ONLY", source_sha256=built["source_sha256"],
            native_sha256=built["native_sha256"], functions=built["functions"], units=len(built["units"]),
            native_tool_processes=len(built["processes"]), processes=records,
            native_runtime_executed=False, Torch_executed=False, two_cold_qualification_complete=False,
            full_source_ancestry_qualification_complete=False, numerical_qualification_transferred=False)
        dump("report.json", report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        dump("failure.json", dict(status="FAIL_DIAGNOSTIC_BUILD", traceback=traceback.format_exc(),
            processes=records, native_runtime_executed=False, numerical_qualification_transferred=False))
        raise


if __name__ == "__main__":
    main()
