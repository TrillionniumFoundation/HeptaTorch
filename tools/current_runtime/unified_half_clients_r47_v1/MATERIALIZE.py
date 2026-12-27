"""Materialize the exact unified half clients and optionally bind a checked source82."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

NAMESPACE = "tools/current_runtime/unified_half_clients_r47_v1"
SPEC_PIN = (723493, "9aeaf7e932adfdfce8635dd20861cdd53fbda31d5139b63e87adb798fd36c414")
ENDPOINTS = "tools/current_runtime/unified_public_interfaces_r47_v1/SOURCE_ENDPOINTS.json"
ENDPOINT_PIN = (13728, "65ac31ce299acf2d6fc5e6896b1229c80f06692d183a4cb6a694bd747abcfb9b")
BUILDER = "tools/current_runtime/build.py"
BUILDER_PIN = (18797, "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")
RUNTIME = "tools/current_runtime/source/runtime.hepta"
MANIFEST = "tools/current_runtime/source/manifest.json"
PREFIX = "tools/current_runtime/source/"
MEMBER = "heptatorch/_tensor.py"
GROUPS = (("matching", "client14"), ("canonical", "canonical_client14"))
LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,
          "instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,
          "parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
          "stack_path_bytes":8384512,"stack_reserve_bytes":4096}

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def identity(row):
    return {key: row[key] for key in ("bytes", "sha256")}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def pairs(rows):
    result = {}
    for key, value in rows:
        need(key not in result, "duplicate JSON member")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=pairs)

def absolute(path):
    return Path(os.path.abspath(os.fspath(path)))

def no_links(path):
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "absolute non-symlink path required: " + str(path))

def relative(name):
    path = Path(name)
    need(not path.is_absolute() and ".." not in path.parts and path.as_posix() == name,
         "normalized relative member required")
    return path

def read(path, expected=None):
    no_links(path)
    with path.open("rb") as source:
        before = os.fstat(source.fileno())
        need(stat.S_ISREG(before.st_mode), "regular input required")
        raw = source.read()
        after = os.fstat(source.fileno())
    current = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) == getattr(current, key)
             for key in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "input changed while reading")
    if expected is not None:
        expected = dict(bytes=expected[0], sha256=expected[1]) if isinstance(expected, tuple) else identity(expected)
        need(pin(raw) == expected, "complete file identity mismatch: " + str(path))
    return raw

def members(root):
    no_links(root)
    need(root.is_dir(), "input directory required")
    result = set()
    for path in root.rglob("*"):
        no_links(path)
        mode = path.lstat().st_mode
        need(stat.S_ISREG(mode) or stat.S_ISDIR(mode), "ordinary input member required")
        if stat.S_ISREG(mode):
            result.add(path.relative_to(root).as_posix())
    return result

def write(path, raw):
    no_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as destination:
        destination.write(raw)
        destination.flush()
        os.fsync(destination.fileno())
    need(read(path) == raw, "complete output readback mismatch")
    return dict(path=str(path), **pin(raw))

def apply(raw, edits):
    result = raw
    for edit in edits:
        before, after = edit["before"].encode(), edit["after"].encode()
        need(result.count(before) == 1, "unique edit preimage required")
        result = result.replace(before, after, 1)
        need(result.count(after) == 1, "unique edit postimage required")
    restored = result
    for edit in reversed(edits):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(restored.count(after) == 1, "unique inverse preimage required")
        restored = restored.replace(after, before, 1)
    need(restored == raw, "whole-file inverse mismatch")
    return result

def source_gate(source, recorded, base):
    need(len(source) == 82 and recorded["unit_count"] == 64 and recorded["limits"] == LIMITS,
         "original 82 source files, 64 units and 14 limits required")
    need(pin(source[BUILDER]) == dict(bytes=BUILDER_PIN[0], sha256=BUILDER_PIN[1]),
         "original 18797-byte builder required")
    ast.parse(source[BUILDER])
    module = types.ModuleType("_half_clients_original_builder")
    module.__file__ = str(base / BUILDER)
    sys.modules[module.__name__] = module
    exec(compile(source[BUILDER], module.__file__, "exec"), module.__dict__)
    need(module.LIMITS == LIMITS, "builder limits changed")
    root = base / PREFIX
    def bind(path, digest):
        raw = source[PREFIX + path.relative_to(root).as_posix()]
        need(pin(raw)["sha256"] == digest, "original source binding mismatch")
        return raw
    raw, units, summary = module.check_sources(parse(source[MANIFEST]), root, bind)
    need(raw == source[RUNTIME] and len(units) == 64, "original source gate membership")
    for key in ("functions", "blocks", "instructions"):
        need(module.parse_source(raw)[key] == recorded[key], "source count mismatch")
    return summary

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--unified-clients", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-assembly", type=Path)
    parser.add_argument("--source-index", type=Path)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "invoke with python3 -I -S -B")
    need(bool(args.source_assembly) == bool(args.source_index),
         "--source-assembly and --source-index must be supplied together")
    repository, unified, output = map(absolute, (args.repository, args.unified_clients, args.output))
    inputs = [repository, unified]
    if args.source_assembly:
        source_root, index_path = map(absolute, (args.source_assembly, args.source_index))
        inputs.extend((source_root, index_path))
    for path in (*inputs, output):
        no_links(path)
    need(not output.exists(), "fresh output required")
    for path in inputs:
        need(path != output and path not in output.parents and output not in path.parents,
             "output must be outside inputs")
    spec_path = repository / NAMESPACE / "COMPLETE_SOURCE_EDITS.json"
    spec_raw = read(spec_path, SPEC_PIN)
    endpoint_raw = read(repository / ENDPOINTS, ENDPOINT_PIN)
    spec, endpoints = parse(spec_raw), parse(endpoint_raw)
    need(spec["revision"] == "v3_physical_failure_metadata", "fixed source revision required")
    originals, candidates, transitions = {}, {}, {}
    for role, group in GROUPS:
        expected = endpoints["after"][group]
        need(len(expected) == 14 and members(unified / group) == set(expected),
             "complete original unified14 membership")
        before = {name: read(unified / group / relative(name), row) for name, row in expected.items()}
        row = spec["roles"][role]
        need(before[MEMBER] == row["whole_original_file_utf8"].encode()
             and pin(before[MEMBER]) == identity(row["original_file"]),
             "whole original Tensor source mismatch")
        after = dict(before)
        after[MEMBER] = apply(before[MEMBER], row["edits"])
        need(after[MEMBER] == row["whole_candidate_file_utf8"].encode()
             and pin(after[MEMBER]) == identity(row["candidate_file"]),
             "whole candidate Tensor source mismatch")
        first = apply(apply(before[MEMBER], row["backward_edits"]), row["frontend_edits"])
        second = apply(apply(before[MEMBER], row["frontend_edits"]), row["backward_edits"])
        need(first == second == after[MEMBER], "frontend/backward application orders differ")
        candidate_path = repository / NAMESPACE / role / MEMBER
        need(read(candidate_path, row["candidate_file"]) == after[MEMBER], "published candidate mismatch")
        for name in before:
            ast.parse(before[name], filename=group + "/before/" + name)
            ast.parse(after[name], filename=group + "/after/" + name)
        originals[group], candidates[group] = before, after
        transitions[group] = dict(
            before={name: pin(raw) for name, raw in before.items()},
            after={name: pin(raw) for name, raw in after.items()},
            changed=[name for name in before if before[name] != after[name]],
            full_forward_inverse=True, both_edit_orders_equal=True)
    source, source_index, source_index_raw = None, None, None
    if args.source_assembly:
        source_index_raw = read(index_path)
        source_index = parse(source_index_raw)
        need(source_index["schema"] == "r47.portable-combined-cast-half-view-source.v1",
             "combined source index required")
        need(members(source_root / "source82") == set(source_index["source82"]),
             "complete original source82 membership")
        source = {name: read(source_root / "source82" / relative(name), row)
                  for name, row in source_index["source82"].items()}
    output.mkdir(parents=True)
    def audit(event, audit_args):
        if event in ("subprocess.Popen", "os.system", "os.fork", "os.forkpty") or event.startswith(
                ("socket.connect", "os.exec", "os.spawn")):
            raise RuntimeError("client materialization forbids compiler/native/network execution")
    sys.addaudithook(audit)
    try:
        selected = {}
        for group, files in candidates.items():
            selected[group] = {name: write(output / group / relative(name), raw)
                               for name, raw in files.items()}
        original_gate = None
        assembly_index = None
        if source is not None:
            original_gate = source_gate(source, source_index, source_root / "source82")
            source_map = {name: write(output / "candidate/source82" / relative(name), raw)
                          for name, raw in source.items()}
            assembly_clients = {}
            for _, group in GROUPS:
                directory = "canonical-client14" if group == "canonical_client14" else group
                assembly_clients[group] = {
                    name: write(output / "candidate" / directory / relative(name), raw)
                    for name, raw in candidates[group].items()}
            assembly_index = dict(schema="r47.combined-source-unified-half-clients.v1",
                status="PASS_ORIGINAL_SOURCE_GATES_AND_CLIENT_SYNTAX_ONLY",
                source82=source_map, **assembly_clients,
                **{key: source_index[key] for key in ("functions", "blocks", "instructions", "external_calls")},
                unit_count=64, limits=LIMITS, actual_cold=None, actual_native=None, actual_full_SOURCE=None)
        for group, files in originals.items():
            need(members(unified / group) == set(files), "original client membership changed")
            for name, raw in files.items():
                need(read(unified / group / name) == raw, "original client bytes changed")
        need(read(spec_path) == spec_raw and read(repository / ENDPOINTS) == endpoint_raw,
             "control inputs changed")
        if source is not None:
            need(read(index_path) == source_index_raw, "source index changed")
            need(members(source_root / "source82") == set(source), "source membership changed")
            for name, raw in source.items():
                need(read(source_root / "source82" / name) == raw, "source input changed")
        if assembly_index is not None:
            write(output / "STATIC_SOURCE_INDEX.json", encode(assembly_index))
        index = dict(schema="r47.unified-half-clients-source-index.v1", **selected,
                     source_edits=pin(spec_raw), endpoints=pin(endpoint_raw),
                     client_count=28, actual_native=None, actual_full_SOURCE=None)
        ix = write(output / "CLIENT_INDEX.json", encode(index))
        write(output / "SOURCE_TRANSITIONS.json", encode(transitions))
        report = dict(status="PASS_CLIENT_SOURCE_AND_SYNTAX_ONLY",
            clients=ix, complete_client28_forward_inverse=True,
            half_physical_failure_metadata=True, original_source_gate=original_gate,
            source82_unchanged=source is not None, integrated_candidate=assembly_index is not None,
            original_native_results_transferred=False, compiler_executed=False,
            native_executed=False, full_SOURCE=None)
        receipt = write(output / "REPORT.json", encode(report))
        print(json.dumps(dict(report=receipt, clients=ix), sort_keys=True), flush=True)
        return 0
    except BaseException as error:
        write(output / "FAILURE.json", encode(dict(status="CLIENT_MATERIALIZATION_FAILED",
            error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc(),
            preserved_output_directory=str(output), compiler_executed=False, native_executed=False)))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
