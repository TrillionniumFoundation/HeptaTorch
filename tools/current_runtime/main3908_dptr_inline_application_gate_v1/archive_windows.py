"""Preserve every attempted3908 build byte and complete ELF-row reports within unchanged original export caps."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parents[3] / "tools/current_runtime/main3908_dptr_inline_native_v1"
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "43cdffe1356f72a7f3faeb6422a18dc5ab135a517999f791d157bed1a784e3b8":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

import argparse
import base64
import json
import io
import os
import stat
import tarfile
import zlib


def files_below(root):
    names = []
    for directory, subdirs, leaves in os.walk(root, followlinks=False):
        for name in subdirs:
            path = Path(directory) / name
            need(stat.S_ISDIR(path.lstat().st_mode) and path.resolve(strict=True) == path,
                 "canonical ordinary evidence directory")
        for name in leaves:
            path = Path(directory) / name
            need(path.is_relative_to(root), "contained complete attempted evidence")
            names.append(path.relative_to(root).as_posix())
    return sorted(names)


def bounded_read(path, maximum):
    path = Path(path)
    need(0 <= path.lstat().st_size <= maximum, "bounded complete original report size")
    raw, fact = read(path)
    need(len(raw) <= maximum, "entire unchanged report remains within its original bound")
    return raw, fact["stat"]


C = types.SimpleNamespace(need=need, identity=identity, read=bounded_read, save=save)


RAW_PART = 900000
MAX_STREAM = 1 << 20
MAX_ENCODED = 4 << 20
CHUNK = 16384
MAX_FILE = 16 << 20
MAX_SELECTED = 64 << 20


def ranges(raw):
    raw.decode("utf-8", errors="strict")
    if not raw:
        return [(0, 0, b"")]
    result, at = [], 0
    while at < len(raw):
        end = min(len(raw), at + RAW_PART)
        while end < len(raw) and raw[end] & 0xc0 == 0x80:
            end -= 1
        C.need(at < end <= at + RAW_PART, "nonempty complete UTF8 range")
        part = raw[at:end]
        part.decode("utf-8", errors="strict")
        result.append((at, end, part))
        at = end
    C.need(b"".join(part for _, _, part in result) == raw, "complete contiguous whole report recovery")
    return result


def encode(raw):
    C.need(len(raw) <= MAX_STREAM, "unchanged original raw stream cap")
    compressed = zlib.compress(raw, 9)
    decoder = zlib.decompressobj()
    restored = decoder.decompress(compressed, MAX_STREAM + 1)
    restored += decoder.flush()
    C.need(restored == raw and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
           "complete zlib EOF and exact raw byte roundtrip")
    encoded = base64.b64encode(compressed).decode("ascii")
    return compressed, encoded


def chunks(member, role, raw, compressed, encoded):
    count = (len(encoded) + CHUNK - 1) // CHUNK
    C.need(count >= 1, "empty original files still have a complete nonempty zlib wrapper")
    for i in range(count):
        part = encoded[i * CHUNK:(i + 1) * CHUNK]
        yield dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK", original_member=member, role=role,
                   complete_identity=C.identity(raw), compressed_identity=C.identity(compressed),
                   encoding="base64-zlib", chunk_index=i, chunk_count=count, text_offset=i * CHUNK,
                   encoded=part, chunk_text_sha256=hashlib.sha256(part.encode("ascii")).hexdigest(),
                   complete_zlib_EOF_and_byte_roundtrip=True)


def export_reports(root, artifact):
    intended = ["run.json", "admission/result.json", "admission/source-processes.json",
                "admission/wide-source/result.json", "admission/wide-source/input-custody-before.json",
                "admission/wide-source/historical-source-qualification.json",
                "admission/wide-source/input-custody-after.json", "admission/wide-source/prepared/report.json",
                "admission/wide-source/prepared/source/source-admission.json",
                "admission/wide-source/prepared/source/composition.json",
                "admission/wide-source/prepared/partition/partition.json",
                "admission/wide-source/prepared/partition/manifest.json",
                "admission/wide-source/prepared/independent-check-only/build.json",
                "admission/wide-source/prepared/source/source.failure.json",
                "admission/wide-source/prepared/failure.json",
                "admission/wide-source/prepared/parent-preparation/report.json",
                "admission/wide-source/prepared/parent-preparation/source/composition.json",
                "admission/wide-source/prepared/parent-preparation/source/source-admission.json",
                "linker-source/result.json", "linker-bind/result.json", "cold/result.json",
                "custody/result.json", "streamed-linker/source/result.json",
                "streamed-linker/toolchain/build.json"]
    for side in ("a", "b"):
        intended.extend("streamed-linker/cold-" + side + "/" + leaf for leaf in
                        ("build.json", "source-admission.json", "driver-result.json", "stream-build-derivation.json"))
        intended.extend("cold/" + side + "/native/" + leaf for leaf in
                        ("build.json", "complete-native-argument-derivation.json", "relocation-audit.json"))
        intended.extend("cold/" + side + "/source/" + leaf for leaf in ("manifest.json", "partition.json"))
    paths = {name for name in intended if (root / name).is_file()}
    paths.update(path.relative_to(root).as_posix() for path in root.rglob("*-failure.json"))
    paths.update(path.relative_to(root).as_posix() for path in root.rglob("failure.txt"))
    paths.update(path.relative_to(root).as_posix() for path in root.rglob("controller-failure.txt"))
    for parent in (root / "processes", root / "admission/processes", root / "cold/processes",
                   root / "streamed-linker/processes"):
        if parent.exists():
            paths.update(path.relative_to(root).as_posix() for path in parent.rglob("runner.*")
                         if path.name in ("runner.json", "runner.stdout", "runner.stderr"))
    files, streams, total_raw, total_encoded = [], [], 0, 0
    for name in sorted(paths):
        raw, physical = C.read(root / name, MAX_FILE)
        total_raw += len(raw)
        C.need(total_raw <= MAX_SELECTED, "unchanged full selected report byte cap")
        parts = []
        for ordinal, (start, end, part) in enumerate(ranges(raw)):
            member = "reports/" + name + ".part-" + str(ordinal).zfill(4) + ".utf8"
            compressed, encoded = encode(part)
            total_encoded += len(encoded)
            fact = dict(member=member, role="main3908-call-forwarders-complete-report-part",
                        part_index=ordinal, start=start, end_exclusive=end,
                        complete_identity=C.identity(part), compressed_identity=C.identity(compressed),
                        encoded_characters=len(encoded))
            parts.append(fact)
            streams.append((member, fact["role"], part, compressed, encoded))
        C.need(parts[0]["start"] == 0 and parts[-1]["end_exclusive"] == len(raw)
               and all(a["end_exclusive"] == b["start"] for a, b in zip(parts, parts[1:])),
               "exact whole report range coverage including empty file")
        files.append(dict(path=name, complete_identity=C.identity(raw),
                          complete_original_physical=physical, complete_parts=parts))
    plan = dict(schema="heptatorch.main3908.call-forwarders.complete-report-export-plan.v1",
                qualification="TRANSPORT_ONLY", complete_files=files,
                missing_intended_reports=[name for name in intended if name not in paths],
                whole_selected_bytes=total_raw, complete_part_streams=len(streams),
                raw_part_bytes=RAW_PART, original_raw_stream_cap=MAX_STREAM,
                original_global_encoded_character_cap=MAX_ENCODED,
                original_chunk_characters=CHUNK, all_whole_file_bytes_retained=True,
                no_native_execution_in_export=True, no_qualification_promoted=True)
    raw_plan = (json.dumps(plan, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with (artifact / "complete-export-plan.json").open("xb") as output:
        output.write(raw_plan)
    # The index must fit one unchanged stream. It is also retained in the full artifact.
    compressed_plan, encoded_plan = encode(raw_plan)
    total_encoded += len(encoded_plan)
    C.need(total_encoded <= MAX_ENCODED, "unchanged complete global inline encoded cap; full archive remains")
    streams.insert(0, ("main3908-call-forwarders-complete-export-plan.json", "main3908-call-forwarders-complete-report-index",
                       raw_plan, compressed_plan, encoded_plan))
    # No chunk is printed before the entire selected population and cap have passed.
    for member, role, raw, compressed, encoded in streams:
        for record in chunks(member, role, raw, compressed, encoded):
            print(json.dumps(record, sort_keys=True, separators=(",", ":")), flush=True)
    result = dict(status="PASS_COMPLETE_MAIN3908_CALL_FORWARDER_REPORT_EXPORT", plan=C.identity(raw_plan),
                  streams=len(streams), complete_files=len(files), encoded_characters=total_encoded,
                  whole_selected_bytes=total_raw, earlier_failures_unchanged=True, qualification="TRANSPORT_ONLY")
    C.save(artifact / "export-result.json", result)
    print(json.dumps(result, sort_keys=True))


# Explicit successor transport profile. All original exporter constants and
# original export_reports remain unchanged above this insertion.
MAX_SPLIT_WINDOWS = 64
WINDOW_INDEX_RAW_CAP = 65536
WINDOW_INDEX_ENCODED_RESERVE = 131072
GLOBAL_CAP_MESSAGE = "unchanged complete global inline encoded cap; full archive remains"
WINDOW_SCHEMA = "heptatorch.main3908.dptr-inline.original48.complete-report-window.v1"


def group_report_streams(lengths, encoded_plan_bytes):
    need(type(encoded_plan_bytes) is int and 0 < encoded_plan_bytes <= MAX_ENCODED,
         "complete original plan encoded length")
    need(isinstance(lengths, list) and all(type(n) is int and n > 0 for n in lengths),
         "exact positive complete-stream encoded lengths")
    budget = MAX_ENCODED - encoded_plan_bytes - WINDOW_INDEX_ENCODED_RESERVE
    need(budget > 0, "one window reserves its complete plan and complete index")
    groups, current, used = [], [], 0
    for ordinal, count in enumerate(lengths):
        need(count <= budget, "one complete original stream fits its window")
        if current and used + count > budget:
            groups.append(current)
            current, used = [], 0
        current.append(ordinal)
        used += count
    if current or not lengths:
        groups.append(current)
    need(1 <= len(groups) <= MAX_SPLIT_WINDOWS,
         "explicit successor window population bound")
    need([i for group in groups for i in group] == list(range(len(lengths))),
         "every original stream once in original order")
    for group in groups:
        need(sum(lengths[i] for i in group) + encoded_plan_bytes
             + WINDOW_INDEX_ENCODED_RESERVE <= MAX_ENCODED,
             "every complete window includes both metadata streams within four MiB")
    return groups


def bind_window_inputs(transport_sha256):
    gate = Path(__file__).resolve().parent
    producer = gate.parents[2]
    need(gate == producer / "tools/current_runtime/main3908_dptr_inline_application_gate_v1",
         "exact successor transport namespace")
    bound = common.Inputs()
    raw = bound.read(gate / "contract.json")
    need(identity(raw)["sha256"] == transport_sha256,
         "workflow-pinned complete successor transport contract")
    contract = decode(raw)
    need(contract["schema"] == "heptatorch.main3908.dptr-inline.original48.same-job-window-contract.v1"
         and contract["source"] == common.SOURCE
         and contract["native_contract"] == dict(bytes=187053,
             sha256="400c4a5612528b71ddd8dfbaa44381340240a331a0c7861b173d578b7462026c")
         and contract["original_limits"] == dict(raw_part_bytes=RAW_PART,
             raw_stream_bytes=MAX_STREAM, global_encoded_characters=MAX_ENCODED,
             chunk_characters=CHUNK, whole_file_bytes=MAX_FILE,
             whole_selected_bytes=MAX_SELECTED)
         and contract["window_limits"] == dict(max_windows=MAX_SPLIT_WINDOWS,
             index_raw_bytes=WINDOW_INDEX_RAW_CAP,
             index_encoded_reserve=WINDOW_INDEX_ENCODED_RESERVE,
             encoded_characters_including_all_indices=MAX_ENCODED)
         and contract["original_global_limit_changed"] is False
         and contract["runtime_qualification_inherited"] is False,
         "fixed new profile and all unchanged original limits")
    for name, pin in contract["local_inputs"].items():
        bound.read(common.relative(gate, name), pin)
    for name, pin in contract["complete_repository_inputs"].items():
        bound.read(common.relative(producer, name), pin)
    need(bound.read(HERE / "contract.json", contract["native_contract"])
         == read(HERE / "contract.json")[0], "same original native contract")
    need(contract["complete_repository_inputs"][
             "tools/current_runtime/main3908_dptr_inline_native_v1/archive.py"]
         == dict(bytes=13852,
             sha256="93be4d40d4514653fef82a00da1512f7b529afeec9f078e3df5a2ae8c7169366"),
         "complete original exporter is a separately retained immutable input")
    return contract, bound


def prepare_split_export(root, artifact, split_contract, source_inputs):
    import contextlib
    import traceback
    captured_stdout = artifact / "original-inline.stdout"
    captured_stderr = artifact / "original-inline.stderr"
    caught = None
    complete_traceback = None
    with captured_stdout.open("x", encoding="utf-8", newline="\n") as out:
        with captured_stderr.open("x", encoding="utf-8", newline="\n") as err:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    export_reports(root, artifact)
                except BaseException as exc:
                    caught = exc
                    complete_traceback = traceback.format_exc()
    stdout_raw, stdout_physical = C.read(captured_stdout, MAX_FILE)
    stderr_raw, stderr_physical = C.read(captured_stderr, MAX_FILE)
    original_attempt = dict(
        schema="heptatorch.main3908.dptr-inline.original48.preserved-original-inline-attempt.v1",
        outcome="PASS" if caught is None else "FAIL",
        exception_type=None if caught is None else type(caught).__name__,
        exception_message=None if caught is None else str(caught),
        complete_traceback=complete_traceback,
        complete_stdout=identity(stdout_raw), complete_stderr=identity(stderr_raw),
        complete_stdout_physical=stdout_physical,
        complete_stderr_physical=stderr_physical,
        original_global_encoded_cap=MAX_ENCODED,
        original_function_unchanged=True, original_failure_reclassified=False,
        runtime_qualified=False)
    if caught is not None:
        save(artifact / "original-inline-attempt.json", original_attempt)
        if not (type(caught) is ValueError and str(caught) == GLOBAL_CAP_MESSAGE):
            raise caught
        need(stdout_raw == stderr_raw == b"",
             "exact original cap refusal preceded every original chunk")
    plan_path = artifact / "complete-export-plan.json"
    raw_plan, plan_physical = C.read(plan_path, MAX_STREAM)
    plan = decode(raw_plan)
    need(plan["schema"] == "heptatorch.main3908.call-forwarders.complete-report-export-plan.v1"
         and plan["qualification"] == "TRANSPORT_ONLY"
         and plan["raw_part_bytes"] == RAW_PART
         and plan["original_raw_stream_cap"] == MAX_STREAM
         and plan["original_global_encoded_character_cap"] == MAX_ENCODED
         and plan["original_chunk_characters"] == CHUNK
         and plan["all_whole_file_bytes_retained"] is True
         and plan["no_native_execution_in_export"] is True
         and plan["no_qualification_promoted"] is True,
         "entire original export plan and unchanged caps")
    compressed_plan, encoded_plan = encode(raw_plan)
    streams, total_raw, files = [], 0, []
    seen = set()
    for file_index, row in enumerate(plan["complete_files"]):
        name = row["path"]
        need(name not in seen, "unique original report path")
        seen.add(name)
        path = common.relative(root, name)
        raw, physical = C.read(path, MAX_FILE)
        total_raw += len(raw)
        need(total_raw <= MAX_SELECTED and identity(raw) == row["complete_identity"]
             and physical == row["complete_original_physical"],
             "complete original report identity and original physical custody")
        parts = ranges(raw)
        need(len(parts) == len(row["complete_parts"]), "all original complete report parts")
        for part_index, ((start, end, part), declared) in enumerate(zip(parts, row["complete_parts"])):
            compressed, encoded = encode(part)
            fact = dict(member="reports/" + name + ".part-" + str(part_index).zfill(4) + ".utf8",
                role="main3908-call-forwarders-complete-report-part", part_index=part_index,
                start=start, end_exclusive=end, complete_identity=identity(part),
                compressed_identity=identity(compressed), encoded_characters=len(encoded))
            need(fact == declared, "every full original part identity and complete compression")
            streams.append(dict(ordinal=len(streams), file_index=file_index,
                fact=fact, raw=part, compressed=compressed, encoded=encoded))
        files.append(dict(path=name, identity=identity(raw), physical=physical))
    need([r["path"] for r in plan["complete_files"]] == sorted(seen)
         and total_raw == plan["whole_selected_bytes"]
         and len(streams) == plan["complete_part_streams"],
         "entire original population and order independently rebuilt")
    original_encoded = len(encoded_plan) + sum(len(s["encoded"]) for s in streams)
    original_accepted = original_encoded <= MAX_ENCODED
    need(original_accepted == (caught is None),
         "recomputed complete original global predicate equals its actual outcome")
    if caught is None:
        success_raw, success_physical = C.read(artifact / "export-result.json", MAX_STREAM)
        success = decode(success_raw)
        need(success["status"] == "PASS_COMPLETE_MAIN3908_CALL_FORWARDER_REPORT_EXPORT"
             and success["plan"] == identity(raw_plan)
             and success["streams"] == len(streams) + 1
             and success["complete_files"] == len(files)
             and success["encoded_characters"] == original_encoded
             and success["whole_selected_bytes"] == total_raw
             and success["earlier_failures_unchanged"] is True
             and success["qualification"] == "TRANSPORT_ONLY",
             "complete preserved original successful result when its original cap passes")
        original_attempt["complete_original_success_result"] = dict(
            identity=identity(success_raw), physical=success_physical)
        save(artifact / "original-inline-attempt.json", original_attempt)
    else:
        need(not (artifact / "export-result.json").exists(),
             "original cap failure has no fabricated original success result")
    attempt_raw, attempt_physical = C.read(artifact / "original-inline-attempt.json", MAX_STREAM)
    need(decode(attempt_raw) == original_attempt, "complete actual original attempt saved and read back")
    archive_raw, archive_physical = C.read(artifact / "complete-archive.json", MAX_FILE)
    archived = decode(archive_raw)
    need(archived["status"] == "PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"
         and archived["independent_every_payload_readback"] is True
         and archived["all_original_payloads_unchanged"] is True
         and archived["earlier_failure_conclusions_changed"] is False
         and archived["runtime_qualified"] is False and archived["qualification"] == "HOLD",
         "whole original attempted-byte archive already passed its original full readback")
    def index_bytes(window, count, ordinals):
        index = dict(schema=WINDOW_SCHEMA, qualification="TRANSPORT_ONLY",
            profile=split_contract["profile"], window=window, windows=count,
            original_complete_plan=identity(raw_plan),
            original_complete_plan_physical=plan_physical,
            preserved_original_inline_attempt=identity(attempt_raw),
            complete_original_archive_report=identity(archive_raw),
            original_selected_file_count=len(files), original_part_stream_count=len(streams),
            original_whole_selected_bytes=total_raw,
            original_global_encoded_characters=original_encoded,
            original_global_encoded_cap=MAX_ENCODED,
            original_global_encoded_predicate_passed=original_accepted,
            original_failure_reclassified=False,
            data_stream_ordinals=ordinals,
            complete_streams=[dict(ordinal=i, file_index=streams[i]["file_index"],
                                  complete_part=streams[i]["fact"]) for i in ordinals],
            unchanged_original_limits=split_contract["original_limits"],
            explicit_window_limits=split_contract["window_limits"],
            data_plus_whole_plan_plus_whole_index_required=True,
            application_bytes_remain_in_original_complete_TAR=True,
            host_received_complete_reports=False, runtime_qualified=False)
        return (json.dumps(index, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    groups = group_report_streams([len(s["encoded"]) for s in streams], len(encoded_plan))
    while True:
        refined, changed = [], False
        for window, ordinals in enumerate(groups):
            raw_index = index_bytes(window, len(groups), ordinals)
            if (len(raw_index) > WINDOW_INDEX_RAW_CAP
                    or len(encode(raw_index)[1]) > WINDOW_INDEX_ENCODED_RESERVE):
                need(len(ordinals) > 1, "one complete part and its exact index fit the explicit metadata bounds")
                middle = len(ordinals) // 2
                refined.extend((ordinals[:middle], ordinals[middle:]))
                changed = True
            else:
                refined.append(ordinals)
        need(1 <= len(refined) <= MAX_SPLIT_WINDOWS,
             "metadata-aware complete grouping remains within the explicit window count")
        groups = refined
        if not changed:
            break
    need([i for group in groups for i in group] == list(range(len(streams))),
         "metadata refinement preserves every complete original stream once")
    destination = artifact / "windows"
    destination.mkdir(exist_ok=False)
    completed = []
    covered = []
    for window, ordinals in enumerate(groups):
        raw_index = index_bytes(window, len(groups), ordinals)
        need(len(raw_index) <= WINDOW_INDEX_RAW_CAP, "whole new window index raw cap")
        compressed_index, encoded_index = encode(raw_index)
        need(len(encoded_index) <= WINDOW_INDEX_ENCODED_RESERVE,
             "complete new index fits its explicit encoded reserve")
        index_member = "main3908-original48-window-" + str(window).zfill(4) + "-index.json"
        outgoing = [(index_member, "main3908-original48-complete-window-index",
                     raw_index, compressed_index, encoded_index),
                    ("main3908-call-forwarders-complete-export-plan.json",
                     "main3908-call-forwarders-complete-report-index",
                     raw_plan, compressed_plan, encoded_plan)]
        outgoing.extend((streams[i]["fact"]["member"], streams[i]["fact"]["role"],
                         streams[i]["raw"], streams[i]["compressed"], streams[i]["encoded"])
                        for i in ordinals)
        encoded_total = sum(len(item[4]) for item in outgoing)
        need(encoded_total <= MAX_ENCODED and all(len(item[2]) <= MAX_STREAM for item in outgoing),
             "actual complete window with both whole indices is at most four MiB")
        index_path = destination / ("window-" + str(window).zfill(4) + "-index.json")
        with index_path.open("xb") as stream:
            stream.write(raw_index)
        need(C.read(index_path, WINDOW_INDEX_RAW_CAP)[0] == raw_index,
             "entire window index independent file readback")
        log_path = destination / ("window-" + str(window).zfill(4) + ".log")
        digest, prefix_bytes, chunk_count = hashlib.sha256(), 0, 0
        with log_path.open("xb") as output:
            for member, role, raw, compressed, encoded in outgoing:
                for chunk in chunks(member, role, raw, compressed, encoded):
                    line = (json.dumps(chunk, sort_keys=True, separators=(",", ":")) + "\n").encode()
                    output.write(line)
                    digest.update(line)
                    prefix_bytes += len(line)
                    chunk_count += 1
            eof = dict(status="COMPLETE_MAIN3908_ORIGINAL48_WINDOW_EOF",
                schema=WINDOW_SCHEMA, window=window, windows=len(groups),
                complete_window_index=identity(raw_index), original_complete_plan=identity(raw_plan),
                complete_chunk_prefix=dict(bytes=prefix_bytes, sha256=digest.hexdigest()),
                chunks=chunk_count, streams=len(outgoing), data_stream_ordinals=ordinals,
                encoded_characters=encoded_total, encoded_cap=MAX_ENCODED,
                all_indices_counted=True, original_global_predicate_passed=original_accepted,
                original_failure_reclassified=False, qualification="TRANSPORT_ONLY")
            output.write((json.dumps(eof, sort_keys=True, separators=(",", ":")) + "\n").encode())
        log_raw, log_physical = C.read(log_path, MAX_FILE)
        need(identity(log_raw[:prefix_bytes]) == eof["complete_chunk_prefix"]
             and log_raw[prefix_bytes:] == (json.dumps(eof, sort_keys=True, separators=(",", ":")) + "\n").encode(),
             "entire original chunk output and complete final EOF independent readback")
        completed.append(dict(window=window, path=log_path.relative_to(artifact).as_posix(),
            identity=identity(log_raw), physical=log_physical,
            index_path=index_path.relative_to(artifact).as_posix(), index_identity=identity(raw_index),
            data_stream_ordinals=ordinals, complete_EOF=eof))
        covered.extend(ordinals)
    need(covered == list(range(len(streams))), "entire collection exactly covers every original part")
    for row in files:
        reread, physical = C.read(common.relative(root, row["path"]), MAX_FILE)
        need(identity(reread) == row["identity"] and physical == row["physical"],
             "whole original report unchanged through all windows")
    reread, physical = C.read(plan_path, MAX_STREAM)
    need(reread == raw_plan and physical == plan_physical, "whole original plan unchanged")
    need(C.read(artifact / "original-inline-attempt.json", MAX_STREAM) == (attempt_raw, attempt_physical)
         and C.read(artifact / "complete-archive.json", MAX_FILE) == (archive_raw, archive_physical),
         "whole original attempt and archive unchanged")
    for row in completed:
        reread, physical = C.read(common.relative(artifact, row["path"]), MAX_FILE)
        need(identity(reread) == row["identity"] and physical == row["physical"],
             "every completed whole window remains unchanged")
    result = dict(schema="heptatorch.main3908.dptr-inline.original48.complete-window-collection.v1",
        status="PASS_COMPLETE_EXPLICIT_REPORT_WINDOWS",
        profile=split_contract["profile"], qualification="TRANSPORT_ONLY",
        original_complete_plan=identity(raw_plan), complete_original_archive_report=identity(archive_raw),
        preserved_original_inline_attempt=identity(attempt_raw),
        original_global_encoded_characters=original_encoded,
        original_global_encoded_cap=MAX_ENCODED, original_global_predicate_passed=original_accepted,
        original_global_refusal_preserved=not original_accepted, original_failure_reclassified=False,
        complete_windows=completed, window_count=len(completed),
        complete_original_files=files, original_part_stream_count=len(streams),
        original_whole_selected_bytes=total_raw, all_original_parts_covered_once=True,
        all_window_metadata_counted=True, complete_source_inputs=source_inputs.finish(),
        all_application_bytes_in_complete_TAR=True,
        host_received_complete_reports=False, runtime_qualified=False,
        native_execution_in_transport=False, Torch_execution_in_transport=False)
    save(artifact / "complete-window-collection.json", result)
    collection_raw, collection_physical = C.read(artifact / "complete-window-collection.json", MAX_STREAM)
    need(decode(collection_raw) == result, "entire final bounded collection index readback")
    print(common.canonical(dict(
        status=result["status"], collection=identity(collection_raw),
        complete_windows=[dict(window=r["window"], path=r["path"], identity=r["identity"]) for r in completed],
        original_global_predicate_passed=original_accepted,
        original_global_encoded_characters=original_encoded,
        original_global_encoded_cap=MAX_ENCODED,
        original_failure_reclassified=False, host_received_complete_reports=False,
        qualification="TRANSPORT_ONLY")), flush=True)
    return result


def main():
    common.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--transport-contract-sha256", required=True)
    args = parser.parse_args()
    root, output, base = args.root.absolute(), args.output.absolute(), args.base.absolute()
    need(root.resolve(strict=True) == root and base.resolve(strict=True) == base,
         "complete actual evidence root and fixed source checkout")
    need(not output.is_relative_to(root), "archive outside the actual evidence tree")
    contract_raw = read(HERE / "contract.json")[0]
    need(identity(contract_raw)["sha256"] == args.contract_sha256, "workflow-pinned whole contract")
    inputs = common.bind_inputs(base, decode(contract_raw))
    split_contract, split_inputs = bind_window_inputs(args.transport_contract_sha256)
    output.mkdir(parents=True, exist_ok=False)
    names = files_below(root)
    need(names and "run.json" in names, "complete attempted run evidence exists")
    bundle = output / "complete-evidence.tar.gz"
    roster = []
    with tarfile.open(bundle, "x:gz", compresslevel=1) as archive:
        for name in names:
            raw, fact = read(common.relative(root, name))
            member = tarfile.TarInfo("evidence/" + name)
            member.size = len(raw)
            member.mode = fact["mode"]
            member.uid = member.gid = member.mtime = 0
            member.uname = member.gname = ""
            archive.addfile(member, io.BytesIO(raw))
            roster.append(dict(path=name, identity=identity(raw), mode=fact["mode"], physical=fact["stat"]))
    need(files_below(root) == names, "complete evidence membership unchanged")
    with tarfile.open(bundle, "r:gz") as archive:
        members = archive.getmembers()
        need(len(members) == len(roster)
             and [m.name for m in members] == ["evidence/" + r["path"] for r in roster],
             "all archive payloads once, in exact recorded order")
        for member, row in zip(members, roster):
            need(member.isfile() and member.mode == row["mode"], "whole archived regular payload and original mode")
            stream = archive.extractfile(member)
            need(stream is not None, "whole archived payload reader")
            with stream:
                raw = stream.read()
            original, fact = read(common.relative(root, row["path"]))
            need(raw == original and identity(raw) == row["identity"]
                 and fact["mode"] == row["mode"] and fact["stat"] == row["physical"],
                 "complete independent archive readback and unchanged original payload")
    digest = hashlib.sha256()
    total = 0
    with bundle.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            total += len(chunk)
            digest.update(chunk)
    need(bundle.stat().st_size == total, "whole completed archive size")
    result = dict(schema="heptatorch.main3908.call-forwarders.complete-attempted-native-evidence-archive.v1",
        status="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE",
        archive=dict(bytes=total, sha256=digest.hexdigest()), complete_files=roster,
        independent_every_payload_readback=True, all_original_payloads_unchanged=True,
        complete_fixed_inputs=inputs.finish(), earlier_failure_conclusions_changed=False,
        application_executed=False, Torch_executed=False, runtime_qualified=False, qualification="HOLD")
    save(output / "complete-archive.json", result)
    prepare_split_export(root, output, split_contract, split_inputs)
    print(common.canonical(dict(status=result["status"], archive=result["archive"],
        complete_files=len(roster), application_executed=False, qualification="HOLD")), flush=True)


if __name__ == "__main__":
    main()
