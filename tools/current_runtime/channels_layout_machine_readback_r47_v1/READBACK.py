"""Read every source/object and decode all64 machine frames for a diagnostic image.

This gate deliberately keeps complete SOURCE and numerical qualification open.
The original fixed builder supplies source/ABI/limit checks; its original fixed
stack inspector supplies complete call-matrix and machine-frame decoding.
"""
import ast
import hashlib
import json
import os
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
R = {"schema": "r47.channels-layout.all64-diagnostic-machine-readback.v1",
     "status": "STARTED", "units_decoded": 0, "compiler_executed": False,
     "linker_executed": False, "native_executed": False, "torch_executed": False,
     "full_SOURCE_admission": None, "numerical_qualification": None}
try:
    need(Q["schema"] == "r47.channels-layout.all64-diagnostic-machine-request.v1",
         "explicit diagnostic machine scope")
    original = parse(read(Q["original_source_index"]))
    corrected = parse(read(Q["corrected_source_index"]))
    need(original["external_calls"] == 25249 and corrected["external_calls"] == 25246,
         "explicit recorded imported-call correction")
    need({k: v for k, v in original.items() if k != "external_calls"}
         == {k: v for k, v in corrected.items() if k != "external_calls"},
         "the corrected index changes only its call-count field")
    need(corrected["full_SOURCE_admission"] is None and corrected["qualification"] is None,
         "diagnostic source remains distinct from complete SOURCE")
    I = corrected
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
    need(M.LIMITS == Q["limits"] == I["limits"] and len(M.LIMITS) == 14,
         "all14 unchanged original limits")
    CR = parse(read(Q["cold_report"]))
    J = parse(read(Q["build"]))
    PR = parse(read(CR["product_readback"]))
    need(CR["status"] == "PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"
         and CR["source_index"] == Q["original_source_index"]
         and CR["build"] == Q["build"] and CR["native"] == Q["native"],
         "original diagnostic build report binding")
    need(J["status"] == "PASS_NATIVE_BUILD_ONLY" and J["all_inputs_unchanged"] is True
         and J["objects_reused"] is False and J["link_exit"] == 0,
         "completed original fresh build")
    need(J["limits"] == M.LIMITS and J["units_planned"] == 64
         and len(J["units"]) == 64 and len(J["processes"]) == len(CR["children"]) == 65,
         "complete original65 population")
    need(PR["all65_original_records"] == J["processes"]
         and PR["children"] == CR["children"] and PR["native"] == Q["native"],
         "complete actual child and product records")
    for path, value in J["inputs"].items():
        read({"path": path, **value})
    operator = module("_channels_original_operator_reader", Q["operator_reader"],
                      {"bytes": 17730, "sha256": "78583a7b3e1002dfb5aaea21d083fd55814fab0b93a2e258109053f27ee29206"})
    actual = operator.verify(read, Q["cold_authority"], Q["cold_expected"])
    need(actual["status"] == "PASS_ACTUAL_RECORD_VERIFICATION_ONLY"
         and actual["actual_exit_code"] == 0, "original cold operator records verified")
    put("ORIGINAL_COLD_OPERATOR_RECHECK.json", encode(actual))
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
    need(all(source_summary[key] == I[key] for key in ("functions", "blocks", "instructions")),
         "complete core counts match corrected index")
    C = Path(Q["build"]["path"]).parent
    need(read({"path": str(C / "manifest.json"), **pin(manifest_raw)}) == manifest_raw,
         "cold manifest has all original bytes")
    need(read({"path": str(C / "runtime.hepta"), **pin(runtime)}) == runtime,
         "cold aggregate runtime has all original bytes")
    views, units, objects = [], [], []
    imported_calls = 0
    whole_counts = {"functions": 0, "blocks": 0, "instructions": 0}
    for number, ((entry, source, parsed), row, process, child) in enumerate(
            zip(checked_units, J["units"], J["processes"][:64], CR["children"][:64])):
        name = entry["name"]
        need(row["name"] == process["name"] == name, "complete unit ordering")
        tool = str(C / "toolchain/stack-module-compiler")
        need(child == {"argv": [tool], "executable": tool, "cwd": str(C), "env": {"PATH": ""}},
             "each original compiler child executable/argv/cwd/environment")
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
        need(PR["units"][number] == {"name": name, "source": pin(source), "object": pin(obj),
                                      "stderr": pin(b"")}, "complete original product row")
        views.append(view)
        objects.append(obj)
        units.append({"name": name, "original_source": original_row, "cold_source": source_row,
                      "object": object_row, "stderr": error_row, "counts": {k: parsed[k] for k in whole_counts},
                      "imported_call_occurrences": unit_imported_calls, "decoded": view})
        R["units_decoded"] = len(units)
    need(imported_calls == I["external_calls"] == 25246, "independent all64 imported-call census")
    budget = inspector.longest(views)
    stack = {key: value for key, value in budget.items() if key != "per_function_path_bytes"}
    need(stack == J["stack"] and stack["maximum_path_bytes"] <= M.LIMITS["stack_path_bytes"]
         and stack["required_stack_bytes"] <= M.LIMITS["stack_bytes"],
         "all64 independent complete machine stack longest path")
    link = b"HIACGS01" + struct.pack("<3Q", 64, 4, 0) + b"step"
    link += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    lp = J["processes"][-1]
    lt = str(C / "toolchain/stack-linker-session")
    need(CR["children"][-1] == {"argv": [lt], "executable": lt, "cwd": str(C), "env": {"PATH": ""}},
         "original linker executable/argv/cwd/environment")
    need(lp["name"] == "link" and type(lp["exit_code"]) is int and lp["exit_code"] == 0
         and lp["started"] is True and lp["stdout_EOF"] is True and lp["stderr_EOF"] is True
         and not lp.get("timed_out", False), "complete original linker terminal state")
    need(pin(link) == {"bytes": lp["input_bytes"], "sha256": lp["input_sha256"]}
         == PR["link_payload"] and len(link) <= M.LIMITS["link_bytes"], "all64 linker payload reconstructed")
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
    proof = {"schema": "r47.channels-layout.complete64-decoded-machine-stack.v1",
             "original_source_index": Q["original_source_index"],
             "corrected_source_index": Q["corrected_source_index"], "native": Q["native"],
             "original_build": Q["build"], "original_inspector": inspector_row,
             "original_limits": M.LIMITS, "units": units, "complete_stack": budget,
             "original_processes": J["processes"], "complete_link_payload": pin(link),
             "all64_call_matrices_recomputed": True, "all64_machine_frames_decoded": True,
             "full_SOURCE_admission": None, "native_executed": False}
    raw = encode(proof)
    packed = zlib.compress(raw, 9)
    need(zlib.decompress(packed) == raw, "complete proof compression is lossless")
    proof_pin = {"compressed": put("COMPLETE64_MACHINE_STACK_PROOF.json.zlib", packed), "decoded": pin(raw)}
    R.update(status="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY", source_index=Q["corrected_source_index"],
             original_source_index=Q["original_source_index"], native=Q["native"], original65=Q["build"],
             source_summary=source_summary, whole_machine_counts=whole_counts, imported_call_occurrences=imported_calls,
             stack=stack, original_limits=M.LIMITS, original_cold_authority=actual,
             complete_machine_proof=proof_pin, all110_files_fully_read=True, all65_products_fully_read=True,
             all64_call_matrices_recomputed=True, all64_machine_frames_decoded=True,
             whole_stack_longest_path_recomputed=True, image_headroom_bytes=M.LIMITS["image_bytes"] - len(image),
             original_source_semantic_admission_inherited=False, all14_limits_unchanged=True)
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
              "corrected_source_index": Q["corrected_source_index"], "complete_machine_proof": R.get("complete_machine_proof"),
              "full_SOURCE_admission": None, "numerical_qualification": None}))
print(json.dumps({"status": R["status"], "report": report, "handoff": handoff,
                  "units_decoded": R["units_decoded"], "stack": R.get("stack"), "error": R.get("error")}, sort_keys=True))
raise SystemExit(0 if R["status"] == "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY" else 1)
