#!/usr/bin/env python3
"""Archive both complete original pipelines with the unchanged bounded-window transport."""
import argparse
import hashlib
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON = ROOT / "tools/current_runtime/main3884_call_forwarders_native_v1/common.py"
data = COMMON.read_bytes()
if len(data) != 6306 or hashlib.sha256(data).hexdigest() != "39ade6bcba4686e86e77b5c7f32d1608e564208114a3edde09b25e602da435a8":
    raise ValueError("entire original common source")
C = types.ModuleType("main3908_performance_archive_common")
C.__file__ = str(COMMON)
exec(compile(data, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)
C.need(COMMON.read_bytes() == data, "whole original common unchanged")


def main():
    C.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for key in ("base", "root", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    args = parser.parse_args()
    source, root, output = args.base.absolute(), args.root.absolute(), args.output.absolute()
    C.need(root.resolve(strict=True) == root and source.resolve(strict=True) == source
           and not output.exists() and not output.is_relative_to(root),
           "original canonical source/evidence paths and fresh external archive")
    inputs = C.Inputs()
    raw = inputs.read(HERE / "contract.json")
    C.need(C.identity(raw)["sha256"] == args.contract_sha256,
           "whole workflow-pinned independent performance contract")
    contract = C.decode(raw)
    C.need(contract["schema"] == "heptatorch.main3908.same-host-performance-contract.v1",
           "explicit performance archive scope")
    for name, pin in contract["local_inputs"].items():
        inputs.read(C.relative(HERE, name), pin)
    for name, pin in contract["repository_inputs"].items():
        inputs.read(C.relative(ROOT, name), pin)
    original = contract["archive_component"]
    path = C.relative(ROOT, original["path"])
    component = inputs.module(path, "main3908_performance_original_archive_windows",
                              original["identity"])
    native = contract["variants"]["main3908"]["native_contract"]
    inputs.read(C.relative(ROOT, original["native_contract_path"]), native)
    inputs.read(C.relative(ROOT, original["transport_contract_path"]), original["transport_contract"])
    observed, physical = C.read(root / "run.json")
    run = C.decode(observed)
    C.need(run["schema"] == "heptatorch.main3908.same-host-original48-performance.v1",
           "complete original independent performance run, including failures")
    receipt = dict(schema="heptatorch.main3908.complete-performance-evidence-archive.v1",
        status="FAIL_OR_INCOMPLETE", performance_contract=C.identity(raw),
        complete_performance_run=C.identity(observed), original_performance_run_physical=physical,
        reported_performance_status=run["status"], actual_run_root=str(root),
        original_archive_component=original,
        original_native_and_application_source_changed=False,
        every_attempted_original_pipeline_byte_required=True,
        original4MiB_global_cap_unchanged=True, original_refusals_reclassified=False,
        current_application_or_native_executed=False, Torch_executed=False,
        complete_host_receipt=False, qualification="TRANSPORT_ONLY")
    code = 1
    previous = sys.argv
    try:
        sys.argv = [str(path), "--base", str(source), "--root", str(root), "--output", str(output),
                    "--contract-sha256", native["sha256"],
                    "--transport-contract-sha256", original["transport_contract"]["sha256"]]
        component.main()
        archive_raw, archive_physical = C.read(output / "complete-archive.json")
        archive = C.decode(archive_raw)
        C.need(archive["status"] == "PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"
               and archive["independent_every_payload_readback"] is True
               and archive["all_original_payloads_unchanged"] is True
               and archive["earlier_failure_conclusions_changed"] is False,
               "unchanged original complete archive and every payload readback")
        rows = [row for row in archive["complete_files"] if row["path"] == "run.json"]
        C.need(len(rows) == 1 and rows[0]["identity"] == C.identity(observed)
               and rows[0]["physical"] == physical["stat"]
               and C.read(root / "run.json") == (observed, physical),
               "entire immutable attempted performance report is in the complete archive")
        receipt.update(status="PASS_COMPLETE_PERFORMANCE_ARCHIVE_TRANSPORT_ONLY",
            complete_original_archive_report=C.identity(archive_raw),
            complete_original_archive_report_physical=archive_physical,
            archive=archive["archive"], complete_archived_files=len(archive["complete_files"]),
            all_complete_source_inputs=inputs.finish())
        code = 0
    except BaseException:
        receipt["complete_failure"] = traceback.format_exc()
    finally:
        sys.argv = previous
        if output.is_dir():
            C.save(output / "performance-scope.json", receipt)
        print(C.canonical({key: receipt.get(key) for key in
              ("status", "qualification", "archive", "complete_archived_files", "complete_failure")}), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
