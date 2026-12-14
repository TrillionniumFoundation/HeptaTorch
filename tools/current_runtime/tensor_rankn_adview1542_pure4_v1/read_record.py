#!/usr/bin/env python3
"""Independently replay every original16970 AD-view record without a native process."""
import argparse
import json
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import support

def execute(args):
    support.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and
                 not sys.flags.optimize and sys.version_info[:2] == (3, 12),
                 "original isolated Python3.12, no site/pyc, full assertion semantics")
    sys.addaudithook(support.execution_guard)
    contract = support.verify_sources(args.expected_contract_sha256)
    output = args.output.absolute()
    support.need(output == Path(contract["pure_output"]) and not output.exists() and
                 output.parent.resolve(strict=True) == output.parent,
                 "one fresh external independent pure output")
    record = Path(contract["native_record_directory"])
    authority_path = Path(contract["native_authority"]["path"])
    support.need(output != record and record not in output.parents and
                 output != authority_path and output not in authority_path.parents,
                 "pure outputs cannot replace any native record or original authority")
    output.mkdir()
    stage = "complete-original-authority-and-record-boundary"
    started = time.monotonic()
    try:
        replay = support.module(HERE / "replay.py", "_adview1542_unchanged_original_replay",
                                contract["local_files"]["replay.py"])
        E = replay.E
        boundary = support.module(HERE / "boundary.py", "_adview1542_original_external_boundary",
                                  contract["local_files"]["boundary.py"])
        adapter = support.module(HERE / "record_adapter.py", "_adview1542_exact_case_record_adapter",
                                 contract["local_files"]["record_adapter.py"])
        projections = support.module(HERE / "projection.py", "_adview1542_whole_qualifier_projection",
                                     contract["local_files"]["projection.py"])
        original_h, streams = support.bind_native_authority(contract, E)
        archive = adapter.CompleteArchive(record, authority_path, contract, replay, boundary)
        progress = []
        with support.producer(contract) as original:
            stage = "whole-source-cold-and-fixed-reference-admission"
            binding = original.admit.require_runtime(contract["source_authority_sha256"])
            support.need(binding["source"]["sha256"] == contract["candidate_sha256"] and
                         binding["binary_identity"]["sha256"] == contract["native_sha256"] and
                         [row["index"] for row in binding["rows"]] == contract["indices"],
                         "same independently admitted own1542 image and all original four cases")
            native = original.native
            wire, noad_observer = native.framework()
            support.need(original.adview_observer.Memory.tensor.__code__.co_code ==
                         noad_observer.Memory.tensor.__code__.co_code,
                         "original noAD reader remains inherited; full modules are separately pinned")
            reports = []
            for row in binding["rows"]:
                stage = "case-" + str(row["index"]).zfill(6)
                session, run = archive.begin(row, binding, native, wire, original.adview_observer)
                final = original.gate.execute_case(run, row)
                actual = archive.finish_case(session, run, final, binding, projections, original.admit)
                reports.append(actual)
                progress.append(projections.progress_bytes(row["index"], actual))
            reconstructed = projections.reconstruct_main(reports, binding, original.admit, original.cases)
            expected_stdout = b"".join(progress) + projections.final_stdout_bytes(reconstructed)
            support.need(streams["stdout"] == expected_stdout and streams["stderr"] == b"",
                         "all four progress lines and the entire actual final stdout reconstructed byte-for-byte")
            stage = "whole-original-source-and-reference-final-reread"
            after = original.admit.require_runtime(contract["source_authority_sha256"])
            support.need(E.canonical(after) == E.canonical(binding),
                         "all original source/build/30 objects/reference/377 inputs retain exact current identities")
        stage = "all74-original-records-final-reread"
        record_proof = archive.finish(reconstructed)
        source_proof = support.finish_sources(args.expected_contract_sha256)
        support.need(replay.E is E and len(archive.completed) == 4 and archive.closed,
                     "original decoder namespace restored and every recorded child completely closed")
        seen = {Path(path).relative_to(record).as_posix() for path in E.FILES if record in Path(path).parents}
        support.need(seen == archive.names and E.file_census(record) == archive.names,
                     "all74 files remain the exact semantic evidence boundary")
        outputs = {}
        def put(name, value):
            outputs[name] = support.put(output / name, value)
        put("source-verification.json", source_proof)
        put("source-and-cold-binding.json", dict(
            source=binding["source"], binary=binding["binary_identity"],
            objects=binding["objects"], external_inputs=binding["external_inputs"],
            plan=binding["plan"], actual_evidence=binding["actual_evidence"],
            all_original_inputs_rechecked=True))
        put("native-authority-verification.json", original_h)
        put("record-projection.json", record_proof)
        put("complete-evidence-files.json", E.FILES)
        put("reconstructed-native-report.json", reconstructed)
        put("timing.json", dict(seconds=time.monotonic() - started))
        report = dict(
            schema="adview1542-fixed4-independent-pure-actual-v1",
            status="PASS_ALL4_ORIGINAL_ADVIEW_RECORDS_AND_LIFETIMES_REPLAYED",
            pure_contract_sha256=args.expected_contract_sha256,
            original_native_job_id=contract["native_job_id"],
            original_native_authority_sha256=contract["native_authority"]["sha256"],
            original_native_report_sha256=contract["native_report"]["sha256"],
            original_native_census_sha256=contract["native_census"]["sha256"],
            candidate_sha256=contract["candidate_sha256"],
            native_sha256=contract["native_sha256"], indices=contract["indices"],
            original_reference_observations_sha256=reconstructed["original151e2_observations_sha256"],
            counts=reconstructed["actual_counts"], children=4, frames=reconstructed["frames"],
            owner_observations=reconstructed["owners"],
            owner_objects=sum(row["capture"]["owner_objects"] for row in reports),
            ordered_events=sum(row["capture"]["ordered_events"] for row in reports),
            readonly_bytes=reconstructed["readonly_bytes"],
            rollback_bytes=reconstructed["rollback_bytes"],
            native_record_files=74, native_record_bytes=1530479,
            complete_case_reports_and_entire_stdout_reconstructed=True,
            all_complete_request_response_owner_bytes_consumed=True,
            original_4_decoder_modules_unchanged=True,
            original_gate_and_AD_observer_modules_unchanged=True,
            process_rows_are_explicit_reader_projections=True,
            current_metadata_is_not_historical_native_inode_claim=True,
            full_current_input_and_record_rereads_unchanged=True,
            native_executed_here=False, subprocess_executed_here=False,
            Torch_executed_here=False, HIA_interpreter_used=False,
            numerical_backward_qualified=False,
            nested_nonleaf_or_no_grad_created_views_qualified=False,
            full_Half47_or_F6448_qualified=False,
            full_upstream_contract_qualified=False, output_files=dict(outputs))
        put("report.json", report)
        records = dict(schema="adview1542-fixed4-pure-output-census-v1",
                       files=dict(outputs), excludes_only_own_census=True)
        support.put(output / "records.json", records)
        print(json.dumps(report, sort_keys=True, allow_nan=False), flush=True)
        return 0
    except BaseException:
        support.put(output / "failure.json", dict(
            status="FAIL_INDEPENDENT_ADVIEW_REPLAY", stage=stage, traceback=traceback.format_exc(),
            original_native_job_id=contract["native_job_id"], automatic_retry=False,
            no_native_or_Torch_execution_requested=True))
        raise

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    return execute(parser.parse_args())

if __name__ == "__main__":
    raise SystemExit(main())
