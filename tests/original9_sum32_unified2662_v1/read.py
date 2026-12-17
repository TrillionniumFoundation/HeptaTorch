#!/usr/bin/env python3
"""Read all original Sum32 frames and both complete Owner endpoints, without native execution."""
import sys
_EARLY_PROCESS_ATTEMPTS=[]
def _original9_earliest_pure_audit(event,arguments):
    if event.startswith(('subprocess.','os.exec','os.spawn','os.posix_spawn')) or event in ('os.system','os.fork','os.forkpty','pty.fork'):
        _EARLY_PROCESS_ATTEMPTS.append(event)
        raise RuntimeError('no process during original complete pure replay: '+event)
    if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):
        _EARLY_PROCESS_ATTEMPTS.append('import:'+arguments[0])
        raise RuntimeError('no Torch during original complete pure replay')
sys.addaudithook(_original9_earliest_pure_audit)
import argparse
from collections import OrderedDict
import json
import lzma
from pathlib import Path
import stat
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
import importlib.util
_guard_path=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
_guard_spec=importlib.util.spec_from_file_location('sum32_complete_current_source_guard',_guard_path)
SOURCE_GUARD=importlib.util.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(SOURCE_GUARD)
SOURCE_GUARD.verify(HERE)
_image_path=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original_groups_image_v1/image.py')
_image_spec=importlib.util.spec_from_file_location('sum32_actual_common2662_complete_image',_image_path)
ci_admission=importlib.util.module_from_spec(_image_spec);sys.modules[_image_spec.name]=ci_admission;_image_spec.loader.exec_module(ci_admission)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("admission-config", "native-directory", "execution-directory", "preparation-directory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    args = parser.parse_args()
    admission = ci_admission.install(args.admission_config)
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                   "isolated complete original Sum32 pure readback")
    config = admission.Profile(args.admission_config)
    source_path = HERE / "source.py"
    pin = config.config["producers"][str(source_path)]
    source_raw = admission.read(source_path, pin["sha256"])
    admission.need(admission.identity(source_raw) == pin, "complete original Sum32 admission producer")
    source = admission.module(source_raw, source_path, "sum32_pure_original_sources")
    driver, profile = source.setup(args.admission_config)
    inputs = driver.Inputs()
    native = args.native_directory.resolve(strict=True)
    output = args.output.resolve()
    admission.need(not output.is_relative_to(native), "independent pure output")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.integrated2662.original-sum32.complete-owner-replay.v1",
        status="RUNNING", native_executed=False, Torch_executed=False, compiler_executed=False,
        all_original_mathematical_predicates_reexecuted_by_reader=False,
        original_numeric_case_results_qualified_separately=True,
        original_owner_predicates_modified=False, missing_endpoints_reconstructed=False,
        full_runtime_transition_recomputed=False, original_reports_modified=False,
        old_PASS_transferred=False, all35_groups_qualified=False, full_pytorch_rewrite_complete=False)
    code = 1

    def census(directory):
        rows = {}
        for path in sorted(directory.rglob("*")):
            admission.need(not path.is_symlink(), "ordinary full original evidence")
            if path.is_file():
                rows[str(path.relative_to(directory))] = admission.identity(inputs.bind(path))
            else:
                admission.need(path.is_dir(), "ordinary complete evidence directory")
        return rows

    def framed(raw, magic):
        result, at = [], 0
        while at < len(raw):
            admission.need(at + 16 <= len(raw), "whole physical frame envelope")
            marker, count = struct.unpack_from("<8sQ", raw, at)
            end = at + 16 + count
            admission.need(marker == magic and 32 <= count <= 1 << 20 and end <= len(raw),
                           "complete bounded original frame")
            result.append(raw[at + 16:end])
            at = end
        admission.need(at == len(raw), "exact original stream EOF")
        return result

    try:
        inputs.bind(Path(__file__).resolve())
        profile.admit_build(profile.build_directory, inputs.bind)
        before_files = census(native)
        top_raw = inputs.bind(native / "report.json", args.expected_report_sha256)
        top = json.loads(top_raw)
        for path, expected in top["checked_inputs"].items():
            inputs.bind(path, expected["sha256"])
            admission.need(inputs.rows[str(Path(path).resolve())] == expected,
                           "every original input byte, mode and identity unchanged")
        gate, unused_gate_bytes, gate_proof = source.original_gate(profile.repository, inputs.bind)
        build_sha = admission.sha(inputs.bind(profile.build_directory / "build.json"))
        qualified = gate.qualify_sum32(top, build_sha)
        process_root = args.execution_directory.resolve(strict=True)
        process = json.loads(inputs.bind(process_root / "process.json"))
        admission.need(json.loads(inputs.bind(process_root / "runner.json")) == process
            and process["started"] is True and process["exit_code"] == 0
            and process["stdout_EOF"] is True and process["stderr_EOF"] is True
            and process["stderr_bytes"] == 0 and process["forced_cleanup"] is False
            and process["cleanup_errors"] == [] and process["running_descendants_after_cleanup"] == [],
            "actual original32 coordinator complete EOF and status")
        for stream in ("stdout", "stderr"):
            raw = inputs.bind(process_root / ("runner." + stream), process[stream + "_sha256"])
            admission.need(len(raw) == process[stream + "_bytes"], "whole coordinator stream")
        prep_path = args.preparation_directory.resolve(strict=True) / "report.json"
        prep = json.loads(inputs.bind(prep_path))
        admission.need(prep["status"] == "PASS_COMPLETE_ORIGINAL_SUM32_PREPARATION_ONLY"
                       and prep["cases"] == 32 and prep["reference_events"] == 626,
                       "whole independent original source/reference preparation")
        for path, expected in prep["inputs"].items():
            inputs.bind(path, expected["sha256"])
            admission.need(inputs.rows[str(Path(path).resolve())] == expected, "whole original preparation input unchanged")
        shared = Path(prep["shared_directory"]).resolve(strict=True)
        original_args = argparse.Namespace(original_source=shared / "original32-source",
            parent_source=shared / "parent-native32-source", reference_source=shared / "reference32-source",
            reference=shared / "reference32/actual.json")
        derived = output / "original-source-reference-admission"
        derived.mkdir()
        replay, reference_reader, owner, observer = driver.admit_sources(original_args, derived, inputs, 2662)
        reference, contract, reference_proof = driver.admit_reference(original_args, derived, inputs, reference_reader)
        for name in ("owner_current.py", "observer_current.py", "replay_sum32_bool700.py"):
            admission.need(inputs.bind(derived / "adapted" / name) == inputs.bind(native / "adapted" / name),
                           "entire reproduced original comparison/Owner producer: " + name)
        owner.bind_profile(admission.SOURCE, admission.IMAGE, 2662)
        wire_path = shared / "parent-native32-source/vendor/protocol.py"
        wire_raw = inputs.bind(wire_path, "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9")
        inputs.bind(wire_path.with_name("owner_client.py"),
                    "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b")
        wire = admission.module(wire_raw, wire_path, "sum32_original_raw_protocol")
        totals = dict(cases=0, events=0, frames=0, complete_owner_files=0, owner_logical_bytes=0,
            endpoint_checks=0, original_owner_frame_predicates=0, ordinary_error_rollbacks=0,
            checkpoint_owner_files=0, checkpoint_owner_records=0, snapshots=0)
        rows = []
        admission.need({path.name for path in native.glob("case-*")} == {"case-%02d" % i for i in range(32)},
                       "all and only original32 case directories")
        for index, (declared_case, expected_case, spec) in enumerate(zip(top["cases"], reference["rows"], contract["cases"])):
            folder = native / ("case-%02d" % index)
            case = json.loads(inputs.bind(folder / "report.json"))
            admission.need(case == declared_case and case["index"] == expected_case["index"] == spec["index"] == index
                and case["reference_event_count"] == len(expected_case["events"])
                and case["completed_reference_events"] == list(range(len(expected_case["events"]))),
                "every full case report, label, geometry, Storage/Version field and event joins the original sealed report")
            admission.need(len(case["operations"]) == len(expected_case["events"]), "all complete operation observations")
            for number, (actual, expected) in enumerate(zip(case["operations"], expected_case["events"])):
                status = replay.normalized_status(expected)
                admission.need(actual["label"] == expected["label"] and actual["reference_event"] == number
                    and actual["normalized_actual_status"] == actual["normalized_reference_status"] == status
                    and actual["reference_error"] == expected["error"]
                    and actual["reference_warnings"] == expected["warnings"],
                    "unchanged original normalization of every complete reference event")
            labels, final_seen = [], False
            for number, event in enumerate(expected_case["events"]):
                if event["label"].startswith("final_drop_") and not final_seen:
                    labels.append("before_final_drops")
                    final_seen = True
                labels.extend("event%03d/%s/%s" % (number, event["label"], side) for side in ("before", "after"))
            if not final_seen:
                labels.append("before_final_drops")
            admission.need([snapshot["label"] for snapshot in case["snapshots"]] == labels,
                           "whole original snapshot-label order, with no missing intermediate or final snapshots")
            transport = json.loads(inputs.bind(folder / "raw/transport.json"))
            requests = framed(inputs.bind(folder / "raw/requests.frames.bin"), b"HTOWNR01")
            responses = framed(inputs.bind(folder / "raw/responses.frames.bin"), b"HTOWNS01")
            journal = [json.loads(line) for line in inputs.bind(folder / "owner-frames.jsonl").splitlines()]
            admission.need(len(requests) == len(responses) == len(journal) == case["frames"]
                == case["complete_frame_count"] == transport["frames"] == transport["complete_owner_boundaries"]
                == len(transport["rows"]), "every original frame and both Owner endpoints")
            admission.need(transport["executable_sha256"] == admission.IMAGE and transport["exit_code"] == 0
                and transport["stdout_eof"] is True and transport["stderr_eof"] is True
                and transport["responses_before_stdin_eof"] is True
                and transport["stderr_bytes"] == transport["extra_stdout_bytes"] == 0
                and transport["forced_cleanup"] is False and transport["cleanup_errors"] == [],
                "actual original per-case native transport and complete EOF")
            for filename, field in (("stderr.bin", "stderr"), ("extra-stdout-after-frames.bin", "extra_stdout")):
                raw = inputs.bind(folder / "raw" / filename, transport[field + "_sha256"])
                admission.need(len(raw) == transport[field + "_bytes"] == 0, "empty physical trailing native streams")
            blobs = transport["owner_blobs"]
            admission.need(blobs == case["complete_frame_owner_blobs"], "whole original complete-Owner inventory join")
            expected_paths = {"complete-owner/" + digest + ".bin.xz" for digest in blobs}
            admission.need({str(path.relative_to(folder)) for path in (folder / "complete-owner").iterdir()} == expected_paths,
                           "all and only complete Owner files")
            for digest, entry in blobs.items():
                admission.need(entry["sha256"] == digest and entry["path"] == "complete-owner/" + digest + ".bin.xz",
                               "exact original complete Owner content address")
            cache, seen = OrderedDict(), set()

            def endpoint(ref):
                digest = ref["sha256"]
                admission.need(digest in blobs and "error" not in ref, "complete successful original Owner endpoint")
                key = (digest, ref["pointer"])
                if key in cache:
                    cache.move_to_end(key)
                    raw, snapshot, summary = cache[key]
                else:
                    entry = blobs[digest]
                    path = folder / entry["path"]
                    packed = inputs.bind(path, entry["compressed_sha256"])
                    admission.need(len(packed) == entry["compressed_bytes"]
                        and stat.S_IMODE(path.stat().st_mode) == entry["mode"], "complete original compressed Owner and mode")
                    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
                    raw = decoder.decompress(packed)
                    admission.need(decoder.eof and not decoder.unused_data and len(raw) == entry["bytes"]
                        and admission.sha(raw) == digest, "complete Owner bytes, CRC, SHA and exact EOF")
                    snapshot = owner.decode_owner(raw, ref["pointer"])
                    summary = owner.verify_snapshot(snapshot)
                    cache[key] = (raw, snapshot, summary)
                    if len(cache) > 8:
                        cache.popitem(last=False)
                admission.need(ref["length"] == len(raw) and ref["verified_summary"] == summary,
                               "all original complete Owner structural assertions recomputed")
                seen.add(digest)
                totals["endpoint_checks"] += 1
                return raw, snapshot

            after_by_frame = {}
            last_after, last_rng = None, None
            rng_at = {}
            for number, (request, response, row, terminal) in enumerate(zip(requests, responses, journal, transport["rows"]), 1):
                admission.need(request[:8] == b"HTORCH03", "original request dialect")
                count, declared, reserved = struct.unpack_from("<3Q", request, 8)
                admission.need(declared == len(request) and reserved == 0 and 32 + 64 * count <= len(request),
                               "whole original command population")
                commands = [list(struct.unpack_from("<8Q", request, 32 + 64 * i)) for i in range(count)]
                status, records = wire.parse(response)
                admission.need(row["frame"] == number and row["commands"] == commands
                    and row["request_sha256"] == admission.sha(request) and row["request_bytes"] == len(request)
                    and row["response_sha256"] == admission.sha(response) and row["response_bytes"] == len(response)
                    and row["frame_status"] == status and row["record_count"] == len(records)
                    and "observer_error" not in row,
                    "whole raw request/response/journal join")
                admission.need(terminal["frame"] == number and terminal["pid"] == transport["pid"]
                    and terminal["response_bytes"] == len(response) and terminal["stdin_open"] is True,
                    "every original native terminal frame receipt")
                admission.need(row["before"]["frame"] == number - 1 and row["before"]["label"] == "before"
                    and row["after"]["frame"] == number and row["after"]["label"] == "after",
                    "exact two endpoint positions")
                left, before = endpoint(row["before"])
                right, after = endpoint(row["after"])
                if last_after is not None:
                    admission.need(last_after == (row["before"]["pointer"], row["before"]["length"], left),
                                   "complete Owner continuity between adjacent actual frames")
                last_after = (row["after"]["pointer"], row["after"]["length"], right)
                checks = owner.verify_frame_boundary(before, after, commands, status, records, request,
                                                      before_raw=left, after_raw=right)
                admission.need(checks == row["checks"], "every original complete frame Owner predicate recomputed")
                totals["original_owner_frame_predicates"] += 1
                totals["ordinary_error_rollbacks"] += int(checks["ordinary_error_rollback"])
                after_by_frame[number] = row["after"]
                for record in records:
                    if record["opcode"] == 63:
                        admission.need(len(record["payload"]) == 5056, "whole original MT state")
                        last_rng = admission.sha(record["payload"])
                rng_at[number] = last_rng
            admission.need(seen == set(blobs), "every complete Owner payload actually decoded")
            checkpoint_paths = {"owners/" + digest + ".bin.xz" for digest in case["owner_blobs"]}
            admission.need({str(path.relative_to(folder)) for path in (folder / "owners").iterdir()} == checkpoint_paths,
                           "complete checkpoint Owner census")
            for digest, entry in case["owner_blobs"].items():
                admission.need(entry["path"] == "owners/" + digest + ".bin.xz" and entry["sha256"] == digest
                    and digest in blobs and entry["bytes"] == blobs[digest]["bytes"],
                    "checkpoint Owner joins a complete frame Owner")
                packed = inputs.bind(folder / entry["path"], entry["compressed_sha256"])
                decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
                raw = decoder.decompress(packed)
                admission.need(len(packed) == entry["compressed_bytes"] and decoder.eof and not decoder.unused_data
                    and len(raw) == entry["bytes"] and admission.sha(raw) == digest,
                    "every whole compressed checkpoint Owner fully read")
            recorded = set()
            for ref in case["owner_records"]:
                frame = ref["frame"]
                admission.need(frame in after_by_frame, "checkpoint at an actual original frame boundary")
                actual = after_by_frame[frame]
                admission.need(all(ref[key] == actual[key] for key in ("pointer", "length", "sha256")),
                               "complete checkpoint boundary identity")
                recorded.add((ref["label"], frame, ref["sha256"]))
            for snapshot in case["snapshots"]:
                admission.need((snapshot["label"], snapshot["frame"], snapshot["owner_sha256"]) in recorded
                    and snapshot["rng_sha256"] == rng_at[snapshot["frame"]],
                    "all full Tensor snapshots join exact Owner and whole MT observations")
            row_counts = dict(cases=1, events=len(expected_case["events"]), frames=len(journal),
                complete_owner_files=len(blobs), owner_logical_bytes=sum(row["bytes"] for row in blobs.values()),
                checkpoint_owner_files=len(case["owner_blobs"]), checkpoint_owner_records=len(case["owner_records"]),
                snapshots=len(case["snapshots"]))
            for key, value in row_counts.items():
                totals[key] += value
            rows.append(dict(index=index, name=case["name"], status="PASS_COMPLETE_ORIGINAL_OWNER_REPLAY",
                             counts=row_counts))
        admission.need(totals["cases"] == 32 and totals["events"] == 626 and totals["frames"] == top["frames"]
            == top["complete_frame_count"] and totals["endpoint_checks"] == 2 * totals["frames"],
            "complete original case/event/frame/two-endpoint populations")
        errors = inputs.recheck()
        admission.need(not errors and census(native) == before_files, "all complete originals unchanged after pure replay")
        ledger = output / "native-files.json"
        source.dump(ledger, before_files)
        report.update(status="PASS_COMPLETE_ORIGINAL_SUM32_OWNER_REPLAY", source_sha256=admission.SOURCE,
            native_sha256=admission.IMAGE, original_report_sha256=args.expected_report_sha256,
            original_final_qualifier=qualified, exact_original_qualifier_source=gate_proof,
            original_reference_admission=reference_proof, counts=totals, cases=rows,
            all_original_owner_frame_predicates_reexecuted=True, every_captured_endpoint_consumed=True,
            complete_case_report_and_all_snapshot_fields_joined=True, all_inputs_unchanged=True,
            complete_native_files=len(before_files),
            complete_native_bytes=sum(value["bytes"] for value in before_files.values()),
            evidence_inventory=dict(path=str(ledger), **admission.identity(inputs.bind(ledger))))
        code = 0
    except BaseException as error:
        report.update(status="FAIL_REPLAY", error=dict(type=type(error).__name__,
                      message=str(error), traceback=traceback.format_exc()))
    report["inputs"] = inputs.rows
    source.dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "counts", "error") if key in report}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
