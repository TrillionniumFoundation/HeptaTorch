"""Read all current c8fd canonical110 source/object bytes and decode all64 machine frames.

The original full machine algorithms remain byte-for-byte unchanged. The
current source relationship and genuine supervised original65 H records are
verified in full; no previous source, native or numerical qualification transfers.
"""
import ast
import hashlib
import json
import os
import resource
from pathlib import Path
import stat
import struct
import sys
import time
import traceback
import types
import zlib


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def ident(row):
    return {key: row[key] for key in ("bytes", "sha256")}


def unique(rows):
    value = {}
    for key, item in rows:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


WATCH = {}


def read(row):
    path = Path(row["path"])
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "ordinary absolute pinned path")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "regular single-link pinned input")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) == getattr(current, key)
             for key in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "complete input stable during read")
    need(pin(raw) == ident(row), "complete input identity: " + str(path))
    need(str(path) not in WATCH or ident(WATCH[str(path)]) == ident(row),
         "one identity for each physical input")
    WATCH[str(path)] = dict(row)
    return raw


def put(name, raw):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete durable output")
    return {"path": str(path), **pin(raw)}


def module(name, row, expected):
    raw = read(row)
    need(pin(raw) == expected, "unchanged original verification module")
    ast.parse(raw)
    value = types.ModuleType(name)
    value.__file__ = row["path"]
    sys.modules[name] = value
    exec(compile(raw, row["path"], "exec"), value.__dict__)
    return value


def audit(event, args):
    if (event == "subprocess.Popen" or event in ("os.system", "os.fork", "os.forkpty")
            or event.startswith(("socket.connect", "os.exec", "os.spawn"))):
        raise AssertionError("machine readback must not execute a child or network operation")


def tool_json(raw):
    value = parse(raw)
    if "content" in value:
        need(not value.get("isError", False), "successful archived tool response")
        texts = [item["text"] for item in value["content"] if item["type"] == "text"]
        need(len(texts) == 1, "one archived structured response")
        return parse(texts[0])
    return value


def verify_controller_adaptation(Q):
    original = read(Q["original_readback_controller"])
    need(pin(original) == {"bytes": 23945, "sha256": "cf6b0139ea8f580d8bb89c0cc4e7ff05f4c953ee9bd64fa7923ea81ae4dffc06"},
         "exact original complete machine reader used as source, without inheriting its native qualification")
    actual = read(Q["readback_controller"])
    need(actual == sys.orig_argv[-1].encode(), "whole executed adapted reader bytes")
    change = parse(read(Q["controller_adaptation"]))
    need(change["schema"] == "r54.c8fd.machine-reader-whole-reversible-adaptation.v1"
         and change["before"] == pin(original) and change["after"] == pin(actual),
         "complete original and adapted controller identities")
    forward = original
    for item in change["replacements"]:
        before, after = item["before_utf8"].encode(), item["after_utf8"].encode()
        need(before and after and before != after and forward.count(before) == 1,
             "one exact complete forward adapter replacement")
        forward = forward.replace(before, after, 1)
    need(forward == actual, "all adapted controller bytes reconstructed")
    reverse = actual
    for item in reversed(change["replacements"]):
        before, after = item["before_utf8"].encode(), item["after_utf8"].encode()
        need(reverse.count(after) == 1, "one exact complete inverse adapter replacement")
        reverse = reverse.replace(after, before, 1)
    need(reverse == original, "every original controller byte recovered")
    preserved = []
    for item in change["preserved_blocks"]:
        start, end = item["start_utf8"].encode(), item["end_utf8"].encode()
        def block(raw):
            need(raw.count(start) == 1 and raw.count(end) == 1, "unique complete core boundaries")
            left, right = raw.index(start), raw.index(end)
            need(left < right, "ordered complete core boundaries")
            return raw[left:right]
        before, after = block(original), block(actual)
        need(before == after and pin(before) == item["identity"], "whole machine core block unchanged")
        preserved.append({"name": item["name"], **pin(before)})
    need(len(preserved) == 4, "all four original computational core blocks retained")
    return {"status": "PASS_EXACT_CONTROLLER_ADAPTATION_AND_INVERSE",
            "before": pin(original), "after": pin(actual), "preserved_blocks": preserved,
            "replacement_count": len(change["replacements"]),
            "native_qualification_inherited": False}


def complete_zlib(row):
    packed = read(row["compressed"])
    limit = row["decoded"]["bytes"]
    need(type(limit) is int and 0 <= limit <= 134217728, "bounded complete source inverse/proof")
    decoder = zlib.decompressobj()
    raw = decoder.decompress(packed, limit + 1)
    need(len(raw) <= limit and not decoder.unconsumed_tail, "bounded complete zlib output")
    raw += decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and pin(raw) == row["decoded"], "single complete exact zlib stream")
    return raw


def verify_h_cold(Q, CR, J, I, M):
    need(CR["schema"] == "r54.c8fd.canonical110.supervised-original65-diagnostic-build.v1"
         and CR["status"] == "PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"
         and CR["error"] is None, "successful current combined47 original65 diagnostic record")
    need(ident(Q["native"]) == {"bytes": 16773120, "sha256": "a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"}
         and ident(Q["source_index"]) == {"bytes": 41463, "sha256": "e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672"},
         "only the actual new combined47 native and frozen110 source are admitted to this diagnostic reader")
    need(CR["source_index"] == Q["source_index"] and CR["build"] == Q["build"]
         and CR["native"] == Q["native"] and CR["product_readback"] == Q["product_readback"]
         and CR["composition"] == Q["composition"] == I["composition"],
         "current source, build, product, composition and native bindings")
    need(CR["native_execution"] is False and CR["torch_execution"] is False
         and CR["whole_machine_readback"] is False and CR["full_SOURCE_admission"] is None
         and CR["qualification"] is None, "cold build claims no prior native or numerical qualification")
    for key in ("all110_source_pins_verified", "all14_limits_unchanged", "all28_clients_bound",
                "all64_original_source_checks", "all65_children_completed", "all65_products_fully_read"):
        need(CR[key] is True, "complete original cold property: " + key)
    need(CR["changed_client_files"] == 0 and CR["unchanged_client_files"] == 28
         and CR["all64_imported_call_occurrences"] == 26478, "exact combined47 cold population")
    execution = Q["cold_execution"]
    controller = read(execution["controller"])
    need(pin(controller) == {"bytes": 16558, "sha256": "7c15a02bf859dcadec9a8fb93cb40aca2f3fd9e985e4d4a4271f37e2ed5457ce"},
         "complete reviewed original65 cold controller")
    request_raw = read(Q["cold_request"])
    request = parse(request_raw)
    launch = tool_json(read(execution["launch"]))
    started = tool_json(read(execution["start"]))
    status = tool_json(read(execution["status"]))
    streams = tool_json(read(execution["streams"]))
    job = started["job"]
    job_id = job["id"]
    expected_launch = {
        "host": "ai395", "executable": "/usr/bin/python3",
        "args": ["-I", "-S", "-B", execution["controller"]["path"]],
        "cwd": str(Path(execution["controller"]["path"]).parent.parent), "env": {},
        "stdin": request_raw.decode(), "timeout_seconds": 600,
        "memory_max_bytes": 4294967296, "nice": 0,
        "idempotency_key": "r54-c8fd-canonical110-supervised-original65-v2"}
    need(launch == expected_launch, "entire exact H cold launch, limits and original request bytes")
    need(started["audit_recorded"] is True and started["reused"] is False
         and started["local_record_pending"] is False
         and type(execution["job_id"]) is str and job_id == execution["job_id"], "one actual original cold job, without restart")
    for key in ("host", "executable", "args", "cwd", "idempotency_key"):
        need(job[key] == launch[key], "H original job launch binding: " + key)
    need(job["env_keys"] == [] and job["execution_mode"] == "operator"
         and job["launch_error"] is None and job["launch_state"] == "launched"
         and started["launch"]["backend"] == "systemd" and started["launch"]["ok"] is True
         and job["unit"] == started["launch"]["unit"] == "hepta-runtime-job-" + job_id,
         "complete recorded H launch and durable unit identity")
    need(status["job_id"] == streams["job_id"] == job_id
         and status["state"] == "succeeded" and type(status["exit_code"]) is int and status["exit_code"] == 0
         and status["audit_recorded"] is True and streams["audit_recorded"] is True
         and status["timed_out"] is False and status["cancelled"] is False
         and status["automatic_retry"] is False and status["output_complete"] is True
         and status["output_durable"] is True and status["terminal_publication_confirmed"] is True,
         "authoritative complete actual H cold terminal")
    need(0 <= status["at_unix_ms"] - job["created_unix_ms"] <= 600000,
         "observed actual cold job completed within the unchanged 600-second limit")
    complete_streams = {}
    for name in ("stdout", "stderr"):
        stream = streams[name]
        raw = bytes.fromhex(stream["bytes_hex"])
        need(raw.decode() == stream["text"] and stream["offset"] == 0
             and stream["next_offset"] == stream["size"] == len(raw) and stream["eof"] is True,
             "complete exact archived cold stream: " + name)
        need(status["log_synced"][name] is True and status["log_truncated"][name] is False
             and status["log_errors"][name] is None
             and status["log_bytes"][name]["seen"] == status["log_bytes"][name]["stored"] == len(raw),
             "whole durable H log counters: " + name)
        complete_streams[name] = raw
    need(complete_streams["stderr"] == b"", "whole cold stderr empty")
    lines = [parse(line) for line in complete_streams["stdout"].splitlines()]
    need(len(lines) == 2, "whole original builder and cold-controller terminal lines")
    original_stdout, finish = lines
    need(original_stdout == {key: J[key] for key in
         ("status", "source_sha256", "functions", "units_planned", "native_sha256", "runtime_qualified")},
         "whole original builder stdout matches original build")
    need(finish == {"status": CR["status"], "report": Q["cold_report"], "native": Q["native"],
                    "error": None, "elapsed_seconds": CR["elapsed_seconds"]}
         and type(CR["elapsed_seconds"]) in (int, float) and 0 <= CR["elapsed_seconds"] <= 600,
         "whole cold-controller stdout binds exact actual report and native")
    need(request["schema"] == "r54.c8fd.canonical110.supervised-original65-request.v1"
         and request["ready"] is True and request["controller"] == execution["controller"]
         and request["resource"] == {"timeout_seconds": 600, "memory_max_bytes": 4294967296}
         and request["source_index"] == Q["source_index"]
         and request["origin_index"] == I["original_index"]
         and request["original_source_index"] == I["parent_index"]
         and request["complete_input_readback"] == I["composition"]
         and request["limits"] == Q["limits"] == M.LIMITS
         and request["compiler"] == Q["compiler"] and request["linker"] == Q["linker"]
         and request["output"] == str(Path(Q["build"]["path"]).parent.parent),
         "entire original request bound to this physical110 and original toolchain")
    need(request["full_SOURCE_admission"] is None and request["qualification"] is None,
         "cold request is diagnostic only")
    product = parse(read(Q["product_readback"]))
    need(product["native"] == Q["native"] and product["all65_original_records"] == J["processes"]
         and product["children"] == CR["children"] and len(product["units"]) == 64
         and len(CR["children"]) == 65, "all original65 observed child and product records")
    cold = Path(Q["build"]["path"]).parent
    children = []
    for index, process in enumerate(J["processes"]):
        tool = str(cold / "toolchain" / ("stack-module-compiler" if index < 64 else "stack-linker-session"))
        expected_child = {"executable": tool, "argv": [tool], "cwd": str(cold), "env": {"PATH": ""}}
        need(CR["children"][index] == expected_child, "entire observed original child argv/cwd/env")
        need(process["started"] is True and type(process["exit_code"]) is int and process["exit_code"] == 0
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True
             and not process.get("timed_out", False) and process["stderr_bytes"] == 0,
             "all original65 complete successful process records")
        children.append(expected_child)
        if index < 64:
            row, unit = product["units"][index], J["units"][index]
            need(row["name"] == unit["name"] == process["name"]
                 and row["source"] == {"bytes": process["input_bytes"], "sha256": process["input_sha256"]}
                 and row["object"] == {"bytes": unit["object_bytes"], "sha256": unit["object_sha256"]}
                 == {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]}
                 and row["stderr"] == {"bytes": process["stderr_bytes"], "sha256": process["stderr_sha256"]},
                 "complete original65 product record pairing")
    need(product["link_payload"] == {"bytes": J["processes"][-1]["input_bytes"],
         "sha256": J["processes"][-1]["input_sha256"]}, "complete original link payload binding")
    need(pin(request_raw) == {"bytes": 7210, "sha256": "e0853ce05281285bee6d7e4a3ff5dd241f44c88645d82b195c61918c8887a120"},
         "whole current supervised65 request retained without data substitution")
    need(CR["current_endpoint"] == {"source_index": Q["source_index"],
         "original_index": request["origin_index"], "member_path_map": request["member_path_map"]}
         and CR["current_counts"] == Q["expected_source_counts"] == request["expected_source_counts"]
         and CR["original_candidate_index"] == request["original_source_index"]
         and CR["source_binding"] == request["source_binding"],
         "all current canonical110 authority endpoints and counts")
    adaptation = parse(read(request["controller_adaptation"]))
    original = read(request["original_controller"])
    need(pin(original) == {"bytes": 19396, "sha256": "fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"}
         and adaptation["before"] == pin(original) and adaptation["after"] == pin(controller)
         and len(adaptation["edits"]) == 13, "entire original supervised65 and thirteen exact adaptations")
    transformed = original
    for edit in adaptation["edits"]:
        before, after = edit["before_utf8"].encode(), edit["after_utf8"].encode()
        need(transformed.count(before) == 1 and pin(transformed) == edit["input"], "whole supervised65 adaptation input")
        transformed = transformed.replace(before, after, 1)
        need(pin(transformed) == edit["output"], "whole supervised65 adaptation output")
    need(transformed == controller, "complete supervised65 forward reconstruction")
    for edit in reversed(adaptation["edits"]):
        before, after = edit["before_utf8"].encode(), edit["after_utf8"].encode()
        need(transformed.count(after) == 1 and pin(transformed) == edit["output"], "whole supervised65 inverse input")
        transformed = transformed.replace(after, before, 1)
        need(pin(transformed) == edit["input"], "whole supervised65 inverse output")
    need(transformed == original, "every original supervised65 controller byte recovered")
    for preserved in adaptation["preserved_blocks"]:
        block = preserved["whole_utf8"].encode()
        need(original.count(block) == controller.count(block) == 1 and pin(block) == preserved["identity"],
             "whole original read/audit/build/product algorithm retained")
    need(len(adaptation["preserved_blocks"]) == 3, "all three complete supervised65 computational blocks")
    SB = module("_current_canonical110_source_binding", request["source_binding"],
                {"bytes": 25720, "sha256": "9f0d21d07b5bee403aca41de0d3fe131f5036a71b93ce765b213955c86796223"})
    helper = read(request["source_binding"])
    helper_change = adaptation["source_binding_derivation"]
    helper_before = helper_change["original_utf8"].encode()
    need(pin(helper_before) == helper_change["before"] ==
         {"bytes": 17744, "sha256": "8f04dc5a57905660972ae334efd666e0aa8fefb867987cff9e2dff2e75533dee"}
         and pin(helper) == helper_change["after"] and helper[:len(helper_before)] == helper_before,
         "entire unchanged source-relation predicates and explicit appended byte codec")
    rebuilt_helper = helper_before
    for edit in helper_change["edits"]:
        before, after = edit["before_utf8"].encode(), edit["after_utf8"].encode()
        need(rebuilt_helper.count(before) == 1 and pin(rebuilt_helper) == edit["input"], "helper full forward input")
        rebuilt_helper = rebuilt_helper.replace(before, after, 1)
        need(pin(rebuilt_helper) == edit["output"], "helper full forward output")
    need(rebuilt_helper == helper and len(helper_change["edits"]) == 1, "full helper forward reconstruction")
    for edit in reversed(helper_change["edits"]):
        before, after = edit["before_utf8"].encode(), edit["after_utf8"].encode()
        need(rebuilt_helper.count(after) == 1, "helper full inverse uniqueness")
        rebuilt_helper = rebuilt_helper.replace(after, before, 1)
    need(rebuilt_helper == helper_before, "full source helper inverse")
    need(SB.evidence_codec_controls() == CR["evidence_encoding_controls"]
         and CR["source_relation_encoding"] == SB.EVIDENCE_SCHEMA,
         "all four positive and twelve rejection transport controls retained")
    prepared = SB.verify(read, request)
    need(prepared["index"] == I and prepared["input_readback"] == parse(read(Q["composition"])),
         "all sixteen canonical fields and complete input-readback bound")
    current_source_root = Path(I["source82"]["tools/current_runtime/source/manifest.json"]["path"]).parent
    def source_bind(path, expected):
        name = "tools/current_runtime/source/" + Path(path).relative_to(current_source_root).as_posix()
        raw = prepared["groups"]["source82"][name]
        need(pin(raw)["sha256"] == expected, "complete current manifest body binding")
        return raw
    checked_runtime, checked_units, checked_summary = M.check_sources(prepared["manifest"], current_source_root, source_bind)
    need(all(J[key] == value for key, value in checked_summary.items()), "whole supervised build source and ABI summary")
    source_relation = SB.parsed_relation(M, prepared, checked_runtime, checked_units, checked_summary)
    packed_value = SB._evidence_pack(source_relation)
    need(SB._evidence_same(source_relation, SB._evidence_unpack(packed_value)),
         "all source proof types, keys, order and arbitrary byte/int leaves roundtrip")
    typed_envelope = {"schema": SB.EVIDENCE_SCHEMA, "value": packed_value,
                      "complete_type_census": SB._evidence_census(source_relation)}
    compact_encoder = json.JSONEncoder(sort_keys=True, separators=(",", ":"), allow_nan=False)
    compact_raw = b"".join(fragment.encode("utf-8") for fragment in compact_encoder.iterencode(typed_envelope))
    compact_binding = Q["source_relation_compaction"]
    need(compact_binding["original"] == CR["complete_source_relation"],
         "original full176MiB source proof remains explicitly bound")
    archived_source_raw = complete_zlib(compact_binding["artifact"])
    need(compact_raw == archived_source_raw, "entire current-source typed object equals compact artifact bytes")
    pretty_encoder = json.JSONEncoder(sort_keys=True, indent=2, allow_nan=False)
    pretty_hash = hashlib.sha256()
    pretty_count = 0
    pretty_adler = 1
    for fragment in pretty_encoder.iterencode(typed_envelope):
        raw_fragment = fragment.encode("utf-8")
        for offset in range(0, len(raw_fragment), 65536):
            chunk = raw_fragment[offset:offset + 65536]
            pretty_count += len(chunk)
            pretty_hash.update(chunk)
            pretty_adler = zlib.adler32(chunk, pretty_adler)
    pretty_count += 1
    pretty_hash.update(b"\n")
    pretty_adler = zlib.adler32(b"\n", pretty_adler)
    need({"bytes": pretty_count, "sha256": pretty_hash.hexdigest()} == CR["complete_source_relation"]["decoded"],
         "entire original indent2 source proof reconstructed and hashed without expanding a document past128MiB")
    original_packed = read(CR["complete_source_relation"]["compressed"])
    need(len(original_packed) >= 6 and original_packed[0] & 15 == 8
         and original_packed[0] >> 4 <= 7 and not original_packed[1] & 32
         and int.from_bytes(original_packed[:2], "big") % 31 == 0
         and int.from_bytes(original_packed[-4:], "big") == pretty_adler,
         "entire original compressed bytes and zlib checksum bind the reconstructed pretty source proof")
    compact_report = parse(read(compact_binding["report"]))
    compact_request_raw = read(compact_binding["request"])
    need(pin(compact_request_raw) == {"bytes": 1436, "sha256": "0110d6e216928f99bb0b031e3721051dd915f9764fd27d6c628c555826a6e0cf"},
         "entire frozen source-proof conversion request")
    compact_request = parse(compact_request_raw)
    need(pin(read(compact_binding["controller"])) ==
         {"bytes": 9597, "sha256": "d9420d1fa71184a750af925a8250d896a9d73fd66c20ae8dc01c45231172dec1"}
         and compact_request["controller"] == compact_binding["controller"]
         and compact_request["cold_report"] == Q["cold_report"]
         and compact_request["source_relation"] == CR["complete_source_relation"]
         and compact_request["resource"] == {"cpu_seconds": 15, "wall_alarm_seconds": 30,
              "outer_timeout_seconds": 35, "memory_max_bytes": 536870912},
         "reviewed bounded conversion of the unchanged original proof")
    need(compact_report["status"] == "PASS_COMPLETE_JSON_WHITESPACE_COMPACTION_ONLY"
         and compact_report["error"] is None and compact_report["original_source_relation"] == CR["complete_source_relation"]
         and compact_report["compact_source_relation"] == compact_binding["artifact"]
         and compact_report["original_cold_report"] == Q["cold_report"]
         and compact_report["original_controller"] == compact_binding["controller"]
         and compact_report["resource"] == compact_request["resource"],
         "actual complete converter endpoints")
    complete_relation = compact_report["complete_relation"]
    need(complete_relation["original_decoded"] == CR["complete_source_relation"]["decoded"]
         and complete_relation["compact_decoded"] == pin(compact_raw)
         and complete_relation["removed_json_whitespace_bytes"] == pretty_count - len(compact_raw)
         and complete_relation["original_consumer_MAX_DECODED"] == 134217728
         and complete_relation["whole_original_UTF8_checked"] is True
         and complete_relation["all_nonwhitespace_token_and_string_bytes_retained"] is True
         and complete_relation["numeric_lexemes_not_converted"] is True,
         "actual original stream transformation agrees with every independently regenerated source byte")
    need(len(compact_report["controls"]["positive"]) == 4 and len(compact_report["controls"]["negative"]) == 12
         and compact_report["controls"]["chunked_cases"] == 20
         and all(v["rejected"] is True for v in compact_report["controls"]["negative"]),
         "complete fixed conversion control population")
    need(compact_report["all_original_176246585_bytes_processed"] is True
         and compact_report["original128MiB_consumer_limit_unchanged"] is True
         and compact_report["only_whitespace_removed"] is True
         and compact_report["source_fields_removed"] is False
         and compact_report["source_fields_reordered"] is False
         and compact_report["source_values_or_types_normalized"] is False
         and compact_report["original_artifact_retained"] is True
         and compact_report["native_execution"] is False
         and compact_report["SOURCE_admission"] is None and compact_report["machine_qualification"] is None,
         "pure complete same-value transport preserves every original gate and scope")
    compact_launch = tool_json(read(compact_binding["launch"]))
    compact_start = tool_json(read(compact_binding["start"]))
    compact_status = tool_json(read(compact_binding["status"]))
    compact_streams_record = tool_json(read(compact_binding["streams"]))
    need(compact_launch == {"host": "ai395", "executable": "/usr/bin/python3",
         "args": ["-I", "-S", "-B", compact_binding["controller"]["path"]],
         "cwd": str(Path(compact_binding["controller"]["path"]).parent.parent), "env": {},
         "stdin": compact_request_raw.decode(), "timeout_seconds": 35,
         "memory_max_bytes": 536870912, "nice": 19,
         "idempotency_key": "r54-c8fd-source-proof-compact-complete-v1"},
         "entire exact pure conversion launch")
    compact_job = compact_start["job"]
    compact_id = compact_job["id"]
    need(compact_id == compact_binding["job_id"] and compact_start["audit_recorded"] is True
         and compact_start["reused"] is False and compact_start["local_record_pending"] is False
         and compact_job["env_keys"] == [] and compact_job["execution_mode"] == "operator"
         and compact_job["launch_error"] is None and compact_job["launch_state"] == "launched"
         and compact_start["launch"]["ok"] is True and compact_start["launch"]["backend"] == "systemd"
         and compact_job["unit"] == compact_start["launch"]["unit"] == "hepta-runtime-job-" + compact_id,
         "one actually observed pure conversion process")
    for key in ("host", "executable", "args", "cwd", "idempotency_key"):
        need(compact_job[key] == compact_launch[key], "actual compact launch field " + key)
    need(compact_status["job_id"] == compact_streams_record["job_id"] == compact_id
         and compact_status["state"] == "succeeded" and type(compact_status["exit_code"]) is int
         and compact_status["exit_code"] == 0 and compact_status["timed_out"] is False
         and compact_status["cancelled"] is False and compact_status["automatic_retry"] is False
         and compact_status["output_complete"] is True and compact_status["output_durable"] is True
         and compact_status["terminal_publication_confirmed"] is True
         and compact_status["audit_recorded"] is True and compact_streams_record["audit_recorded"] is True,
         "complete actual converter terminal and durable output")
    compact_streams = {}
    for name in ("stdout", "stderr"):
        stream = compact_streams_record[name]
        body = bytes.fromhex(stream["bytes_hex"])
        need(body.decode() == stream["text"] and stream["offset"] == 0
             and stream["next_offset"] == stream["size"] == len(body) and stream["eof"] is True
             and compact_status["log_synced"][name] is True and compact_status["log_truncated"][name] is False
             and compact_status["log_errors"][name] is None
             and compact_status["log_bytes"][name]["seen"] == compact_status["log_bytes"][name]["stored"] == len(body),
             "whole actual converter stream " + name)
        compact_streams[name] = body
    need(compact_streams["stderr"] == b"" and parse(compact_streams["stdout"]) ==
         {"status": compact_report["status"], "report": compact_binding["report"],
          "compact_source_relation": compact_binding["artifact"], "error": None}
         and 0 <= compact_report["elapsed_seconds"] <= 30,
         "entire genuine converter result and unchanged original time budget")
    for row in compact_report["watched_inputs"].values():
        read(row)
    need(CR["original65_child_argv_cwd_env_runtime_observed"] is True
         and CR["new_native_reproduces_both_independent_colds"] is True,
         "actual original65 runtime observations and two independent prior-image matches")
    source_inverse = {"complete_source_relation": CR["complete_source_relation"],
                      "source_binding": request["source_binding"],
                      "all110_current_prior_and_original_bytes_checked": True,
                      "all4470_functions_and_all64_unit_relations_recomputed": True,
                      "all65_changed_and9_added_function_rows_recomputed": True,
                      "all8_changed_and20_unchanged_client_bytes_checked": True,
                      "complete_typed_proof_bytes_equal": True,
                      "compact_source_relation": compact_binding["artifact"],
                      "actual_whitespace_conversion_report": compact_binding["report"],
                      "actual_whitespace_conversion_job": compact_id,
                      "original_pretty_decoded_complete_reconstruction": CR["complete_source_relation"]["decoded"],
                      "original_full_compressed_artifact_retained_in_WATCH": True,
                      "original128MiB_decoder_limit_unchanged": True}
    del prepared, checked_runtime, checked_units, source_relation, archived_source_raw
    del packed_value, typed_envelope, compact_raw, original_packed
    q = request
    O = Path(request["output"])
    nb = read(Q["native"])
    native = Q["native"]
    objects = [read({"path": str(cold / (row["name"] + ".o")), "bytes": row["object_bytes"],
                    "sha256": row["object_sha256"]}) for row in J["units"]]
    link = read({"path": str(cold / "link.request.bin"), "bytes": J["processes"][-1]["input_bytes"],
                 "sha256": J["processes"][-1]["input_sha256"]})
    def relative(name):
        path = Path(name)
        need(str(path) == name and not path.is_absolute() and ".." not in path.parts, "ordinary exact prior cold member")
        return path
    recorded_relations=[]
    assert len(q["recorded_cold"])==2
    for recorded in q["recorded_cold"]:
     old_build_raw=read(recorded["build"]);old_build=parse(old_build_raw);old_process=parse(read(recorded["process"]));old_custody=parse(read(recorded["custody"]))
     old_root=Path(recorded["build"]["path"]).parent;old_output=old_root.parent
     assert old_build["status"]=="PASS_NATIVE_BUILD_ONLY"and old_build["all_inputs_unchanged"]is True and old_build["objects_reused"]is False and old_build["limits"]==q["limits"]
     assert old_build["units_planned"]==64 and len(old_build["units"])==64 and len(old_build["processes"])==65 and old_build["units"]==J["units"]and old_build["stack"]==J["stack"]
     assert old_process["schema"]=="heptatorch.unified-r54.exact-cold.v1"and old_process["status"]=="PASS_MODULE80_R54_ORIGINAL_COLD_ONLY"
     assert old_process["build"]==pin(old_build_raw)and old_process["source_index"]=={k:q["original_source_index"][k]for k in("bytes","sha256")}
     assert old_process["all65_complete"]is True and old_process["all_inputs_unchanged"]is True and old_process["objects_reused"]is False and old_process["native_executed"]is False
     assert old_process["inputs_before"]==old_process["inputs_after"]and len(old_process["inputs_before"])==115 and len(old_build["inputs"])==70
     assert old_process["original_tool_wall_seconds"]==120 and old_process["controller_wall_seconds"]==900 and old_process["outer_timeout_seconds"]==1100 and old_process["outer_memory_max_bytes"]==4294967296
     assert old_process["exit_code"]==0 and old_process["timed_out"]is False and old_process["stdout_EOF"]is True and old_process["stderr_EOF"]is True
     for path,value in old_process["inputs_before"].items():read(dict(path=path,**value))
     for path,value in old_build["inputs"].items():read(dict(path=path,**value))
     assert old_custody["all_inputs_unchanged"]is True and old_custody["objects_reused"]is False and old_custody["native_executed"]is False and old_custody["source_index"]==old_process["source_index"]and len(old_custody["files"])==205
     for name,value in old_custody["files"].items():read(dict(path=str(old_output/relative(name)),**value))
     assert old_custody["files"]["native/build.json"]==pin(old_build_raw)and old_custody["files"]["COLD_PROCESS.json"]=={k:recorded["process"][k]for k in("bytes","sha256")}
     assert old_custody["files"]["native/heptatorch"]==q["expected_native"]==old_process["native"]=={k:recorded["native"][k]for k in("bytes","sha256")}
     old_native=read(recorded["native"]);assert old_native==nb
     pairs=[]
     for number,(old_unit,new_unit,old_tool,new_tool)in enumerate(zip(old_build["units"],J["units"],old_build["processes"][:64],J["processes"][:64])):
      assert old_unit==new_unit and old_tool["name"]==new_tool["name"]==old_unit["name"]
      assert old_tool["started"]is True and old_tool["exit_code"]==0 and old_tool["stdout_EOF"]is True and old_tool["stderr_EOF"]is True and not old_tool.get("timed_out",False)and old_tool["stderr_bytes"]==0
      assert {k:old_tool[k]for k in("input_bytes","input_sha256","stdout_bytes","stdout_sha256","stderr_bytes","stderr_sha256")}=={k:new_tool[k]for k in("input_bytes","input_sha256","stdout_bytes","stdout_sha256","stderr_bytes","stderr_sha256")}
      old_object=dict(path=str(old_root/(old_unit["name"]+".o")),bytes=old_unit["object_bytes"],sha256=old_unit["object_sha256"])
      assert read(old_object)==objects[number];pairs.append(dict(name=old_unit["name"],previous_object=old_object,new_object=dict(path=str(O/"cold"/(old_unit["name"]+".o")),**pin(objects[number])),whole_bytes_equal=True))
     old_link=old_build["processes"][-1];assert old_link["name"]=="link"and old_link["started"]is True and old_link["exit_code"]==0 and old_link["stdout_EOF"]is True and old_link["stderr_EOF"]is True and not old_link.get("timed_out",False)and old_link["stderr_bytes"]==0
     assert read(dict(path=str(old_root/"link.request.bin"),bytes=old_link["input_bytes"],sha256=old_link["input_sha256"]))==link
     assert old_link["stdout_bytes"]==len(nb)and old_link["stdout_sha256"]==pin(nb)["sha256"]
     recorded_relations.append(dict(original_build=recorded["build"],original_process=recorded["process"],original_custody=recorded["custody"],original_native=recorded["native"],new_native=native,whole_native_bytes_equal=True,all64_object_bytes_equal=True,complete64_object_pairs=pairs,all65_recorded_terminals_checked=True,all70_original_build_inputs_read=True,all115_before_after_inputs_read=True,all205_custody_members_read=True,whole_link_request_bytes_equal=True,previous_child_environment_observations_invented=False))
    assert q["recorded_cold"][0]["build"]["path"]!=q["recorded_cold"][1]["build"]["path"]
    recorded_raw = read(CR["previous_cold_full_byte_relation"])
    need(recorded_raw == encode(recorded_relations), "complete two prior cold/native/object/input relationships freshly recomputed")
    for row in CR["watched_inputs"].values():
        read(row)
    return {"status": "PASS_ACTUAL_H_ORIGINAL65_COMPLETE_RECORDS_AND_SOURCE110_INVERSE",
            "job_id": job_id, "actual_exit_code": 0, "elapsed_seconds": CR["elapsed_seconds"],
            "controller": execution["controller"], "launch": execution["launch"],
            "complete_stdout": pin(complete_streams["stdout"]), "complete_stderr": pin(complete_streams["stderr"]),
            "all_original65_process_records_present": True,
            "original65_child_argv_cwd_env_basis": "actual_cold_controller_subprocess_audit_and_pinned_builder_source",
            "original65_child_argv_cwd_env_runtime_observed": True,
            "all110_current_inputs_bound": True, "all110_parent_and_current_bytes_read": True,
            "changed_files": 67, "unchanged_files": 43, "changed_client_files": 8,
            "unchanged_client_files": 20, "full_source_inverse": source_inverse,
            "current_canonical_endpoint": CR["current_endpoint"],
            "original_candidate_client_comparison": {"changed": 0, "unchanged": 28,
                "basis": CR["client_comparison_basis"]},
            "complete_previous_cold_relation": CR["previous_cold_full_byte_relation"],
            "previous_cold_environment_observations_invented": False,
            "resource_profile": {"kind": "H_DURABLE_ORIGINAL65_REQUEST_AND_TERMINAL",
                "requested_memory_max_bytes": 4294967296, "requested_wall_limit_seconds": 600,
                "actual_cold_elapsed_seconds": CR["elapsed_seconds"],
                "actual_job_elapsed_ms": status["at_unix_ms"] - job["created_unix_ms"],
                "child_getrlimit_observed": False, "cgroup_limit_runtime_observed": False,
                "cgroup_qualification": None},
            "full_SOURCE_admission": None, "numerical_qualification": None}

need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
     and not sys.flags.optimize, "isolated interpreter with assertions enabled")
request_raw = sys.stdin.buffer.read()
Q = parse(request_raw)
need(Q["execution"]["environment"] == {"LC_ALL": "C", "PATH": ""}
     and Q["execution"]["wall_limit_seconds"] == 600, "fixed bounded reader profile")
resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
resource.setrlimit(resource.RLIMIT_CPU, (600, 600))
os.environ.clear()
os.environ.update(Q["execution"]["environment"])
OUT = Path(Q["output"])
need(OUT.is_absolute() and not any(p.is_symlink() for p in (OUT, *OUT.parents)),
     "ordinary output path")
OUT.mkdir(parents=True, exist_ok=False)
put("REQUEST.raw.json", request_raw)
put("CONTROLLER.py", sys.orig_argv[-1].encode())
sys.addaudithook(audit)
started = time.monotonic()
cpu = time.process_time()
R = {"schema": "r54.c8fd.h-original65-all64-diagnostic-machine-readback.v1",
     "status": "STARTED", "units_decoded": 0, "compiler_executed": False,
     "linker_executed": False, "native_executed": False, "torch_executed": False,
     "full_SOURCE_admission": None, "numerical_qualification": None}
try:
    need(Q["schema"] == "r54.c8fd.h-original65-all64-diagnostic-machine-request.v1",
         "explicit integrated diagnostic machine scope")
    need(read(Q["readback_controller"]) == sys.orig_argv[-1].encode(), "actual executed reader source pinned")
    R["controller_adaptation"] = verify_controller_adaptation(Q)
    put("CONTROLLER_ADAPTATION_RECHECK.json", encode(R["controller_adaptation"]))
    I = parse(read(Q["source_index"]))
    expected_counts = Q["expected_source_counts"]
    need(set(expected_counts) == {"functions", "blocks", "instructions", "external_calls", "unit_count"}
         and all(type(value) is int and value > 0 for value in expected_counts.values())
         and expected_counts["unit_count"] == 64, "explicit whole expected source population")
    for key, value in expected_counts.items():
        if key in I:
            need(I[key] == value, "source index count agrees with explicit request: " + key)
        if "counts" in I and key in I["counts"]:
            need(I["counts"][key] == value, "nested source count agrees with explicit request: " + key)
    groups = {}
    for group, count in (("source82", 82), ("client14", 14), ("canonical_client14", 14)):
        need(len(I[group]) == count, "complete physical source/client population")
        groups[group] = {name: read(row) for name, row in I[group].items()}
        root = Path(next(iter(I[group].values()))["path"])
        first = next(iter(I[group]))
        for part in Path(first).parts:
            root = root.parent
        found = set()
        for path in root.rglob("*"):
            need(not path.is_symlink(), "no symlink in source/client tree")
            if path.is_file():
                need(stat.S_ISREG(path.lstat().st_mode), "ordinary physical member")
                found.add(path.relative_to(root).as_posix())
        need(found == set(I[group]), "exact source/client tree membership")
    need(sum(map(len, groups.values())) == 110, "all110 complete physical input files")
    M = module("_channels_original_builder", I["source82"]["tools/current_runtime/build.py"],
               {"bytes": 18797, "sha256": "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"})
    inspector_row = I["source82"]["tools/stack_budget/inspect_stack.py"]
    inspector = module("_channels_original_stack_inspector", inspector_row,
                       {"bytes": 4962, "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"})
    need(M.LIMITS == Q["limits"] and len(M.LIMITS) == 14, "all14 unchanged original limits")
    for key in ("limits", "original_limits", "all14limits"):
        if key in I:
            need(I[key] == M.LIMITS, "source index retains original limits: " + key)
    observed = {"address_space_limit_bytes": list(resource.getrlimit(resource.RLIMIT_AS)),
                "cwd": os.getcwd(), "environment": dict(os.environ), "pid": os.getpid(),
                "process_group": os.getpgrp(), "isolated": sys.flags.isolated,
                "no_site": sys.flags.no_site, "dont_write_bytecode": sys.flags.dont_write_bytecode,
                "assertions_enabled": not sys.flags.optimize}
    need(observed["address_space_limit_bytes"] == [4294967296, 4294967296]
         and observed["cwd"] == Q["execution"]["cwd"]
         and observed["environment"] == Q["execution"]["environment"],
         "readback process directly observes the exact POSIX AS/cwd/environment profile")
    R["observed_execution"] = observed
    need(Q["execution"]["wall_limit_seconds"] == 600, "readback 600-second external timeout contract")
    CR = parse(read(Q["cold_report"]))
    J = parse(read(Q["build"]))
    need(J["status"] == "PASS_NATIVE_BUILD_ONLY" and J["all_inputs_unchanged"] is True
         and J["objects_reused"] is False and type(J["link_exit"]) is int and J["link_exit"] == 0,
         "completed original fresh build")
    need(J["limits"] == M.LIMITS and J["units_planned"] == 64
         and len(J["units"]) == 64 and len(J["processes"]) == 65,
         "complete original65 population")
    for path, value in J["inputs"].items():
        read({"path": path, **value})
    actual = verify_h_cold(Q, CR, J, I, M)
    put("ORIGINAL_COLD_H_RECORD_RECHECK.json", encode(actual))
    source_root = Path(I["source82"]["tools/current_runtime/source/manifest.json"]["path"]).parent
    physical = {row["path"]: row for row in I["source82"].values()}

    def bind(path, expected=None):
        need(str(path) in physical, "source validator reads only indexed physical members")
        row = physical[str(path)]
        if expected is not None:
            need(row["sha256"] == expected, "manifest source identity")
        return read(row)

    manifest_raw = groups["source82"]["tools/current_runtime/source/manifest.json"]
    manifest = parse(manifest_raw)
    runtime, checked_units, source_summary = M.check_sources(manifest, source_root, bind)
    need(all(J[key] == value for key, value in source_summary.items()),
         "complete source/runtime/ABI/module-DAG checks match original build")
    need(all(source_summary[key] == expected_counts[key] for key in ("functions", "blocks", "instructions")),
         "complete core counts match exact expected source population")
    C = Path(Q["build"]["path"]).parent
    need(read({"path": str(C / "manifest.json"), **pin(manifest_raw)}) == manifest_raw,
         "cold manifest has all original bytes")
    need(read({"path": str(C / "runtime.hepta"), **pin(runtime)}) == runtime,
         "cold aggregate runtime has all original bytes")
    views, units, objects = [], [], []
    imported_calls = 0
    whole_counts = {"functions": 0, "blocks": 0, "instructions": 0}
    for number, ((entry, source, parsed), row, process) in enumerate(
            zip(checked_units, J["units"], J["processes"][:64])):
        name = entry["name"]
        need(row["name"] == process["name"] == name, "complete unit ordering")
        tool = str(C / "toolchain/stack-module-compiler")
        launch_contract = {"argv": [tool], "executable": tool, "cwd": str(C), "env": {"PATH": ""},
                           "basis": "pinned_original_builder_source", "runtime_observed": False}
        need(process["started"] is True and type(process["exit_code"]) is int
             and process["exit_code"] == 0 and process["stdout_EOF"] is True
             and process["stderr_EOF"] is True and not process.get("timed_out", False),
             "complete actual compiler terminal state")
        need(pin(source) == {"bytes": process["input_bytes"], "sha256": process["input_sha256"]}
             and row["source_sha256"] == pin(source)["sha256"], "whole original source input")
        need(all(parsed[key] == row[key] for key in whole_counts), "original unit source counts")
        for key in whole_counts:
            whole_counts[key] += parsed[key]
        imports = set(parsed["imports"])
        unit_imported_calls = sum(target.decode() in imports for target in M.CALL.findall(source))
        imported_calls += unit_imported_calls
        original_row = I["source82"]["tools/current_runtime/source/units/" + name + ".hepta"]
        source_row = {"path": str(C / (name + ".hepta")), **pin(source)}
        need(read(source_row) == source, "whole cold source snapshot")
        object_row = {"path": str(C / (name + ".o")), "bytes": row["object_bytes"],
                      "sha256": row["object_sha256"]}
        obj = read(object_row)
        need(pin(obj) == {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]}
             and len(obj) <= M.LIMITS["object_bytes"], "whole compiler object stdout")
        need(obj[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", obj, 16) == (1, 62),
             "original x86-64 relocatable object")
        error_row = {"path": str(C / (name + ".stderr")), "bytes": process["stderr_bytes"],
                     "sha256": process["stderr_sha256"]}
        need(read(error_row) == b"", "complete empty compiler stderr")
        view = inspector.inspect(source, obj)
        need(view["source_sha256"] == original_row["sha256"]
             and view["object_sha256"] == object_row["sha256"], "complete decoded source/object pairing")
        views.append(view)
        objects.append(obj)
        units.append({"name": name, "original_source": original_row, "cold_source": source_row,
                      "object": object_row, "stderr": error_row, "counts": {k: parsed[k] for k in whole_counts},
                      "imported_call_occurrences": unit_imported_calls, "decoded": view,
                      "pinned_builder_launch_contract": launch_contract})
        R["units_decoded"] = len(units)
    need(imported_calls == expected_counts["external_calls"], "independent all64 imported-call census")
    budget = inspector.longest(views)
    stack = {key: value for key, value in budget.items() if key != "per_function_path_bytes"}
    need(stack == J["stack"] and stack["maximum_path_bytes"] <= M.LIMITS["stack_path_bytes"]
         and stack["required_stack_bytes"] <= M.LIMITS["stack_bytes"],
         "all64 independent complete machine stack longest path")
    link = b"HIACGS01" + struct.pack("<3Q", 64, 4, 0) + b"step"
    link += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    lp = J["processes"][-1]
    lt = str(C / "toolchain/stack-linker-session")
    linker_launch_contract = {"argv": [lt], "executable": lt, "cwd": str(C), "env": {"PATH": ""},
                              "basis": "pinned_original_builder_source", "runtime_observed": False}
    need(lp["name"] == "link" and type(lp["exit_code"]) is int and lp["exit_code"] == 0
         and lp["started"] is True and lp["stdout_EOF"] is True and lp["stderr_EOF"] is True
         and not lp.get("timed_out", False), "complete original linker terminal state")
    need(pin(link) == {"bytes": lp["input_bytes"], "sha256": lp["input_sha256"]}
         and len(link) <= M.LIMITS["link_bytes"], "all64 linker payload reconstructed")
    need(read({"path": str(C / "link.request.bin"), **pin(link)}) == link, "every original linker input byte")
    image = read(Q["native"])
    need(pin(image) == {"bytes": lp["stdout_bytes"], "sha256": lp["stdout_sha256"]}
         == {"bytes": J["native_bytes"], "sha256": J["native_sha256"]}, "complete image and stdout identity")
    need(image[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", image, 16) == (2, 62)
         and len(image) <= M.LIMITS["image_bytes"], "original executable ELF and 16-MiB bound")
    need(read({"path": str(C / "link.stderr"), "bytes": lp["stderr_bytes"],
               "sha256": lp["stderr_sha256"]}) == b"", "whole original linker stderr")
    for name, row in (("stack-module-compiler", Q["compiler"]), ("stack-linker-session", Q["linker"])):
        tool = read(row)
        need(read({"path": str(C / "toolchain" / name), **pin(tool)}) == tool,
             "unchanged original tool snapshot")
    proof = {"schema": "r54.c8fd.h-original65-complete64-decoded-machine-stack.v1",
             "source_index": Q["source_index"], "native": Q["native"],
             "original_build": Q["build"], "original_inspector": inspector_row,
             "original_limits": M.LIMITS, "units": units, "complete_stack": budget,
             "original_processes": J["processes"], "complete_link_payload": pin(link),
             "pinned_builder_linker_launch_contract": linker_launch_contract,
             "original65_child_argv_cwd_env_runtime_observed": True,
             "cold_resource_profile": actual["resource_profile"],
             "all64_call_matrices_recomputed": True, "all64_machine_frames_decoded": True,
             "full_SOURCE_admission": None, "native_executed": False}
    raw = encode(proof)
    packed = zlib.compress(raw, 9)
    need(zlib.decompress(packed) == raw, "complete proof compression is lossless")
    proof_pin = {"compressed": put("COMPLETE64_MACHINE_STACK_PROOF.json.zlib", packed), "decoded": pin(raw)}
    R.update(status="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY", source_index=Q["source_index"], native=Q["native"], original65=Q["build"],
             expected_source_counts=expected_counts,
             source_summary=source_summary, whole_machine_counts=whole_counts, imported_call_occurrences=imported_calls,
             stack=stack, original_limits=M.LIMITS, original_cold_authority=actual,
             complete_machine_proof=proof_pin, all110_files_fully_read=True, all65_products_fully_read=True,
             all64_call_matrices_recomputed=True, all64_machine_frames_decoded=True,
             whole_stack_longest_path_recomputed=True, image_headroom_bytes=M.LIMITS["image_bytes"] - len(image),
             original_source_semantic_admission_inherited=False, all14_limits_unchanged=True,
             original65_process_records_fully_verified=True,
             original65_child_argv_cwd_env_basis="actual_cold_controller_subprocess_audit_and_pinned_builder_source",
             original65_child_argv_cwd_env_runtime_observed=True,
             cgroup_qualification=None)
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_MACHINE_READBACK", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc())
try:
    for row in list(WATCH.values()):
        read(row)
    R["all_inputs_unchanged"] = True
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_MACHINE_READBACK", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc(), all_inputs_unchanged=False)
R.update(elapsed_seconds=time.monotonic() - started, cpu_seconds=time.process_time() - cpu, watched_inputs=WATCH)
report = put("REPORT.json", encode(R))
handoff = put("HANDOFF.json", encode({"status": R["status"], "report": report, "native": Q["native"],
              "source_index": Q["source_index"], "complete_machine_proof": R.get("complete_machine_proof"),
              "full_SOURCE_admission": None, "numerical_qualification": None}))
print(json.dumps({"status": R["status"], "report": report, "handoff": handoff,
                  "units_decoded": R["units_decoded"], "stack": R.get("stack"), "error": R.get("error")}, sort_keys=True))
raise SystemExit(0 if R["status"] == "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY" else 1)
