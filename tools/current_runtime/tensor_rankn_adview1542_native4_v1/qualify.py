#!/usr/bin/env python3
"""Four original151e2 Half/BF16 AD-view cases on one explicitly admitted own1542 image."""
import argparse
import hashlib
import json
import stat
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import admit
import cases
import gate
import adview_observer
import native

def put(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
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

def one_case(row, output, binding):
    index = row["index"]
    admit.need(index in cases.INDICES and not output.exists(), "one original selected case, fresh child record directory")
    wire, original_observer = native.framework()
    admit.need(adview_observer.Memory.tensor.__code__.co_code == original_observer.Memory.tensor.__code__.co_code,
         "the original noAD reader remains inherited; full source bytes are separately pinned")
    run = native.CapturedRun(wire, adview_observer, binding["binary"], output)
    try:
        report = gate.execute_case(run, row)
        run.finish()
        transport_raw = (output / "transport/transport.json").read_bytes()
        transport = json.loads(transport_raw)
        admit.need(transport["exit_code"] == 0 and transport["frames"] == report["frames"] and
                   transport["responses_before_stdin_eof"] is True and
                   transport["executable_sha256"] == binding["binary_identity"]["sha256"],
                   "original native child complete EOF/exit0/binary and exact frame record")
        report.update(schema="adview1542-original151e2-case-actual-v1", status="PASS",
            original_index=index, binary_sha256=binding["binary_identity"]["sha256"],
            candidate_sha256=binding["source"]["sha256"],
            transport_file="transport/transport.json", transport_bytes=len(transport_raw),
            transport_sha256=hashlib.sha256(transport_raw).hexdigest(), native_pid=transport["pid"],
            capture=dict(owner_objects=len(run.owner_objects), ordered_events=len(run.events),
                         exact_native_captured_run_sha256="42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883"))
        put(output / "case-report.json", report)
        print(json.dumps(dict(stage="adview1542", original_index=index,
            complete_snapshots=report["actual_counts"]["snapshots"], status="PASS"),
            sort_keys=True, allow_nan=False), flush=True)
        return report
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
            completed_snapshot_counts=getattr(run, "view_counts", None),
            automatic_retry=False))
        raise

def execute(output, binding):
    admit.need(not output.exists(), "fresh original numeric record root")
    output.mkdir()
    reports = []
    start = time.monotonic_ns()
    try:
        for row in binding["rows"]:
            admit.need(time.monotonic_ns() - start < 7200 * 1_000_000_000,
                       "unchanged total 7200-second request budget; no new timeout grant")
            reports.append(one_case(row, output / ("case-" + str(row["index"]).zfill(6)), binding))
        totals = {key: sum(row["actual_counts"][key] for row in reports)
                  for key in reports[0]["actual_counts"]}
        expected = binding["plan"]
        for key, planned in (("snapshots", "snapshot_positions"), ("AD_view_snapshots", "AD_view_snapshots"),
                             ("noAD_snapshots", "unchanged_noAD_snapshots"),
                             ("tensors_created", "tensors_created"), ("tensors_released", "tensors_released"),
                             ("successful_fill_calls", "successful_fill_calls"), ("AD_view_grad_refusals", "AD_view_grad_refusals"),
                             ("late_create_rollbacks", "late_create_rollbacks"),
                             ("committed_views", "committed_views"),
                             ("base_first_orders", "base_first_orders"), ("view_first_orders", "view_first_orders"),
                             ("lazy_refreshes", "lazy_refreshes")):
            admit.need(totals[key] == expected[planned], ("complete actual fixed denominator", key))
        admit.need(len(reports) == 4 and sum(row["frames"] for row in reports) == expected["planned_exchange_frames"],
                   "four native children and all original fixed exchanges; no Python worker subprocesses")
        report = dict(schema="adview1542-fixed4-native-actual-v1", status="PASS",
            candidate=binding["source"], binary=binding["binary_identity"], indices=list(cases.INDICES),
            children=len(reports), actual_counts=totals, frames=sum(row["frames"] for row in reports),
            owners=sum(row["owners"] for row in reports), readonly_bytes=sum(row["readonly_bytes"] for row in reports),
            rollback_bytes=sum(row["rollback_bytes"] for row in reports), cases=reports,
            original151e2_observations_sha256=cases.REFERENCE_FILES["observations.jsonl"][1],
            reference_semantic_root=admit.REFERENCE_ROOTS["semantic"],
            reference_custody_root=admit.REFERENCE_ROOTS["custody"],
            source_and_cold_evidence=binding["actual_evidence"],
            scope="Only original cases36--39, Half/BF16 AD views with real base/ViewInfo/graph ownership; no numerical backward, nested/nonleaf or no_grad-created view claim.",
            independent_pure_replay=False, original_remote_authority_is_external=True)
        put(output / "report.json", report)
        records = census(output)
        put(output / "records.json", dict(schema="adview1542-fixed4-complete-record-census-v1",
            files=records, total_files=len(records), total_bytes=sum(x["bytes"] for x in records.values()),
            excludes_only_own_census=True))
        admit.need({k: v for k, v in census(output).items() if k != "records.json"} == records,
                   "all original records remain unchanged after the census")
        print(json.dumps(report, sort_keys=True, allow_nan=False), flush=True)
        return 0
    except BaseException:
        put(output / "failure.json", dict(status="FAIL", error=traceback.format_exc(),
            completed_native_cases=reports, automatic_retry=False))
        raise

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-authority-sha256", required=True)
    args = parser.parse_args()
    import source_binding
    admit.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and
               not sys.flags.optimize and sys.version_info[:2] == (3, 12),
               "unchanged isolated Python3.12 and complete assertion semantics")
    admit.need(args.output == source_binding.NATIVE_OUTPUT, "one fixed fresh native record root")
    binding = admit.require_runtime(args.source_authority_sha256)
    return execute(args.output, binding)

if __name__ == "__main__":
    raise SystemExit(main())
