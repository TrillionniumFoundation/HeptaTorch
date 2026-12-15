#!/usr/bin/env python3
"""Read every original76 physical record and captured Owner without native execution.

Original76 stores Owner snapshots and refusals, not every frame's two Owner
endpoints. This reader repeats the unchanged final qualifier and the original
complete Owner structural predicates. It does not claim to regenerate missing
intermediate states or to reexecute the numerical case predicates in pure mode.
"""
import argparse
from collections import OrderedDict
import hashlib
import json
import lzma
from pathlib import Path
import stat
import struct
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
import admission
import f32
import f32_replay
import legacy76
import legacy76_explicit

COORDINATOR = "ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618"
POPULATION = [("view26", 26), ("scalar32", 32), ("view14", 14), ("input4", 4)]
ORIGINAL_FAILURE = "8157ac0629144f9595eeb88a967467cdddab4b317c23b52db6b3d4dd50eff2e6"


def physical_census(directory, inputs):
    rows = {}
    for path in sorted(directory.rglob("*")):
        admission.need(not path.is_symlink(), "no symlink in original evidence")
        if path.is_file():
            rows[str(path.relative_to(directory))] = admission.identity(inputs.bind(path))
        else:
            admission.need(path.is_dir(), "no special physical evidence")
    return rows


def frames(raw, magic):
    rows, at = [], 0
    while at < len(raw):
        admission.need(at + 16 <= len(raw), "complete physical frame header")
        mark, count = struct.unpack_from("<8sQ", raw, at)
        end = at + 16 + count
        admission.need(mark == magic and 32 <= count <= 1 << 20 and end <= len(raw),
                       "complete bounded physical frame")
        rows.append(raw[at + 16:end])
        at = end
    admission.need(at == len(raw), "exact complete stream EOF")
    return rows


def exact_qualifier(repository, inputs):
    path = repository / "tests/qualify_current_runtime.py"
    raw = inputs.bind(path, COORDINATOR)
    body = admission.function_span(raw, "require") + b"\n\n" + admission.function_span(raw, "qualify_legacy") + b"\n"
    result = admission.module(body, path, "original76_unchanged_final_qualifier")
    return result, dict(whole_original_module=admission.identity(raw),
        exact_executed_original_functions=["require", "qualify_legacy"],
        executed_function_bytes=admission.identity(body),
        original_function_bytes_changed=False)


def complete_case(folder, row, owner, wire, inputs, totals):
    case = json.loads(inputs.bind(folder / "report.json"))
    summary_fields = ("index", "name", "status", "assertions", "exact_words", "full_rng_bytes",
                      "rollback_bytes", "frames", "exit_code", "error", "mismatches")
    admission.need(set(row) == set(summary_fields)
                   and {key: case[key] for key in summary_fields} == row,
                   "every original suite summary field joins its complete case report")
    transport = json.loads(inputs.bind(folder / "raw/transport.json"))
    requests = frames(inputs.bind(folder / "raw/requests.frames.bin"), b"HTOWNR01")
    responses = frames(inputs.bind(folder / "raw/responses.frames.bin"), b"HTOWNS01")
    admission.need(len(requests) == len(responses) == case["frames"] == transport["frames"]
                   == len(transport["rows"]), "every original request, response and transport row")
    admission.need(transport["executable_sha256"] == admission.IMAGE and transport["exit_code"] == 0
                   and case["exit_code"] == 0 and transport["responses_before_stdin_eof"] is True,
                   "one fully completed original native process")
    frame_status, last_rng, rng_at = {}, None, {}
    for index, (request, response, terminal) in enumerate(zip(requests, responses, transport["rows"]), 1):
        admission.need(request[:8] == b"HTORCH03", "original exact request dialect")
        count, declared, reserved = struct.unpack_from("<3Q", request, 8)
        admission.need(declared == len(request) and reserved == 0 and 32 + count * 64 <= len(request),
                       "whole bounded command population")
        commands = [struct.unpack_from("<8Q", request, 32 + i * 64) for i in range(count)]
        status, records = wire.parse(response)
        admission.need(terminal["frame"] == index and terminal["pid"] == transport["pid"]
                       and terminal["response_bytes"] == len(response) and terminal["stdin_open"] is True,
                       "complete original native terminal frame join")
        if not status:
            admission.need(len(records) == count
                           and [record["opcode"] for record in records] == [command[0] for command in commands],
                           "all successful native response records")
            for record in records:
                if record["opcode"] == 63:
                    admission.need(len(record["payload"]) == 5056, "complete MT state observation")
                    last_rng = admission.sha(record["payload"])
        else:
            admission.need(records == [], "original all-or-nothing error response")
        frame_status[index] = status
        rng_at[index] = last_rng
    blobs = case["owner_blobs"]
    declared = set()
    for digest, entry in blobs.items():
        relative = "owners/" + digest + ".bin.xz"
        admission.need(entry["path"] == relative and entry["sha256"] == digest,
                       "canonical complete Owner content address")
        declared.add(relative)
    admission.need({str(p.relative_to(folder)) for p in (folder / "owners").iterdir()} == declared,
                   "all and only original complete Owner payloads")
    used, decoded, by_frame, cache = set(), set(), {}, OrderedDict()
    summaries = []

    def observe(ref):
        digest = ref["sha256"]
        admission.need(digest in blobs and 1 <= ref["frame"] <= len(requests),
                       "recorded Owner belongs to one complete original frame")
        key = (digest, ref["pointer"])
        if key in cache:
            cache.move_to_end(key)
            raw, summary = cache[key]
        else:
            entry = blobs[digest]
            packed = inputs.bind(folder / entry["path"], entry["compressed_sha256"])
            admission.need(len(packed) == entry["compressed_bytes"], "entire original XZ bytes")
            decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
            raw = decoder.decompress(packed)
            admission.need(decoder.eof and not decoder.unused_data and len(raw) == entry["bytes"]
                           and admission.sha(raw) == digest, "complete Owner payload, CRC, SHA and EOF")
            snapshot = owner.decode_owner(raw, ref["pointer"])
            summary = owner.verify_snapshot(snapshot)
            cache[key] = (raw, summary)
            if len(cache) > 8:
                cache.popitem(last=False)
        admission.need(ref["length"] == len(raw), "exact complete captured Owner length")
        used.add(digest)
        if key not in decoded:
            summaries.append(dict(sha256=digest, pointer=ref["pointer"], bytes=len(raw),
                                  original_owner_summary=summary))
            decoded.add(key)
        return raw

    prior_frame = 0
    for ref in case["owner_records"]:
        admission.need(ref["frame"] >= prior_frame, "original observation order")
        prior_frame = ref["frame"]
        raw = observe(ref)
        value = dict(sha256=ref["sha256"], pointer=ref["pointer"], length=ref["length"])
        admission.need(ref["frame"] not in by_frame or by_frame[ref["frame"]] == value,
                       "all observations at the same physical boundary agree")
        by_frame[ref["frame"]] = value
    admission.need(used == set(blobs), "every stored complete Owner was read and structurally checked")
    labels = {(r["label"], r["frame"], r["sha256"]) for r in case["owner_records"]}
    for snap in case["snapshots"]:
        admission.need((snap["label"], snap["frame"], snap["owner_sha256"]) in labels,
                       "every recorded Tensor snapshot joins its complete Owner")
        admission.need(snap["rng_sha256"] == rng_at[snap["frame"]],
                       "snapshot MT digest joins the complete raw native payload")
    adjacent = 0
    for frame, after in by_frame.items():
        if frame_status[frame] and frame - 1 in by_frame:
            admission.need(by_frame[frame - 1] == after,
                           "all available adjacent error endpoints prove complete Owner rollback")
            adjacent += 1
    counts = dict(cases=1, frames=len(requests), complete_owner_files=len(blobs),
        owner_logical_bytes=sum(entry["bytes"] for entry in blobs.values()),
        complete_owner_observations=len(case["owner_records"]),
        owner_structural_checks=len(decoded), snapshots=len(case["snapshots"]),
        adjacent_error_rollbacks=adjacent, error_frames=sum(bool(x) for x in frame_status.values()))
    for key, value in counts.items():
        totals[key] += value
    return dict(index=case["index"], name=case["name"], original_native_status=case["status"],
        original_mismatches=len(case["mismatches"]), original_error=case["error"], counts=counts,
        original_owner_checks=summaries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("admission-config", "native-directory", "execution-directory", "f32-admission-config",
                 "f32-reader-directory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--getter-mode", choices=("unadapted", "explicit"), required=True)
    args = parser.parse_args()
    directory = args.native_directory.resolve(strict=True)
    output = args.output.resolve()
    admission.need(not output.is_relative_to(directory), "new independent reader output")
    output.mkdir(parents=True, exist_ok=False)
    inputs = f32_replay.Inputs()
    result = dict(schema="heptatorch.integrated2322.original76.complete-captured-record-readback.v1",
        status="RUNNING", native_executed_by_reader=False, Torch_executed_by_reader=False,
        compiler_executed_by_reader=False, original_reports_modified=False,
        unrecorded_intermediate_Owner_states_reconstructed=False,
        all_original_numerical_predicates_reexecuted_by_reader=False,
        whole_final_qualifier_reexecuted=True, original_Owner_structural_predicates_modified=False,
        per_frame_two_endpoint_capture_claimed=False, old_PASS_transferred=False,
        default_runtime_promotion_qualified=False, all35_groups_qualified=False,
        full_pytorch_rewrite_complete=False)
    code = 1
    try:
        inputs.bind(Path(__file__).resolve())
        for module in (admission, f32, f32_replay, legacy76, legacy76_explicit):
            inputs.bind(Path(module.__file__).resolve())
        for path in sorted(args.f32_reader_directory.resolve(strict=True).rglob("*")):
            if path.is_file():
                inputs.bind(path)
        before = physical_census(directory, inputs)
        setup = legacy76_explicit.setup if args.getter_mode == "explicit" else legacy76.setup
        unused, profile = setup(args.admission_config)
        profile.admit_build(profile.build_directory, inputs.bind)
        top = json.loads(inputs.bind(directory / "report.json", args.expected_report_sha256))
        for path, expected in top["inputs"].items():
            admission.need(admission.identity(inputs.bind(Path(path), expected["sha256"])) == expected,
                           "all original bound inputs remain complete")
        q, proof = exact_qualifier(profile.repository, inputs)
        build_sha = admission.sha(inputs.bind(profile.build_directory / "build.json"))
        if args.getter_mode == "explicit":
            qualification = q.qualify_legacy(top, build_sha)
            final_status = "PASS_ORIGINAL76_EXPLICIT_GETTER_AND_ALL_CAPTURED_OWNER_RECORDS"
        else:
            admission.need(args.expected_report_sha256 == ORIGINAL_FAILURE and top["status"] == "FAIL"
                           and top["cases"] == 76 and top["passed_cases"] == 61 and top["failed_cases"] == 15,
                           "preserved exact unadapted original76 failure")
            try:
                q.qualify_legacy(top, build_sha)
            except ValueError as error:
                qualification = dict(status="ORIGINAL_QUALIFIER_REJECTED_FAIL_AS_REQUIRED", error=str(error))
            else:
                raise ValueError("unchanged original final qualifier incorrectly admitted FAIL")
            final_status = "PASS_COMPLETE_CAPTURED_RECORD_READBACK_WITH_ORIGINAL_FAIL15_PRESERVED"
        execution = args.execution_directory.resolve(strict=True)
        process = json.loads(inputs.bind(execution / "process.json"))
        admission.need(json.loads(inputs.bind(execution / "runner.json")) == process,
                       "full unchanged coordinator terminal receipt")
        admission.need(process["exit_code"] == (0 if args.getter_mode == "explicit" else 1)
                       and process["stdout_EOF"] and process["stderr_EOF"]
                       and process["stderr_bytes"] == 0 and not process["forced_cleanup"]
                       and process["cleanup_errors"] == [] and process["running_descendants_after_cleanup"] == [],
                       "actual complete original coordinator outcome")
        for stream in ("stdout", "stderr"):
            raw = inputs.bind(execution / ("runner." + stream), process[stream + "_sha256"])
            admission.need(len(raw) == process[stream + "_bytes"], "complete physical coordinator output")
        f32_driver, f32_profile = f32.setup(args.f32_admission_config)
        support = sys.modules["fusion_support"]
        unused_native, unused_support, adapter = support.load_reader(args.f32_reader_directory.resolve(strict=True))
        unused_observer, owner, owner_proof = adapter.make_observer(profile.repository, inputs, admission.SOURCE, admission.IMAGE)
        protocol_path = profile.repository / "tests/differentiable_view_native_review/protocol.py"
        inputs.bind(protocol_path, "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9")
        inputs.bind(protocol_path.with_name("owner_client.py"),
                    "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b")
        wire = admission.load(protocol_path, "original76_physical_response_decoder")
        totals = {key: 0 for key in ("cases", "frames", "complete_owner_files", "owner_logical_bytes",
            "complete_owner_observations", "owner_structural_checks", "snapshots",
            "adjacent_error_rollbacks", "error_frames")}
        rows = []
        admission.need([(x["name"], x["expected_cases"]) for x in top["native_suites"]] == POPULATION,
                       "entire original four-suite population")
        for suite_row, (name, count) in zip(top["native_suites"], POPULATION):
            suite_dir = directory / name
            suite = json.loads(inputs.bind(suite_dir / "report.json", suite_row["report_sha256"]))
            admission.need(suite["cases"] == count and len(suite["rows"]) == count
                           and [x["index"] for x in suite["rows"]] == list(range(count)),
                           "complete unchanged original case order")
            admission.need({p.name for p in suite_dir.glob("case-*")} ==
                           {"case-%02d" % i for i in range(count)}, "all original native case directories")
            for path, pin in suite["inputs_sha256"].items():
                inputs.bind(Path(path), pin)
            custody_path = suite_dir / "input-custody.json"
            custody = json.loads(inputs.bind(custody_path))
            for original, entry in custody.items():
                copied = inputs.bind(suite_dir / entry["copy"], entry["sha256"])
                admission.need(len(copied) == entry["bytes"]
                               and copied == inputs.bind(Path(original), entry["sha256"]),
                               "complete original producer/reference byte copies")
            children = [complete_case(suite_dir / ("case-%02d" % i), row, owner, wire, inputs, totals)
                        for i, row in enumerate(suite["rows"])]
            rows.append(dict(name=name, original_native_status=suite["status"], cases=children))
        admission.need(totals["cases"] == top["cases"] == 76 and totals["frames"] == top["frames"],
                       "complete original case/frame populations")
        for path, pin in list(inputs.rows.items()):
            admission.need(admission.identity(inputs.bind(Path(path), pin["sha256"])) == pin,
                           "all complete inputs unchanged after pure readback")
        after = physical_census(directory, inputs)
        admission.need(before == after, "complete original file census and bytes unchanged")
        result.update(status=final_status, original_native_status=top["status"],
            original_passed_cases=top["passed_cases"], original_failed_cases=top["failed_cases"],
            original_native_report_sha256=args.expected_report_sha256,
            actual_getter_mode=args.getter_mode, original_final_qualification=qualification,
            original_qualifier_source=proof, original_owner_source_proof=owner_proof,
            counts=totals, suites=rows, complete_native_files=len(before),
            complete_native_bytes=sum(x["bytes"] for x in before.values()),
            all_captured_Owner_payloads_fully_read_and_structurally_checked=True,
            all_raw_request_response_bytes_read=True, all_inputs_unchanged=True,
            source_sha256=admission.SOURCE, native_sha256=admission.IMAGE)
        (output / "evidence-files.json").write_text(json.dumps(before, sort_keys=True, indent=2) + "\n")
        result["evidence_files_sha256"] = admission.sha((output / "evidence-files.json").read_bytes())
        code = 0
    except BaseException as error:
        result.update(status="FAIL_READBACK", error=dict(type=type(error).__name__,
            message=str(error), traceback=traceback.format_exc()))
    result["inputs"] = inputs.rows
    (output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k in ("status", "counts", "error",
                                                           "original_native_status", "complete_native_files")}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
