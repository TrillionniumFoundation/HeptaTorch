"""Prepare deterministic bounded windows of arbitrary original bytes, never numerical results."""
import base64
import hashlib
import json
import os
from pathlib import Path
import zlib

RAW_PART = 675000
MAX_STREAM = 1048576
MAX_FILE = 16777216
MAX_SELECTED = 67108864
DATA_RAW_ALLOCATION = MAX_SELECTED - 2 * RAW_PART
MAX_ENCODED = 4194304
DATA_ALLOCATION = 3145728
INDEX_ALLOCATION = 524288
DELIVERY_ALLOCATION = 524288
CHUNK = 16384
MAX_WINDOWS = 64
MAX_FILES = 256
MAX_WINDOW_LOG = 16777216
MAX_PLAN = 16777216
MAX_PROOF = 67108864
FIELDS12 = {"status", "original_member", "role", "complete_identity", "compressed_identity",
            "encoding", "chunk_index", "chunk_count", "text_offset", "encoded",
            "chunk_text_sha256", "complete_zlib_EOF_and_byte_roundtrip"}

def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")

def encode_records(S, D, member, raw, role):
    S.need(len(raw) <= RAW_PART <= MAX_STREAM, "every arbitrary-byte part obeys both fixed raw bounds")
    records = D.binary_chunks(member, raw, role)
    S.need(records and all(set(r) == FIELDS12 and len(r["encoded"]) <= CHUNK for r in records),
           "unchanged original twelve-field complete zlib chunk protocol")
    encoded = "".join(r["encoded"] for r in records)
    S.need(base64.b64encode(base64.b64decode(encoded, validate=True)).decode("ascii") == encoded,
           "canonical full base64 bytes, including padding")
    return records, len(encoded)

def original_allowed(S, selection, manifest_identity, row):
    S.need(manifest_identity == selection["complete_original_manifest"], "exact fixed whole manifest")
    if row["identity"]["bytes"] <= MAX_FILE:
        return
    exceptions = selection["complete_fixed_oversized_originals"]
    S.need(any(row["path"] == e["path"] and row["identity"] == e["identity"]
               and row["mode"] == e["mode"] for e in exceptions),
           "only the exact two manifest/path/whole-identity large originals in this separate profile")

def prepare_windows(S, D, contract, selection, manifest, selected_root, proof_root, handoff):
    selected_root, proof_root, handoff = Path(selected_root), Path(proof_root), Path(handoff)
    S.need(not handoff.exists(), "fresh complete window handoff")
    handoff.mkdir()
    windows_root = handoff / "windows"
    windows_root.mkdir()
    archive_rows = {r["path"]: r for r in manifest["complete_files"]}
    S.need(len(archive_rows) == 4467 and selection["required_original_files"] == 1071
           and selection["required_original_bytes"] == 231463063, "fixed whole selection and full manifest population")
    originals = selection["complete_ordered_originals"]
    S.need(len(originals) == len({r["path"] for r in originals}) == 1071
           and sum(r["identity"]["bytes"] for r in originals) == 231463063,
           "all original files and bytes before any window construction")
    logical = []
    for ordinal, frozen in enumerate(originals):
        row = archive_rows[frozen["path"]]
        S.need(frozen["ordinal"] == ordinal and frozen["identity"] == row["identity"]
               and frozen["mode"] == row["mode"], "all exact source-owned original identities and modes")
        original_allowed(S, selection, selection["complete_original_manifest"], row)
        logical.append(dict(kind="original", path=row["path"], actual_path=selected_root / row["path"],
            expected=row["identity"], original_mode=row["mode"], original_physical=row["physical"],
            whole_limit=MAX_FILE if row["identity"]["bytes"] <= MAX_FILE else row["identity"]["bytes"],
            case_priority=frozen["kind"] == "original-case-file"))
    S.need(all(r["case_priority"] for r in logical[:672])
           and not any(r["case_priority"] for r in logical[672:]), "all96 seven-file cases have first priority")
    proof_paths = sorted((p for p in proof_root.rglob("*") if p.is_file()), key=lambda p: p.relative_to(proof_root).as_posix())
    S.need(not any(p.is_symlink() for p in proof_root.rglob("*")), "no linked generated proof path")
    for path in proof_paths:
        pin, state = S.digest_file(path, maximum=MAX_PROOF)
        relative = path.relative_to(proof_root).as_posix()
        logical.append(dict(kind="current-proof", path=relative, actual_path=path, expected=pin,
            original_mode=None, original_physical=None, whole_limit=MAX_PROOF, case_priority=False))
    files, all_parts, windows = [], [], []
    current, output = None, None
    def open_window():
        number = len(windows)
        S.need(number < MAX_WINDOWS, "original explicit64-window upper bound")
        return dict(window=number, data_encoded_characters=0, raw_part_bytes=0, file_ordinals=[],
                    complete_file_bytes_referenced=0, complete_part_ordinals=[], complete_chunk_count=0)
    def close_window():
        nonlocal current, output
        if current is None:
            return
        S.sync(output)
        output.close()
        output = None
        path = windows_root / ("window-" + str(current["window"]).zfill(4) + ".data.log")
        current["complete_data_log"] = S.digest_file(path, maximum=MAX_WINDOW_LOG)[0]
        current["data_log_path"] = path.relative_to(handoff).as_posix()
        windows.append(current)
        current = None
    try:
        for ordinal, source in enumerate(logical):
            pin, before = S.digest_file(source["actual_path"], source["expected"], source["whole_limit"])
            file_row = dict(ordinal=ordinal, kind=source["kind"], path=source["path"], complete_identity=pin,
                original_mode=source["original_mode"], original_physical=source["original_physical"],
                prepared_physical=before, case_priority=source["case_priority"],
                old16MiB_original_predicate_passed=pin["bytes"] <= MAX_FILE if source["kind"] == "original" else None,
                complete_parts=[])
            start, part_index = 0, 0
            whole = hashlib.sha256()
            with source["actual_path"].open("rb") as stream:
                S.fd_equal(stream, before)
                while start < pin["bytes"] or (pin["bytes"] == 0 and part_index == 0):
                    payload = stream.read(min(RAW_PART, pin["bytes"] - start))
                    S.need(len(payload) == min(RAW_PART, pin["bytes"] - start),
                           "exact arbitrary-byte675k interval, including unique empty interval")
                    whole.update(payload)
                    member = ("original1071/" if source["kind"] == "original" else "recovery-proof/") + source["path"]
                    member += ".part-" + str(part_index).zfill(4) + ".bin"
                    role = "complete-fixed-main3908-original-byte-part" if source["kind"] == "original" else "complete-fixed-main3908-receiver-proof-part"
                    records, encoded = encode_records(S, D, member, payload, role)
                    S.need(encoded <= DATA_ALLOCATION, "one bounded complete part fits original window allocation")
                    if current is None:
                        current = open_window()
                        output = (windows_root / ("window-" + str(current["window"]).zfill(4) + ".data.log")).open("xb")
                    new_file = ordinal not in current["file_ordinals"]
                    if current["complete_part_ordinals"] and (
                        current["data_encoded_characters"] + encoded > DATA_ALLOCATION
                        or current["raw_part_bytes"] + len(payload) > DATA_RAW_ALLOCATION
                        or current["complete_file_bytes_referenced"] + (pin["bytes"] if new_file else 0) > DATA_RAW_ALLOCATION
                        or len(current["file_ordinals"]) + int(new_file) > MAX_FILES - 2):
                        close_window()
                        current = open_window()
                        output = (windows_root / ("window-" + str(current["window"]).zfill(4) + ".data.log")).open("xb")
                        new_file = True
                    S.need(current["data_encoded_characters"] + encoded <= DATA_ALLOCATION
                           and current["raw_part_bytes"] + len(payload) <= DATA_RAW_ALLOCATION
                           and current["complete_file_bytes_referenced"] + (pin["bytes"] if new_file else 0) <= DATA_RAW_ALLOCATION
                           and len(current["file_ordinals"]) + int(new_file) <= MAX_FILES - 2,
                           "all original bounds including two reserved complete metadata streams")
                    part = dict(ordinal=len(all_parts), file_ordinal=ordinal, part_index=part_index,
                        start=start, end_exclusive=start + len(payload), member=member, role=role,
                        raw_identity=records[0]["complete_identity"],
                        compressed_identity=records[0]["compressed_identity"],
                        encoded_characters=encoded, chunk_count=len(records), window=current["window"])
                    for record in records:
                        S.write_all(output, canonical(record))
                    current["data_encoded_characters"] += encoded
                    current["raw_part_bytes"] += len(payload)
                    current["complete_chunk_count"] += len(records)
                    current["complete_part_ordinals"].append(part["ordinal"])
                    if new_file:
                        current["file_ordinals"].append(ordinal)
                        current["complete_file_bytes_referenced"] += pin["bytes"]
                    all_parts.append(part)
                    file_row["complete_parts"].append(part)
                    start += len(payload)
                    part_index += 1
                    del payload, records
                S.need(stream.read(1) == b"" and start == pin["bytes"]
                       and dict(bytes=start, sha256=whole.hexdigest()) == pin,
                       "every complete original or proof independently rehashed across all675k parts through EOF")
                S.fd_equal(stream, before)
            S.need(S.physical(source["actual_path"]) == before, "whole input unchanged after complete streaming partition")
            files.append(file_row)
            S.sync(output)
        close_window()
    finally:
        if output is not None:
            S.sync(output)
            output.close()
    S.need(len(files) == len(logical) and sum(f["complete_identity"]["bytes"] for f in files[:1071]) == 231463063
           and sum(len(f["complete_parts"]) for f in files[:1071]) == 1301,
           "all1071 originals and1301 original raw intervals retained exactly once")
    plan = dict(schema="heptatorch.main3908.original48.complete-streaming-data-plan.v1",
        profile=contract["schema"], original=contract["original"], original_artifact_id=contract["artifact_id"],
        original_ZIP=contract["zip"], original_gzip=contract["original_gzip"],
        original_manifest=contract["original_archive_manifest"], fixed_selection=contract["fixed_selection"],
        complete_original_files=1071, complete_original_bytes=231463063,
        priority_case_files=672, priority_case_bytes=58477200,
        complete_current_proof_files=len(files)-1071, complete_files=files,
        complete_parts=all_parts, complete_windows=windows,
        original16MiB_global_predicate_passed=False, original64MiB_global_selected_predicate_passed=False,
        original_inline_failure_reclassified=False, every_part_is_arbitrary_bytes=True,
        complete_whole_hashes_and_EOF_independently_verified=True,
        runtime_or_application_qualified=False)
    plan_path = handoff / "complete-data-plan.json"
    plan_pin, _ = S.write_json(plan_path, plan, MAX_PLAN)
    final_windows = []
    for window in windows:
        number = window["window"]
        index = dict(schema="heptatorch.main3908.original48.complete-streaming-window-index.v1",
            profile=contract["schema"], original_artifact_id=contract["artifact_id"],
            original_ZIP=contract["zip"], original_manifest=contract["original_archive_manifest"],
            whole_data_plan=plan_pin, window=number, window_count=len(windows),
            complete_window=window,
            complete_files=[{k: v for k, v in files[o].items() if k != "complete_parts"}
                            for o in window["file_ordinals"]],
            complete_parts=[all_parts[o] for o in window["complete_part_ordinals"]],
            original16MiB_global_predicate_passed=False,
            whole_file_completion_must_be_joined_across_all_declared_parts=True,
            original_failure_reclassified=False, every_part_is_arbitrary_bytes=True,
            runtime_or_application_qualified=False)
        index_raw = canonical(index)
        S.need(len(index_raw) <= RAW_PART
               and window["raw_part_bytes"] + len(index_raw) + RAW_PART <= MAX_SELECTED
               and window["complete_file_bytes_referenced"] + len(index_raw) + RAW_PART <= MAX_SELECTED,
               "whole index and reserved full delivery proof count in original64MiB raw and reference bounds")
        index_records, index_encoded = encode_records(S, D,
            "recovery/window-" + str(number).zfill(4) + "/complete-index.json",
            index_raw, "complete-main3908-streaming-window-index")
        S.need(index_encoded <= INDEX_ALLOCATION
               and window["data_encoded_characters"] + index_encoded + DELIVERY_ALLOCATION <= MAX_ENCODED,
               "all static metadata and reserved actual delivery proof count in original4MiB cap")
        index_path = windows_root / ("window-" + str(number).zfill(4) + "-index.json")
        index_pin, _ = S.write_bytes(index_path, index_raw)
        terminal = dict(schema="heptatorch.main3908.original48.prepared-window-EOF.v1",
            status="COMPLETE_PREPARED_ORIGINAL_BYTES_WINDOW_EOF", window=number,
            whole_data_plan=plan_pin, complete_index=index_pin,
            data_encoded_characters=window["data_encoded_characters"], index_encoded_characters=index_encoded,
            complete_encoded_characters=window["data_encoded_characters"] + index_encoded,
            complete_raw_part_bytes=window["raw_part_bytes"],
            complete_file_bytes_referenced=window["complete_file_bytes_referenced"],
            distinct_files_referenced=len(window["file_ordinals"]),
            complete_data_part_count=len(window["complete_part_ordinals"]),
            complete_chunk_count=window["complete_chunk_count"] + len(index_records),
            original_failure_reclassified=False, actual_native_or_application_qualification=False)
        log_path = windows_root / ("window-" + str(number).zfill(4) + ".log")
        with log_path.open("xb") as target:
            for record in index_records:
                S.write_all(target, canonical(record))
            data_path = handoff / window["data_log_path"]
            data_pin, data_state = S.digest_file(data_path, window["complete_data_log"], MAX_WINDOW_LOG)
            with data_path.open("rb") as source:
                S.fd_equal(source, data_state)
                for block in iter(lambda: source.read(S.IO), b""):
                    S.write_all(target, block)
                S.fd_equal(source, data_state)
            S.need(S.physical(data_path) == data_state, "prepared full data log unchanged")
            S.write_all(target, canonical(terminal))
            S.sync(target)
        log_pin, _ = S.digest_file(log_path, maximum=MAX_WINDOW_LOG)
        final_windows.append(dict(window=number, log_path=log_path.relative_to(handoff).as_posix(),
            complete_log=log_pin, index_path=index_path.relative_to(handoff).as_posix(),
            complete_index=index_pin, complete_EOF=terminal))
    collection = dict(schema="heptatorch.main3908.original48.complete-streaming-window-collection.v1",
        profile=contract["schema"], original_artifact_id=contract["artifact_id"], whole_data_plan=plan_pin,
        complete_original_files=1071, complete_original_bytes=231463063, complete_case_files=672,
        window_count=len(final_windows), complete_windows=final_windows,
        complete_all_data_part_count=len(all_parts),
        complete_all_original_part_count=1301,
        complete_all_encoded_characters=sum(w["complete_EOF"]["complete_encoded_characters"] for w in final_windows),
        every_window_cap_counts_complete_index_and_reserves_delivery=True,
        original16MiB_global_predicate_passed=False, original_inline_failure_reclassified=False,
        native_or_application_qualification=False)
    collection_pin, _ = S.write_json(handoff / "complete-window-collection.json", collection, MAX_PLAN)
    return plan, plan_pin, collection, collection_pin

def export_small_metadata(S, D, paths, prefix):
    planned, encoded_total, raw_total, file_records = [], 0, 0, []
    S.need(len(paths) <= MAX_FILES, "all complete small metadata files count in original256-file cap")
    for name, path in paths:
        pin, state = S.digest_file(path, maximum=MAX_PLAN)
        raw_total += pin["bytes"]
        S.need(raw_total <= MAX_SELECTED, "complete prepare export raw bytes")
        with Path(path).open("rb") as stream:
            S.fd_equal(stream, state)
            start, i, whole = 0, 0, hashlib.sha256()
            while start < pin["bytes"] or (pin["bytes"] == 0 and i == 0):
                raw = stream.read(min(RAW_PART, pin["bytes"] - start))
                S.need(len(raw) == min(RAW_PART, pin["bytes"] - start), "complete small metadata interval")
                whole.update(raw)
                records, encoded = encode_records(S, D, prefix + "/" + name + ".part-" + str(i), raw,
                                                   "complete-main3908-streaming-prepare-metadata")
                encoded_total += encoded
                S.need(encoded_total <= MAX_ENCODED, "complete prepare metadata obeys original4MiB encoded cap")
                planned.append((name, i, records))
                start += len(raw)
                i += 1
            S.need(start == pin["bytes"] and stream.read(1) == b""
                   and dict(bytes=start, sha256=whole.hexdigest()) == pin,
                   "every complete prepare metadata identity independently rehashed through EOF")
            S.fd_equal(stream, state)
        S.need(S.physical(path) == state, "same complete metadata before emission")
        file_records.append(dict(path=name, complete_identity=pin, complete_part_count=i))
    for name, i, records in planned:
        for record in records:
            print(canonical(record).decode("utf-8"), end="", flush=True)
    result = dict(status="COMPLETE_MAIN3908_STREAMING_SMALL_METADATA_EXPORTED",
        complete_files=len(paths), complete_parts=len(planned), complete_file_records=file_records,
        complete_raw_bytes=raw_total, complete_encoded_characters=encoded_total,
        actual_native_or_application_qualification=False)
    print(canonical(result).decode("utf-8"), end="", flush=True)
    return result
