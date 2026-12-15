#!/usr/bin/env python3
"""Collect fixed length-two boundary pairs through complete private Torch custody."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from support import document, identity, load, need, producer_inventory, read, save

SUPERVISOR = "tests/current_runtime_process.py"
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
ENVIRONMENT = "tests/rankn_float_copysign_v1/reference_environment.py"
ENVIRONMENT_SHA = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
PROBE = """import json,sys
from pathlib import Path
p=Path(sys.argv[1]).resolve(strict=True)
assert Path(sys.executable).resolve(strict=True)==p/'bin/python3.12'
assert Path(sys.prefix).resolve(strict=True)==p and Path(sys.base_prefix).resolve(strict=True)==p
assert sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize
assert all(Path(x).resolve().is_relative_to(p) for x in sys.path)
assert sys.version_info[:2]==(3,12)
print(json.dumps(dict(status='PASS_PRIVATE_INTERPRETER',python=sys.executable,prefix=sys.prefix,base_prefix=sys.base_prefix,paths=sys.path,isolated=True,no_bytecode=True),sort_keys=True))
"""


def clean_process(receipt, directory):
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error") and not receipt["cleanup_errors"]
         and not receipt["running_descendants_after_cleanup"], "complete clean actual reference process")
    for stream in ("stdout", "stderr"):
        row = identity(directory / ("runner." + stream))
        need(row["bytes"] == receipt[stream + "_bytes"] and row["sha256"] == receipt[stream + "_sha256"],
             "complete actual reference stream")
    need(receipt["stderr_bytes"] == 0, "reference stderr empty")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prefix", "wheel", "copied-manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=HERE.parents[1])
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "isolated no-site collector")
    os.umask(0o077)
    root, prefix, wheel, copied = (p.resolve(strict=True) for p in
                                  (args.repository, args.prefix, args.wheel, args.copied_manifest))
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.zero-stride-length2.reference-custody.v1",
        status="FAIL", repository=str(root), prefix=str(prefix), wheel=str(wheel),
        copied_manifest=str(copied), processes=[], native_executed=False,
        full_pytorch_rewrite_complete=False)
    try:
        sources = producer_inventory()
        supervisor = load(root / SUPERVISOR, "length2_process_supervisor", SUPERVISOR_SHA)
        load(root / ENVIRONMENT, "length2_environment_verifier", ENVIRONMENT_SHA)
        external = {name: identity(root / name) for name in (SUPERVISOR, ENVIRONMENT)}
        stage = out / "producer"
        for name, pin in sources.items():
            destination = stage / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as stream:
                stream.write(read(HERE / name))
            destination.chmod(pin["mode"])
            need(identity(destination) == pin, "whole staged reference producer")
        report.update(source_files=sources, external_sources=external,
                      copied_manifest_identity=identity(copied))
        command = ["/usr/bin/env", "ATEN_CPU_CAPABILITY=avx2", "OMP_NUM_THREADS=1",
                   "MKL_NUM_THREADS=1", "OPENBLAS_NUM_THREADS=1",
                   str(prefix / "bin/python3.12"), "-I", "-B"]

        def execute(label, tail):
            directory = out / "processes" / label
            directory.mkdir(parents=True, exist_ok=False)
            receipt = supervisor.execute(command + tail, directory, 1200, cwd=root, mirror_stderr=False)
            report["processes"].append(dict(stage=label, receipt=str(directory / "runner.json"),
                                             receipt_identity=identity(directory / "runner.json")))
            clean_process(receipt, directory)

        def installation(label):
            execute(label, [str(root / ENVIRONMENT), "--prefix", str(prefix), "--wheel", str(wheel),
                            "--copied-manifest", str(copied), "--output", str(out / (label + ".json"))])
            return document(read(out / (label + ".json")))

        with (prefix / "strict-oracle.lock").open("a+b") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            before = installation("installation-before")
            execute("private-interpreter", ["-c", PROBE, str(prefix)])
            execute("reference", [str(stage / "reference.py"), "--prefix", str(prefix), "--output", str(out / "reference")])
            after = installation("installation-after")
            need(before == after and before["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
                 and before["wheel_members"] == 12567 and before["wheel_member_bytes"] == 751277549,
                 "whole before/after private installation custody")
        need(producer_inventory() == sources and
             {name: identity(root / name) for name in external} == external,
             "all collection producers unchanged")
        need({name: identity(stage / name) for name in sources} == sources
             and identity(copied) == report["copied_manifest_identity"], "all staged sources and copy manifest unchanged")
        reference = document(read(out / "reference/report.json"))
        need(reference["status"] == "PASS_FRESH_LENGTH2_BOUNDARY_REFERENCE_ONLY", "actual complete fixed length-two boundary reference")
        report.update(status="PASS_COMPLETE_PRIVATE_LENGTH2_BOUNDARY_COLLECTION", reference=reference,
            reference_report_identity=identity(out / "reference/report.json"), installation=before,
            complete_private_custody=True, fresh_torch_execution=True, all_inputs_unchanged=True)
    except BaseException as error:
        report.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
    finally:
        save(out / "report.json", report)
        print(json.dumps(dict(status=report["status"], report=str(out / "report.json")), sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_COMPLETE_PRIVATE_LENGTH2_BOUNDARY_COLLECTION" else 1


if __name__ == "__main__":
    raise SystemExit(main())
