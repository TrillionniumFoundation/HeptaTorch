"""Export one complete fixed report window under every original transport cap."""
import hashlib
from pathlib import Path
import json
import types
import base64
import zlib

RAW_PART = 900000
MAX_STREAM = 1 << 20
MAX_ENCODED = 4 << 20
CHUNK = 16384
MAX_FILE = 16 << 20
MAX_SELECTED = 64 << 20
C = None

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



def export_window(R, D, contract, original_plan, window, output):
    global C
    C = types.SimpleNamespace(need=R.need, identity=R.identity, save=R.save)
    limits = contract["limits"]
    expected = {row["path"]: row for row in original_plan["complete_files"]}
    names = window["complete_report_names"]
    original_names = set(names)
    C.need(len(names) == len(original_names) and names == sorted(names),
           "one fixed complete original report window")
    result_path = output / "result.json"
    complete = False
    if result_path.is_file():
        result_raw, _ = R.stable(result_path, maximum=MAX_FILE)
        result = D.parse_json(result_raw)
        complete = result.get("status") == "PASS_COMPLETE_ORIGINAL_NATIVE_REPORT_WINDOW_BYTES_ONLY"
        C.need(not complete or (result["window"] == window["window"]
               and result["complete_selected_file_count"] == len(names)
               and result["original_failure_reclassified"] is False
               and result["native_reexecuted"] is False),
               "current complete receipt matches this fixed window")
    C.need(not (complete and (output / "failure.json").exists()),
           "a failed receipt cannot have a successful export classification")
    paths = sorted(path for path in output.rglob("*")
                   if path.is_file() and path.name not in ("transport-inventory.json", "export.json"))
    C.need(not any(path.is_symlink() for path in output.rglob("*")),
           "no output symbolic link followed")
    C.need(len(paths) <= limits["maximum_export_files"], "original complete export file bound")
    observed_selected = {path.relative_to(output / "selected").as_posix()
                         for path in paths if path.is_relative_to(output / "selected")}
    C.need(observed_selected <= original_names
           and (not complete or observed_selected == original_names),
           "all and only current-window original paths; incompleteness is explicit")
    files, streams, raw_total, original_encoded, metadata_encoded = [], [], 0, 0, 0
    for ordinal, path in enumerate(paths):
        relative = path.relative_to(output).as_posix()
        raw, current = R.stable(path, maximum=limits["maximum_selected_member_bytes"])
        raw_total += len(raw)
        C.need(raw_total <= limits["maximum_export_raw_bytes"], "whole export raw bound")
        original_name = relative[len("selected/"):] if relative.startswith("selected/") else None
        admitted = complete and original_name is not None
        parts = []
        if admitted:
            row = expected[original_name]
            C.need(C.identity(raw) == row["complete_identity"], "whole admitted report equals original manifest and export plan")
            ranges_now = ranges(raw)
            C.need(len(ranges_now) == len(row["complete_parts"]), "entire original UTF8 part population")
            for index, ((start, end, payload), frozen) in enumerate(zip(ranges_now, row["complete_parts"])):
                compressed, encoded = encode(payload)
                C.need(frozen["part_index"] == index and frozen["start"] == start
                       and frozen["end_exclusive"] == end
                       and frozen["complete_identity"] == C.identity(payload)
                       and frozen["compressed_identity"] == C.identity(compressed)
                       and frozen["encoded_characters"] == len(encoded),
                       "complete original raw and compressed bytes, ranges and encoded counts")
                records = list(chunks(frozen["member"], frozen["role"], payload, compressed, encoded))
                C.need(records and all(len(record) == 12 and len(record["encoded"]) <= CHUNK for record in records),
                       "unchanged original twelve-field stream")
                streams.extend(records)
                original_encoded += len(encoded)
                parts.append(dict(index=index, start=start, end=end, member=frozen["member"],
                    role=frozen["role"], raw_identity=C.identity(payload),
                    compressed_identity=C.identity(compressed), encoded_characters=len(encoded),
                    chunk_count=len(records)))
        else:
            offsets = list(range(0, len(raw), limits["metadata_raw_part_bytes"])) or [0]
            for index, start in enumerate(offsets):
                end = min(start + limits["metadata_raw_part_bytes"], len(raw))
                payload = raw[start:end]
                C.need(len(payload) <= limits["maximum_stream_bytes"], "unchanged complete raw stream bound")
                member = "native3908-window/" + str(window["window"]) + "/" + relative + ".part-" + str(index)
                role = "complete-original-native3908-recovery-proof-or-attempted-bytes"
                records = D.binary_chunks(member, payload, role)
                C.need(records and all(len(record) == 12 and len(record["encoded"]) <= CHUNK for record in records),
                       "whole metadata and attempted bytes use unchanged twelve-field transport")
                encoded_count = sum(len(record["encoded"]) for record in records)
                metadata_encoded += encoded_count
                streams.extend(records)
                parts.append(dict(index=index, start=start, end=end, member=member, role=role,
                    raw_identity=C.identity(payload), compressed_identity=records[0]["compressed_identity"],
                    encoded_characters=encoded_count, chunk_count=len(records)))
        files.append(dict(ordinal=ordinal, path=relative, complete_identity=C.identity(raw),
            current_extracted_or_generated_physical=current,
            admitted_original_report=admitted, original_path=original_name,
            original_identity=expected[original_name]["complete_identity"] if original_name is not None else None,
            original_physical=expected[original_name]["complete_original_physical"] if original_name is not None else None,
            complete_parts=parts))
    C.need(not complete or original_encoded == window["original_encoded_characters"],
           "entire window exactly reproduces original selected encoded census")
    inventory = dict(schema="heptatorch.main3908.original-native-report-window.inventory.v1",
        original_run=contract["original"], original_artifact=dict(id=contract["artifact_id"],
            name=contract["artifact_name"], **contract["zip"]), window=window,
        whole_original_export_plan=contract["original_export_plan"],
        whole_original_archive_manifest=contract["original_archive_manifest"],
        fixed_complete_window_plan=contract["fixed_window_plan"],
        complete_current_file_count=len(files), complete_current_raw_file_bytes=raw_total,
        complete_files=files, selected_window_complete=complete,
        all_current_output_bytes_retained=True, original_failure_reclassified=False,
        native_reexecuted=False, archived_code_executed=False, full_native_qualification=False)
    inventory_raw = (json.dumps(inventory, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    C.need(len(inventory_raw) <= limits["maximum_stream_bytes"], "whole inventory within unchanged one-stream bound")
    inventory_streams = D.binary_chunks("native3908-window/" + str(window["window"]) + "/complete-inventory.json",
        inventory_raw, "complete-original-native3908-window-inventory")
    C.need(inventory_streams and all(len(row) == 12 and len(row["encoded"]) <= CHUNK for row in inventory_streams),
           "complete inventory uses the same bounded transport")
    metadata_encoded += sum(len(row["encoded"]) for row in inventory_streams)
    R.write_raw(output / "transport-inventory.json", inventory_raw)
    C.need(original_encoded <= limits["maximum_original_report_encoded_characters_per_window"]
           and metadata_encoded <= limits["maximum_receiver_metadata_encoded_characters_per_window"]
           and original_encoded + metadata_encoded <= limits["maximum_encoded_characters"]
           and raw_total + len(inventory_raw) <= limits["maximum_export_raw_bytes"],
           "complete original and new proof bytes including inventory obey all fixed per-window bounds")
    for row in files:
        raw, state = R.stable(output / row["path"], row["complete_identity"])
        C.need(state == row["current_extracted_or_generated_physical"], "every complete exported file unchanged before emission")
    for record in inventory_streams + streams:
        print(json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    terminal = dict(schema="heptatorch.main3908.original-native-report-window.export-complete.v1",
        status="COMPLETE_ORIGINAL_NATIVE_REPORT_WINDOW_BYTES_EXPORTED" if complete else "COMPLETE_ATTEMPTED_NATIVE_REPORT_WINDOW_BYTES_EXPORTED",
        window=window["window"], selected_window_complete=complete, inventory=C.identity(inventory_raw),
        complete_file_count=len(files), complete_part_count=sum(len(row["complete_parts"]) for row in files),
        complete_chunk_count=len(inventory_streams) + len(streams),
        complete_raw_bytes_including_inventory=raw_total + len(inventory_raw),
        complete_original_report_encoded_characters=original_encoded,
        complete_receiver_encoded_characters_including_inventory=metadata_encoded,
        complete_encoded_characters_including_inventory=original_encoded + metadata_encoded,
        original_failure_reclassified=False, native_reexecuted=False,
        archived_code_executed=False, full_native_qualification=False)
    R.save(output / "export.json", terminal)
    print(json.dumps(terminal, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    return terminal
