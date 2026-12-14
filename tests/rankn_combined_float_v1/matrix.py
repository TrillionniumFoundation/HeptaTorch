#!/usr/bin/env python3
"""Run the frozen combined float jobs serially and retain actual process exits."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUITE_SHA = "2d8af23c61e22d206ad29bead60fd7c2a317c958045130d2ec53319e9ec9b57a"
raw = (HERE / "suite.py").read_bytes()
if hashlib.sha256(raw).hexdigest() != SUITE_SHA:
    raise AssertionError("entire fixed suite adapter")
s = types.ModuleType("serial_float_matrix")
s.__file__ = str(HERE / "suite.py")
exec(compile(raw, s.__file__, "exec"), s.__dict__)
FAMILIES = ("f32_binary", "f64_binary", "f32_div", "f64_div")


def captured(command, directory, name):
    outpath, errpath = directory / (name + ".stdout"), directory / (name + ".stderr")
    print(json.dumps(dict(stage=name, command=command)), flush=True)
    started = time.time()
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT, start_new_session=True)
    timeout = False
    try:
        stdout, stderr = process.communicate(timeout=1800)
    except subprocess.TimeoutExpired:
        timeout = True
        os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate()
    code = process.returncode
    outpath.open("xb").write(stdout)
    errpath.open("xb").write(stderr)
    streams = {}
    for stream, path in (("stdout", outpath), ("stderr", errpath)):
        data = s.read(path)
        streams[stream] = dict(bytes=len(data), sha256=s.sha(data))
    record = dict(command=command, cwd=str(ROOT), wrapper_pid=os.getpid(), child_pid=process.pid,
                  started_epoch=started, ended_epoch=time.time(), exit_code=code, timeout=timeout,
                  process_wait_completed=True, stdout_EOF=True, stderr_EOF=True, streams=streams,
                  serial_execution=True, supervisor_sha256=s.sha(s.read(HERE / "matrix.py")))
    s.save(directory / (name + ".process.json"), record)
    s.need(code == 0 and not timeout and streams["stderr"]["bytes"] == 0,
           "actual serial process completed with empty stderr: " + name)
    print(json.dumps(dict(stage=name, exit_code=code, stdout_sha256=streams["stdout"]["sha256"])), flush=True)
    return record


def native(args):
    args.output.mkdir(parents=True, exist_ok=False)
    records = {}
    for family in (*FAMILIES, "controls"):
        command = [sys.executable, "-I", "-S", "-B", str(HERE / "suite.py")]
        command += (["native", "--family", family] if family != "controls" else ["controls"])
        command += ["--binary", str(args.build_report.parent / "heptatorch"),
                    "--build-report", str(args.build_report), "--output", str(args.output / family)]
        records[family] = captured(command, args.output, family + "-native")
    result = dict(schema="heptatorch.rankn-combined-float.serial-native.v1",
                  status="PASS_ALL_FOUR_COMBINED_FLOAT_NATIVE_FAMILIES_AND_CONTROLS",
                  processes=records, all_jobs_serial=True, actual_torch_comparison=False,
                  full_pytorch_rewrite_complete=False)
    s.save(args.output / "native-phase.json", result)


def compare(args):
    s.need(args.reference_root is not None and args.wheel is not None, "actual references and official wheel required")
    records, results = {}, {}
    for family in FAMILIES:
        reference = args.reference_root / ("f64_binary-portable" if family == "f64_binary" else family)
        destination = args.output / (family + "-comparison.json")
        command = [sys.executable, "-I", "-S", "-B", str(HERE / "compare.py"),
            "--family", family, "--execution", str(args.output / family), "--build-report", str(args.build_report),
            "--reference", str(reference), "--wheel", str(args.wheel), "--output", str(destination)]
        records[family] = captured(command, args.output, family + "-comparison")
        results[family] = s.document(s.read(destination))
    command = [sys.executable, "-I", "-S", "-B", str(HERE / "suite.py"), "replay",
        "--execution", str(args.output / "controls"), "--build-report", str(args.build_report),
        "--output", str(args.output / "controls-replay.json")]
    records["controls"] = captured(command, args.output, "controls-replay")
    fixed = s.frozen()
    totals = {key:sum(result[key] for result in results.values())
              for key in ("cases", "calls", "logical_words", "frames", "owner_observations")}
    s.need(totals == dict(cases=2168, calls=4184, logical_words=36656, frames=12992, owner_observations=12856),
           "complete original four-family fixed census")
    result = dict(schema="heptatorch.rankn-combined-float.serial-comparison.v1",
        status="PASS_ALL_FOUR_COMBINED1877_FLOAT_NATIVE_TORCH_COMPARISONS_AND_CONTROLS_REPLAY",
        totals=totals, actual_native_sha256=fixed["native_sha256"], actual_source_sha256=fixed["source_sha256"],
        processes=records, comparison_files={family:dict(sha256=s.sha(s.read(args.output / (family + "-comparison.json"))))
                                          for family in FAMILIES},
        controls_replay_sha256=s.sha(s.read(args.output / "controls-replay.json")),
        all_jobs_serial=True, actual_torch_comparison=True, all_numeric_layout_ownership_predicates_preserved=True,
        f64_binary_reference_entry_metadata_explicitly_adapted=True,
        whole_native_image_qualified=False, full_pytorch_rewrite_complete=False)
    s.save(args.output / "matrix.json", result)
    print(json.dumps(result, sort_keys=True), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase", choices=("native", "compare"))
    for name in ("build-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    for name in ("reference-root", "wheel"):
        p.add_argument("--" + name, type=Path)
    args = p.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "isolated original assertions")
    for name, value in vars(args).items():
        if isinstance(value, Path):
            setattr(args, name, value.resolve())
    s.frozen()
    native(args) if args.phase == "native" else compare(args)


if __name__ == "__main__":
    main()

