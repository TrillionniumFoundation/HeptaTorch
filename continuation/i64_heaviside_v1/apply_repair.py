#!/usr/bin/env python3
"""Compose fixed I64 div/rem with heaviside action7 on complete original source70."""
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
SOURCE_SCHEMA = "heptatorch.i64-heaviside.source-repair.v1"
SOURCE_STATUS = "PASS_COMPLETE_SOURCE70_DIVREM_AND_HEAVISIDE_SOURCE_ONLY"
SOURCE_ROOT = "tools/current_runtime/source/"
UNITS = ("scan3920v1_08", "scan3920v1_13")
UNIT_PATHS = {name: SOURCE_ROOT + "units/" + name + ".hepta" for name in UNITS}
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
TARGETS = ("rankn_i64_binary_combine", "rankn_i64_default_fill", "rankn_i64_default_command")
AUTHORITY = dict(native_compilation=False, native_execution=False, Torch=False,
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
    need(value["schema"] == "heptatorch.i64-heaviside.input.v1",
         "repair input schema")
    need(same(value["authority"], AUTHORITY), "source-only input authority")
    program = value["programs"][program_role]
    own_path = relative(repository, program["path"])
    need(own_path == Path(caller_file).absolute(), "exact current program path")
    custody.read(own_path, program, 1 << 20)
    for pin in value["fixed_dependencies"]:
        custody.read(relative(repository, pin["path"]), pin, 1 << 20)
    return repository, value



def external_calls(builder, units):
    return sum(sum(target.decode("ascii") in parsed["imports"] for target in builder.CALL.findall(raw))
               for _, raw, parsed in units)


def source_controls(builder, parsed, I, repository, custody):
    pin = I["programs"]["source_controls"]
    raw = custody.read(relative(repository, pin["path"]), pin, 1 << 20)
    module = load_module(raw, relative(repository, pin["path"]), "fixed_i64_divrem_source_controls")
    return module.source_controls(builder, parsed, I, repository, custody)


def calculate(repository, I, parent_source, parent_client, custody):
    contract = decode(custody.read(relative(repository, I["original_contract"]["path"]),
                                  I["original_contract"], 1 << 20))
    proof = decode(custody.read(relative(repository, I["original_source_proof"]["path"]),
                               I["original_source_proof"], 1 << 20))
    need(same(contract["counts"], I["original_counts"]), "fixed 4211/52/70/14/53/22154 counts")
    need(same(proof["after"], contract["after_source70"]) and
         same(proof["client_after"], contract["after_client14"]), "original source proof and contract")
    parent = whole_tree(custody, parent_source, contract["after_source70"])
    client = whole_tree(custody, parent_client, contract["after_client14"])
    need(len(parent) == 70 and len(client) == 14, "complete source70/client14")
    builder = load_module(parent[BUILDER], relative(parent_source, BUILDER), "fixed_i64_divrem_source_builder")
    need(builder.sha(parent[BUILDER]) == "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
         and same(builder.LIMITS, contract["limits"]), "unchanged builder and all14 limits")
    old_manifest = decode(parent[MANIFEST])
    old_runtime, old_units, old_summary = builder.check_sources(old_manifest,
        relative(parent_source, SOURCE_ROOT.rstrip("/")), lambda path, expected=None: custody.read(
            path, None if expected is None else dict(bytes=path.stat().st_size, sha256=expected)))
    need(old_runtime == parent[RUNTIME] and same(old_summary, proof["source_summary"]),
         "entire fixed current4211 summary")
    old_parsed = builder.parse_source(old_runtime)
    old_owner = {name: entry["name"] for entry, _, parsed in old_units
                 if entry["name"] not in builder.SUPPORT for name in parsed["definitions"]}
    need(same(old_owner, proof["ownership"]) and old_parsed["functions"] == 4211,
         "all4211 original function owners")
    need(external_calls(builder, old_units) == proof["external_calls_after"] == 22154,
         "complete original external call-site count")
    changed, routes = dict(parent), []
    need(list(I["targets"]) == list(TARGETS) and
         [row["name"] for row in I["whole_function_routes"]] == list(TARGETS), "three ordered routes")
    for row in I["whole_function_routes"]:
        name, owner = row["name"], row["owner_unit"]
        need(owner in UNITS and old_owner[name] == owner, "exact current owner")
        before = custody.read(relative(repository, row["before"]["path"]), row["before"], 1 << 20)
        after = custody.read(relative(repository, row["after"]["path"]), row["after"], 1 << 20)
        need(old_parsed["definitions"][name] == before, "complete original function")
        parsed_after = builder.parse_source(b"hia-asm.v1 hepta.hia.program.v8 i64_divrem_delta\n" + after)
        need(list(parsed_after["definitions"]) == [name] and
             old_parsed["signatures"][name] == parsed_after["signatures"][name], "same complete function ABI")
        need(old_parsed["calls"][name] == parsed_after["calls"][name], "original complete callee set")
        forward, inverse = before, after
        for edit in row["edits"]:
            old, new = edit["before"].encode(), edit["after"].encode()
            need(type(edit["count"]) is int and edit["count"] == 1 and forward.count(old) == 1,
                 "unique whole forward literal")
            forward = forward.replace(old, new)
        for edit in reversed(row["edits"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(inverse.count(new) == 1, "unique whole inverse literal")
            inverse = inverse.replace(new, old)
        need(forward == after and inverse == before, "whole function forward and inverse")
        for path in (RUNTIME, UNIT_PATHS[owner]):
            need(changed[path].count(before) == 1, "one complete body in aggregate and owner unit")
            changed[path] = changed[path].replace(before, after)
        routes.append(dict(name=name, original_owner=owner, before=row["before"], after=row["after"],
                           whole_forward_inverse=True))
    new_parsed = builder.parse_source(changed[RUNTIME])
    need(list(new_parsed["definitions"]) == list(old_parsed["definitions"]) and
         new_parsed["signatures"] == old_parsed["signatures"] and new_parsed["calls"] == old_parsed["calls"],
         "all4211 order, ABI and callee graph unchanged")
    actual_changes = {name for name in old_parsed["definitions"]
                      if old_parsed["definitions"][name] != new_parsed["definitions"][name]}
    need(actual_changes == set(TARGETS), "exactly three complete body changes")
    need(new_parsed["functions"] == 4211 and new_parsed["blocks"] == 43194 and
         new_parsed["blocks"] == old_parsed["blocks"] + 8 and
         new_parsed["instructions"] == 198494 == old_parsed["instructions"] + 58,
         "explicit current complete counters")
    inverse_files = {path: changed[path] for path in (RUNTIME, *UNIT_PATHS.values())}
    for row in reversed(I["whole_function_routes"]):
        before = custody.read(relative(repository, row["before"]["path"]), row["before"], 1 << 20)
        after = custody.read(relative(repository, row["after"]["path"]), row["after"], 1 << 20)
        for path in (RUNTIME, UNIT_PATHS[row["owner_unit"]]):
            need(inverse_files[path].count(after) == 1, "unique complete-file inverse site")
            inverse_files[path] = inverse_files[path].replace(after, before)
    need(all(inverse_files[path] == parent[path] for path in inverse_files), "complete two-unit and aggregate inverse")
    for owner in UNITS:
        old = builder.parse_source(parent[UNIT_PATHS[owner]], unit=True)
        new = builder.parse_source(changed[UNIT_PATHS[owner]], unit=True)
        need(old["imports"] == new["imports"] and old["exports"] == new["exports"] and
             old["signatures"] == new["signatures"], "unchanged full unit signatures/imports/exports")
    manifest = copy.deepcopy(old_manifest)
    old_expectation = manifest.pop("expected_native_sha256", None)
    manifest["name"] += "-i64-divrem-heaviside-v1"
    manifest["runtime"] = dict(path="runtime.hepta", sha256=identity(changed[RUNTIME])["sha256"],
                              **{key: new_parsed[key] for key in ("functions", "blocks", "instructions")})
    old_objects = {}
    for entry in manifest["units"]:
        if entry["name"] in UNITS:
            old_objects[entry["name"]] = entry.pop("expected_object_sha256", None)
            entry["sha256"] = identity(changed[UNIT_PATHS[entry["name"]]])["sha256"]
    changed[MANIFEST] = encode(manifest)
    restored = copy.deepcopy(manifest)
    restored["name"], restored["runtime"] = old_manifest["name"], old_manifest["runtime"]
    if old_expectation is not None:
        restored["expected_native_sha256"] = old_expectation
    for old, new in zip(old_manifest["units"], restored["units"]):
        if old["name"] in UNITS:
            new.clear()
            new.update(old)
    need(same(restored, old_manifest) and encode(restored) == parent[MANIFEST], "complete manifest inverse")
    expected_changed = {RUNTIME, MANIFEST, *UNIT_PATHS.values()}
    need({name for name in parent if parent[name] != changed[name]} == expected_changed,
         "exactly four changed source70 files")
    custody.stable()
    return contract, parent, client, changed, routes, old_summary, old_objects


def verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody):
    C, original, client, expected, routes, old_summary, old_objects = calculate(
        repository, I, parent_source, parent_client, custody)
    actual = whole_tree(custody, candidate, {name: identity(raw) for name, raw in expected.items()})
    actual_client = whole_tree(custody, client14, C["after_client14"])
    need(actual == expected and actual_client == client, "complete source70 and unchanged client14")
    builder = load_module(actual[BUILDER], relative(candidate, BUILDER), "fixed_i64_divrem_candidate_builder")
    runtime, units, summary = builder.check_sources(decode(actual[MANIFEST]),
        relative(candidate, SOURCE_ROOT.rstrip("/")), lambda path, expected=None: custody.read(
            path, None if expected is None else dict(bytes=path.stat().st_size, sha256=expected)))
    need(runtime == actual[RUNTIME] and summary["functions"] == 4211 and summary["units_planned"] == 52
         and summary["global_exports"] == old_summary["global_exports"]
         and summary["module_dependencies"] == old_summary["module_dependencies"], "whole candidate graph")
    need(external_calls(builder, units) == 22155, "one additional existing terror call site")
    controls = source_controls(builder, builder.parse_source(runtime), I, repository, custody)
    custody.stable()
    return dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
                parent_source=str(parent_source), parent_client14=str(parent_client),
                candidate=str(candidate), client14=str(client14), routes=routes,
                after_source70={name: identity(raw) for name, raw in actual.items()},
                after_client14={name: identity(raw) for name, raw in actual_client.items()},
                original_counts=C["counts"], summary=summary, all14_limits=C["limits"],
                unchanged_functions=4208, changed_source_files=[RUNTIME, MANIFEST, *UNIT_PATHS.values()],
                changed_owner_units=list(UNITS), added_functions=0, added_callee_edges=0,
                added_existing_terror_call_sites=1, external_call_sites=22155,
                instruction_delta=58, block_delta=8,
                original_native_expectation_not_transferred=True,
                original_owner_object_expectations=old_objects,
                whole_aggregate_units_and_manifest_inverse=True,
                all_original_source70_and_client14_read=True, SOURCE_controls=controls)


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
