"""Read all smallint complete110 source/object bytes and decode all64 machine frames.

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


CURRENT_NATIVE = {'bytes': 16777216, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-actual-v1/cold/heptatorch', 'sha256': '91e7b3342cafa19afb03d7305831f6303d4e61dae1503b5ad1b42d7ef067896a'}
SMALLINT_COLD_REQUEST = parse('{"builder":{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"candidate":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/candidate","compiler":{"bytes":729088,"path":"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-module-compiler","sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"complete_source_custody":{"bytes":155354,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/COMPLETE110_SOURCE_RELATION.json","sha256":"d92dff4fa98f8d5e7551dea725f8388bd7b79f8bb5d43a51700d11ceedd5bbf6"},"composition_index":{"bytes":20715,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/COMPOSITION_INDEX.json","sha256":"babe9c813d71a1b881139d21f35cef39872f447ce6cf5574a320fbc1b318f849"},"controller":{"bytes":10891,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-controls-v1/SUPERVISED_ORIGINAL65.py","sha256":"a0c506dd13a3768def5c3b7eef7a5be7b200d6b2bdde293d9ce9f728843b3c82"},"controller_adaptation":{"bytes":26815,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-controls-v1/COMPLETE_CONTROLLER_INVERSE.json","sha256":"4c93b7ea3b5a4beb0ce10dae1d3154a9e4f20a1a8bd5da4555469e2a15b5099e"},"expected_source_counts":{"blocks":44363,"external_calls":26480,"functions":4470,"instructions":211358,"unit_count":64},"full_SOURCE_admission":null,"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"linker":{"bytes":450560,"path":"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-linker-session","sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"},"materializer":{"bytes":42398,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-controls-v1/MATERIALIZE_SOURCE110.py","sha256":"0daee125d4336f5de7b04de56102d0659c4692dc6f7540e3788007973f9b835e"},"materializer_packet":{"bytes":138503,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-controls-v1/MATERIALIZER_PACKET.json","sha256":"fc36237b23a996490a8d575503aabd15f53e0731c9c8f5e1f3dde4375acf9117"},"member_path_map":{"bytes":89542,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/MEMBER_PATH_MAP.json","sha256":"3f30d586a52f9e082f88811d23c7d7cff13e5767a9b591ad0757aea3333ea86f"},"origin_index":{"bytes":41584,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/ORIGIN_SOURCE_INDEX.json","sha256":"69ad00da8164295449b10c6d1b3215b4e6ae2e3540474a2a9b40c96ec64c64ab"},"original_controller":{"bytes":19396,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-controls-v1/ORIGINAL_PAGE_CURSOR_SUPERVISED65.py","sha256":"fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"},"output":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-actual-v1","qualification":null,"ready":true,"resource":{"memory_max_bytes":4294967296,"timeout_seconds":600},"schema":"r54.smallint-classify.complete110.supervised-original65-request.v1","source_binding":{"bytes":10170,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-controls-v1/SMALLINT_SOURCE_BINDING.py","sha256":"127a295ffd378da3fb7cd2e304432ee68592102e6d9ae48a0a30db06c4338939"},"source_index":{"bytes":41581,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/SOURCE_INDEX.json","sha256":"31e41f6403b4076b6e5e92e569491c752b775bbc956811169fcd3ccf9cd98313"},"source_preparation_handoff":{"bytes":1043,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/HANDOFF.json","sha256":"22e13280ec555a9391ed23fdb788abda6228a44c04b583679c784e955e550205"},"source_preparation_report":{"bytes":434840,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/REPORT.json","sha256":"93eaede0516ab80fb4d2c4bed3633eafe739a987c0753466894e29fe591ebb38"}}')
SMALLINT_COLD_REQUEST_PIN = {'bytes': 5328, 'sha256': '136aa4f9f1e96db8c81740fa5c1407c8ccbfe880e1b4955937d0d329ebdb190a'}


def verify_h_cold(Q, CR, J, I, M):
    need(CURRENT_NATIVE is not None and Q["native"] == CURRENT_NATIVE,
         "actual smallint original65 native must first bind this template")
    need(Q["source_index"] == SMALLINT_COLD_REQUEST["source_index"]
         and Q["expected_source_counts"] == SMALLINT_COLD_REQUEST["expected_source_counts"],
         "exact actual smallint source endpoint and complete population")
    need(CR["schema"] == "r54.smallint-classify.supervised-original65-build.v1"
         and CR["status"] == "PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"
         and CR["error"] is None, "successful current smallint original65 diagnostic record")
    need(CR["source_index"] == Q["source_index"] and CR["build"] == Q["build"]
         and CR["native"] == Q["native"] and CR["product_readback"] == Q["product_readback"]
         and CR["composition"] == Q["composition"] == SMALLINT_COLD_REQUEST["composition_index"],
         "current source, build, product, composition and native bindings")
    need(CR["native_execution"] is False and CR["torch_execution"] is False
         and CR["whole_machine_readback"] is False and CR["full_SOURCE_admission"] is None
         and CR["qualification"] is None, "cold build claims no prior native or numerical qualification")
    for key in ("all110_source_pins_verified", "all14_limits_unchanged", "all28_clients_bound",
                "all64_original_source_checks", "all65_children_completed", "all65_products_fully_read",
                "all4_source_changes_and106_unchanged_checked", "all2_function_changes_replayed",
                "original65_child_argv_cwd_env_runtime_observed", "new_native_identity_observed"):
        need(CR[key] is True, "complete original smallint cold property: " + key)
    need(CR["source_binding"] == SMALLINT_COLD_REQUEST["source_binding"],
         "actual original65 report binds the complete reviewed source verifier")
    need(CR["changed_client_files"] == 0 and CR["unchanged_client_files"] == 28
         and CR["all64_imported_call_occurrences"] == 26480
         and CR["source_counts"] == Q["expected_source_counts"]
         and CR["previous_native_identity_inherited"] is False,
         "exact smallint cold population without prior native identity transfer")
    execution = Q["cold_execution"]
    controller = read(execution["controller"])
    need(pin(controller) == {'bytes': 10891, 'sha256': 'a0c506dd13a3768def5c3b7eef7a5be7b200d6b2bdde293d9ce9f728843b3c82'},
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
        "idempotency_key": 'r54-smallint-classify-supervised-original65-v1'}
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
    need(request == SMALLINT_COLD_REQUEST and pin(request_raw) == SMALLINT_COLD_REQUEST_PIN,
         "whole frozen actual smallint supervised65 request retained without data substitution")
    need(request["schema"] == "r54.smallint-classify.complete110.supervised-original65-request.v1"
         and request["ready"] is True and request["controller"] == execution["controller"]
         and request["resource"] == {"timeout_seconds": 600, "memory_max_bytes": 4294967296}
         and request["source_index"] == Q["source_index"]
         and request["origin_index"] == I["original_index"]
         and request["complete_source_custody"] == I["composition"]
         and request["composition_index"] == Q["composition"]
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
    adaptation = parse(read(request["controller_adaptation"]))
    original = read(request["original_controller"])
    need(pin(original) == {"bytes": 19396, "sha256": "fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"}
         and adaptation["before"] == pin(original) and adaptation["after"] == pin(controller)
         and adaptation["schema"] == "r54.smallint-classify.original65.whole-controller-inverse.v1"
         and len(adaptation["edits"]) == 9, "entire original supervised65 and nine exact adaptations")
    transformed = original
    for edit in adaptation["edits"]:
        before, after = edit["before_utf8"].encode(), edit["after_utf8"].encode()
        need(transformed.count(before) == 1 and transformed.index(before) == edit["offset"]
             and pin(transformed) == edit["input"], "whole supervised65 adaptation input")
        transformed = transformed.replace(before, after, 1)
        need(pin(transformed) == edit["output"], "whole supervised65 adaptation output")
    need(transformed == controller, "complete supervised65 forward reconstruction")
    for edit in reversed(adaptation["edits"]):
        before, after = edit["before_utf8"].encode(), edit["after_utf8"].encode()
        at = edit["offset"]
        need(pin(transformed) == edit["output"] and transformed[at:at + len(after)] == after,
             "whole supervised65 inverse input")
        transformed = transformed[:at] + before + transformed[at + len(after):]
        need(pin(transformed) == edit["input"], "whole supervised65 inverse output")
    need(transformed == original, "every original supervised65 controller byte recovered")
    for preserved in adaptation["preserved_blocks"]:
        block = preserved["whole_utf8"].encode()
        need(original.count(block) == controller.count(block) == 1 and pin(block) == preserved["identity"],
             "whole original read/audit/build/product algorithm retained")
    need(len(adaptation["preserved_blocks"]) == 3, "all three complete supervised65 computational blocks")
    SB = module("_smallint_complete_source_binding", request["source_binding"],
                {"bytes": 10170, "sha256": "127a295ffd378da3fb7cd2e304432ee68592102e6d9ae48a0a30db06c4338939"})
    prepared = SB.verify(read, request)
    need(prepared["index"] == I and prepared["origin"] == parse(read(request["origin_index"]))
         and parse(read(request["composition_index"])) == parse(read(Q["composition"])),
         "all current sixteen fields and complete source preparation freshly recomputed")
    current_source_root = Path(I["source82"]["tools/current_runtime/source/manifest.json"]["path"]).parent
    def source_bind(path, expected):
        name = "tools/current_runtime/source/" + Path(path).relative_to(current_source_root).as_posix()
        raw = prepared["groups"]["source82"][name]
        need(pin(raw)["sha256"] == expected, "complete current manifest body binding")
        return raw
    checked_runtime, checked_units, checked_summary = M.check_sources(prepared["manifest"], current_source_root, source_bind)
    need(all(J[key] == value for key, value in checked_summary.items()), "whole supervised build source and ABI summary")
    need(prepared["source_relation"]["current_summary"] == checked_summary
         and len(checked_units) == 64, "whole4470 and all64 source relation rechecked")
    source_root = Path(request["output"])
    expected_relation = {"path": str(source_root / "COMPLETE110_SOURCE_RELATION.json"), **pin(encode(prepared["source_relation"]))}
    expected_preparation = {"path": str(source_root / "COMPLETE_ACTUAL_SOURCE_PREPARATION.json"), **pin(encode(prepared["actual_preparation"]))}
    need(CR["complete_source_relation"] == expected_relation
         and read(expected_relation) == encode(prepared["source_relation"]),
         "every current source relation byte freshly reconstructed")
    need(CR["actual_source_preparation"] == expected_preparation
         and read(expected_preparation) == encode(prepared["actual_preparation"]),
         "every complete original preparation byte freshly reconstructed")
    input_binding = dict(schema="r54.smallint-classify.supervised65.complete-input-binding.v1",
         source_index=request["source_index"], origin_index=request["origin_index"],
         member_path_map=request["member_path_map"], composition_index=request["composition_index"],
         source_relation=expected_relation, actual_source_preparation=expected_preparation,
         whole_input_rows=prepared["watched_inputs"], ordered_readback=prepared["ordered_readback"],
         source_only=True, full_SOURCE_admission=None, qualification=None)
    input_binding_raw = encode(input_binding)
    need(CR["complete_input_binding"] == {"path": str(source_root / "COMPLETE110_SOURCE_READBACK.json"), **pin(input_binding_raw)}
         and read(CR["complete_input_binding"]) == input_binding_raw,
         "all238 whole inputs and589 ordered binding reads equal original65 actual bytes")
    need(len(prepared["watched_inputs"]) == 238 and len(prepared["ordered_readback"]) == 589,
         "complete current source binding input population")
    source_inverse = {"complete_source_relation": expected_relation, "source_binding": request["source_binding"],
         "actual_source_preparation": expected_preparation, "complete_input_binding": CR["complete_input_binding"],
         "all110_current_and_parent_bytes_checked": True, "all4470_functions_and64_units_recomputed": True,
         "all2_changed_functions_and4_changed_files_recomputed": True, "all106_unchanged_files_checked": True,
         "all28_unchanged_clients_checked": True, "all113_original_preparation_inputs_rechecked": True,
         "all339_original_preparation_reads_checked": True, "all120_original_derived_outputs_rechecked": True,
         "whole_source_relation_bytes_equal": True, "whole_source_preparation_bytes_equal": True,
         "whole_ordered_source_binding_bytes_equal": True, "prior_native_or_SOURCE_qualification_inherited": False}
    del prepared, checked_runtime, checked_units, input_binding, input_binding_raw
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
            "changed_files": 4, "unchanged_files": 106, "changed_client_files": 0,
            "unchanged_client_files": 28, "full_source_inverse": source_inverse,
            "current_endpoint": {key: request[key] for key in ("source_index", "origin_index", "member_path_map", "composition_index")},
            "previous_native_identity_inherited": False,
            "resource_profile": {"kind": "H_DURABLE_ORIGINAL65_REQUEST_AND_TERMINAL",
                "requested_memory_max_bytes": 4294967296, "requested_wall_limit_seconds": 600,
                "actual_cold_elapsed_seconds": CR["elapsed_seconds"],
                "actual_job_elapsed_ms": status["at_unix_ms"] - job["created_unix_ms"],
                "child_getrlimit_observed": False, "cgroup_limit_runtime_observed": False,
                "cgroup_qualification": None},
            "full_SOURCE_admission": None, "numerical_qualification": None}

def verify_readonly_replay_adaptation(Q):
    original = read(Q["original_wrapper"])
    need(pin(original) == {"bytes": 44712, "sha256": "05b86f1d455463c15ad74c47750b2f9eaa9de9b099ed3f62566195bc61be75d7"},
         "whole original executed machine wrapper")
    actual = read(Q["replay_controller"])
    need(actual == sys.orig_argv[-1].encode(), "whole executed readonly replay wrapper")
    change = parse(read(Q["wrapper_inverse"]))
    need(change["before"] == dict(**pin(original), whole_utf8=original.decode())
         and change["after"] == dict(**pin(actual), whole_utf8=actual.decode())
         and change["whole_forward_and_reverse"] is True and len(change["edits"]) == 2,
         "complete readonly wrapper inverse endpoints")
    forward = original
    for edit in change["edits"]:
        before, after, at = edit["before_utf8"].encode(), edit["after_utf8"].encode(), edit["offset"]
        need(pin(forward) == edit["input"] and forward[at:at + len(before)] == before,
             "exact readonly wrapper forward input")
        forward = forward[:at] + after + forward[at + len(before):]
        need(pin(forward) == edit["output"], "exact readonly wrapper forward output")
    need(forward == actual, "entire readonly wrapper forward")
    for edit in reversed(change["edits"]):
        before, after, at = edit["before_utf8"].encode(), edit["after_utf8"].encode(), edit["offset"]
        need(pin(forward) == edit["output"] and forward[at:at + len(after)] == after,
             "exact readonly wrapper reverse input")
        forward = forward[:at] + before + forward[at + len(after):]
        need(pin(forward) == edit["input"], "exact readonly wrapper reverse output")
    need(forward == original, "every original standalone wrapper byte recovered")
    need(original[:28998] == actual[:28998]
         and pin(actual[:28998]) == {"bytes": 28998, "sha256": "3647c6101ceb39b89dc91a5121125ed94bddb0876e9e5eec83999e63efd7fea7"},
         "entire original machine definitions retained")
    start, end = b"\nneed(sys.flags.isolated and sys.flags.no_site", b"R = {"
    a = original[original.index(start):original.index(end, original.index(start))]
    b = actual[actual.index(start):actual.index(end, actual.index(start))]
    need(a == b, "entire original isolation resource create-only no-child wrapper retained")
    return dict(status="PASS_COMPLETE_ORIGINAL_MACHINE_WRAPPER_DERIVATION", before=pin(original),
                after=pin(actual), inverse_edits=2, original_definition_prefix=pin(actual[:28998]),
                complete_resource_and_IO_wrapper=pin(a))


need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
     and not sys.flags.optimize, "isolated interpreter with assertions enabled")
request_raw = sys.stdin.buffer.read()
Q = parse(request_raw)
need(Q.get("ready") is True and CURRENT_NATIVE is not None and Q.get("native") == CURRENT_NATIVE,
     "genuine smallint original65 must first bind this machine request")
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
R = {"schema": "r54.smallint-classify.h-original65-readonly-replay.v1",
     "status": "STARTED", "units_decoded": 0, "compiler_executed": False,
     "linker_executed": False, "native_executed": False, "torch_executed": False,
     "full_SOURCE_admission": None, "numerical_qualification": None,
     "standalone_resource_wrapper_executed": True, "readonly_physical_replay_completed": False}
try:
    need(Q["schema"] == "r54.smallint-classify.h-original65-readonly-replay-request.v1"
         and Q["ready"] is True and Q["full_SOURCE_admission"] is None
         and Q["numerical_qualification"] is None, "explicit complete readonly replay scope")
    R["controller_adaptation"] = verify_readonly_replay_adaptation(Q)
    put("CONTROLLER_ADAPTATION_RECHECK.json", encode(R["controller_adaptation"]))
    observed = {"address_space_limit_bytes": list(resource.getrlimit(resource.RLIMIT_AS)),
                "cpu_limit_seconds": list(resource.getrlimit(resource.RLIMIT_CPU)),
                "cwd": os.getcwd(), "environment": dict(os.environ), "pid": os.getpid(),
                "process_group": os.getpgrp(), "isolated": sys.flags.isolated,
                "no_site": sys.flags.no_site, "dont_write_bytecode": sys.flags.dont_write_bytecode,
                "assertions_enabled": not sys.flags.optimize}
    need(observed["address_space_limit_bytes"] == [4294967296, 4294967296]
         and observed["cpu_limit_seconds"] == [600, 600]
         and observed["cwd"] == Q["execution"]["cwd"]
         and observed["environment"] == Q["execution"]["environment"],
         "readonly process directly observes original POSIX AS CPU cwd environment profile")
    R["observed_execution"] = observed
    factory = module("_smallint_readonly_factory", Q["factory"], ident(Q["factory"]))
    factory_request = parse(read(Q["factory_request"]))
    bound = factory.bind(read, factory_request)
    need(set(bound) == set(Q["factory_outputs"]), "complete actual factory output population")
    for name, raw in bound.items():
        need(read(Q["factory_outputs"][name]) == raw, "entire deterministic actual readonly binding: " + name)
        put("factory-recheck/" + name, raw)
    need(Q["readonly"] == Q["factory_outputs"]["CURRENT_READONLY_MACHINE_BINDING.py"]
         and Q["readonly_request"] == Q["factory_outputs"]["READONLY_REQUEST.ready.json"],
         "same installed factory-produced readonly endpoints")
    readonly = module("_smallint_readonly_machine", Q["readonly"], ident(Q["readonly"]))
    frozen = parse(read(Q["readonly_request"]))
    need(frozen == readonly.FROZEN and frozen["native"] == Q["native"]
         and frozen["source_index"] == Q["source_index"], "same readonly native source and whole request")
    index, fact = readonly.verify_machine_only(read, frozen)
    need(fact["status"] == "PASS_CURRENT_READONLY_ORIGINAL65_MACHINE_REBIND_ONLY"
         and fact["all110_whole_files_checked"] is True and fact["all65_record_bytes_checked"] is True
         and fact["all64_machine_frames_redecoded"] is True and fact["all_stack_paths_recomputed"] is True
         and fact["native"] == Q["native"] and fact["source_index"] == Q["source_index"]
         and fact["original_actual_proof"] == factory_request["complete_machine_proof"]
         and fact["exact_recomputed_proof"] == factory_request["complete_machine_proof"]["decoded"]
         and fact["full_SOURCE_admission"] is None and fact["numerical_qualification"] is None
         and fact["native_executed"] is False and fact["compiler_executed"] is False
         and fact["linker_executed"] is False and fact["resource_wrapper_reexecuted"] is False,
         "entire original readonly computation completed without inherited qualification")
    raw = encode(fact)
    packed = zlib.compress(raw, 9)
    need(zlib.decompress(packed) == raw, "complete readonly fact compression is lossless")
    result = {"compressed": put("COMPLETE_READONLY_MACHINE_FACT.json.zlib", packed), "decoded": pin(raw)}
    R.update(status="PASS_COMPLETE_ORIGINAL64_READONLY_MACHINE_REPLAY_ONLY", units_decoded=64,
             source_index=Q["source_index"], native=Q["native"], complete_readonly_fact=result,
             complete_machine_proof=fact["original_actual_proof"], exact_recomputed_proof=fact["exact_recomputed_proof"],
             original_machine_job=factory_request["job_id"], stack=fact["stack"], source_summary=fact["source_summary"],
             original_definition_prefix=fact["original_definition_prefix"],
             original_verbatim_spans=fact["verbatim_computational_spans"],
             readonly_physical_replay_completed=True, all110_whole_files_checked=True,
             all65_record_bytes_checked=True, all64_machine_frames_redecoded=True,
             all_stack_paths_recomputed=True, original_resource_profile_record_preserved=True,
             cgroup_qualification=None)
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_READONLY_MACHINE_REPLAY", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc())
try:
    for row in list(WATCH.values()):
        read(row)
    R["all_inputs_unchanged"] = True
except BaseException as error:
    R.update(status="FAIL_DIAGNOSTIC_READONLY_MACHINE_REPLAY", error={"type": type(error).__name__, "text": str(error)},
             traceback=traceback.format_exc(), all_inputs_unchanged=False)
R.update(elapsed_seconds=time.monotonic() - started, cpu_seconds=time.process_time() - cpu, watched_inputs=WATCH)
report = put("REPORT.json", encode(R))
handoff = put("HANDOFF.json", encode({"status": R["status"], "report": report, "native": Q["native"],
              "source_index": Q["source_index"], "complete_machine_proof": R.get("complete_machine_proof"),
              "complete_readonly_fact": R.get("complete_readonly_fact"),
              "full_SOURCE_admission": None, "numerical_qualification": None}))
print(json.dumps({"status": R["status"], "report": report, "handoff": handoff,
                  "units_decoded": R["units_decoded"], "stack": R.get("stack"), "error": R.get("error")}, sort_keys=True))
raise SystemExit(0 if R["status"] == "PASS_COMPLETE_ORIGINAL64_READONLY_MACHINE_REPLAY_ONLY" else 1)
