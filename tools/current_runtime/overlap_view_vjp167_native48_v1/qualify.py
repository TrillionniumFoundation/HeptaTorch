#!/usr/bin/env python3
"""Fixed48 wire167 VJP comparisons/refusals on one separately admitted own1565 image."""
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
    admit.need(index in cases.INDICES and not output.exists(), "one fixed48 case, fresh child record directory")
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
        numerical = row["expected_native_status"] == 0
        status = "PASS_NUMERICAL_COMPARISON" if numerical else "PASS_IMPLEMENTATION_DOMAIN_REFUSAL"
        report.update(schema="overlap-vjp167-fixed48-case-actual-v1", status=status,
            original_index=index, binary_sha256=binding["binary_identity"]["sha256"],
            candidate_sha256=binding["source"]["sha256"],
            transport_file="transport/transport.json", transport_bytes=len(transport_raw),
            transport_sha256=hashlib.sha256(transport_raw).hexdigest(), native_pid=transport["pid"],
            native_status_expected=row["expected_native_status"],
            refusal_is_not_a_Torch_refusal=not numerical,
            raw_reference_gradient_has_no_native_counterpart=True,
            original_reference_snapshot_count=row["original_snapshot_count"],
            capture=dict(owner_objects=len(run.owner_objects), ordered_events=len(run.events),
                         exact_native_captured_run_sha256="42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883"))
        put(output / "case-report.json", report)
        print(json.dumps(dict(stage="overlap-vjp167", original_index=index,
            complete_snapshots=report["actual_counts"]["snapshots"], status=status),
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
        admit.need(totals == expected["actual_counts_expected"],
                   "all actual counters equal the complete original fixed48 plan")
        admit.need(len(reports) == expected["children"] == 48 and
                   sum(row["frames"] for row in reports) == expected["planned_exchange_frames"],
                   "48 original native children and every planned exchange; no Python worker subprocesses")
        admit.need(sum(row["status"] == "PASS_NUMERICAL_COMPARISON" for row in reports) == 36 and
                   sum(row["status"] == "PASS_IMPLEMENTATION_DOMAIN_REFUSAL" for row in reports) == 12,
                   "36 real numerical comparisons and 12 implementation-domain refusals, never 48 numerical passes")
        admit.need([admit.whole_file(pin) for pin in binding["current_input_pins"]] ==
                   binding["external_inputs"], "complete original input ledger unchanged after all native children")
        admit.need({pin["path"]:admit.whole_file(pin) for pin in binding["auxiliary_pins"]} ==
                   binding["auxiliary_identities"], "all external actual authorities remain byte/metadata identical")
        report = dict(schema="overlap-vjp167-fixed48-native-actual-v1",
            status="PASS_NATIVE_36_NUMERICAL_12_IMPLEMENTATION_REFUSALS",
            candidate=binding["source"], binary=binding["binary_identity"], indices=list(cases.INDICES),
            children=len(reports), actual_counts=totals, frames=sum(row["frames"] for row in reports),
            owners=sum(row["owners"] for row in reports), readonly_bytes=sum(row["readonly_bytes"] for row in reports),
            rollback_bytes=sum(row["rollback_bytes"] for row in reports), cases=reports,
            original48_observations_sha256=binding["reference_files"]["observations.jsonl"]["sha256"],
            reference_semantic_root=binding["reference_files"]["reference-root-review.json"],
            reference_custody_root=binding["reference_files"]["custody-root-review.json"],
            source_and_cold_evidence=binding["actual_evidence"],
            scope="Fixed48 original observations: 36 normalized numerical VJPs and 12 native finite/positive-stride domain refusals. The twelve are not PyTorch refusals.",
            original_reference_snapshot_count=expected["original_reference_snapshot_count"],
            normalized_gradient_compared_cases=36, implementation_domain_refusal_cases=12,
            original_raw_gradient_retained_as_reference_only=True, base_grad_assigned=False,
            zero_stride_view_presum_implemented=False, complete_autograd_qualification=False,
            injected_allocator_failures_executed=False, independent_pure_replay=False,
            original_remote_authority_is_external=True)
        put(output / "report.json", report)
        records = census(output)
        put(output / "records.json", dict(schema="overlap-vjp167-fixed48-complete-record-census-v1",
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
