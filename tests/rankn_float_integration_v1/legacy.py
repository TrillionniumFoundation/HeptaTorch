#!/usr/bin/env python3
"""Run unchanged legacy scenarios and physical replay on a floating successor.

The fixed 1317 baseline, candidate alone, and candidate with live rank-N
tensors execute all original scenarios. Only cold-build admission changes.
This finite coexistence gate does not replace the complete original35 gate.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import traceback


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ORIGINAL = "tests/rankn_legacy_coexistence/qualify.py"
REPLAY = "tests/rankn_legacy_coexistence/replay.py"
PINS = {
    ORIGINAL: "67720322abbd944df23971a1a34c834e37591b2f9f91ab3684fa08361c6f91db",
    REPLAY: "b8dc94dd0a7bbb54699cb1cc547dd103a553893aba12970e25cf015bfe59e58c",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
}
BASELINE_SOURCE = "f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
BASELINE_IMAGE = "f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    for name in ("binary", "build-report", "baseline", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "all original assertions must remain enabled")
    for name in ("binary", "build_report", "baseline", "output"):
        setattr(args, name, getattr(args, name).resolve())
    need(not args.output.exists(), "a fresh output directory is required")
    captured = {ROOT / name: (ROOT / name).read_bytes() for name in PINS}
    for name, digest in PINS.items():
        need(sha(captured[ROOT / name]) == digest, "entire unchanged original: " + name)
    binder_path = HERE / "build_binding.py"
    for path in (Path(__file__).resolve(), binder_path):
        captured[path] = path.read_bytes()
    binding = load(binder_path, "registered_float_legacy_build_binding")
    candidate_build = binding.bind_build(args.profile, args.build_report, args.binary)
    original = load(ROOT / ORIGINAL, "unchanged_legacy_scenarios")
    original_bind = original.bind_build

    def admit(executable):
        executable = executable.resolve(strict=True)
        if executable == args.baseline:
            result = original_bind(executable)
            need(result["native_sha256"] == BASELINE_IMAGE
                 and result["source_sha256"] == BASELINE_SOURCE
                 and result["functions"] == 1317 and result["native_objects"] == 26,
                 "exact actual 1317 baseline")
            return result
        need(executable == args.binary, "only the fixed baseline and selected candidate are admitted")
        result = binding.bind_build(args.profile, args.build_report, executable)
        return dict(executable=str(executable), native_sha256=result["native_sha256"],
                    source_sha256=result["source_sha256"],
                    build_report_sha256=result["report_sha256"],
                    functions=result["functions"], native_objects=result["objects"])

    baseline_build = admit(args.baseline)
    receipt = dict(schema="heptatorch.rankn-float.legacy-integration.v1",
                   status="FAIL_FINITE_LEGACY_INTEGRATION", registered_profile=args.profile,
                   candidate_build=candidate_build, baseline_build=baseline_build,
                   original_semantic_tests_unchanged=True, source_transformed=False,
                   delegated_attribute="bind_build", original_full35_executed=False,
                   full_pytorch_rewrite_complete=False,
                   sources={str(p.relative_to(ROOT)): sha(raw) for p, raw in captured.items()})
    previous_argv = sys.argv
    original.bind_build = admit
    sys.argv = [str(ROOT / ORIGINAL), "--binary", str(args.binary),
                "--baseline", str(args.baseline), "--output", str(args.output)]
    try:
        original.main()
        report_path = args.output / "report.json"
        report = json.loads(report_path.read_bytes())
        need(report["status"] == "PASS_FINITE_LEGACY_COEXISTENCE"
             and report["sessions"] == 3 and report["baseline_compared"] is True
             and report["frames"] == 423 and report["checks"] == 1494
             and report["shared_numerical_observations"] == 18
             and report["original_full35_executed"] is False,
             "all unchanged three-context legacy scenarios")
        replay_path = args.output / "independent-replay.json"
        argv = [sys.executable, "-I", "-S", "-B", str(ROOT / REPLAY),
                "--directory", str(args.output), "--output", str(replay_path)]
        process = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True,
                                 cwd=ROOT, timeout=120, check=False)
        (args.output / "independent-replay.stdout").write_bytes(process.stdout)
        (args.output / "independent-replay.stderr").write_bytes(process.stderr)
        save(args.output / "independent-replay.process.json", dict(
            argv=argv, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True,
            stdout_sha256=sha(process.stdout), stderr_sha256=sha(process.stderr)))
        need(process.returncode == 0 and not process.stderr, "original independent replay passed")
        replayed = json.loads(replay_path.read_bytes())
        need(json.loads(process.stdout) == replayed
             and replayed["status"] == "PASS_INDEPENDENT_LEGACY_COEXISTENCE_REPLAY"
             and replayed["frames"] == 423 and replayed["sessions"] == 3
             and replayed["exact_numerical_observations_per_session"] == 18
             and replayed["rollback_observations"] == 85
             and replayed["native_executed"] is False,
             "all original physical snapshots and rollback checks replayed")
        for path, raw in captured.items():
            need(path.read_bytes() == raw, "bound original or adapter changed during execution")
        need(binding.bind_build(args.profile, args.build_report, args.binary) == candidate_build,
             "candidate build remained unchanged")
        need(admit(args.baseline) == baseline_build, "baseline remained unchanged")
        receipt.update(status="PASS_FINITE_LEGACY_INTEGRATION", native_executed_here=True,
                       sessions=3, frames=423, checks=1494,
                       original_report_sha256=sha(report_path.read_bytes()),
                       independent_replay_sha256=sha(replay_path.read_bytes()),
                       independent_replay=replayed)
    except BaseException:
        receipt["traceback"] = traceback.format_exc()
        raise
    finally:
        sys.argv = previous_argv
        original.bind_build = original_bind
        if args.output.is_dir():
            save(args.output / "integration.json", receipt)
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
