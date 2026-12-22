#!/usr/bin/env python3
"""Replay the recorded whole-function partition from the public Joint3892 source."""
import argparse
import hashlib
import json
import os
import re
import stat
import types
from collections import Counter
from pathlib import Path, PurePosixPath

PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
            "st_mtime_ns", "st_ctime_ns", "st_uid", "st_gid")

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode()

def decode(data):
    def pairs(items):
        out = {}
        for key, value in items:
            require(key not in out, "duplicate JSON key: " + key)
            out[key] = value
        return out
    return json.loads(data, object_pairs_hook=pairs)

def child(root, relative):
    require(isinstance(relative, str), "path must be text")
    rel = PurePosixPath(relative)
    require(relative and not rel.is_absolute() and ".." not in rel.parts
            and str(rel) == relative, "invalid relative path: " + relative)
    path = root
    for part in rel.parts:
        path = path / part
        require(not path.is_symlink(), "symlink component: " + str(path))
    return path

def physical(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
            "input must be an ordinary single-link file: " + str(path))
    return {key: str(getattr(info, key)) for key in PHYSICAL}

def save(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with path.open("xb") as handle:
        require(handle.write(data) == len(data), "short write")
        handle.flush()
        os.fsync(handle.fileno())
    path.chmod(0o600)
    require(path.read_bytes() == data, "output readback differs")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", required=True, type=Path,
                        help="public developer workspace's source directory")
    parser.add_argument("--output", required=True, type=Path,
                        help="new directory for candidate and verification report")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    parent = args.parent.resolve(strict=True)
    output = args.output.absolute()
    require(not output.exists() and not output.is_symlink(),
            "output must be absent: " + str(output))
    require(not output.is_relative_to(parent) and not parent.is_relative_to(output),
            "parent and output must not contain each other")
    bound = {}

    def bind(path, expected=None):
        path = Path(path)
        before = physical(path)
        raw = path.read_bytes()
        require(physical(path) == before, "input changed while reading: " + str(path))
        actual = digest(raw)
        if isinstance(expected, str):
            require(actual == expected, "SHA mismatch: " + str(path))
        elif expected is not None:
            require(len(raw) == expected["bytes"] and actual == expected["sha256"],
                    "size/SHA mismatch: " + str(path))
        if path in bound:
            require(bound[path]["raw"] == raw and bound[path]["physical"] == before,
                    "input changed between reads: " + str(path))
        else:
            bound[path] = {"raw": raw, "physical": before}
        return raw

    index = decode(bind(here / "SOURCE_INPUTS.json"))
    require(index["schema"] == "heptatorch.partition-capsule-inputs.v1",
            "wrong capsule index schema")
    capsule = {}
    for entry in index["files"]:
        name = entry["path"]
        require(name not in capsule, "duplicate index path")
        capsule[name] = bind(child(here, name), entry)
    require(capsule["apply.py"] == bind(Path(__file__)),
            "entry is not the indexed source")
    contract = decode(capsule["contract.json"])
    moves = decode(capsule["moves.json"])
    expected_units = decode(capsule["units.json"])
    before_manifest = capsule["before-manifest.json"]
    expected_manifest = capsule["after-manifest.json"]
    source = child(parent, "tools/current_runtime/source")
    old_manifest_raw = bind(source / "manifest.json", contract["parent_manifest"])
    require(old_manifest_raw == before_manifest, "whole parent manifest differs")
    manifest = decode(old_manifest_raw)
    for entry in manifest["units"]:
        child(source, entry["path"])
    child(source, manifest["runtime"]["path"])
    builder_path = child(parent, "tools/current_runtime/build.py")
    builder_raw = bind(builder_path, contract["builder"])
    inspector_raw = bind(child(parent, "tools/stack_budget/inspect_stack.py"),
                         contract["inspector"])
    builder = types.ModuleType("fixed_original_builder")
    builder.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), "exec"), builder.__dict__)
    require(builder.LIMITS == contract["limits"] and len(builder.LIMITS) == 14,
            "original fourteen limits differ")
    runtime, units, summary = builder.check_sources(manifest, source, bind)
    require(len(runtime) == contract["runtime"]["bytes"]
            and digest(runtime) == contract["runtime"]["sha256"],
            "whole runtime differs")
    require(summary["functions"] == 3847 and len(units) == 31,
            "wrong parent function/unit count")
    definitions = builder.parse_source(runtime)["definitions"]
    by_unit = {entry["name"]: (entry, raw, parsed) for entry, raw, parsed in units}
    require(len(by_unit) == 31, "duplicate parent unit")
    core_units = [name for name in by_unit if name not in builder.SUPPORT]
    require(len(core_units) == 29, "wrong support partition")
    dependencies = {key: set(value) for key, value in summary["module_dependencies"].items()}
    order = []
    while len(order) < len(units):
        ready = sorted(name for name, deps in dependencies.items()
                       if name not in order and deps <= set(order))
        require(bool(ready), "cyclic parent dependencies")
        order.extend(ready)
    rank = {name: i for i, name in enumerate(order)}
    where = {name: unit for unit in core_units
             for name in by_unit[unit][2]["definitions"]}
    require(len(where) == len(definitions) == 3847, "incomplete core coverage")
    original_where = dict(where)
    members = {unit: set(by_unit[unit][2]["definitions"]) for unit in core_units}
    providers = {name: unit for unit, (_, _, parsed) in by_unit.items()
                 for name in parsed["exports"]}
    provider_bodies = {name: parsed["definitions"][name]
                       for _, _, parsed in units for name in parsed["exports"]}
    imports = {}
    for name, body in provider_bodies.items():
        match = builder.HEADER.match(body)
        require(match is not None, "invalid provider signature")
        imports[name] = (b"fn " + match[1] + b"(" + match[2] + b") -> ("
                         + match[3] + b") effects(" + match[4] + b") external()\n")
    calls = {name: Counter(target.decode() for target in builder.CALL.findall(body))
             for name, body in definitions.items()}
    for unit in builder.SUPPORT:
        parsed = by_unit[unit][2]
        calls["@" + unit] = Counter(
            target.decode() for body in parsed["definitions"].values()
            for target in builder.CALL.findall(body)
            if target.decode() in parsed["imports"])
        for name in parsed["imports"]:
            calls["@" + unit].setdefault(name, 0)

    def location(name):
        return where[name] if name in where else (
            name[1:] if name.startswith("@") else providers[name])

    def call_count():
        return sum(count for name, targets in calls.items()
                   for target, count in targets.items()
                   if location(name) != location(target))

    stats = {name: {"instructions": body.count(b" = "),
                    "blocks": len(re.findall(rb"^block ", body, re.M)),
                    "bytes": len(body)} for name, body in definitions.items()}
    headers = {unit: raw[:raw.index(b"\n") + 1]
               for unit, (_, raw, _) in by_unit.items()}

    def metrics(unit, local):
        external = set()
        for name in local:
            external.update(calls[name])
        external -= local
        return {
            "functions": len(local) + len(external), "definitions": len(local),
            "imports": len(external),
            "blocks": sum(stats[name]["blocks"] for name in local),
            "instructions": sum(stats[name]["instructions"] for name in local),
            "source_bytes": len(headers[unit]) + len(
                b"exports(" + b",".join(name.encode() for name in sorted(local)) + b")\n")
                + sum(len(imports[name]) for name in external)
                + sum(stats[name]["bytes"] for name in local)}

    count = call_count()
    require(count == contract["calls_before"] == 32707, "parent call count differs")
    require(len(moves) == 62, "wrong accepted move count")
    events = []
    for number, move in enumerate(moves):
        require(move["kind"] in ("single-function", "closure-group"), "invalid move kind")
        updates = {}
        affected = set()
        for item in move["functions"]:
            name, destination = item["name"], item["to"]
            require(name not in updates and name in where and destination in members,
                    "invalid/duplicate move")
            require(where[name] == item["from"] and destination != where[name],
                    "move origin differs")
            require(digest(definitions[name]) == item["body_sha256"],
                    "move body differs")
            updates[name] = destination
            affected.update((where[name], destination))
            events.append(name)
        require(bool(updates), "empty move")
        for name in updates:
            members[where[name]].remove(name)
        for name, destination in updates.items():
            where[name] = destination
            members[destination].add(name)
        for unit in affected:
            current = metrics(unit, members[unit])
            require(current["definitions"] > 0 and all(
                current[key] <= builder.LIMITS[key]
                for key in ("functions", "blocks", "instructions", "source_bytes")),
                "move exceeds an unchanged module limit")
        require(all(rank[location(target)] <= rank[location(name)]
                    for name, targets in calls.items() for target in targets),
                "move breaks original topological order")
        after = call_count()
        require(after == move["calls_after"] and count - after == move["gain"]
                and move["gain"] > 0, "saved move cost differs at " + str(number))
        count = after
    require(count == contract["calls_after"] == 32418, "final call count differs")
    require(len(events) == 107 and len(set(events)) == 104
            and sum(where[name] != original_where[name] for name in where) == 103,
            "final assignment differs")
    new_manifest = decode(old_manifest_raw)
    new_manifest["name"] += "-whole-function-call-partition-r36-v1"
    new_manifest.pop("expected_native_sha256", None)
    outputs = {}
    records = []
    inverse = []
    for entry in new_manifest["units"]:
        unit = entry["name"]
        _, old_raw, old_parsed = by_unit[unit]
        if unit in builder.SUPPORT:
            raw = old_raw
        else:
            ordered = [name for name in old_parsed["definitions"] if where[name] == unit]
            ordered += sorted(name for name in members[unit] if original_where[name] != unit)
            require(set(ordered) == members[unit] and len(ordered) == len(members[unit]),
                    "ordered placement differs")
            external = set().union(*(set(calls[name]) for name in ordered)) - set(ordered)
            raw = (headers[unit] + b"exports(" + b",".join(name.encode() for name in ordered)
                   + b")\n" + b"".join(imports[name] for name in sorted(external))
                   + b"".join(definitions[name] for name in ordered))
            parsed = builder.parse_source(raw, unit=True)
            require(parsed["definitions"] == {name: definitions[name] for name in ordered},
                    "emitted whole function body differs")
            first = next(iter(old_parsed["definitions"].values()))
            prefix = old_raw[:old_raw.index(first)]
            require(prefix + b"".join(definitions[name] for name in old_parsed["definitions"])
                    == old_raw, "original whole unit inverse differs")
            inverse.append((unit, prefix, list(old_parsed["definitions"]), old_raw))
        if raw != old_raw:
            entry.pop("expected_object_sha256", None)
        entry["sha256"] = digest(raw)
        require(entry["path"] not in outputs, "duplicate output path")
        outputs[entry["path"]] = raw
        records.append({
            "name": unit, "before_sha256": digest(old_raw), "after_sha256": digest(raw),
            "changed": raw != old_raw,
            "before": {"functions": len(old_parsed["signatures"]),
                       "definitions": len(old_parsed["definitions"]),
                       "imports": len(old_parsed["imports"]), "blocks": old_parsed["blocks"],
                       "instructions": old_parsed["instructions"], "source_bytes": len(old_raw)},
            "after": metrics(unit, members[unit]) if unit in members else None})
    require(json_bytes(records) == capsule["units.json"], "whole unit metrics differ")
    new_manifest_raw = json_bytes(new_manifest)
    require(new_manifest_raw == expected_manifest, "whole target manifest differs")
    require(len(new_manifest_raw) == contract["manifest"]["bytes"]
            and digest(new_manifest_raw) == contract["manifest"]["sha256"],
            "target manifest pin differs")
    for path, state in bound.items():
        require(physical(path) == state["physical"] and path.read_bytes() == state["raw"],
                "input changed before publication: " + str(path))
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    candidate = output / "candidate"
    target_source = candidate / "tools/current_runtime/source"
    save(candidate / "tools/current_runtime/build.py", builder_raw)
    save(candidate / "tools/stack_budget/inspect_stack.py", inspector_raw)
    save(target_source / "runtime.hepta", runtime)
    for relative, raw in outputs.items():
        save(child(target_source, relative), raw)
    save(target_source / "manifest.json", new_manifest_raw)
    after_runtime, after_units, after_summary = builder.check_sources(
        new_manifest, target_source, bind)
    require(after_runtime == runtime and after_summary["complete_core_bodies_matched"] == 3847,
            "fresh output source check differs")
    after_bodies = {name: body for entry, _, parsed in after_units
                    if entry["name"] not in builder.SUPPORT
                    for name, body in parsed["definitions"].items()}
    require(after_bodies == definitions, "complete core body mapping differs")
    inverse_records = []
    for unit, prefix, names, old_raw in inverse:
        rebuilt = prefix + b"".join(after_bodies[name] for name in names)
        require(rebuilt == old_raw, "whole original unit inverse differs: " + unit)
        inverse_records.append({"name": unit, "bytes": len(rebuilt),
                                "sha256": digest(rebuilt), "equal": True})
    output_files = []
    for relative in ("tools/current_runtime/build.py", "tools/stack_budget/inspect_stack.py",
                     "tools/current_runtime/source/runtime.hepta",
                     "tools/current_runtime/source/manifest.json"):
        raw = bind(candidate / relative)
        output_files.append({"path": relative, "bytes": len(raw), "sha256": digest(raw)})
    for entry in new_manifest["units"]:
        relative = "tools/current_runtime/source/" + entry["path"]
        raw = bind(candidate / relative, entry["sha256"])
        output_files.append({"path": relative, "bytes": len(raw), "sha256": digest(raw)})
    snapshots = []
    for path, state in bound.items():
        require(physical(path) == state["physical"] and path.read_bytes() == state["raw"],
                "input/output changed during verification: " + str(path))
        snapshots.append({"path": str(path), "bytes": len(state["raw"]),
                          "sha256": digest(state["raw"]), "physical": state["physical"]})
    report = {
        "schema": "heptatorch.public-whole-function-partition-replay.v1",
        "status": "PASS_EXACT_RECORDED_PARTITION_AND_COMPLETE_UNIT_INVERSE",
        "parent": str(parent), "candidate": str(candidate),
        "public_parent_commit": contract["public_parent_commit"],
        "runtime": contract["runtime"], "parent_manifest": contract["parent_manifest"],
        "manifest": contract["manifest"], "output_files": output_files,
        "complete_core_functions": 3847, "units": 31, "accepted_moves": 62,
        "move_events": len(events), "mentioned_functions": len(set(events)),
        "final_placement_changes": 103, "changed_units": [
            item["name"] for item in records if item["changed"]],
        "source_external_call_count_before": 32707,
        "source_external_call_count_after": count,
        "all_recorded_move_gains_recomputed": True,
        "original_topological_order_preserved": True,
        "fixed_topological_order": order,
        "whole_original_runtime_byte_identical": True,
        "all_3847_core_function_bodies_byte_identical": True,
        "whole_original_core_unit_inverse": inverse_records,
        "support_units_byte_identical": True,
        "limits": builder.LIMITS, "all_fourteen_limits_unchanged": True,
        "all_input_and_output_bytes_and_physical_fields_unchanged": True,
        "bindings": snapshots,
        "native_Torch_compiler_executed": False,
        "placement_search_executed": False,
        "source33_original35_default_promoted": False,
        "whole_pytorch_rewrite_complete": False}
    save(output / "report.json", json_bytes(report))
    print(json.dumps({"status": report["status"], "candidate": str(candidate),
                      "functions": 3847, "units": 31, "moves": 62,
                      "manifest": contract["manifest"],
                      "report": {"path": str(output / "report.json"),
                                 "bytes": len(json_bytes(report)),
                                 "sha256": digest(json_bytes(report))}},
                     sort_keys=True, allow_nan=False))

if __name__ == "__main__":
    main()
