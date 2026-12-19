#!/usr/bin/env python3
"""Isolated source-only Int64 argument composition for one fixed Bool/ordinary57 parent."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
PARENT = {"bytes": 11275912, "sha256": "598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"}
BEFORE = {"bytes": 1976, "sha256": "a01990a2128719007bacc14a714a3ce893181b0328c402c3dcf0c53220a80ac2"}
AFTER = {"bytes": 2474, "sha256": "6a851dd2e822c035fe22a7cdca43ffa04c8d7eceeccc31b3c38142beee05fe17"}
CANDIDATE = {"bytes": 11276410, "sha256": "3fde9c0e479cd05307b0ee11f3d1242be93853f83237053b8741f80544858d7e"}
TARGET = "ranknmm_restore_v1_previous_argument"
FUNCTIONS = 3435
AUDIT = {"process_attempts": 0, "network_attempts": 0}

def audit(event, arguments):
    if event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp"):
        AUDIT["process_attempts"] += 1
        raise RuntimeError("source-only composition does not launch processes")
    if event.startswith("socket."):
        AUDIT["network_attempts"] += 1
        raise RuntimeError("source-only composition does not access the network")

def need(condition, message):
    if not condition:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def unique(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value

def parse_json(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def read(path, wanted=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         "ordinary single-link input: " + str(path))
    if wanted is not None:
        need(before.st_size == wanted["bytes"], "exact input byte length: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "stable whole input: " + str(path))
    if wanted is not None:
        need(pin(raw) == wanted, "whole immutable input: " + str(path))
    return raw

def inputs():
    index_raw = read(HERE / "inputs.json")
    index = parse_json(index_raw)
    need(set(index) == {"schema", "files"} and index["schema"] ==
         "heptatorch.current3435.int64-argument.component-inputs.v1", "fixed input schema")
    need(set(p.name for p in HERE.iterdir()) == set(index["files"]) | {"inputs.json"},
         "complete isolated component census")
    raw = {}
    for name, wanted in index["files"].items():
        need(isinstance(name, str) and Path(name).name == name and name not in (".", ".."),
             "one normalized component filename")
        need(set(wanted) == {"bytes", "sha256"} and type(wanted["bytes"]) is int
             and wanted["bytes"] > 0 and re.fullmatch(r"[0-9a-f]{64}", wanted["sha256"]),
             "whole input identity")
        raw[name] = read(HERE / name, wanted)
    need({"compose.py", "before.hepta", "argument.hepta", "source-lock.json",
          "basis-source-checker.py", "basis-call-checker.py",
          "basis-dense-parser.py", "basis-ssa-slot-checker.py"} <= raw.keys(),
         "all source checker inputs")
    return index_raw, index, raw

def module(name, filename, raw):
    mod = types.ModuleType(name)
    mod.__file__ = str(HERE / filename)
    sys.modules[name] = mod
    exec(compile(raw, str(HERE / filename), "exec", dont_inherit=True, optimize=0), mod.__dict__)
    return mod

def check_changed_function(body, all_bodies):
    text = body.decode("ascii")
    header = re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)",
                          text.splitlines()[0])
    need(header is not None and header[1] == TARGET and header[3] == "u64",
         "exact changed function ABI")
    def params(value):
        if not value:
            return []
        rows = [part.split(":") for part in value.split(",")]
        need(all(len(row) == 2 and re.fullmatch(r"\w+", row[0]) and
                 row[1] in ("mutbuf", "u64", "bool") for row in rows), "typed parameter syntax")
        return rows
    blocks, order = {}, []
    current = None
    for line in text.splitlines()[1:]:
        m = re.fullmatch(r"block (\w+)\(([^)]*)\)", line)
        if m:
            need(m[1] not in blocks, "unique changed block")
            current = {"parameters": params(m[2]), "lines": []}
            blocks[m[1]] = current
            order.append(m[1])
        elif line != "end":
            need(current is not None and line.startswith("  "), "complete changed block line")
            current["lines"].append(line)
    need(header[5] in blocks and params(header[2]) == blocks[header[5]]["parameters"],
         "entry block signature")
    definitions = set()
    assignments = calls = edges = 0
    for name in order:
        block = blocks[name]
        env = {}
        for variable, kind in block["parameters"]:
            need(variable not in definitions, "unique changed SSA parameter")
            definitions.add(variable)
            env[variable] = kind
        need(block["lines"], "nonempty changed block")
        for line in block["lines"][:-1]:
            m = re.fullmatch(r'  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?', line)
            need(m is not None and m[1] not in definitions, "whole changed instruction")
            args = m[4].split(",") if m[4] else []
            need(all(arg in env for arg in args), "local changed operand definitions")
            kinds = [env[arg] for arg in args]
            attr = parse_json(m[5]) if m[5] else {}
            op = m[3]
            if op == "const":
                need(not args and m[2] == "u64" and set(attr) == {"value"}
                     and type(attr["value"]) is int and 0 <= attr["value"] < 2**64,
                     "exact u64 constant")
            elif op in ("compare.eq", "compare.gt"):
                need(kinds == ["u64", "u64"] and m[2] == "bool" and not attr,
                     "exact changed comparison types")
            elif op in ("bool.or", "bool.and"):
                need(kinds == ["bool", "bool"] and m[2] == "bool" and not attr,
                     "exact boolean types")
            elif op == "call":
                need(set(attr) == {"function"} and attr["function"] in all_bodies,
                     "existing complete callee")
                h = re.match(rb"fn \w+\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\)",
                             all_bodies[attr["function"]])
                need(h is not None, "complete actual callee ABI")
                wanted = [row.split(":")[1] for row in h[1].decode().split(",")] if h[1] else []
                need(kinds == wanted and h[2].decode() == m[2]
                     and set(h[3].decode().split(",")) <= set(header[4].split(",")),
                     "actual typed call and effect containment")
                calls += 1
            else:
                raise ValueError("unexpected changed instruction: " + op)
            definitions.add(m[1])
            env[m[1]] = m[2]
            assignments += 1
        end = block["lines"][-1]
        if end.startswith("  ret("):
            m = re.fullmatch(r"  ret\((\w+)\)", end)
            need(m is not None and env.get(m[1]) == "u64", "one exact u64 result")
        else:
            m = re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", end)
            need(m is not None and env.get(m[1]) == "bool", "exact changed branch")
            for target, values in ((m[2], m[3]), (m[4], m[5])):
                actual = values.split(",") if values else []
                need(target in blocks and all(x in env for x in actual)
                     and [env[x] for x in actual] ==
                     [kind for _, kind in blocks[target]["parameters"]],
                     "typed changed branch arguments")
                edges += 1
    return {"blocks": len(blocks), "assignments": assignments, "calls": calls,
            "edges": edges, "highest_ssa_slot": max(0, len(definitions) - 1),
            "maximum_block_arguments": max(len(x["parameters"]) for x in blocks.values())}

def compose(parent, source_files):
    need(pin(parent) == PARENT, "one exact fixed Bool plus ordinary57 parent")
    lock = parse_json(source_files["source-lock.json"])
    need(lock["parent"] == PARENT and lock["parent_functions"] == FUNCTIONS
         and lock["target"] == TARGET and lock["before"] == BEFORE and lock["after"] == AFTER,
         "fixed isolated component subject")
    before, after = source_files["before.hepta"], source_files["argument.hepta"]
    need(pin(before) == BEFORE and pin(after) == AFTER, "entire exact donor functions")
    old_region, new_region = lock["complete_edit"]["before"].encode(), lock["complete_edit"]["after"].encode()
    at = before.find(old_region)
    need(at >= 0 and before.count(old_region) == 1 and after.count(new_region) == 1
         and before[:at] + old_region + before[at + len(old_region):] == before,
         "one exact complete function edit")
    need(before.replace(old_region, new_region, 1) == after
         and after.replace(new_region, old_region, 1) == before
         and after[:at] + old_region + after[at + len(new_region):] == before,
         "function forward and global plus coordinate inverses")
    P = module("_i64_current_original_parser", "basis-dense-parser.py", source_files["basis-dense-parser.py"])
    S = module("_i64_current_original_ssa", "basis-source-checker.py", source_files["basis-source-checker.py"])
    A = module("_i64_current_original_calls", "basis-call-checker.py", source_files["basis-call-checker.py"])
    V = module("_i64_current_original_slots", "basis-ssa-slot-checker.py", source_files["basis-ssa-slot-checker.py"])
    original = P.parse_source(parent)
    old = original["definitions"]
    need(len(old) == FUNCTIONS and old[TARGET] == before, "complete parent census and exact old target")
    for name, wanted in lock["preserved_current_bodies"].items():
        need(name in old and pin(old[name]) == wanted, "complete current dependency: " + name)
    point = parent.find(before)
    need(point >= 0 and parent.count(before) == 1, "unique whole target in parent")
    derived = parent[:point] + after + parent[point + len(before):]
    need(pin(derived) == CANDIDATE and lock["candidate_sha256"] == CANDIDATE["sha256"]
         and lock["expected_candidate_bytes"] == CANDIDATE["bytes"],
         "exact independently composed whole candidate")
    current = P.parse_source(derived)
    new = current["definitions"]
    need(len(derived) == PARENT["bytes"] + AFTER["bytes"] - BEFORE["bytes"]
         and len(new) == FUNCTIONS and list(old) == list(new), "whole candidate length and function order")
    need([name for name in old if old[name] != new[name]] == [TARGET]
         and original["signatures"] == current["signatures"], "every other whole body and every original ABI")
    need(derived.count(after) == 1 and derived.replace(after, before, 1) == parent
         and derived[:point] + before + derived[point + len(after):] == parent,
         "whole global and coordinate inverse")
    provenance, highest = [], 0
    for name, body in new.items():
        S.check_function(name, body)
        slot = V.highest_slot(body)
        need(slot <= V.LIMIT == 2047, "unchanged compiler SSA capacity")
        highest = max(highest, slot)
        provenance.append({"name": name, "before": pin(old[name]), "after": pin(body),
                           "changed": old[name] != body, "highest_ssa_slot": slot})
    external = A.check_calls({n: b.decode("ascii") for n, b in old.items()},
                             {n: b.decode("ascii") for n, b in new.items()})
    typed = check_changed_function(after, new)
    need(typed["highest_ssa_slot"] <= 2047 and typed["maximum_block_arguments"] <= 16,
         "changed function retains original compiler limits")
    report = {"schema": "heptatorch.current3435.int64-argument.complete-source-composition.v1",
              "status": "PASS_EXACT_INT64_ARGUMENT_SOURCE_COMPOSITION_ONLY",
              "parent": pin(parent), "candidate": pin(derived), "functions": FUNCTIONS,
              "changed": [TARGET], "added": [], "unchanged_complete_function_bodies": FUNCTIONS - 1,
              "complete_original_ABIs_preserved": True, "whole_global_and_coordinate_inverses": True,
              "function_global_and_coordinate_inverses": True, "whole_function_order_preserved": True,
              "all_original_SSA_checks": FUNCTIONS, "highest_ssa_slot": highest,
              "original_ssa_slot_limit": 2047, "original_call_arity_and_acyclic_DAG": True,
              "unchanged_original_external_dependencies": external, "changed_function_types": typed,
              "whole_edit": {"at": point, "before": before.decode("ascii"), "after": after.decode("ascii")},
              "unchanged_admission_closure": lock["admission_closure"],
              "complete_function_provenance": provenance,
              "default_runtime_promoted": False, "partition_regenerated": False,
              "compiler_executed": False, "native_executed": False, "Torch_executed": False}
    return derived, report

def write(path, raw):
    with Path(path).open("xb") as output:
        output.write(raw)
    need(read(path) == raw, "complete output readback")
    return pin(raw)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    sys.addaudithook(audit)
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    original_index, index, source_files = inputs()
    parent = read(args.parent, PARENT)
    output = args.output.absolute()
    need(not output.exists() and not output.is_symlink() and output != HERE
         and HERE not in output.parents and args.parent.resolve() not in output.parents,
         "fresh independent output directory")
    output.mkdir(parents=True, exist_ok=False)
    report = {"schema": "heptatorch.current3435.int64-argument.complete-source-composition.v1",
              "status": "FAIL_SOURCE_COMPOSITION", "parent": pin(parent),
              "default_runtime_promoted": False, "compiler_executed": False,
              "native_executed": False, "Torch_executed": False}
    try:
        derived, report = compose(parent, source_files)
        write(output / "aggregate.hepta", derived)
        need(read(args.parent, PARENT) == parent and read(HERE / "inputs.json") == original_index,
             "complete parent and component index unchanged")
        for name, wanted in index["files"].items():
            need(read(HERE / name, wanted) == source_files[name], "every component input unchanged")
        need(AUDIT == {"process_attempts": 0, "network_attempts": 0}, "no network or child process")
        report.update(all_inputs_unchanged=True, input_manifest=pin(original_index), audit=dict(AUDIT))
    except BaseException:
        report["status"] = "FAIL_SOURCE_COMPOSITION"
        report["error"] = traceback.format_exc()
        report["audit"] = dict(AUDIT)
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    identity = write(output / "report.json", raw)
    print(json.dumps({"status": report["status"], "report": identity,
                      "candidate": report.get("candidate"), "native_executed": False}, sort_keys=True),
          flush=True)
    return int(report["status"] != "PASS_EXACT_INT64_ARGUMENT_SOURCE_COMPOSITION_ONLY")

if __name__ == "__main__":
    raise SystemExit(main())
