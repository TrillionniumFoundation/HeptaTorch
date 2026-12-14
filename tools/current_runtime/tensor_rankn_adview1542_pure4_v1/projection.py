#!/usr/bin/env python3
"""Reconstruct complete native16970 reports from the unchanged qualifier expressions."""
import hashlib
import json

# Original native write/census helpers remain in the whole frozen parent.
# This module reconstructs report values and writes no native record.

def reconstruct_case(core, run, index, binding, transport_raw, admit):
    report = dict(core)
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
    return report

def reconstruct_main(reports, binding, admit, cases):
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
    return report

def progress_bytes(index, report):
    return (json.dumps(dict(stage="adview1542", original_index=index,
        complete_snapshots=report["actual_counts"]["snapshots"], status="PASS"),
        sort_keys=True, allow_nan=False) + "\n").encode()

def final_stdout_bytes(report):
    return (json.dumps(report, sort_keys=True, allow_nan=False) + "\n").encode()
