#!/usr/bin/env python3
"""Apply one exact dtype0..3 geometry branch and execute the original-G proof."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
SOURCE_SCHEMA = "heptatorch.source33.r45-geometry.source-repair.v1"
SOURCE_STATUS = "PASS_COMPLETE_SOURCE70_R45_GEOMETRY_AND_ORIGINAL_G_ONLY"
SOURCE_ROOT = "tools/current_runtime/source/"
UNIT = SOURCE_ROOT + "units/scan3920v1_01.hepta"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
TARGETS = ("r45_f64leafview_geometry",)
AUTHORITY = dict(native_compilation=False, original_SOURCE33=False, Torch=False,
                 runtime_qualification=False, full_pytorch_rewrite=False)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "duplicate JSON key")
        value[key] = item
    return value


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def same(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def relative(root, name):
    need(type(name) is str and name and "\\" not in name, "relative path")
    p = PurePosixPath(name)
    need(not p.is_absolute() and str(p) == name and ".." not in p.parts, "normalized relative path")
    return root.joinpath(*p.parts)


def no_links(path):
    need(path.is_absolute() and ".." not in path.parts, "normalized absolute path required")
    for parent in (path, *path.parents):
        need(not parent.is_symlink(), "symlinked path")


def fields(st):
    return {name: str(getattr(st, name)) for name in STAT_FIELDS}


class Custody:
    def __init__(self):
        self.files = {}

    def read(self, path, expected=None, limit=32 << 20):
        path = Path(path)
        no_links(path)
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular file required")
        need(0 <= before.st_size <= limit, "complete file exceeds fixed byte bound")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as stream:
            need(fields(os.fstat(stream.fileno())) == fields(before), "file changed before open")
            raw = stream.read(limit + 1)
            after = os.fstat(stream.fileno())
        need(len(raw) == before.st_size and fields(before) == fields(after)
             == fields(path.lstat()), "file changed during whole read")
        actual = identity(raw)
        if expected is not None:
            need(type(expected) is dict and type(expected.get("bytes")) is int, "typed expected identity")
            for key in ("bytes", "sha256"):
                need(type(expected[key]) is type(actual[key]) and expected[key] == actual[key],
                     "whole file identity mismatch")
            if "blob_sha" in expected:
                need(type(expected["blob_sha"]) is str and expected["blob_sha"] == actual["blob_sha"],
                     "whole Git identity mismatch")
        fact = dict(path=str(path), identity=actual, stat=fields(after))
        need(str(path) not in self.files or same(self.files[str(path)], fact), "input custody changed")
        self.files[str(path)] = fact
        return raw

    def stable(self):
        before = dict(self.files)
        for path, fact in before.items():
            self.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        need(same(before, self.files), "complete input custody changed")


def inventory(root):
    root = Path(root)
    no_links(root)
    need(root.is_dir(), "source directory required")
    files = []
    def walk(directory):
        entries = sorted(directory.iterdir(), key=lambda p: p.name)
        for path in entries:
            st = path.lstat()
            if stat.S_ISDIR(st.st_mode):
                walk(path)
            else:
                need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "unexpected source tree node")
                files.append(path.relative_to(root).as_posix())
    walk(root)
    return sorted(files)


def whole_tree(custody, root, expected):
    need(type(expected) is dict and inventory(root) == sorted(expected), "exact source file roster")
    raw = {name: custody.read(relative(root, name), pin) for name, pin in expected.items()}
    need(inventory(root) == sorted(expected), "source roster changed during read")
    return raw


def put(path, raw, mode=0o600):
    path = Path(path)
    no_links(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "short output write")
        stream.flush()
        os.fsync(stream.fileno())
    check = Custody()
    need(check.read(path, identity(raw)) == raw, "whole output write/readback")
    return dict(path=str(path), **identity(raw))


def load_module(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def bind_input(repository, input_path, input_sha256, program_role, custody, caller_file):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "actual isolated -I -B -S Python required")
    repository = Path(repository).absolute()
    no_links(repository)
    need(repository.is_dir(), "repository root")
    input_path = Path(input_path).absolute()
    raw = custody.read(input_path, limit=1 << 20)
    need(identity(raw)["sha256"] == input_sha256, "CLI input SHA256 mismatch")
    value = decode(raw)
    need(value["schema"] == "heptatorch.source33.r45-geometry.input.v1",
         "repair input schema")
    need(same(value["authority"], AUTHORITY), "source-only input authority")
    program = value["programs"][program_role]
    own_path = relative(repository, program["path"])
    need(own_path == Path(caller_file).absolute(), "exact current program path")
    custody.read(own_path, program, 1 << 20)
    for pin in value["fixed_dependencies"]:
        custody.read(relative(repository, pin["path"]), pin, 1 << 20)
    return repository, value


def calculate(repository, I, parent_source, parent_client, custody):
    contract = decode(custody.read(relative(repository, I["original_contract"]["path"]),
                                  I["original_contract"], 1 << 20))
    proof = decode(custody.read(relative(repository, I["original_source_proof"]["path"]),
                               I["original_source_proof"], 1 << 20))
    need(same(contract["counts"], I["original_counts"]), "fixed 4211/52/70/14/53/22154 counts")
    need(same(proof["after"], contract["after_source70"])
         and same(proof["client_after"], contract["after_client14"]), "original source proof and contract")
    need(proof["functions"] == 4211 and proof["unit_count"] == 52
         and proof["external_calls_after"] == 22154, "original complete source proof counters")
    parent = whole_tree(custody, parent_source, contract["after_source70"])
    client = whole_tree(custody, parent_client, contract["after_client14"])
    need(len(parent) == 70 and len(client) == 14, "complete source70/client14")
    builder = load_module(parent[BUILDER], relative(parent_source, BUILDER), "fixed_r45_geometry_source_builder")
    need(builder.sha(parent[BUILDER]) == "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46",
         "unchanged fixed current builder")
    need(same(builder.LIMITS, contract["limits"]), "all14 original limits")
    old_manifest = decode(parent[MANIFEST])
    source_root = relative(parent_source, SOURCE_ROOT.rstrip("/"))
    old_runtime, old_units, old_summary = builder.check_sources(
        old_manifest, source_root, lambda path, expected=None: custody.read(
            path, None if expected is None else dict(bytes=path.stat().st_size, sha256=expected)))
    need(old_runtime == parent[RUNTIME] and same(old_summary, proof["source_summary"]),
         "entire current4211 source summary")
    old_parsed = builder.parse_source(old_runtime)
    old_owner = {name: entry["name"] for entry, _, parsed in old_units
                 if entry["name"] not in builder.SUPPORT for name in parsed["definitions"]}
    need(same(old_owner, proof["ownership"]), "all4211 exact original owners")
    changed = dict(parent)
    routes = []
    for row in I["whole_function_routes"]:
        name = row["name"]
        need(name in TARGETS and row["owner_unit"] == "scan3920v1_01", "exact repair target owner")
        before = custody.read(relative(repository, row["before"]["path"]), row["before"], 1 << 20)
        after = custody.read(relative(repository, row["after"]["path"]), row["after"], 1 << 20)
        need(old_parsed["definitions"][name] == before and old_owner[name] == row["owner_unit"],
             "complete current function body and owner")
        parsed_after = builder.parse_source(b"hia-asm.v1 hepta.hia.program.v8 r45_geometry_delta\n" + after)
        need(list(parsed_after["definitions"]) == [name], "exact single whole after function")
        need(old_parsed["signatures"][name] == parsed_after["signatures"][name], "complete unchanged ABI")
        need(builder.CALL.findall(before) == builder.CALL.findall(after), "all ordered call sites unchanged")
        restored = after
        for edit in reversed(row["edits"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(edit["count"] == 1 and restored.count(new) == 1, "exact inverse literal")
            restored = restored.replace(new, old)
        need(restored == before, "whole-function exact inverse")
        forward = before
        for edit in row["edits"]:
            old, new = edit["before"].encode(), edit["after"].encode()
            need(forward.count(old) == 1, "exact forward literal")
            forward = forward.replace(old, new)
        need(forward == after, "whole-function exact forward")
        for name_in_source in (RUNTIME, UNIT):
            need(changed[name_in_source].count(before) == 1, "one whole function in complete source")
            changed[name_in_source] = changed[name_in_source].replace(before, after)
        routes.append(dict(name=name, before=row["before"], after=row["after"],
                           original_owner=row["owner_unit"], whole_forward_inverse=True))
    need([row["name"] for row in I["whole_function_routes"]] == list(TARGETS), "one ordered complete route")
    new_parsed = builder.parse_source(changed[RUNTIME])
    need(list(new_parsed["definitions"]) == list(old_parsed["definitions"]), "all4211 declaration order")
    need(new_parsed["signatures"] == old_parsed["signatures"]
         and new_parsed["calls"] == old_parsed["calls"], "all ABI and exact call graph retained")
    actual_changed = [name for name in old_parsed["definitions"]
                      if old_parsed["definitions"][name] != new_parsed["definitions"][name]]
    need(set(actual_changed) == set(TARGETS), "exactly one changed complete function")
    need(new_parsed["functions"] == 4211 and old_parsed["blocks"] == 43186
         and new_parsed["blocks"] == old_parsed["blocks"] + 1
         and new_parsed["instructions"] == old_parsed["instructions"] + 2 == 198438,
         "unchanged functions and exact1 block/exact2 instruction addition")
    need(identity(changed[UNIT]) == I["expected_after_owner_unit"], "complete predetermined repaired owner unit")
    unit_before = builder.parse_source(parent[UNIT], unit=True)
    unit_after = builder.parse_source(changed[UNIT], unit=True)
    need(unit_before["imports"] == unit_after["imports"]
         and unit_before["exports"] == unit_after["exports"], "whole unit imports and exports retained")
    inverse_runtime, inverse_unit = changed[RUNTIME], changed[UNIT]
    for row in reversed(I["whole_function_routes"]):
        before = custody.read(relative(repository, row["before"]["path"]), row["before"])
        after = custody.read(relative(repository, row["after"]["path"]), row["after"])
        need(inverse_runtime.count(after) == inverse_unit.count(after) == 1, "whole source inverse sites")
        inverse_runtime = inverse_runtime.replace(after, before)
        inverse_unit = inverse_unit.replace(after, before)
    need(inverse_runtime == parent[RUNTIME] and inverse_unit == parent[UNIT],
         "complete aggregate and complete owner unit inverse")
    manifest = copy.deepcopy(old_manifest)
    old_expectation = manifest.pop("expected_native_sha256", None)
    manifest["name"] += "-source33-r45-geometry-v1"
    manifest["runtime"] = dict(path="runtime.hepta", sha256=identity(changed[RUNTIME])["sha256"],
                              **{k: new_parsed[k] for k in ("functions", "blocks", "instructions")})
    old_object_expectation = None
    for entry in manifest["units"]:
        if entry["name"] == "scan3920v1_01":
            old_object_expectation = entry.pop("expected_object_sha256", None)
            entry["sha256"] = identity(changed[UNIT])["sha256"]
    changed[MANIFEST] = encode(manifest)
    restored_manifest = copy.deepcopy(manifest)
    restored_manifest["name"] = old_manifest["name"]
    restored_manifest["runtime"] = old_manifest["runtime"]
    if old_expectation is not None:
        restored_manifest["expected_native_sha256"] = old_expectation
    for original, entry in zip(old_manifest["units"], restored_manifest["units"]):
        if entry["name"] == "scan3920v1_01":
            entry.clear()
            entry.update(original)
    need(same(restored_manifest, old_manifest) and encode(restored_manifest) == parent[MANIFEST],
         "whole exact manifest inverse")
    need([name for name in parent if parent[name] != changed[name]] ==
         [name for name in parent if name in (RUNTIME, UNIT, MANIFEST)], "exact three changed source files")
    custody.stable()
    return contract, parent, client, changed, routes, old_summary, old_object_expectation


def verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody):
    C, original, client, expected, routes, old_summary, old_object = calculate(
        repository, I, parent_source, parent_client, custody)
    actual = whole_tree(custody, candidate, {name: identity(raw) for name, raw in expected.items()})
    actual_client = whole_tree(custody, client14, C["after_client14"])
    need(actual == expected and actual_client == client, "exact candidate and all14 unchanged client bytes")
    builder = load_module(actual[BUILDER], relative(candidate, BUILDER), "fixed_r45_geometry_candidate_builder")
    runtime, units, summary = builder.check_sources(decode(actual[MANIFEST]),
        relative(candidate, SOURCE_ROOT.rstrip("/")), lambda path, expected=None: custody.read(
            path, None if expected is None else dict(bytes=path.stat().st_size, sha256=expected)))
    need(runtime == actual[RUNTIME] and summary["functions"] == 4211
         and summary["units_planned"] == 52 and summary["global_exports"] == old_summary["global_exports"]
         and summary["module_dependencies"] == old_summary["module_dependencies"], "whole candidate graph")
    proof_pin = I["programs"]["geometry_proof"]
    proof_raw = custody.read(relative(repository, proof_pin["path"]), proof_pin, 1 << 20)
    proof_module = load_module(proof_raw, relative(repository, proof_pin["path"]), "current_r45_geometry_proof")
    guard_pin = I["original_guard"]
    guard_raw = custody.read(relative(repository, guard_pin["path"]), guard_pin, 1 << 20)
    G = proof_module.r45_load_original_guard(guard_raw, relative(repository, guard_pin["path"]))
    command_pin = I["original_command_routes"]
    command_raw = custody.read(relative(repository, command_pin["path"]), command_pin, 1 << 20)
    C_original = load_module(command_raw, relative(repository, command_pin["path"]), "actual_source33_original_C")
    complete_actual_functions = C_original.functions(runtime)
    need(complete_actual_functions == builder.parse_source(runtime)["definitions"],
         "actual original SOURCE33 C and fixed builder parse all4211 complete bodies identically")
    complete_geometry_source = proof_module.r45_source_controls(complete_actual_functions, G, guard_raw)
    need(complete_geometry_source["status"] == "PASS_ORIGINAL_G_GEOMETRY_REPAIR_AND_REFUSALS_SOURCE_ONLY"
         and complete_geometry_source["rejection_control_count"] == 10,
         "complete original GuardVM geometry proof and every specific refusal")
    custody.stable()
    return dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
                parent_source=str(parent_source), parent_client14=str(parent_client),
                candidate=str(candidate), client14=str(client14), routes=routes,
                after_source70={name: identity(raw) for name, raw in actual.items()},
                after_client14={name: identity(raw) for name, raw in actual_client.items()},
                original_counts=C["counts"], summary=summary, all14_limits=C["limits"],
                unchanged_functions=4210, changed_source_files=[RUNTIME, UNIT, MANIFEST],
                changed_owner_units=["scan3920v1_01"], added_functions=0, added_calls=0,
                instruction_delta=2, blocks_delta=1,
                original_native_expectation_not_transferred=True,
                original_owner_object_expectation=old_object,
                whole_aggregate_unit_and_manifest_inverse=True,
                all_original_Source70_and_client14_read=True,
                complete_original_G_geometry_source=complete_geometry_source,
                original_SOURCE33_four_failures_not_claimed_closed=True)


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "source", "client", "output"):
        ap.add_argument("--" + key, required=True)
    a = ap.parse_args()
    custody = Custody()
    repository, I = bind_input(a.repository, a.input, a.input_sha256, "apply", custody, __file__)
    parent_source, parent_client = Path(a.source).absolute(), Path(a.client).absolute()
    output = Path(a.output).absolute()
    no_links(output.parent)
    need(not output.exists() and not output.is_symlink(), "fresh output required")
    for root in (repository, parent_source, parent_client):
        need(output != root and output not in root.parents and root not in output.parents,
             "separate output root")
    C, _, client, expected, _, _, _ = calculate(repository, I, parent_source, parent_client, custody)
    output.mkdir(mode=0o700, parents=True)
    candidate, client14 = output / "candidate", output / "client14"
    for name, raw in expected.items():
        put(relative(candidate, name), raw)
    for name, raw in client.items():
        put(relative(client14, name), raw)
    report = verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody)
    custody.stable()
    report["complete_input_custody"] = custody.files
    report["all_input_bytes_and_nine_fields_unchanged"] = True
    report_pin = put(output / "REPORT.json", encode(report))
    print(json.dumps(dict(status=report["status"], report=report_pin, authority=AUTHORITY),
                     sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
