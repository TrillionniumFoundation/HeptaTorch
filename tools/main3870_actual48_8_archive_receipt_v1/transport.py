"""Lossless bounded binary report transport. No subprocess, native application or archived program."""
import hashlib
import json
from pathlib import Path, PurePosixPath

PREFIX = "main3870-actual48-8/"
PART_ROLE = "main3870-complete-original-byte-range"
WINDOW_ROLE = "main3870-complete-window-index"
METADATA_ROLE = "main3870-complete-archive-receipt-metadata"

def require(ok, why):
    if not ok:
        raise AssertionError("fixed main3870 complete original transport: " + why)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")

def save_new(P, path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    require(path.is_absolute() and path.parent.resolve(strict=True) == path.parent
            and not path.exists() and not path.is_symlink(), "fresh canonical whole output")
    with path.open("xb") as stream:
        stream.write(raw)
    require(P.read_stable(path)[0] == raw, "whole new output independently reread")
    return identity(raw)

def ranges(raw, maximum):
    require(type(raw) is bytes and type(maximum) is int and 0 < maximum <= 900000,
            "fixed original bounded binary intervals")
    if not raw:
        yield 0, 0, b""
    else:
        for at in range(0, len(raw), maximum):
            yield at, min(len(raw), at + maximum), raw[at:at + maximum]

def stream(P, R, root, member, role, raw, limits, disk_name):
    require(len(raw) <= limits["maximum_original_stream_bytes"], "unchanged1MiB raw stream cap")
    rows = R.binary_chunks(member, raw, role)
    require(rows and all(len(row["encoded"]) <= limits["chunk_characters"] for row in rows),
            "unchanged16KiB exact original chunks")
    rendered = b"".join((json.dumps(row, sort_keys=True, separators=(",", ":"),
                                  allow_nan=False) + "\n").encode("ascii") for row in rows)
    record = dict(member=member, role=role, complete_identity=identity(raw),
                  compressed_identity=rows[0]["compressed_identity"],
                  encoded_characters=sum(len(row["encoded"]) for row in rows),
                  chunk_count=len(rows), stream_file=disk_name,
                  complete_stream_file=save_new(P, root / disk_name, rendered))
    require(record["encoded_characters"] == 4 * ((record["compressed_identity"]["bytes"] + 2) // 3),
            "entire encoded extent equals original complete compressed bytes")
    return record

def window_document(contract, source_pin, producing_context, index, files):
    return dict(schema="heptatorch.main3870.complete-original-window.v1", index=index,
        original_run=contract["run_id"], original_job=contract["job_id"],
        original_head=contract["run_head"], original_artifact=contract["artifact_id"],
        original_ZIP=contract["zip"], original_gzip=contract["gzip"],
        complete_receiver_contract=source_pin, prepare_context=producing_context,
        complete_files=files, complete_original_file_count=len(files),
        complete_original_bytes=sum(row["identity"]["bytes"] for row in files),
        all_original_file_fields_preserved=True, native_reexecuted=False,
        qualifier_reexecuted=False, Torch_reexecuted=False, qualification="TRANSPORT_ONLY")

def fits(R, contract, document):
    limits = contract["limits"]
    raw = encoded(document)
    if not (0 < len(document["complete_files"]) <= limits["maximum_selected_file_count"]
            and document["complete_original_bytes"] <= limits["maximum_selected_original_bytes"]
            and len(raw) <= limits["maximum_original_stream_bytes"]):
        return False
    chunks = R.binary_chunks(PREFIX + "window-" + ("%02d" % document["index"]) + "/index.json",
                             raw, WINDOW_ROLE)
    total = sum(len(row["encoded"]) for row in chunks)
    total += sum(part["encoded_characters"] for f in document["complete_files"] for part in f["parts"])
    return total <= limits["maximum_encoded_characters"]

def prepare(P, R, contract, source_pin, selection, original_root, handoff, producing_context):
    limits = contract["limits"]
    rows = [row for group in selection["complete_windows"] for row in group["complete_original_rows"]]
    require(len(rows) == len({row["path"] for row in rows}) == 840,
            "all840 exact selected originals enter transport once")
    files, total = [], 0
    for ordinal, original in enumerate(rows):
        path = original_root.joinpath(*PurePosixPath(original["path"]).parts)
        raw, physical = P.read_stable(path, original["identity"])
        require(len(raw) <= limits["maximum_member_bytes"], "unchanged16MiB complete original file cap")
        total += len(raw)
        require(total <= limits["maximum_all_window_original_bytes"],
                "explicit cumulative selected original byte cap")
        parts, digest, at = [], hashlib.sha256(), 0
        for part_index, (start, end, part) in enumerate(ranges(raw, limits["maximum_part_bytes"])):
            require(start == at and end - start == len(part), "every exact raw interval through EOF")
            member = PREFIX + "files/" + ("%04d" % ordinal) + "/part-" + ("%04d" % part_index) + ".bin"
            disk_name = "streams/file-" + ("%04d" % ordinal) + "-part-" + ("%04d" % part_index) + ".jsonl"
            row = stream(P, R, handoff, member, PART_ROLE, part, limits, disk_name)
            row.update(index=part_index, start=start, end_exclusive=end)
            parts.append(row); digest.update(part); at = end
        require(at == len(raw) and digest.hexdigest() == original["identity"]["sha256"],
                "complete original file recovered from all byte intervals")
        files.append(dict(ordinal=ordinal, path=original["path"], identity=original["identity"],
            original_mode=original["mode"], complete_original_physical=original["physical"],
            extracted_physical=physical, extracted_path="originals/" + original["path"],
            parts=parts, bytes_are_original=True, extracted_physical_is_original=False))
    require(total == selection["cumulative_whole_original_bytes"], "no selected original bytes omitted")
    grouped, current = [], []
    for row in files:
        candidate = current + [row]
        candidate_doc = window_document(contract, source_pin, producing_context, len(grouped), candidate)
        if current and not fits(R, contract, candidate_doc):
            grouped.append(current); current = []
            require(len(grouped) < limits["maximum_windows"], "bounded actual transport window count")
        current.append(row)
        require(fits(R, contract, window_document(contract, source_pin, producing_context, len(grouped), current)),
                "one entire original file and index fit unchanged window budgets; never truncate")
    if current:
        grouped.append(current)
    require(0 < len(grouped) <= limits["maximum_windows"], "all actual windows within fixed count")
    windows = []
    for index, group in enumerate(grouped):
        document = window_document(contract, source_pin, producing_context, index, group)
        raw = encoded(document)
        require(fits(R, contract, document), "final complete window budgets checked before any stdout")
        path = "windows/window-" + ("%02d" % index) + ".json"
        pin = save_new(P, handoff / path, raw)
        index_stream = stream(P, R, handoff, PREFIX + "window-" + ("%02d" % index) + "/index.json",
                              WINDOW_ROLE, raw, limits, "streams/window-" + ("%02d" % index) + "-index.jsonl")
        encoded_count = index_stream["encoded_characters"] + sum(p["encoded_characters"] for f in group for p in f["parts"])
        raw_total = document["complete_original_bytes"] + len(raw)
        require(encoded_count <= limits["maximum_encoded_characters"]
                and raw_total <= limits["maximum_total_export_bytes"],
                "original4MiB encoded and96MiB complete-export caps retained per separate window")
        windows.append(dict(index=index, path=path, identity=pin, index_stream=index_stream,
            complete_original_file_ordinals=[row["ordinal"] for row in group],
            complete_original_file_count=len(group), complete_original_bytes=document["complete_original_bytes"],
            complete_encoded_characters=encoded_count,
            complete_stream_count=1 + sum(len(f["parts"]) for f in group),
            complete_chunk_count=index_stream["chunk_count"] + sum(p["chunk_count"] for f in group for p in f["parts"])))
    require([n for w in windows for n in w["complete_original_file_ordinals"]] == list(range(840)),
            "all selected840 originals assigned exactly once and in the actual selection order")
    result = dict(schema="heptatorch.main3870.complete-original-window-plan.v1",
        source_contract=source_pin, prepare_context=producing_context,
        original_run=contract["run_id"], original_head=contract["run_head"],
        original_artifact=contract["artifact_id"], original_ZIP=contract["zip"],
        original_gzip=contract["gzip"], complete_original_file_count=4385,
        complete_selected_original_file_count=840, complete_actual_native_cases=112,
        complete_case_original_files=784, complete_context_original_files=56,
        complete_selected_original_bytes=total, complete_windows=windows,
        per_window_limits=limits, no_original_bytes_truncated=True, no_archived_code_executed=True,
        native_reexecuted=False, Torch_reexecuted=False, qualifier_reexecuted=False,
        qualification="TRANSPORT_ONLY")
    pin = save_new(P, handoff / "plan.json", encoded(result))
    return result, pin

def metadata_export(P, R, contract, output, paths):
    limits = contract["limits"]
    require(len(paths) == len(set(paths)), "complete metadata outputs selected once")
    files, staged, raw_total, encoded_total = [], [], 0, 0
    for ordinal, name in enumerate(paths):
        raw, physical = P.read_stable(output / name)
        require(len(raw) <= limits["maximum_new_proof_bytes"], "unchanged16MiB complete metadata bound")
        raw_total += len(raw)
        require(raw_total <= limits["maximum_selected_original_bytes"], "unchanged64MiB metadata set bound")
        parts = []
        for index, (start, end, part) in enumerate(ranges(raw, limits["maximum_part_bytes"])):
            member = PREFIX + "metadata/" + ("%04d" % ordinal) + "/part-" + ("%04d" % index) + ".bin"
            rows = R.binary_chunks(member, part, METADATA_ROLE)
            require(len(part) <= limits["maximum_original_stream_bytes"]
                    and all(len(r["encoded"]) <= limits["chunk_characters"] for r in rows),
                    "unchanged metadata stream and chunk limits")
            count = sum(len(r["encoded"]) for r in rows)
            parts.append(dict(index=index, start=start, end_exclusive=end, member=member,
                role=METADATA_ROLE, identity=identity(part), compressed_identity=rows[0]["compressed_identity"],
                encoded_characters=count, chunk_count=len(rows)))
            encoded_total += count; staged.extend(rows)
        files.append(dict(path=name, identity=identity(raw), extracted_physical=physical, complete_parts=parts))
    manifest = dict(schema="heptatorch.main3870.complete-archive-receipt-metadata-index.v1",
        original_ZIP=contract["zip"], original_artifact=contract["artifact_id"],
        complete_files=files, complete_original_bytes=raw_total,
        qualification="TRANSPORT_ONLY")
    raw = encoded(manifest)
    require(len(raw) <= limits["maximum_original_stream_bytes"], "one bounded complete metadata index")
    index_rows = R.binary_chunks(PREFIX + "metadata-index.json", raw, "main3870-complete-metadata-index")
    encoded_total += sum(len(row["encoded"]) for row in index_rows)
    require(encoded_total <= limits["maximum_encoded_characters"], "unchanged4MiB complete metadata encoded cap")
    save_new(P, output / "metadata-index.json", raw)
    for row in index_rows + staged:
        print(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    result = dict(status="PASS_COMPLETE_MAIN3870_ARCHIVE_PREPARE_METADATA_EXPORT",
        manifest=identity(raw), complete_files=len(files), complete_streams=1 + sum(len(f["complete_parts"]) for f in files),
        complete_chunks=len(index_rows) + len(staged), complete_encoded_characters=encoded_total,
        original_ZIP=contract["zip"], original_artifact=contract["artifact_id"],
        native_reexecuted=False, Torch_reexecuted=False, qualification="TRANSPORT_ONLY")
    save_new(P, output / "metadata-export-result.json", encoded(result))
    print(json.dumps(result, sort_keys=True), flush=True)
    return result

def emit_window(P, R, contract, source_pin, handoff, expected_plan, index, context, output):
    limits = contract["limits"]
    plan_raw, _ = P.read_stable(handoff / "plan.json", expected_plan)
    plan = P.parse_json(plan_raw)
    require(plan["schema"] == "heptatorch.main3870.complete-original-window-plan.v1"
            and plan["source_contract"] == source_pin and plan["original_ZIP"] == contract["zip"]
            and plan["original_artifact"] == contract["artifact_id"], "exact original archive and receiver source binding")
    before = plan["prepare_context"]
    require(before["GITHUB_JOB"] == "prepare" and context["GITHUB_JOB"] == "window"
            and all(context[k] == v for k, v in before.items() if k != "GITHUB_JOB"),
            "same actual receiving run/head/attempt/workflow; distinct prepare/window jobs")
    require(type(index) is int and 0 <= index < len(plan["complete_windows"]) <= limits["maximum_windows"],
            "one declared actual bounded receipt window")
    row = plan["complete_windows"][index]
    require(row["index"] == index, "complete original window order")
    document_raw, _ = P.read_stable(handoff / row["path"], row["identity"])
    document = P.parse_json(document_raw)
    files = document["complete_files"]
    require(document == window_document(contract, source_pin, before, index, files)
            and fits(R, contract, document), "whole original window document and unchanged budgets")
    require([f["ordinal"] for f in files] == row["complete_original_file_ordinals"],
            "same complete original file population")
    index_rows = R.binary_chunks(row["index_stream"]["member"], document_raw, WINDOW_ROLE)
    index_rendered = b"".join((json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False)
                                + "\n").encode("ascii") for x in index_rows)
    require(P.read_stable(handoff / row["index_stream"]["stream_file"],
                         row["index_stream"]["complete_stream_file"])[0] == index_rendered,
            "entire index codec regenerated from the independently read complete index")
    streams = [row["index_stream"]]
    actual_chars, actual_chunks = 0, 0
    for f in files:
        raw, _ = P.read_stable(handoff / f["extracted_path"], f["identity"])
        require(f["extracted_path"] == "originals/" + f["path"], "exact preserved original relative path")
        at = 0
        require(type(f["parts"]) is list and f["parts"], "complete original range population")
        for part_index, part in enumerate(f["parts"]):
            require(part["index"] == part_index and part["start"] == at and part["end_exclusive"] <= len(raw)
                    and (part["end_exclusive"] > at or len(raw) == 0 and len(f["parts"]) == 1)
                    and 0 <= part["end_exclusive"] - at <= limits["maximum_part_bytes"],
                    "every complete original byte range once")
            piece = raw[at:part["end_exclusive"]]
            require(identity(piece) == part["complete_identity"], "actual received whole original range")
            records = R.binary_chunks(part["member"], piece, part["role"])
            rebuilt = b"".join((json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False)
                                + "\n").encode("ascii") for x in records)
            prior, _ = P.read_stable(handoff / part["stream_file"], part["complete_stream_file"])
            require(prior == rebuilt, "entire separately received original bytes reproduce the original stored codec rows")
            streams.append(part); at = part["end_exclusive"]
        require(at == len(raw), "complete original window file EOF")
    # Validate every stream in full before printing the first payload.
    for item in streams:
        raw, _ = P.read_stable(handoff / item["stream_file"], item["complete_stream_file"])
        lines = raw.splitlines()
        require(len(lines) == item["chunk_count"] and raw.endswith(b"\n"), "whole stored stream records and EOF")
        values = [P.parse_json(line) for line in lines]
        require(all(v["original_member"] == item["member"] and v["role"] == item["role"]
                    and v["complete_identity"] == item["complete_identity"]
                    and v["compressed_identity"] == item["compressed_identity"] for v in values),
                "all actual complete chunk identities agree with the fixed window")
        actual_chars += sum(len(v["encoded"]) for v in values); actual_chunks += len(values)
    require(actual_chars == row["complete_encoded_characters"] <= limits["maximum_encoded_characters"]
            and actual_chunks == row["complete_chunk_count"] and len(streams) == row["complete_stream_count"],
            "complete actual window chunk/stream/encoded census")
    save_new(P, output / "complete-original-window.json", document_raw)
    save_new(P, output / "complete-transport-plan.json", plan_raw)
    for ordinal, item in enumerate(streams):
        raw, _ = P.read_stable(handoff / item["stream_file"], item["complete_stream_file"])
        save_new(P, output / "emitted-streams" / ("%04d.jsonl" % ordinal), raw)
    for ordinal, item in enumerate(streams):
        raw, _ = P.read_stable(output / "emitted-streams" / ("%04d.jsonl" % ordinal),
                               item["complete_stream_file"])
        for line in raw.splitlines():
            print(line.decode("ascii"), flush=True)
    result = dict(schema="heptatorch.main3870.complete-original-window-result.v1",
        status="PASS_COMPLETE_MAIN3870_ORIGINAL_APPLICATION_WINDOW_BYTES_ONLY",
        index=index, complete_plan=expected_plan, complete_window=row["identity"],
        complete_original_files=len(files), complete_original_bytes=document["complete_original_bytes"],
        complete_streams=len(streams), complete_chunks=actual_chunks, complete_encoded_characters=actual_chars,
        original_ZIP=contract["zip"], original_artifact=contract["artifact_id"], current_context=context,
        native_reexecuted=False, Torch_reexecuted=False, qualifier_reexecuted=False,
        original_failures_changed=False, qualification="TRANSPORT_ONLY")
    save_new(P, output / "window-result.json", encoded(result))
    print(json.dumps(result, sort_keys=True), flush=True)
    return result
