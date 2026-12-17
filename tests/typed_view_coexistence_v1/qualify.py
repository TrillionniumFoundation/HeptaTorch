#!/usr/bin/env python3
"""Independently re-admit all cold products, original source guards, five process receipts and all pure results."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != "119f446b9a10b30f269647567b4da1114f8aad3e8bbe36c73738e77d82ef99c0":
    raise AssertionError("complete boundary orchestration common source")
_spec=importlib.util.spec_from_file_location("coexist_full_boundary_common",HERE/"common.py")
common=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
if (HERE/"common.py").read_bytes() != _raw:
    raise AssertionError("common unchanged during import")
need=common.need

LAUNCH=common.load(HERE/"launch.py","coexist_complete_actual_launch","81ffcf3c5bf2df27149858328ec02e8c6f7c932aae86a42846e5b4ae648fa949")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-build","candidate-build","short-callers","preflight","execution","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal -I -S -B with original assertions")
    parent,candidate,short,preflight_path,root=(p.resolve(strict=True) for p in
        (args.parent_build,args.candidate_build,args.short_callers,args.preflight,args.execution))
    output=args.output.resolve()
    need(root != output and root not in output.parents and not output.exists(),
         "fresh final receipt outside all immutable actual execution evidence")
    before=common.inventory(root)
    source=LAUNCH.preflight(preflight_path)
    checker=common.load(HERE/"check.py","coexist_repeated_full_source_guard",source["checker"]["sha256"])
    need(checker.check() == source, "every complete original source guard, inverse and receiving control re-executed")
    build=common.builds(parent,candidate,short)
    report=json.loads((root/"report.json").read_bytes())
    need(report["schema"] == "heptatorch.typed-view-coexistence.execution.v1"
         and report["status"] == "PASS_COMPLETE_EXPLICIT2492_BOUNDARY_EXECUTION"
         and report["preflight"] == source and report["preflight_file"] == common.identity(preflight_path)
         and report["complete_build_before"] == report["complete_build_after"] == build
         and report["native_boundary_children"] == 9 and report["original_native_children"] == 16
         and report["original_unactivated_isolation8_per_image"] is True
         and report["actual_Torch_executed"] is False and report["old_qualification_transferred"] is False
         and report["runtime_qualified"] is False and report["public_qualification"] == "HOLD",
         "complete actual boundary execution and original scope, without numerical qualification transfer")
    rows=report["processes"]
    need(len(rows) == 5, "all five supervised native/pure processes")
    python=Path(rows[0]["receipt"]["argv"][0])
    planned=LAUNCH.plan(parent,candidate,short,root,python)
    need(report["plan"] == planned, "complete ordered original/native/pure argv and fixed7200 deadlines")
    inputs=common.program.admission.reference.Inputs()
    for actual,wanted in zip(rows,planned):
        directory=root/"processes"/wanted["name"]
        receipt=actual["receipt"]
        need(actual["name"] == wanted["name"] and receipt["argv"] == wanted["argv"]
             and receipt["timeout_seconds"] == wanted["timeout"] == 7200
             and actual["complete_receipt"] == common.identity(directory/"runner.json"),
             "each actual process uses the exact declared physical entry, image paths and unchanged budget")
        common.program.admission.reference.completed(receipt,directory,inputs)
    binaries=common.binaries(parent,candidate,short)
    native=json.loads(inputs.read(root/"native/report.json"))
    pure=json.loads(inputs.read(root/"pure/report.json"))
    isolation=json.loads(inputs.read(root/"isolation-pure/report.json"))
    need(native["status"] == "PASS_COMPLETE_EXPLICIT2492_NATIVE_ACTIVATION_BOUNDARIES"
         and pure["status"] == "PASS_COMPLETE_EXPLICIT2492_BOUNDARIES_AND_ALL_RAW_OWNER_REPLAY"
         and native["complete_build_before"] == native["complete_build_after"] == pure["build"] == build
         and native["actual_native_children"] == pure["actual_native_children"] == 9
         and native["actual_activation_frames"] == pure["actual_activation_frames"] == 5
         and native["complete_original_setup_cycles"] == pure["complete_original_setup_cycles"] == 8
         and pure["every_complete_original_frame_response_Owner_and_CAS_consumed"] is True
         and pure["native_executed_by_reader"] is False and pure["Torch_executed_by_reader"] is False,
         "all nine actual boundary children, five activations and full original setup/lifetime raw replay")
    need(pure["original_report"] == common.identity(root/"native/report.json")
         and pure["original_inventory"] == common.inventory(root/"native"),
         "whole actual native report and every byte consumed by the independent reader")
    need(isolation["status"] == "PASS_BOTH_COMPLETE_UNCHANGED_OLD_ISOLATION8_POPULATIONS"
         and isolation["complete_build"] == build and isolation["actual_native_children"] == 16
         and isolation["exact_owner_refusals"] == 400 and isolation["committed_backwards"] == 32
         and isolation["complete_reclamations"] == 32 and isolation["original_unactivated_scope_only"] is True
         and isolation["all_old_scope_and_error_expectations_preserved"] is True
         and isolation["native_executed_by_reader"] is False and isolation["Torch_executed_by_reader"] is False,
         "both complete original8 unactivated numerical/rollback/lifetime populations preserved")
    originals={}
    for name in ("parent","candidate"):
        original=json.loads(inputs.read(root/"isolation"/name/"report.json"))
        retained=isolation["sides"][name]
        need(original["status"] == "PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION"
             and original["complete8"] is True and original["cases_executed"] == 8
             and original["cases"] == retained["cases"] and retained["complete8"] is True
             and original["binary"] == dict(path=str(binaries[name]),**common.identity(binaries[name]))
             and retained["original_report"] == common.identity(root/"isolation"/name/"report.json")
             and retained["original_inventory"] == common.inventory(root/"isolation"/name),
             "both entire old numerical reports, selected current ELFs and every actual artifact")
        originals[name]=original
    need(inputs.recheck() and common.builds(parent,candidate,short) == build
         and common.inventory(root) == before and common.sources() == source["sources"],
         "all complete process, source, cold and numerical evidence unchanged during final join")
    result=dict(schema="heptatorch.typed-view-coexistence.boundary-qualification.v1",
        status="PASS_EXPLICIT2492_BOUNDARIES_WITH_ORIGINAL_UNACTIVATED_ISOLATION",
        complete_source_preflight=source,complete_paired_and_companion_build=build,
        original_execution_report=report,complete_native_boundary_report=native,
        complete_native_boundary_readback=pure,complete_original_isolation_reports=originals,
        complete_original_isolation_readback=isolation,actual_native_children=25,
        old_isolation_native_children=16,boundary_native_children=9,
        activation_frames=5,full_original_typed_setup_cycles=8,
        old_isolation_exact_Owner_refusals=400,old_isolation_backwards=32,
        old_isolation_complete_reclamations=32,complete_actual_source_inventory=common.sources(),
        complete_execution_inventory=before,all_raw_response_and_Owner_evidence_consumed=True,
        actual_Torch_compared=False,complete3104_numerical_execution=False,
        original194_session_3104_qualification_pending=True,
        previous_failures_reclassified=False,old_qualification_transferred=False,
        native_executed_by_final_reader=False,Torch_executed_by_final_reader=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False,public_qualification="HOLD")
    output.parent.mkdir(parents=True,exist_ok=True)
    common.write_json(output,result)
    print(common.canonical({key:result[key] for key in
        ("status","actual_native_children","activation_frames","old_isolation_exact_Owner_refusals",
         "old_isolation_backwards","original194_session_3104_qualification_pending",
         "runtime_qualified","public_qualification")}),flush=True)


if __name__ == "__main__":
    main()
