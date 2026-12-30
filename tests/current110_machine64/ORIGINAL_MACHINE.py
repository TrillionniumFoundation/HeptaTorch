"""Read every source/object and decode all64 machine frames for a pinned integrated diagnostic image.

This gate deliberately keeps complete SOURCE and numerical qualification open.
The original fixed builder supplies source/ABI/limit checks; its original fixed
stack inspector supplies complete call-matrix and machine-frame decoding.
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


def verify_posix_cold(Q, CR, J, I, M):
    need(CR["schema"] == "r47.direct-cold-observed-records.v1", "explicit direct cold evidence profile")
    controller = read(CR["controller"])
    need(pin(controller) == {"bytes": 1365, "sha256": "cb27c2a51996ebb4deeddfde40bb64b97c28df8c8d55b626b903ca8485760f02"},
         "complete independently reviewed executed cold program")
    request = parse(read(CR["job_request"]))
    started = parse(read(CR["job_started"]))
    terminal = parse(read(CR["job_exit"]))
    status = tool_json(read(CR["authoritative_status"]))
    stdout_raw = read(CR["stdout"])
    need(read(CR["stderr"]) == b"", "complete cold stderr empty")
    lines = [parse(line) for line in stdout_raw.splitlines()]
    need(len(lines) == 3, "complete observed resource, original builder and terminal lines")
    observation, original_stdout, finish = lines
    job_id = request["job_id"]
    need(request["executable"] == "/usr/bin/python3" and request["args"] == ["-B", "-"]
         and request["env"] == {} and request["cwd"] is None
         and request["stdin_path"] == CR["controller"]["path"]
         and request["memory_max_bytes"] == 4294967296 and request["timeout_seconds"] == 620,
         "exact recorded cold launch and original stdin program")
    need(request["launch_nonce"] == started["launch_nonce"] == terminal["launch_nonce"] == status["launch_nonce"]
         and started["job_id"] == terminal["job_id"] == status["job_id"] == job_id,
         "one actual cold job and launch")
    need(status["state"] == "succeeded" and type(status["exit_code"]) is int and status["exit_code"] == 0
         and status["audit_recorded"] is True and status["timed_out"] is False
         and status["cancelled"] is False and status["output_complete"] is True
         and status["output_durable"] is True and status["terminal_publication_confirmed"] is True,
         "authoritative complete cold terminal")
    need(all(status[key] == value for key, value in terminal.items()), "entire raw terminal matches authoritative status")
    need(0 <= terminal["at_unix_ms"] - started["at_unix_ms"] <= 600000,
         "actual whole cold execution finished within original 600 seconds")
    for stream, raw in (("stdout", stdout_raw), ("stderr", b"")):
        need(status["log_synced"][stream] is True and status["log_truncated"][stream] is False
             and status["log_errors"][stream] is None
             and status["log_bytes"][stream]["seen"] == status["log_bytes"][stream]["stored"] == len(raw),
             "complete durable cold logs")
    need(observation["rlimit_as"] == [4294967296, 4294967296]
         and observation["rlimit_cpu"] == [600, 600], "directly observed original POSIX limits")
    source = I["source82"]
    builder = source["tools/current_runtime/build.py"]["path"]
    manifest = source["tools/current_runtime/source/manifest.json"]["path"]
    cold = Path(Q["build"]["path"]).parent
    expected_argv = ["/usr/bin/python3", "-B", builder, "--manifest", manifest,
                     "--source-root", str(Path(manifest).parent),
                     "--compiler", Q["compiler"]["path"], "--linker", Q["linker"]["path"],
                     "--output", str(cold)]
    need(observation["argv"] == expected_argv, "observed exact original builder argv")
    need(original_stdout == {key: J[key] for key in
         ("status", "source_sha256", "functions", "units_planned", "native_sha256", "runtime_qualified")},
         "complete original builder stdout matches build record")
    need(finish["exit_code"] == 0 and finish["status"] == J["status"] and finish["error"] is None
         and finish["native_sha256"] == J["native_sha256"] == Q["native"]["sha256"]
         and finish["native_bytes"] == J["native_bytes"] == Q["native"]["bytes"]
         and finish["build_record"] == Q["build"]
         and type(finish["elapsed_seconds"]) in (int, float) and 0 <= finish["elapsed_seconds"] <= 600,
         "complete controller terminal binds exact build and native image")
    need(CR["source_index"] == Q["source_index"] and CR["build"] == Q["build"]
         and CR["native"] == Q["native"], "complete current source and native bindings")
    return {"status": "PASS_REVIEWED_DIRECT_COLD_AND_ORIGINAL65_RECORDS",
            "job_id": job_id, "actual_exit_code": status["exit_code"],
            "elapsed_seconds": finish["elapsed_seconds"], "controller": CR["controller"],
            "builder_command": expected_argv, "builder_environment_contract": "inherits operator environment",
            "builder_cwd_contract": "inherits operator cwd; no separate child observation",
            "all_original65_process_records_present": True,
            "original65_child_argv_cwd_env_basis": "pinned_original_builder_source",
            "original65_child_argv_cwd_env_runtime_observed": False,
            "all110_current_inputs_bound": True,
            "resource_profile": {"kind": "POSIX_RLIMIT_AS", "address_space_limit_bytes": 4294967296,
                "cpu_limit_seconds": 600, "observed_parent_getrlimit": True,
                "actual_cold_elapsed_seconds": finish["elapsed_seconds"],
                "actual_job_elapsed_ms": terminal["at_unix_ms"] - started["at_unix_ms"],
                "parent_alarm_seconds": 600, "operator_supervisor_timeout_seconds": 620,
                "wall_limit_seconds": 600, "wall_time_basis": "observed successful execution within original 600 seconds",
                "child_getrlimit_observed": False, "cgroup_qualification": None},
            "full_SOURCE_admission": None, "numerical_qualification": None}


need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
     and not sys.flags.optimize, "isolated interpreter with assertions enabled")
request_raw = sys.stdin.buffer.read()
Q = parse(request_raw)
OUT = Path(Q["output"])
need(OUT.is_absolute() and not any(p.is_symlink() for p in (OUT, *OUT.parents)),
     "ordinary output path")
OUT.mkdir(parents=True, exist_ok=False)
put("REQUEST.raw.json", request_raw)
put("CONTROLLER.py", sys.orig_argv[-1].encode())
sys.addaudithook(audit)
started = time.monotonic()
cpu = time.process_time()
R = {"schema": "r47.integrated.posix-as-all64-diagnostic-machine-readback.v1",
     "status": "STARTED", "units_decoded": 0, "compiler_executed": False,
     "linker_executed": False, "native_executed": False, "torch_executed": False,
     "full_SOURCE_admission": None, "numerical_qualification": None}
try:
    need(Q["schema"] == "r47.integrated.posix-as-all64-diagnostic-machine-request.v1",
         "explicit integrated diagnostic machine scope")
    need(read(Q["readback_controller"]) == sys.orig_argv[-1].encode(), "actual executed reader source pinned")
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
    actual = verify_posix_cold(Q, CR, J, I, M)
    put("ORIGINAL_COLD_POSIX_RECORD_RECHECK.json", encode(actual))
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
    proof = {"schema": "r47.integrated.posix-as-complete64-decoded-machine-stack.v1",
             "source_index": Q["source_index"], "native": Q["native"],
             "original_build": Q["build"], "original_inspector": inspector_row,
             "original_limits": M.LIMITS, "units": units, "complete_stack": budget,
             "original_processes": J["processes"], "complete_link_payload": pin(link),
             "pinned_builder_linker_launch_contract": linker_launch_contract,
             "original65_child_argv_cwd_env_runtime_observed": False,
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
             original65_child_argv_cwd_env_basis="pinned_original_builder_source",
             original65_child_argv_cwd_env_runtime_observed=False,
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
