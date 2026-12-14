#!/usr/bin/env python3
"""Four original151e2 strict-leaf cases on one explicitly admitted own1524 image."""
import argparse
import hashlib
import json
import os
import stat
import subprocess
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import admit
import cases
import gate
import leaf_observer
import native

def put(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with Path(path).open("xb") as stream:
        stream.write(raw)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def raw_put(path, raw):
    with Path(path).open("xb") as stream:
        stream.write(raw)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def census(root):
    rows = {}
    for path in sorted(Path(root).rglob("*")):
        info = path.lstat()
        if stat.S_ISDIR(info.st_mode):
            continue
        admit.need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "all retained records are real regular files")
        raw = path.read_bytes()
        admit.need(admit.identity(path.lstat()) == admit.identity(info), "stable complete record read")
        rows[str(path.relative_to(root))] = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
            mode=stat.S_IMODE(info.st_mode))
    return rows

def worker(index, output, binding):
    rows = {row["index"]: row for row in binding["rows"]}
    admit.need(index in rows and not output.exists(), "one original selected case, fresh child record directory")
    wire, original_observer = native.framework()
    admit.need(leaf_observer.Memory.tensor.__code__.co_code == original_observer.Memory.tensor.__code__.co_code,
         "the original noAD reader remains inherited; source bytes are separately pinned")
    run = native.CapturedRun(wire, leaf_observer, binding["binary"], output)
    try:
        report = gate.execute_case(run, rows[index])
        run.finish()
        report.update(schema="strict-leaf1524-original151e2-case-actual-v1", status="PASS",
            original_index=index, binary_sha256=binding["binary_identity"]["sha256"],
            candidate_sha256=binding["source"]["sha256"],
            capture=dict(owner_objects=len(run.owner_objects), ordered_events=len(run.events),
                         exact_native_captured_run_sha256="42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883"))
        put(output / "case-report.json", report)
        print(json.dumps(report, sort_keys=True, allow_nan=False), flush=True)
        return 0
    except BaseException:
        original_error = traceback.format_exc()
        cleanup_error = None
        try:
            returncode = run.failure()
        except BaseException:
            returncode = None
            cleanup_error = traceback.format_exc()
        put(output / "failure.json", dict(status="FAIL", index=index, error=original_error,
            cleanup_error=cleanup_error, child_returncode=returncode, observed_frames=len(run.frames),
            completed_snapshot_counts=getattr(run, "leaf_counts", None),
            automatic_retry=False))
        raise

def parent(output, binding):
    admit.need(not output.exists(), "fresh original numeric record root")
    output.mkdir()
    children = []
    start = time.monotonic_ns()
    limit_seconds = 7200
    try:
        reports = []
        for row in binding["rows"]:
            index = row["index"]
            child = output / ("case-" + str(index).zfill(6))
            argv = [sys.executable, "-I", "-S", "-B", str(HERE / "qualify.py"),
                    "--child", str(index), "--output", str(child)]
            remaining = limit_seconds - (time.monotonic_ns() - start) / 1_000_000_000
            admit.need(remaining > 0, "the original total 7200-second controller budget")
            before = time.monotonic_ns()
            process = subprocess.run(argv, cwd=HERE, env={}, stdin=subprocess.DEVNULL,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=remaining)
            stop = time.monotonic_ns()
            stdout_name = "child-" + str(index) + ".stdout"
            stderr_name = "child-" + str(index) + ".stderr"
            record = dict(index=index, argv=argv, cwd=str(HERE), env={}, returncode=process.returncode,
                started_monotonic_ns=before, completed_monotonic_ns=stop,
                stdout_file=stdout_name, stderr_file=stderr_name,
                stdout=raw_put(output / stdout_name, process.stdout),
                stderr=raw_put(output / stderr_name, process.stderr))
            children.append(record)
            put(output / ("child-" + str(index) + "-process.json"), record)
            admit.need(process.returncode == 0 and process.stderr == b"", "actual child exit0 and complete empty stderr")
            report_raw = (child / "case-report.json").read_bytes()
            report = json.loads(report_raw)
            admit.need(json.loads(process.stdout) == report and report["status"] == "PASS",
                       "whole child report equals complete stdout")
            reports.append(report)
        totals = {key: sum(row["actual_counts"][key] for row in reports)
                  for key in reports[0]["actual_counts"]}
        expected = binding["plan"]
        for key, planned in (("snapshots", "snapshot_positions"), ("strict_leaf_snapshots", "strict_leaf_snapshots"),
                             ("noAD_snapshots", "unchanged_noAD_snapshots"),
                             ("tensors_created", "tensors_created"), ("tensors_released", "tensors_released"),
                             ("successful_fill_calls", "successful_fill_calls"), ("leaf_grad_refusals", "leaf_grad_refusals")):
            admit.need(totals[key] == expected[planned], ("complete actual fixed denominator", key))
        admit.need(sum(row["frames"] for row in reports) == expected["planned_exchange_frames"],
                   "all original fixed exchanges")
        report = dict(schema="strict-leaf1524-fixed4-native-actual-v1", status="PASS",
            candidate=binding["source"], binary=binding["binary_identity"], indices=list(cases.INDICES),
            children=len(children), actual_counts=totals, frames=sum(row["frames"] for row in reports),
            owners=sum(row["owners"] for row in reports), readonly_bytes=sum(row["readonly_bytes"] for row in reports),
            rollback_bytes=sum(row["rollback_bytes"] for row in reports), cases=reports,
            original151e2_observations_sha256=cases.REFERENCE_FILES["observations.jsonl"][1],
            reference_semantic_root=admit.REFERENCE_ROOTS["semantic"],
            reference_custody_root=admit.REFERENCE_ROOTS["custody"],
            source_and_cold_evidence=binding["actual_evidence"],
            scope="Only original cases32--35, strict F32/F64 leaf; no AD views or derivative/backward claim.",
            independent_pure_replay=False, original_remote_authority_is_external=True)
        put(output / "report.json", report)
        records = census(output)
        put(output / "records.json", dict(schema="strict-leaf1524-fixed4-complete-record-census-v1",
            files=records, total_files=len(records), total_bytes=sum(x["bytes"] for x in records.values()),
            excludes_only_own_census=True))
        admit.need({k: v for k, v in census(output).items() if k != "records.json"} == records,
                   "all original records remain unchanged after the census")
        print(json.dumps(report, sort_keys=True, allow_nan=False), flush=True)
        return 0
    except BaseException:
        put(output / "failure.json", dict(status="FAIL", error=traceback.format_exc(),
            completed_child_processes=children, automatic_retry=False))
        raise

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--child", type=int, choices=cases.INDICES)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    binding = admit.require_runtime()
    admit.need(args.output.is_absolute(), "absolute isolated record root")
    return worker(args.child, args.output, binding) if args.child is not None else parent(args.output, binding)

if __name__ == "__main__":
    raise SystemExit(main())
