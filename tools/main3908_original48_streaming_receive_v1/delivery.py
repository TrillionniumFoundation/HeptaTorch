"""Deliver one prepared arbitrary-byte window after complete handoff and source readback."""
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import zlib

def known_json(D, S, path, sha, maximum):
    S.need(type(sha) is str and re.fullmatch("[0-9a-f]{64}", sha) is not None, "whole fixed hexadecimal SHA256")
    raw, state = S.read_small(path, maximum=maximum)
    S.need(S.identity(raw)["sha256"] == sha, "complete prepared input SHA256")
    return raw, D.parse_json(raw), state

def current_artifact(R, D, S, contract, args, output, label):
    token = os.environ.get("GH_TOKEN", "")
    S.need(bool(token), "read-only current handoff provenance token")
    run_id, attempt = int(os.environ["GITHUB_RUN_ID"]), int(os.environ["GITHUB_RUN_ATTEMPT"])
    run = D.api_json(contract, "/actions/runs/" + str(run_id), token, output / (label + "-run.json"))
    artifacts = D.api_json(contract, "/actions/runs/" + str(run_id) + "/artifacts?per_page=100",
                           token, output / (label + "-artifacts.json"))
    S.need(run["id"] == run_id and run["run_attempt"] == attempt
           and run["head_sha"] == os.environ["GITHUB_SHA"]
           and run["path"] == ".github/workflows/hia-main3908-original48-streaming-receive.yml"
           and run["event"] == "push" and run["head_branch"] == "hia/continuation-20261215",
           "same actual receiver run, attempt, head and workflow")
    S.need(artifacts["total_count"] == len(artifacts["artifacts"]) <= 100,
           "complete current artifact page without omitted pagination")
    matches = [r for r in artifacts["artifacts"] if r["id"] == args.handoff_artifact_id]
    S.need(len(matches) == 1 and re.fullmatch("[0-9a-f]{64}", args.handoff_artifact_digest) is not None,
           "one exact actual prepared artifact and complete digest")
    artifact = matches[0]
    S.need(artifact["name"] == contract["handoff"]["name_prefix"] + "-" + str(run_id) + "-" + str(attempt)
           and artifact["expired"] is False and 0 < artifact["size_in_bytes"] <= contract["limits"]["maximum_handoff_bytes"]
           and artifact["digest"] == "sha256:" + args.handoff_artifact_digest
           and artifact["workflow_run"]["id"] == run_id
           and artifact["workflow_run"]["head_sha"] == os.environ["GITHUB_SHA"],
           "entire actual same-run handoff identity, size, head and digest")
    fixed = dict(run={k: run[k] for k in ("id", "run_attempt", "head_sha", "path", "event", "head_branch")},
                 complete_artifact=artifact)
    return dict(complete_run=run, complete_artifacts=artifacts, fixed_binding=fixed)

def full_handoff(D, S, contract, args, handoff):
    manifest_raw, manifest, state = known_json(D, S, handoff / "complete-handoff-manifest.json",
                                               args.handoff_sha256, 16777216)
    S.need(manifest["schema"] == "heptatorch.main3908.original48.complete-streaming-handoff.v1"
           and manifest["fixed_selection"] == contract["fixed_selection"]
           and manifest["original_artifact_id"] == contract["artifact_id"]
           and manifest["original_ZIP"] == contract["zip"]
           and manifest["native_or_application_qualification"] is False,
           "entire prepared handoff belongs to this exact fixed original profile")
    rows = manifest["complete_files"]
    names = [r["path"] for r in rows]
    S.need(names == sorted(set(names)) and manifest["complete_file_count"] == len(rows)
           and len(rows) + 1 <= contract["limits"]["maximum_handoff_files"],
           "complete unique sorted handoff file population including separately bound manifest")
    actual_paths = sorted(p for p in handoff.rglob("*") if p.is_file())
    S.need(not any(p.is_symlink() for p in handoff.rglob("*"))
           and sorted(p.relative_to(handoff).as_posix() for p in actual_paths) ==
               sorted(names + ["complete-handoff-manifest.json"]),
           "all and only complete handoff files, with no linked path")
    receipts, total = [], len(manifest_raw)
    for row in rows:
        name = row["path"]
        relative = PurePosixPath(name)
        S.need(not relative.is_absolute() and str(relative) == name and "\\" not in name
               and "\0" not in name and all(p not in ("", ".", "..") for p in relative.parts),
               "canonical contained handoff filename")
        pin, physical = S.digest_file(handoff.joinpath(*relative.parts), row["identity"],
                                      contract["limits"]["maximum_plan_bytes"])
        total += pin["bytes"]
        S.need(total <= contract["limits"]["maximum_handoff_bytes"], "all handoff bytes including full manifest")
        receipts.append(dict(path=name, identity=pin, physical=physical))
    S.need(total - len(manifest_raw) == manifest["complete_file_bytes"],
           "complete handoff content count without skipping data-log copies")
    S.digest_file(handoff / "complete-handoff-manifest.json", S.identity(manifest_raw), 16777216, state)
    return manifest_raw, manifest, receipts

def validate_log(D, S, T, path, expected_log, index_raw, index, terminal):
    log_pin, state = S.digest_file(path, expected_log, T.MAX_WINDOW_LOG)
    expected_index, index_encoded = T.encode_records(S, D,
        "recovery/window-" + str(index["window"]).zfill(4) + "/complete-index.json",
        index_raw, "complete-main3908-streaming-window-index")
    chunk_count, raw_count, encoded_count = 0, 0, 0
    with path.open("rb") as stream:
        S.fd_equal(stream, state)
        for expected in expected_index:
            line = stream.readline(65537)
            S.need(line == T.canonical(expected), "every exact complete prepared index chunk")
            chunk_count += 1
            encoded_count += len(expected["encoded"])
        for part in index["complete_parts"]:
            count, encoded = part["chunk_count"], []
            S.need(type(count) is int and 1 <= count <= 256
                   and 0 <= part["raw_identity"]["bytes"] <= T.RAW_PART
                   and 0 < part["encoded_characters"] <= T.DATA_ALLOCATION,
                   "one bounded complete arbitrary-byte part")
            for i in range(count):
                line = stream.readline(65537)
                S.need(line.endswith(b"\n") and len(line) <= 65536, "one complete bounded chunk line")
                row = D.parse_json(line)
                S.need(set(row) == T.FIELDS12 and line == T.canonical(row)
                       and row["status"] == "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
                       and row["encoding"] == "base64-zlib"
                       and row["original_member"] == part["member"] and row["role"] == part["role"]
                       and row["complete_identity"] == part["raw_identity"]
                       and row["compressed_identity"] == part["compressed_identity"]
                       and type(row["chunk_index"]) is int and type(row["chunk_count"]) is int
                       and type(row["text_offset"]) is int
                       and row["chunk_index"] == i and row["chunk_count"] == count
                       and row["text_offset"] == i * T.CHUNK
                       and row["complete_zlib_EOF_and_byte_roundtrip"] is True,
                       "all twelve original chunk fields and exact stream order")
                text = row["encoded"]
                S.need(type(text) is str and 0 < len(text) <= T.CHUNK
                       and (i == count - 1 or len(text) == T.CHUNK)
                       and hashlib.sha256(text.encode("ascii")).hexdigest() == row["chunk_text_sha256"],
                       "entire ordered ASCII base64 chunk and exact chunk SHA256")
                encoded.append(text)
                chunk_count += 1
                encoded_count += len(text)
            encoded = "".join(encoded)
            S.need(len(encoded) == part["encoded_characters"], "all complete stream characters")
            compressed = base64.b64decode(encoded, validate=True)
            S.need(base64.b64encode(compressed).decode("ascii") == encoded
                   and S.identity(compressed) == part["compressed_identity"], "canonical full base64 and compressed SHA256")
            decoder = zlib.decompressobj()
            raw = decoder.decompress(compressed, T.RAW_PART + 1)
            S.need(len(raw) <= T.RAW_PART and decoder.eof and not decoder.unused_data
                   and not decoder.unconsumed_tail and decoder.flush() == b""
                   and S.identity(raw) == part["raw_identity"], "all decoded arbitrary bytes, SHA256 and exact zlib EOF")
            raw_count += len(raw)
            del compressed, encoded, raw
        line = stream.readline(65537)
        S.need(line == T.canonical(terminal) and stream.read(1) == b"", "entire prepared EOF and no trailing bytes")
        S.fd_equal(stream, state)
    S.need(S.physical(path) == state and chunk_count == terminal["complete_chunk_count"]
           and encoded_count == terminal["complete_encoded_characters"]
           and raw_count == terminal["complete_raw_part_bytes"]
           and index_encoded == terminal["index_encoded_characters"],
           "all complete prepared window counts and physical custody")
    return dict(complete_log=log_pin, physical=state, complete_chunk_count=chunk_count,
                complete_encoded_characters=encoded_count, complete_raw_part_bytes=raw_count,
                all_arbitrary_part_bytes_independently_decoded=True)

def deliver(R, D, S, T, contract, lock_raw, lock, source_raw, source_snapshot, args, output, handoff):
    S.need(not output.exists() and handoff.resolve(strict=True) == handoff, "fresh delivery and canonical prepared handoff")
    output.mkdir(parents=True)
    before_source = source_snapshot(R, lock, source_raw)
    before_official = current_artifact(R, D, S, contract, args, output, "before")
    manifest_raw, manifest, readbacks = full_handoff(D, S, contract, args, handoff)
    S.need(manifest["complete_source_lock"] == S.identity(lock_raw), "same full fixed source lock in prepare and delivery")
    context = manifest["source_context"]
    for key in ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
                "GITHUB_RUN_ATTEMPT", "GITHUB_WORKFLOW_REF"):
        S.need(context[key] == os.environ[key], "same actual prepare/delivery context: " + key)
    plan_raw, plan, _ = known_json(D, S, handoff / "complete-data-plan.json", args.plan_sha256, T.MAX_PLAN)
    collection_raw, collection, _ = known_json(D, S, handoff / "complete-window-collection.json",
                                               args.collection_sha256, T.MAX_PLAN)
    S.need(S.identity(plan_raw) == manifest["whole_data_plan"] == collection["whole_data_plan"]
           and S.identity(collection_raw) == manifest["whole_collection"]
           and plan["profile"] == collection["profile"] == contract["schema"]
           and plan["fixed_selection"] == contract["fixed_selection"]
           and plan["original_manifest"] == contract["original_archive_manifest"]
           and plan["original_ZIP"] == contract["zip"]
           and plan["complete_original_files"] == collection["complete_original_files"] == 1071
           and plan["complete_original_bytes"] == collection["complete_original_bytes"] == 231463063
           and collection["complete_all_original_part_count"] == 1301
           and plan["original16MiB_global_predicate_passed"] is False,
           "complete fixed plan, collection, original population and original refusal")
    windows = collection["complete_windows"]
    S.need(0 <= args.window < len(windows) == collection["window_count"] <= T.MAX_WINDOWS,
           "one exact complete prepared window")
    window = windows[args.window]
    S.need(window["window"] == args.window, "fixed window ordinal")
    index_raw, _ = S.read_small(handoff / window["index_path"], window["complete_index"], T.RAW_PART)
    index = D.parse_json(index_raw)
    S.need(index["whole_data_plan"] == S.identity(plan_raw) and index["window"] == args.window
           and index["window_count"] == len(windows)
           and index["complete_window"] == plan["complete_windows"][args.window]
           and index["complete_parts"] == [plan["complete_parts"][o]
               for o in index["complete_window"]["complete_part_ordinals"]]
           and index["complete_files"] == [{k: v for k, v in plan["complete_files"][o].items()
               if k != "complete_parts"} for o in index["complete_window"]["file_ordinals"]],
           "whole index exactly projects all complete original part and file records")
    log_path = handoff / window["log_path"]
    validated = validate_log(D, S, T, log_path, window["complete_log"], index_raw, index, window["complete_EOF"])
    after_official = current_artifact(R, D, S, contract, args, output, "after")
    S.need(before_official["fixed_binding"] == after_official["fixed_binding"],
           "same entire handoff artifact and fixed current-run fields after all reads")
    after_source = source_snapshot(R, lock, source_raw)
    S.need(before_source == after_source, "all complete delivery source bytes and physical fields unchanged")
    proof = dict(schema="heptatorch.main3908.original48.complete-streaming-delivery-proof.v1",
        window=args.window, complete_source_lock=S.identity(lock_raw),
        complete_sources_before=before_source, complete_sources_after=after_source,
        complete_actual_before_official=before_official, complete_actual_after_official=after_official,
        complete_handoff_manifest=S.identity(manifest_raw), complete_data_plan=S.identity(plan_raw),
        complete_window_collection=S.identity(collection_raw), complete_handoff_readbacks=readbacks,
        complete_window_index=window["complete_index"], complete_window_log=validated,
        every_arbitrary_part_independently_decoded=True, original_failure_reclassified=False,
        original16MiB_global_predicate_passed=False, original_ZIP_or_TAR_redecoded=False,
        whole_original_file_completion_requires_all_parts=True, actual_native_or_application_qualified=False)
    proof_raw = T.canonical(proof)
    S.need(len(proof_raw) <= T.RAW_PART, "one complete actual delivery proof within675k")
    records, proof_encoded = T.encode_records(S, D,
        "recovery/window-" + str(args.window).zfill(4) + "/complete-delivery.json",
        proof_raw, "complete-main3908-streaming-delivery-proof")
    complete_raw = validated["complete_raw_part_bytes"] + len(index_raw) + len(proof_raw)
    complete_references = index["complete_window"]["complete_file_bytes_referenced"] + len(index_raw) + len(proof_raw)
    complete_files = len(index["complete_files"]) + 2
    S.need(proof_encoded <= T.DELIVERY_ALLOCATION
           and proof_encoded + validated["complete_encoded_characters"] <= T.MAX_ENCODED
           and complete_raw <= T.MAX_SELECTED and complete_references <= T.MAX_SELECTED
           and complete_files <= T.MAX_FILES,
           "all actual metadata and original parts obey complete4MiB/64MiB/256-file caps")
    proof_pin, _ = S.write_bytes(output / "delivery.json", proof_raw)
    for record in records:
        print(T.canonical(record).decode("utf-8"), end="", flush=True)
    with log_path.open("rb") as stream:
        S.fd_equal(stream, validated["physical"])
        for block in iter(lambda: stream.read(65536), b""):
            S.write_all(sys.stdout.buffer, block)
            sys.stdout.buffer.flush()
        S.fd_equal(stream, validated["physical"])
    S.digest_file(log_path, window["complete_log"], T.MAX_WINDOW_LOG, validated["physical"])
    S.need(source_snapshot(R, lock, source_raw) == before_source, "complete source custody after full emission")
    terminal = dict(schema="heptatorch.main3908.original48.complete-streaming-delivery-EOF.v1",
        status="COMPLETE_FIXED1071_ORIGINAL_WINDOW_BYTES_DELIVERED",
        window=args.window, windows=len(windows), complete_delivery_proof=proof_pin,
        complete_data_plan=S.identity(plan_raw), complete_window_collection=S.identity(collection_raw),
        complete_prepared_log=window["complete_log"], complete_window_index=window["complete_index"],
        complete_encoded_characters_including_all_indices_and_proof=proof_encoded + validated["complete_encoded_characters"],
        complete_chunk_count=len(records) + validated["complete_chunk_count"],
        complete_raw_part_bytes=validated["complete_raw_part_bytes"],
        complete_raw_bytes_including_index_and_proof=complete_raw,
        complete_whole_file_reference_bytes_including_index_and_proof=complete_references,
        complete_files_including_index_and_proof=complete_files,
        original_failure_reclassified=False, original16MiB_global_predicate_passed=False,
        whole_original_file_completion_requires_all_parts=True,
        archived_code_executed=False, native_reexecuted=False, full_native_or_application_qualification=False)
    S.write_json(output / "delivery-result.json", terminal, T.MAX_STREAM)
    print(T.canonical(terminal).decode("utf-8"), end="", flush=True)
    return terminal
