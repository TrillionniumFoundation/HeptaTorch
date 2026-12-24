#!/usr/bin/env python3
"""Apply two complete current I64 shift bodies and run finite independent SOURCE controls."""
import argparse
import copy
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
SOURCE_SCHEMA = "heptatorch.i64-shift.source-repair.v1"
SOURCE_STATUS = "PASS_COMPLETE_SOURCE70_I64_SHIFT_SOURCE_ONLY"
SOURCE_ROOT = "tools/current_runtime/source/"
UNITS = ("scan3920v1_08", "scan3920v1_13")
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
TARGETS = ("rankn_i64_bitwise_combine", "rankn_i64_bitwise_command")
AUTHORITY = dict(native_compilation=False, actual_HIA_execution=False, Torch=False,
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
    need(value["schema"] == "heptatorch.i64-shift.input.v1",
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
         and same(proof["client_after"], contract["after_client14"]), "complete original source proof and contract")
    need(proof["functions"] == 4211 and proof["unit_count"] == 52
         and proof["external_calls_after"] == 22154, "original complete source counters")
    parent = whole_tree(custody, parent_source, contract["after_source70"])
    client = whole_tree(custody, parent_client, contract["after_client14"])
    need(len(parent) == 70 and len(client) == 14, "complete source70 and client14")
    builder = load_module(parent[BUILDER], relative(parent_source, BUILDER), "fixed_i64_shift_builder")
    need(builder.sha(parent[BUILDER]) == "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46",
         "unchanged complete current builder")
    need(same(builder.LIMITS, contract["limits"]) and len(builder.LIMITS) == 14, "all14 original limits")
    old_manifest = decode(parent[MANIFEST])
    old_runtime, old_units, old_summary = builder.check_sources(
        old_manifest, relative(parent_source, SOURCE_ROOT.rstrip("/")),
        lambda path, expected=None: custody.read(path, None if expected is None
            else dict(bytes=path.stat().st_size, sha256=expected)))
    need(old_runtime == parent[RUNTIME] and same(old_summary, proof["source_summary"]),
         "complete current4211 original source summary")
    old_parsed = builder.parse_source(old_runtime)
    old_owner = {name: entry["name"] for entry, _, parsed in old_units
                 if entry["name"] not in builder.SUPPORT for name in parsed["definitions"]}
    need(same(old_owner, proof["ownership"]), "all4211 exact original function owners")
    changed, routes = dict(parent), []
    need([row["name"] for row in I["whole_function_routes"]] == list(TARGETS),
         "two ordered complete shift function routes")
    for row, unit in zip(I["whole_function_routes"], UNITS):
        name = row["name"]
        need(row["owner_unit"] == unit, "exact current shift owner unit")
        before = custody.read(relative(repository, row["before"]["path"]), row["before"], 1 << 20)
        after = custody.read(relative(repository, row["after"]["path"]), row["after"], 1 << 20)
        need(old_parsed["definitions"][name] == before and old_owner[name] == unit,
             "entire current function body and exact owner")
        parsed_after = builder.parse_source(b"hia-asm.v1 hepta.hia.program.v8 i64_shift_delta\n" + after)
        need(list(parsed_after["definitions"]) == [name], "one complete replacement HIA function")
        need(old_parsed["signatures"][name] == parsed_after["signatures"][name], "exact unchanged ABI")
        need(builder.CALL.findall(before) == builder.CALL.findall(after), "all ordered call sites unchanged")
        forward, inverse = before, after
        for edit in row["edits"]:
            old, new = edit["before"].encode(), edit["after"].encode()
            need(edit["count"] == 1 and forward.count(old) == 1, "one exact forward literal")
            forward = forward.replace(old, new)
        for edit in reversed(row["edits"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(inverse.count(new) == 1, "one exact inverse literal")
            inverse = inverse.replace(new, old)
        need(forward == after and inverse == before, "complete function forward and inverse")
        unit_path = SOURCE_ROOT + "units/" + unit + ".hepta"
        for path in (RUNTIME, unit_path):
            need(changed[path].count(before) == 1, "one exact whole function in complete source")
            changed[path] = changed[path].replace(before, after)
        need(identity(changed[unit_path]) == I["expected_after_owner_units"][unit],
             "predetermined complete changed owner unit")
        original_unit = builder.parse_source(parent[unit_path], unit=True)
        candidate_unit = builder.parse_source(changed[unit_path], unit=True)
        need(original_unit["imports"] == candidate_unit["imports"]
             and original_unit["exports"] == candidate_unit["exports"], "all original imports and exports")
        need(changed[unit_path].replace(after, before) == parent[unit_path], "complete owner-unit inverse")
        routes.append(dict(name=name, owner_unit=unit, before=row["before"], after=row["after"],
                           edits=row["edits"], whole_forward_inverse=True))
    parsed = builder.parse_source(changed[RUNTIME])
    need(list(parsed["definitions"]) == list(old_parsed["definitions"]), "all4211 original definition order")
    need(parsed["signatures"] == old_parsed["signatures"] and parsed["calls"] == old_parsed["calls"],
         "all original ABIs and exact call graph")
    actual_changed = [name for name in old_parsed["definitions"]
                      if old_parsed["definitions"][name] != parsed["definitions"][name]]
    need(set(actual_changed) == set(TARGETS), "exactly two changed semantic functions")
    need(parsed["functions"] == 4211 and old_parsed["blocks"] == 43186
         and parsed["blocks"] == old_parsed["blocks"] + 6 == 43192
         and old_parsed["instructions"] == 198436
         and parsed["instructions"] == old_parsed["instructions"] + 19 == 198455,
         "zero new functions, six new blocks and nineteen new instructions")
    inverse_runtime = changed[RUNTIME]
    for row in reversed(I["whole_function_routes"]):
        before = custody.read(relative(repository, row["before"]["path"]), row["before"])
        after = custody.read(relative(repository, row["after"]["path"]), row["after"])
        need(inverse_runtime.count(after) == 1, "complete aggregate inverse site")
        inverse_runtime = inverse_runtime.replace(after, before)
    need(inverse_runtime == parent[RUNTIME], "entire aggregate inverse")
    manifest = copy.deepcopy(old_manifest)
    old_image = manifest.pop("expected_native_sha256", None)
    manifest["name"] += "-i64-bitwise-shift-v1"
    manifest["runtime"] = dict(path="runtime.hepta", sha256=identity(changed[RUNTIME])["sha256"],
                              **{k: parsed[k] for k in ("functions", "blocks", "instructions")})
    old_objects = {}
    for entry in manifest["units"]:
        if entry["name"] in UNITS:
            name = entry["name"]
            old_objects[name] = entry.pop("expected_object_sha256", None)
            entry["sha256"] = identity(changed[SOURCE_ROOT + "units/" + name + ".hepta"])["sha256"]
    need(set(old_objects) == set(UNITS), "both current changed owner entries found exactly once")
    changed[MANIFEST] = encode(manifest)
    inverse_manifest = copy.deepcopy(manifest)
    inverse_manifest["name"], inverse_manifest["runtime"] = old_manifest["name"], old_manifest["runtime"]
    if old_image is not None:
        inverse_manifest["expected_native_sha256"] = old_image
    for original, entry in zip(old_manifest["units"], inverse_manifest["units"]):
        if entry["name"] in UNITS:
            entry.clear()
            entry.update(original)
    need(same(inverse_manifest, old_manifest) and encode(inverse_manifest) == parent[MANIFEST],
         "entire exact manifest inverse")
    changed_paths = {RUNTIME, MANIFEST, *(SOURCE_ROOT + "units/" + unit + ".hepta" for unit in UNITS)}
    need({name for name in parent if parent[name] != changed[name]} == changed_paths,
         "exactly four transformed source files")
    custody.stable()
    return contract, parent, client, changed, routes, old_summary, old_objects


def verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody):
    C, original, client, expected, routes, old_summary, old_objects = calculate(
        repository, I, parent_source, parent_client, custody)
    actual = whole_tree(custody, candidate, {name: identity(raw) for name, raw in expected.items()})
    actual_client = whole_tree(custody, client14, {name: identity(raw) for name, raw in client.items()})
    need(actual == expected and actual_client == client, "entire emitted candidate and all original client14")
    builder = load_module(actual[BUILDER], relative(candidate, BUILDER), "fixed_i64_shift_candidate_builder")
    runtime, units, summary = builder.check_sources(decode(actual[MANIFEST]),
        relative(candidate, SOURCE_ROOT.rstrip("/")), lambda path, expected=None: custody.read(
            path, None if expected is None else dict(bytes=path.stat().st_size, sha256=expected)))
    need(runtime == actual[RUNTIME] and summary["functions"] == 4211
         and summary["units_planned"] == 52 and summary["global_exports"] == old_summary["global_exports"]
         and summary["module_dependencies"] == old_summary["module_dependencies"], "complete candidate graph")
    control_pin = I["programs"]["source_controls"]
    control_raw = custody.read(relative(repository, control_pin["path"]), control_pin, 1 << 20)
    controls = load_module(control_raw, relative(repository, control_pin["path"]), "fixed_i64_shift_source_controls")
    control_report = controls.verify_shift_functions(
        builder.parse_source(original[RUNTIME])["definitions"],
        builder.parse_source(runtime)["definitions"])
    need(control_report["status"] == "PASS_COMPLETE_HIA_SOURCE_FINITE_SHIFT_CONTROLS"
         and control_report["actual_HIA_execution"] is False, "complete actual finite SOURCE controls")
    cases_pin = I["programs"]["cases"]
    cases_raw = custody.read(relative(repository, cases_pin["path"]), cases_pin, 1 << 20)
    cases_module = load_module(cases_raw, relative(repository, cases_pin["path"]), "fixed_i64_shift_cases")
    rows = cases_module.cases()
    need(len(rows) == 27 and sum(len(row["actions"]) for row in rows) == 135, "complete finite native input roster")
    for row in rows:
        for action in row["actions"]:
            expected_logical = cases_module.expected_logical(row, action)
            need((expected_logical is None) == (row["expected_error"] == 2), "independent broadcast domain")
            if expected_logical is not None:
                need(len(bytes.fromhex(expected_logical["logical_hex"])) ==
                     8 * math.prod(expected_logical["shape"]), "complete integer output oracle")
    custody.stable()
    return dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
                parent_source=str(parent_source), parent_client14=str(parent_client),
                candidate=str(candidate), client14=str(client14), routes=routes,
                after_source70={name: identity(raw) for name, raw in actual.items()},
                after_client14={name: identity(raw) for name, raw in actual_client.items()},
                original_counts=C["counts"], summary=summary, all14_limits=C["limits"],
                unchanged_functions=4209, changed_source_files=[RUNTIME, MANIFEST,
                    *(SOURCE_ROOT + "units/" + unit + ".hepta" for unit in UNITS)],
                changed_owner_units=list(UNITS), added_functions=0, added_calls=0,
                instruction_delta=19, blocks_delta=6,
                original_native_expectation_not_transferred=True,
                original_owner_object_expectations=old_objects,
                whole_aggregate_unit_and_manifest_inverse=True,
                all_original_Source70_and_client14_read=True,
                finite_SOURCE_controls=control_report, native_cases_identity=cases_module.case_identity(),
                native_cases=27, native_operation_attempts=135,
                native_numeric_qualification=False, full_pytorch_rewrite_complete=False)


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
