#!/usr/bin/env python3
"""Compose the current complex channels-last guard with the frozen C32 source.

This command verifies all 110 input/output files and the original 64-unit
structural contract. Complete SOURCE semantics and native behavior have separate
execution records. It neither edits the parent nor reuses compiled objects.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import resource
import signal
import stat
import time
import traceback
import types

PARENT_INDEX_SHA = "91ab9dc37b394364203dfb93bfb13aa8af0e2dc51af9ffc9d5492a47dd1e3e24"
BUILDER_SHA = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
GROUPS = {"source82": ("source82", 82), "client14": ("client14", 14),
          "canonical_client14": ("canonical-client14", 14)}
PREFIX = "tools/current_runtime/source/"
FUNCTION = "normalization_cast_layout_valid_r46_v1"
OWNER = "f64_normalization_low_r46_v1"


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def read(path, expected=None):
    path = Path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "regular unshared file required: " + str(path))
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read()
        after = os.fstat(fd)
        need((before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
             == (after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
             "input changed during complete read: " + str(path))
    finally:
        os.close(fd)
    if expected is not None:
        need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")},
             "complete input identity: " + str(path))
    return raw


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path) == raw, "complete output readback: " + str(path))
    return {"path": str(path), **pin(raw)}


def source_path(root, name):
    p = PurePosixPath(name)
    need(not p.is_absolute() and ".." not in p.parts and str(p) == name,
         "normalized indexed path")
    result = root.joinpath(*p.parts)
    need(all(not result.parents[i].is_symlink() for i in range(len(p.parts))),
         "no symlinked indexed parents")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-index", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (180, 180))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    signal.alarm(180)
    need(not sys.flags.optimize, "assertions enabled")
    started = time.monotonic()
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    phase = "parent110"
    inputs = {}
    try:
        index_raw = read(args.base_index)
        need(pin(index_raw)["sha256"] == PARENT_INDEX_SHA, "frozen physical110 index")
        original = json.loads(index_raw)
        groups = {}
        for group, (directory, count) in GROUPS.items():
            need(len(original[group]) == count, "exact indexed group population")
            groups[group] = {}
            for name, row in original[group].items():
                groups[group][name] = read(row["path"], row)
                inputs[row["path"]] = pin(groups[group][name])
        builder_raw = groups["source82"]["tools/current_runtime/build.py"]
        need(pin(builder_raw)["sha256"] == BUILDER_SHA, "unchanged original builder")
        builder = types.ModuleType("c32_original_complete_builder")
        builder.__file__ = original["source82"]["tools/current_runtime/build.py"]["path"]
        exec(compile(builder_raw, builder.__file__, "exec"), builder.__dict__)
        manifest = json.loads(groups["source82"][PREFIX + "manifest.json"])
        runtime_name = PREFIX + manifest["runtime"]["path"]
        old_runtime = groups["source82"][runtime_name]
        old_parsed = builder.parse_source(old_runtime)
        need(tuple(old_parsed[k] for k in ("functions", "blocks", "instructions"))
             == (4461, 44278, 211465), "complete physical C32 parent counts")
        phase = "complete layout function composition"
        package = Path(__file__).resolve().parent
        inverse = json.loads(read(package / "WHOLE_LAYOUT_INVERSE.json"))
        before = read(package / "LAYOUT.before.hepta")
        after = read(package / "LAYOUT.after.hepta")
        need(before == inverse["whole_before_utf8"].encode()
             and after == inverse["whole_after_utf8"].encode(), "complete layout endpoints")
        need(pin(before) == inverse["before"] and pin(after) == inverse["after"],
             "complete layout endpoint hashes")
        changed = before
        for edit in inverse["edits"]:
            a, b = edit["before_utf8"].encode(), edit["after_utf8"].encode()
            need(changed.count(a) == 1, "unique whole-body layout edit")
            changed = changed.replace(a, b, 1)
        need(changed == after, "complete layout forward")
        for edit in reversed(inverse["edits"]):
            a, b = edit["before_utf8"].encode(), edit["after_utf8"].encode()
            need(changed.count(b) == 1, "unique whole-body layout inverse")
            changed = changed.replace(b, a, 1)
        need(changed == before and old_parsed["definitions"][FUNCTION] == before,
             "complete relocated parent body retained")
        owner_entry = next(x for x in manifest["units"] if x["name"] == OWNER)
        owner_name = PREFIX + owner_entry["path"]
        old_owner = groups["source82"][owner_name]
        need(builder.parse_source(old_owner, unit=True)["definitions"][FUNCTION] == before,
             "exact relocated physical owner")
        new_groups = {g: dict(v) for g, v in groups.items()}
        for name in (runtime_name, owner_name):
            raw = groups["source82"][name]
            need(raw.count(before) == 1, "unique full function in " + name)
            updated = raw.replace(before, after, 1)
            need(updated.replace(after, before, 1) == raw, "complete file inverse")
            new_groups["source82"][name] = updated
        runtime = new_groups["source82"][runtime_name]
        parsed = builder.parse_source(runtime)
        need(set(parsed["definitions"]) == set(old_parsed["definitions"]), "all original functions")
        need({n for n in parsed["definitions"]
              if parsed["definitions"][n] != old_parsed["definitions"][n]} == {FUNCTION},
             "only intended layout body changes")
        need(tuple(parsed[k] for k in ("functions", "blocks", "instructions"))
             == (4461, 44278, 211471), "six instructions and no function/block growth")
        manifest["name"] = "complex32_channels_layout_native_integration_r47_v1"
        manifest["runtime"] = {**manifest["runtime"], "sha256": pin(runtime)["sha256"],
                                **{k: parsed[k] for k in ("functions", "blocks", "instructions")}}
        owner_entry["sha256"] = pin(new_groups["source82"][owner_name])["sha256"]
        new_groups["source82"][PREFIX + "manifest.json"] = encode(manifest)
        phase = "all110 fresh outputs and original64 source checks"
        index = {"schema": "r47.complex32-native-integration.index.v1",
                 "parent_index": {"path": str(args.base_index), **pin(index_raw)},
                 **{k: parsed[k] for k in ("functions", "blocks", "instructions")},
                 "unit_count": 64, "full_SOURCE_admission": None,
                 "compiler": None, "native": None}
        changes = []
        for group, (directory, count) in GROUPS.items():
            index[group] = {}
            for name, raw in new_groups[group].items():
                target = source_path(out / "candidate" / directory, name)
                index[group][name] = write(target, raw)
                if raw != groups[group][name]:
                    changes.append({"group": group, "path": name,
                                    "before": pin(groups[group][name]), "after": pin(raw)})
                if name.endswith(".py"):
                    ast.parse(raw, filename=str(target))
        need(len(changes) == 3 and all(x["group"] == "source82" for x in changes),
             "only aggregate, relocated unit and manifest change")
        source_root = out / "candidate" / "source82" / PREFIX
        _, units, summary = builder.check_sources(
            manifest, source_root, lambda p, sha: read(p, {"bytes": p.stat().st_size, "sha256": sha}))
        need(len(units) == 64 and len(builder.LIMITS) == 14, "original64 and original14")
        imported_calls = sum(sum(1 for name in builder.CALL.findall(raw)
                                 if name.decode() in unit["imports"])
                             for _, raw, unit in units)
        index["external_calls"] = imported_calls
        index["external_calls_definition"] = "all64 imported call occurrences, including both support units"
        index_pin = write(out / "STATIC_SOURCE_INDEX.json", encode(index))
        for group in GROUPS:
            for name, row in original[group].items():
                need(read(row["path"], row) == groups[group][name], "parent final complete readback")
        report = {"schema": "r47.complex32-native-integration.source.v1",
                  "status": "PASS_C32_CHANNELS_LAYOUT_PHYSICAL110_COMPOSITION",
                  "elapsed_seconds": time.monotonic() - started, "changed_members": changes,
                  "source_index": index_pin, "summary": summary, "limits": builder.LIMITS,
                  "all64_imported_call_occurrences": imported_calls,
                  "all110_input_output_readback": True, "all28_clients_unchanged": True,
                  "whole_function_inverse": inverse, "inputs": inputs,
                  "full_SOURCE_admission": None, "native_executed": False,
                  "compiler_executed": False}
        write(out / "REPORT.json", encode(report))
        print(json.dumps({k: report[k] for k in ("status", "elapsed_seconds", "source_index",
                                                "all64_imported_call_occurrences")}), flush=True)
    except BaseException as error:
        write(out / "FAILURE.json", encode({"phase": phase, "type": type(error).__name__,
              "message": str(error), "traceback": traceback.format_exc(), "inputs": inputs}))
        raise


if __name__ == "__main__":
    import sys
    main()
