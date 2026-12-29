"""Read all current combined47 source/object bytes and decode every original machine frame.

Only the H cold-receipt binding and execution wrapper are adapted. Complete
original source/ABI/object/link/call-matrix/stack checks remain in unchanged
computational blocks whose exact bytes are verified in both directions.
The actual new native is pinned; no external image qualification is inherited.
Complete SOURCE and numerical qualification remain open.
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
    need(change["schema"] == "r47.combined47-machine-reader-exact-reversible-adaptation.v1"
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
    need(CR["schema"] == "r47.highcomplex196-forward9-combined47.original65-diagnostic-build.v1"
         and CR["status"] == "PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"
         and CR["error"] is None, "successful current combined47 original65 diagnostic record")
    need(ident(Q["native"]) == {"bytes": 16769024, "sha256": "3b17c3b2b83a19f4f30a42ac2ccae03da5ad9d5b7ba26eeddbf074553592ee72"}
         and ident(Q["source_index"]) == {"bytes": 39356, "sha256": "86453fec4ba190e92a73e65bd4c073211acfc996a37a4f39ef3251647392faa4"},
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
    need(CR["changed_client_files"] == 2 and CR["unchanged_client_files"] == 26
         and CR["all64_imported_call_occurrences"] == 26485, "exact combined47 cold population")
    execution = Q["cold_execution"]
    controller = read(execution["controller"])
    need(pin(controller) == {"bytes": 19118, "sha256": "47fe2ff9336eb4ffb7a02d2269e99988d779009c4c08e3d76986759f8d00658a"},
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
        "cwd": str(Path(execution["controller"]["path"]).parent), "env": {},
        "stdin": request_raw.decode(), "timeout_seconds": 600,
        "memory_max_bytes": 4294967296, "nice": 0,
        "idempotency_key": "r47-combined47-index45e7-fresh-original65-v1"}
    need(launch == expected_launch, "entire exact H cold launch, limits and original request bytes")
    need(started["audit_recorded"] is True and started["reused"] is False
         and started["local_record_pending"] is False
         and job_id == "1a2c00dbeb2-49c7-11414", "one actual original cold job, without restart")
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
    need(request["schema"] == "r47.highcomplex196-forward9-combined47.original65-request.v1"
         and request["ready"] is True and request["controller"] == execution["controller"]
         and request["resource"] == {"timeout_seconds": 600, "memory_max_bytes": 4294967296}
         and request["source_index"] == I["original_index"] and request["parent_index"] == I["parent_index"]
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
    composition = parse(read(Q["composition"]))
    need(composition["schema"] == "r47.highcomplex196-forward9-combined47.frozen-physical110-readback.v1"
         and composition["source_index"] == I["original_index"]
         and composition["parent_index"] == I["parent_index"]
         and composition["all110_inputs_fully_read"] is True
         and composition["changed_files"] == 23 and composition["unchanged_files"] == 87
         and composition["all28_clients_bound"] is True
         and composition["changed_client_files"] == 2 and composition["unchanged_client_files"] == 26
         and composition["source82_historical_rankn_client_unchanged"] is True
         and composition["full_SOURCE_admission"] is None and composition["qualification"] is None,
         "complete combined47 physical110 change contract")
    original_index = parse(read(I["original_index"]))
    parent_index = parse(read(I["parent_index"]))
    inverse = parse(complete_zlib(composition["full_inverse"]))
    need(inverse["before_index"] == parent_index and inverse["after_index"] == original_index
         and set(inverse["groups"]) == {"source82", "client14", "canonical_client14"},
         "whole before/after source110 inverse bound to exact indexes")
    changed, unchanged_clients = [], 0
    for group, count in (("source82", 82), ("client14", 14), ("canonical_client14", 14)):
        need(I[group] == original_index[group]
             and len(I[group]) == len(parent_index[group]) == len(inverse["groups"][group]) == count
             and set(I[group]) == set(parent_index[group]) == set(inverse["groups"][group]),
             "exact full physical group membership")
        for name, after_row in I[group].items():
            record = inverse["groups"][group][name]
            before, after = record["before_utf8"].encode(), record["after_utf8"].encode()
            need(pin(before) == record["before"] == ident(parent_index[group][name])
                 and pin(after) == record["after"] == ident(after_row)
                 and read(parent_index[group][name]) == before and read(after_row) == after,
                 "every original and combined physical110 byte equals the complete inverse")
            if before != after:
                changed.append(group + "/" + name)
            elif group != "source82":
                unchanged_clients += 1
    need(changed == inverse["changed_members"] == composition["changed_from_parent"]
         and len(changed) == 23 and 110 - len(changed) == 87 and unchanged_clients == 26,
         "independent full source110 23/87 exact change census")
    need(sorted(name for name in changed if not name.startswith("source82/"))
         == composition["selected_client_changes"]
         == ["canonical_client14/heptatorch/_rankn.py", "client14/heptatorch/_rankn.py"]
         and "source82/client/heptatorch/_rankn.py" not in changed,
         "only the two selected group clients change; historical source82 client preserved")
    del inverse
    structure = parse(read(composition["structure_report"]))
    handoff = parse(read(composition["structure_handoff"]))
    need(structure["status"] == handoff["status"]
         == "PASS_HIGHCOMPLEX196_FORWARD9_COMBINED47_COMPLETE110_ORIGINAL64_14_STRUCTURE_ONLY"
         and structure["source_index"] == handoff["source_index"] == I["original_index"]
         and structure["parent_index"] == handoff["parent_index"] == I["parent_index"]
         and handoff["report"] == composition["structure_report"]
         and structure["full_source_inverse"] == handoff["full_source_inverse"] == composition["full_inverse"]
         and structure["structure_proof"] == handoff["structure_proof"] == composition["full_structure_proof"]
         and structure["counts"] == {"functions": 4461, "blocks": 44269, "instructions": 211637}
         and structure["original14limits"] == M.LIMITS and structure["whole110_inverse_checked"] is True
         and structure["all64_units"] == 64 and structure["unchanged_members"] == 87,
         "whole current structural records and limits bound to full source inverse")
    complete_zlib(composition["full_structure_proof"])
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
            "changed_files": 23, "unchanged_files": 87, "changed_client_files": 2,
            "unchanged_client_files": 26, "full_source_inverse": composition["full_inverse"],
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
R = {"schema": "r47.combined47.h-original65-all64-diagnostic-machine-readback.v1",
     "status": "STARTED", "units_decoded": 0, "compiler_executed": False,
     "linker_executed": False, "native_executed": False, "torch_executed": False,
     "full_SOURCE_admission": None, "numerical_qualification": None}
try:
    need(Q["schema"] == "r47.combined47.h-original65-all64-diagnostic-machine-request.v1",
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
    proof = {"schema": "r47.combined47.h-original65-complete64-decoded-machine-stack.v1",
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
