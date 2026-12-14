#!/usr/bin/env python3
"""Run the unchanged finite legacy controller on a complete index-select build.

Only the original module's build-admission function is delegated. Its three
contexts, numerical scenarios, comparison with the fixed 1317 baseline and
all ownership/refusal predicates are called without source transformations.
The original independent frame/Owner reader then replays the new execution.
"""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import traceback


REPO = Path(__file__).resolve().parents[2]
PARENT_SOURCE = "62a3b9733d927b96a67a3a3baf709598c0507403122547bac3a02374e8fd75e4"
BASELINE_SOURCE = "f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
BASELINE_IMAGE = "f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71"
ORIGINAL = "tests/rankn_legacy_coexistence/qualify.py"
REPLAY = "tests/rankn_legacy_coexistence/replay.py"
PINS = {
    ORIGINAL: "67720322abbd944df23971a1a34c834e37591b2f9f91ab3684fa08361c6f91db",
    REPLAY: "b8dc94dd0a7bbb54699cb1cc547dd103a553893aba12970e25cf015bfe59e58c",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tools/current_runtime/rankn_i64_compare_v1/compose.py": "07815931315a400e27f29db611b8163870e741a3a32a17580fcb15247fb2c541",
}
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, document):
    path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    bodies = {m[1].decode(): m[0] for m in matches}
    need(len(bodies) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique HIA function population")
    return bodies


def independent_replay(output):
    report_path = output / "independent-replay.json"
    command = [sys.executable, "-I", "-S", "-B", str(REPO / REPLAY),
               "--directory", str(output), "--output", str(report_path)]
    process = subprocess.run(command, cwd=REPO, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    (output / "independent-replay.stdout").write_bytes(process.stdout)
    (output / "independent-replay.stderr").write_bytes(process.stderr)
    record = {"command": command, "exit_code": process.returncode,
              "stdout_bytes": len(process.stdout), "stderr_bytes": len(process.stderr),
              "stdout_sha256": sha(process.stdout), "stderr_sha256": sha(process.stderr)}
    save(output / "independent-replay.process.json", record)
    need(process.returncode == 0 and not process.stderr, "original physical replay completed cleanly")
    report = json.loads(report_path.read_bytes())
    need(json.loads(process.stdout) == report, "replay report equals the actual original-reader output")
    need(report["status"] == "PASS_INDEPENDENT_LEGACY_COEXISTENCE_REPLAY"
         and report["frames"] == 423 and report["sessions"] == 3
         and report["exact_numerical_observations_per_session"] == 18
         and report["rollback_observations"] == 85
         and report["native_executed"] is False
         and report["original_full35_executed"] is False,
         "complete unchanged finite independent replay")
    return {"report_sha256": sha(report_path.read_bytes()), "report": report, "process": record}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "baseline", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not sys.flags.optimize, "run the original predicates with assertions enabled")
    for name in ("binary", "build_report", "baseline", "output"):
        setattr(args, name, getattr(args, name).resolve())
    need(not args.output.exists(), "fresh output directory required")
    captured = {REPO / name: (REPO / name).read_bytes() for name in PINS}
    for name, expected in PINS.items():
        need(sha(captured[REPO / name]) == expected, "fixed original source: " + name)
    composer_path = REPO / "tools/current_runtime/rankn_index_select_v1/compose.py"
    binder_path = REPO / "tests/rankn_index_select/build_binding.py"
    for path in (Path(__file__).resolve(), composer_path, binder_path):
        captured[path] = path.read_bytes()
    parent, parent_admission = load(REPO / "tools/current_runtime/rankn_i64_compare_v1/compose.py",
                                    "inherited_legacy_parent").compose()
    candidate, admission = load(composer_path, "inherited_legacy_source").compose()
    need(sha(parent) == PARENT_SOURCE and parent_admission["functions"] == 1421,
         "complete fixed comparison parent")
    need(admission["complete_parent_inverse"] and admission["parent_source_sha256"] == PARENT_SOURCE,
         "complete source successor-to-parent inverse")
    old, new = functions(parent), functions(candidate)
    need(set(old) <= set(new) and [name for name in old if old[name] != new[name]] == ["command"],
         "all 1420 parent semantic bodies retained unchanged")
    need(admission["functions"] == len(new) and admission["source_sha256"] == sha(candidate)
         and (args.build_report.parent / "runtime.hepta").read_bytes() == candidate,
         "actual complete compiled candidate source and population")
    binder = load(binder_path, "inherited_legacy_cold_binder")
    candidate_build = binder.bind_build(args.build_report, args.binary)
    need(candidate_build["source_sha256"] == sha(candidate) and candidate_build["functions"] == len(new),
         "exact candidate cold-build admission")
    original = load(REPO / ORIGINAL, "unchanged_finite_legacy_controller")
    original_bind_build = original.bind_build

    def admitted_build(executable):
        executable = executable.resolve(strict=True)
        if executable == args.baseline:
            bound = original_bind_build(executable)
            need(bound["native_sha256"] == BASELINE_IMAGE and bound["source_sha256"] == BASELINE_SOURCE
                 and bound["functions"] == 1317 and bound["native_objects"] == 26,
                 "unchanged original 1317 baseline build")
            return bound
        need(executable == args.binary, "only the exact candidate or fixed baseline is admitted")
        bound = binder.bind_build(args.build_report, executable)
        need(bound["source_sha256"] == sha(candidate) and bound["functions"] == len(new),
             "complete candidate admission in every original context")
        return {"executable": str(executable), "native_sha256": bound["native_sha256"],
                "source_sha256": bound["source_sha256"], "build_report_sha256": bound["report_sha256"],
                "functions": bound["functions"], "native_objects": bound["objects"]}

    baseline_build = admitted_build(args.baseline)
    original.bind_build = admitted_build
    receipt = {"schema": "heptatorch.rankn-index-select.inherited-legacy.v1",
               "status": "PREPARED_NATIVE_NOT_RUN", "source_sha256": sha(candidate),
               "parent_source_sha256": PARENT_SOURCE, "functions": len(new),
               "complete_parent_inverse": True, "unchanged_parent_functions": 1420,
               "original_controller_sha256": PINS[ORIGINAL], "controller_source_transformed": False,
               "delegated_attribute": "bind_build", "original_semantic_tests_unchanged": True,
               "original_baseline_comparison_required": True, "candidate_build": candidate_build,
               "baseline_build": baseline_build,
               "sources": {str(path.relative_to(REPO)): sha(raw) for path, raw in captured.items()},
               "original_full35_executed": False, "full_pytorch_rewrite_complete": False}
    previous_argv = sys.argv
    sys.argv = [str(REPO / ORIGINAL), "--binary", str(args.binary), "--baseline", str(args.baseline),
                "--output", str(args.output)]
    try:
        original.main()
        report_path = args.output / "report.json"
        report = json.loads(report_path.read_bytes())
        need(report["status"] == "PASS_FINITE_LEGACY_COEXISTENCE" and report["sessions"] == 3
             and report["baseline_compared"] is True and report["frames"] == 423
             and report["checks"] == 1494 and report["shared_numerical_observations"] == 18
             and report["original_full35_executed"] is False,
             "complete original three-context finite legacy gate")
        replay = independent_replay(args.output)
        for path, raw in captured.items():
            need(path.read_bytes() == raw, "all controller/observer/transport/binder inputs unchanged")
        need(binder.bind_build(args.build_report, args.binary) == candidate_build,
             "complete candidate build unchanged after execution and replay")
        need(admitted_build(args.baseline) == baseline_build, "fixed baseline source/image/build unchanged")
        candidate_after, _ = load(composer_path, "inherited_legacy_source_after").compose()
        need(candidate_after == candidate, "complete source composition unchanged after execution")
        receipt.update(status="PASS_INHERITED_FINITE_LEGACY_NATIVE", native_executed_here=True,
                       original_report_sha256=sha(report_path.read_bytes()), sessions=3, frames=423,
                       checks=1494, independent_replay=replay)
    except BaseException:
        receipt.update(status="FAIL_INHERITED_FINITE_LEGACY_NATIVE", traceback=traceback.format_exc())
        raise
    finally:
        sys.argv = previous_argv
        original.bind_build = original_bind_build
        if args.output.is_dir():
            (args.output / "controller.original.py").write_bytes(captured[REPO / ORIGINAL])
            (args.output / "binding-delegation.py").write_bytes(captured[Path(__file__).resolve()])
            save(args.output / "successor-admission.json", receipt)
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
