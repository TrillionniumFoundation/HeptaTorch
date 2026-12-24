#!/usr/bin/env python3
"""Compose four fixed repairs from one complete original source70, SOURCE only."""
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
SOURCE_SCHEMA = "heptatorch.current-core.joint-repairs.source.v1"
SOURCE_STATUS = "PASS_COMPLETE_FOUR_REPAIR_SOURCE70_COMPOSITION_ONLY"
SOURCE_ROOT = "tools/current_runtime/source/"
UNITS = ("scan3920v1_01", "scan3920v1_08", "scan3920v1_13", "owners")
RUNTIME_UNITS = UNITS[:3]
OWNER = SOURCE_ROOT + "units/owners.hepta"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
PACKAGES = ("i64", "bool_clone", "geometry", "readonly_owner")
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
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "actual isolated CPython3.12 -I -B -S")
    repository, input_path = Path(repository).absolute(), Path(input_path).absolute()
    no_links(repository)
    need(repository.is_dir(), "complete current checkout")
    raw = custody.read(input_path, limit=2 << 20)
    need(identity(raw)["sha256"] == input_sha256, "complete joint input SHA")
    I = decode(raw)
    need(I["schema"] == "heptatorch.current-core.joint-repairs.input.v1"
         and same(I["authority"], AUTHORITY)
         and same(I["package_order"], list(PACKAGES))
         and set(I["packages"]) == set(PACKAGES)
         and same(I["changed_owner_units"], list(UNITS)),
         "exact four-package source-only composition contract")
    own = I["programs"][program_role]
    need(relative(repository, own["path"]) == Path(caller_file).absolute(), "fixed current program path")
    custody.read(Path(caller_file).absolute(), own, 1 << 20)
    paths = {}
    for row in I["fixed_dependencies"]:
        need(row["path"] not in paths, "one exact input per physical source path")
        paths[row["path"]] = row
        custody.read(relative(repository, row["path"]), row, 1 << 20)
    need(list(paths) == sorted(paths), "complete fixed dependency order")
    return repository, I


def package_inputs(repository, I, custody):
    result = {}
    schemas = dict(i64="heptatorch.i64-incremental.input.v1",
                   bool_clone="heptatorch.bool-clone.input.v1",
                   geometry="heptatorch.source33.r45-geometry.input.v1",
                   readonly_owner="heptatorch.truth-owner.readonly.input.v1")
    for name in PACKAGES:
        pin = I["packages"][name]["input"]
        value = decode(custody.read(relative(repository, pin["path"]), pin, 1 << 20))
        need(value["schema"] == schemas[name]
             and same(value["original_contract"], I["original_contract"])
             and same(value["original_source_proof"], I["original_source_proof"])
             and same(value["original_counts"], I["original_counts"])
             and same(value["programs"]["apply"], I["packages"][name]["apply"]),
             "all four complete package inputs bind the same original70 and original14")
        for source in value["fixed_dependencies"]:
            custody.read(relative(repository, source["path"]), source, 1 << 20)
        pin = value["programs"]["apply"]
        module = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                             relative(repository, pin["path"]), "joint_original_" + name + "_apply")
        need(module.RUNTIME == RUNTIME and module.MANIFEST == MANIFEST
             and module.BUILDER == BUILDER and module.SOURCE_ROOT == SOURCE_ROOT,
             "original package's exact complete source interface")
        result[name] = dict(input=value, module=module)
    return result


def external_calls(builder, units):
    return sum(sum(target.decode("ascii") in parsed["imports"] for target in builder.CALL.findall(raw))
               for _, raw, parsed in units)


def parsed_units(builder, source, manifest):
    result = []
    names = []
    for entry in manifest["units"]:
        name = entry["name"]
        need(name not in names, "one complete source unit per original manifest record")
        names.append(name)
        raw = source[SOURCE_ROOT + "units/" + name + ".hepta"]
        result.append((entry, raw, builder.parse_source(raw, unit=True)))
    need(len(result) == 52, "all52 original support and runtime source units")
    return result


def runtime_routes(repository, packages, custody):
    result = []
    i64 = packages["i64"]
    families = i64["module"].family_inputs(repository, i64["input"], custody)
    for family in ("shift", "divrem"):
        for route in families[family]["input"]["whole_function_routes"]:
            result.append(dict(package="i64", family=family, route=copy.deepcopy(route)))
    for package in ("bool_clone", "geometry"):
        for route in packages[package]["input"]["whole_function_routes"]:
            result.append(dict(package=package, family=package, route=copy.deepcopy(route)))
    need(len(result) == 7 and len({row["route"]["name"] for row in result}) == 7,
         "five I64 plus one Bool clone plus one geometry complete disjoint functions")
    return result


def calculate(repository, I, parent_source, parent_client, custody):
    packages = package_inputs(repository, I, custody)
    independent = {}
    for package in PACKAGES:
        item = packages[package]
        independent[package] = item["module"].calculate(
            repository, item["input"], parent_source, parent_client, custody)
    C, parent, original_client, _, _, old_summary, _ = independent["bool_clone"]
    need(len(parent) == 70 and len(original_client) == 14
         and same(C["counts"], I["original_counts"]), "complete shared original70 and14")
    for package in PACKAGES:
        value = independent[package]
        need(same(value[0], C) and value[1] == parent and same(value[5], old_summary),
             "every standalone calculation consumed exactly the same complete original source")
        if package != "i64":
            need(value[2] == original_client, "three source repairs retain the original recovered14")
    final_client = independent["i64"][2]
    need(same({name: {key: identity(raw)[key] for key in ("bytes", "sha256")}
               for name, raw in original_client.items()}, C["after_client14"])
         and same({name: identity(raw) for name, raw in final_client.items()}, I["expected_client14"])
         and same(I["expected_client14"], packages["i64"]["input"]["expected_client14"]),
         "recovered14 and separately derived eight-operation14 are explicitly distinguished")
    proof = decode(custody.read(relative(repository, I["original_source_proof"]["path"]),
                               I["original_source_proof"], 1 << 20))
    builder = load_module(parent[BUILDER], relative(parent_source, BUILDER), "joint_original_builder")
    need(builder.sha(parent[BUILDER]) == "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
         and same(builder.LIMITS, C["limits"]) and len(builder.LIMITS) == 14,
         "complete original builder and all14 unmodified limits")
    old_parsed = builder.parse_source(parent[RUNTIME])
    old_manifest = decode(parent[MANIFEST])
    old_units = parsed_units(builder, parent, old_manifest)
    old_owners = {name: entry["name"] for entry, _, parsed in old_units
                  if entry["name"] not in builder.SUPPORT for name in parsed["definitions"]}
    need(same(old_owners, proof["ownership"]) and len(old_owners) == 4211
         and external_calls(builder, old_units) == 22154,
         "all original4211 owners and all22154 original external source call sites")
    changed = dict(parent)
    expected_definitions = dict(old_parsed["definitions"])
    expected_calls = copy.deepcopy(old_parsed["calls"])
    routes, delta, source_counts = [], dict(functions=0, blocks=0, instructions=0), {}
    standalone_parsed_cache = {}
    for package in PACKAGES:
        standalone = independent[package][3]
        parsed = builder.parse_source(standalone[RUNTIME])
        standalone_parsed_cache[package] = (standalone[RUNTIME], parsed)
        for key in delta:
            delta[key] += parsed[key] - old_parsed[key]
        source_counts[package] = dict(
            runtime={key: parsed[key] for key in delta},
            external_call_sites=external_calls(builder, parsed_units(
                builder, standalone, decode(standalone[MANIFEST]))),
            changed_source_files=sorted(name for name in parent if parent[name] != standalone[name]),
            complete_after_source70={name: identity(raw) for name, raw in standalone.items()},
            original_manifest_object_expectations=independent[package][6])
    for item in runtime_routes(repository, packages, custody):
        route, package = item["route"], item["package"]
        name, unit = route["name"], route["owner_unit"]
        before = custody.read(relative(repository, route["before"]["path"]), route["before"], 1 << 20)
        after = custody.read(relative(repository, route["after"]["path"]), route["after"], 1 << 20)
        cached_raw, standalone = standalone_parsed_cache[package]
        need(cached_raw is independent[package][3][RUNTIME],
             "same immutable independently read aggregate object for local parse reuse")
        need(unit in RUNTIME_UNITS and old_owners[name] == unit
             and before == old_parsed["definitions"][name]
             and after == standalone["definitions"][name],
             "each complete replacement belongs to its exact original and independently calculated owner")
        need(name not in [row["name"] for row in routes], "no overlapping complete function replacement")
        expected_definitions[name] = after
        expected_calls[name] = standalone["calls"][name]
        for path in (RUNTIME, SOURCE_ROOT + "units/" + unit + ".hepta"):
            need(changed[path].count(before) == 1, "one complete function replacement site")
            changed[path] = changed[path].replace(before, after)
        routes.append(dict(package=package, family=item["family"], **copy.deepcopy(route),
                           whole_forward_inverse=True))
    need(same([row["name"] for row in routes], I["changed_functions"]),
         "all seven fixed complete aggregate routes in declared order")
    owner_candidate = independent["readonly_owner"][3]
    for path in (OWNER, BUILDER):
        changed[path] = owner_candidate[path]
        need(same(identity(changed[path]), I["expected_support_files"][path]),
             "exact independent Owner support and complete builder")
    need(owner_candidate[RUNTIME] == parent[RUNTIME]
         and set(name for name in parent if parent[name] != owner_candidate[name]) == {OWNER, BUILDER, MANIFEST},
         "Owner standalone changed no aggregate function or unrelated source")
    current_builder = load_module(changed[BUILDER], relative(parent_source, BUILDER),
                                  "joint_owner_current_builder")
    need(same(current_builder.LIMITS, C["limits"])
         and set(current_builder.SUPPORT) == set(builder.SUPPORT)
         and all(current_builder.SUPPORT[name] == builder.SUPPORT[name]
                 for name in builder.SUPPORT if name != "owners")
         and current_builder.SUPPORT["owners"] == identity(changed[OWNER])["sha256"],
         "only the complete Owner support hash changes, with all14 limits unchanged")
    parsed = current_builder.parse_source(changed[RUNTIME])
    need(same(identity(changed[RUNTIME]), I["expected_composed_runtime"])
         and list(parsed["definitions"]) == list(old_parsed["definitions"])
         and parsed["definitions"] == expected_definitions
         and parsed["signatures"] == old_parsed["signatures"]
         and parsed["calls"] == expected_calls,
         "whole aggregate identity, all4211 bodies/order/ABI and only approved call-site changes")
    for key in delta:
        need(type(I["composed_runtime_counts"][key]) is int
             and parsed[key] == old_parsed[key] + delta[key] == I["composed_runtime_counts"][key],
             "complete aggregate counts equal the independently calculated disjoint deltas")
    need(parsed["functions"] == 4211 and delta["functions"] == 0
         and len(routes) == 7, "seven complete changed functions and zero added functions")
    inverse = {path: changed[path] for path in (
        RUNTIME, *(SOURCE_ROOT + "units/" + unit + ".hepta" for unit in RUNTIME_UNITS))}
    for route in reversed(routes):
        before = custody.read(relative(repository, route["before"]["path"]), route["before"])
        after = custody.read(relative(repository, route["after"]["path"]), route["after"])
        for path in (RUNTIME, SOURCE_ROOT + "units/" + route["owner_unit"] + ".hepta"):
            need(inverse[path].count(after) == 1, "one complete inverse replacement site")
            inverse[path] = inverse[path].replace(after, before)
    need(all(inverse[path] == parent[path] for path in inverse),
         "complete aggregate and all three changed runtime units restore every original byte")
    for unit in RUNTIME_UNITS:
        path = SOURCE_ROOT + "units/" + unit + ".hepta"
        before = builder.parse_source(parent[path], unit=True)
        after = current_builder.parse_source(changed[path], unit=True)
        need(before["imports"] == after["imports"] and before["exports"] == after["exports"]
             and before["signatures"] == after["signatures"]
             and list(before["definitions"]) == list(after["definitions"]),
             "all three original runtime unit imports/exports/ABIs/declaration order")
        need(same(identity(changed[path]), I["expected_composed_runtime_units"][unit]),
             "predetermined complete combined runtime-unit identity")
    old_owner = builder.parse_source(parent[OWNER], unit=True)
    new_owner = current_builder.parse_source(changed[OWNER], unit=True)
    need(list(old_owner["definitions"]) == list(new_owner["definitions"])
         and len(new_owner["definitions"]) == 10
         and [name for name in old_owner["definitions"]
              if old_owner["definitions"][name] != new_owner["definitions"][name]] == ["step_impl"]
         and all(old_owner["signatures"][name] == new_owner["signatures"][name]
                 for name in old_owner["signatures"])
         and old_owner["exports"] == new_owner["exports"]
         and set(new_owner["imports"]) - set(old_owner["imports"]) == {"so_slot_lookup", "dptr"},
         "ten existing support functions, one whole step_impl and two original read-only imports")
    need("expected_native_sha256" not in old_manifest,
         "original manifest has no native image expectation to transfer")
    manifest = copy.deepcopy(old_manifest)
    manifest["name"] += "-current-core-joint-repairs-v1"
    manifest["runtime"] = dict(path="runtime.hepta", sha256=identity(changed[RUNTIME])["sha256"],
                              **{key: parsed[key] for key in ("functions", "blocks", "instructions")})
    removed_objects = {}
    for entry in manifest["units"]:
        if entry["name"] in UNITS:
            if "expected_object_sha256" in entry:
                removed_objects[entry["name"]] = entry.pop("expected_object_sha256")
            entry["sha256"] = identity(changed[SOURCE_ROOT + "units/" + entry["name"] + ".hepta"])["sha256"]
    need(removed_objects == {"owners": "f3a5a9704f2cb50f95a9c1abf174dfe34b6954bf63de96a53fc330d7bf2c4727"},
         "only the one actually present obsolete Owner object expectation is removed")
    changed[MANIFEST] = encode(manifest)
    need(same(identity(changed[MANIFEST]), I["expected_composed_manifest"]),
         "complete canonical common manifest identity")
    restored = copy.deepcopy(manifest)
    restored["name"], restored["runtime"] = old_manifest["name"], old_manifest["runtime"]
    for before, after in zip(old_manifest["units"], restored["units"]):
        if after["name"] in UNITS:
            after.clear()
            after.update(before)
        else:
            need(same(before, after), "every unchanged unit record and rng03 expectation retained")
    need(same(restored, old_manifest) and encode(restored) == parent[MANIFEST],
         "whole manifest inverse without dropping any original record")
    changed_paths = sorted([BUILDER, MANIFEST, RUNTIME,
                            *(SOURCE_ROOT + "units/" + unit + ".hepta" for unit in UNITS)])
    need(same(changed_paths, I["changed_source_files"])
         and sorted(name for name in parent if parent[name] != changed[name]) == changed_paths
         and len(changed_paths) == 7,
         "only seven complete source70 files change and the other63 remain identical")
    units = parsed_units(current_builder, changed, manifest)
    actual_calls = external_calls(current_builder, units)
    derived_calls = 22154 + sum(row["external_call_sites"] - 22154 for row in source_counts.values())
    need(type(I["composed_external_call_sites"]) is int
         and actual_calls == derived_calls == I["composed_external_call_sites"] == 22177,
         "every actual source external callsite and sum of independently derived package deltas")
    unchanged_units = sorted(entry["name"] for entry, raw, _ in units
                             if raw == parent[SOURCE_ROOT + "units/" + entry["name"] + ".hepta"])
    need(len(unchanged_units) == 48
         and set(entry["name"] for entry, _, _ in units) - set(unchanged_units) == set(UNITS),
         "exact four changed of52 units and48 complete unchanged source units")
    old_objects = {name + ".o": C["products"][name + ".o"] for name in unchanged_units}
    need(same(old_objects, I["future_unchanged_object_expectations"])
         and len(old_objects) == 48,
         "all48 complete original object expectations are future gates, not current compiled outputs")
    custody.stable()
    return C, parent, final_client, changed, routes, old_summary, dict(
        future_unchanged_objects=old_objects, standalone_complete_calculations=source_counts,
        removed_manifest_object_expectations=removed_objects)


def verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody):
    C, original, client, expected, routes, old_summary, ancestry = calculate(
        repository, I, parent_source, parent_client, custody)
    actual = whole_tree(custody, candidate, {name: identity(raw) for name, raw in expected.items()})
    actual_client = whole_tree(custody, client14, I["expected_client14"])
    need(actual == expected and actual_client == client, "complete joint source70 and derived eight-operation14")
    packages = package_inputs(repository, I, custody)
    original_client = whole_tree(custody, parent_client, C["after_client14"])
    repeated_client, client_routes = packages["i64"]["module"].derive_client(
        repository, packages["i64"]["input"], original_client, custody)
    need(repeated_client == client, "whole original14 to final14 repeated derivation and original396 controls")
    builder = load_module(actual[BUILDER], relative(candidate, BUILDER), "fixed_joint_candidate_builder")
    need(same(builder.LIMITS, C["limits"]), "all14 original compilation and stack limits retained")
    runtime, units, summary = builder.check_sources(decode(actual[MANIFEST]),
        relative(candidate, SOURCE_ROOT.rstrip("/")), lambda path, expected=None: custody.read(
            path, None if expected is None else dict(bytes=path.stat().st_size, sha256=expected)))
    need(runtime == actual[RUNTIME] and summary["functions"] == 4211 and summary["units_planned"] == 52
         and summary["global_exports"] == old_summary["global_exports"]
         and summary["module_dependencies"] == old_summary["module_dependencies"]
         and summary["complete_core_bodies_matched"] == 4211,
         "all actual52 units,4211 complete body owners, original global exports and dependency graph")
    actual_owners = {name: entry["name"] for entry, _, parsed_unit in units
                     if entry["name"] not in builder.SUPPORT for name in parsed_unit["definitions"]}
    proof = decode(custody.read(relative(repository, I["original_source_proof"]["path"]),
                               I["original_source_proof"], 1 << 20))
    need(same(actual_owners, proof["ownership"]), "every current aggregate function retains its exact owner")
    need(external_calls(builder, units) == I["composed_external_call_sites"] == 22177,
         "complete current external source calls, distinct from unexecuted physical relocation tests")
    parsed, original_parsed = builder.parse_source(runtime), builder.parse_source(original[RUNTIME])
    controls, cases = {}, {}
    i64 = packages["i64"]
    families = i64["module"].family_inputs(repository, i64["input"], custody)
    for family in ("shift", "divrem"):
        FI, module = families[family]["input"], families[family]["module"]
        if family == "shift":
            pin = FI["programs"]["source_controls"]
            control = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                                  relative(repository, pin["path"]), "joint_original_shift_SOURCE")
            controls[family] = control.verify_shift_functions(original_parsed["definitions"], parsed["definitions"])
            need(controls[family]["status"] == "PASS_COMPLETE_HIA_SOURCE_FINITE_SHIFT_CONTROLS"
                 and controls[family]["actual_HIA_execution"] is False,
                 "all original shift controls on the actual final composed functions")
        else:
            controls[family] = module.source_controls(builder, parsed, FI, repository, custody)
            need(controls[family]["status"] == "PASS_THREE_WHOLE_FUNCTION_SOURCE_CONTROLS_ONLY"
                 and controls[family]["model_is_SOURCE_only"] is True,
                 "all original divrem controls and unchanged guards on the final functions")
        pin = FI["programs"]["cases"]
        case_module = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                                  relative(repository, pin["path"]), "joint_" + family + "_cases")
        rows = case_module.cases()
        counts = dict(cases=len(rows), attempts=sum(len(row["actions"]) for row in rows))
        need(same(counts, i64["input"]["native_case_counts"][family]), "original finite native input roster retained")
        cases[family] = dict(source=pin, counts=counts, original_complete_rows=identity(encode(rows)))
    BI = packages["bool_clone"]["input"]
    pin = BI["programs"]["source_controls"]
    clone = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                        relative(repository, pin["path"]), "joint_original_bool_clone_SOURCE")
    controls["bool_clone"] = clone.verify_clone_functions(original_parsed["definitions"], parsed["definitions"])
    need(controls["bool_clone"]["status"] == "PASS_COMPLETE_RAW_BOOL_CLONE_STORE_SOURCE_CONTROLS"
         and controls["bool_clone"]["observation_total"] == 304
         and controls["bool_clone"]["changed_boolean_bytes"] == 254
         and controls["bool_clone"]["all_five_mutations_rejected"] is True
         and controls["bool_clone"]["actual_HIA_execution"] is False,
         "all304 original Bool clone source observations and all5 targeted mutations")
    GI = packages["geometry"]["input"]
    pin = GI["programs"]["geometry_proof"]
    geometry = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                           relative(repository, pin["path"]), "joint_original_geometry_SOURCE")
    pin = GI["original_guard"]
    guard_raw = custody.read(relative(repository, pin["path"]), pin, 1 << 20)
    G = geometry.r45_load_original_guard(guard_raw, relative(repository, pin["path"]))
    pin = GI["original_command_routes"]
    original_C = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                             relative(repository, pin["path"]), "joint_original_SOURCE33_C")
    complete_functions = original_C.functions(runtime)
    need(complete_functions == parsed["definitions"], "both original parsers agree on every complete current body")
    controls["geometry"] = geometry.r45_source_controls(complete_functions, G, guard_raw)
    need(controls["geometry"]["status"] == "PASS_ORIGINAL_G_GEOMETRY_REPAIR_AND_REFUSALS_SOURCE_ONLY"
         and controls["geometry"]["rejection_control_count"] == 10,
         "original complete GuardVM proof and all10 refusals on the combined actual source")
    OI = packages["readonly_owner"]["input"]
    pin = OI["programs"]["source_controls"]
    owner = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                        relative(repository, pin["path"]), "joint_original_readonly_owner_SOURCE")
    context = types.SimpleNamespace(need=need, same=same, decode=decode, encode=encode,
                                    identity=identity, relative=relative, load_module=load_module)
    controls["readonly_owner"] = owner.run(context, OI, repository, custody, original, actual, builder)
    need(controls["readonly_owner"]["schema"] == "heptatorch.truth-owner.readonly.source-controls.v1"
         and controls["readonly_owner"]["status"] == "PASS_EXACT_READONLY_HIA_BLOCKS_AND_OWNER_BOUNDARIES_SOURCE_ONLY"
         and controls["readonly_owner"]["source_control_total"] == 400
         and len(controls["readonly_owner"]["original_138"]) == 138
         and len(controls["readonly_owner"]["current_254"]) == 254
         and len(controls["readonly_owner"]["final_predicate_refusals"]) == 8,
         "original138 plus current254 plus8 actual final readonly predicate controls")
    unit_facts = {}
    for entry, raw, unit in units:
        unit_facts[entry["name"]] = dict(
            identity=identity(raw),
            functions=unit["functions"], blocks=unit["blocks"], instructions=unit["instructions"],
            imports=sorted(unit["imports"]), exports=unit["exports"],
            external_call_sites=external_calls(builder, [(entry, raw, unit)]),
            original_source_unchanged=raw == original[SOURCE_ROOT + "units/" + entry["name"] + ".hepta"])
    custody.stable()
    return dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
                parent_source=str(parent_source), parent_client14=str(parent_client),
                candidate=str(candidate), client14=str(client14), routes=routes,
                after_source70={name: identity(raw) for name, raw in actual.items()},
                original_client14={name: identity(raw) for name, raw in original_client.items()},
                after_client14={name: identity(raw) for name, raw in actual_client.items()},
                complete_client_routes=client_routes,
                original_counts=C["counts"], composed_runtime_counts=I["composed_runtime_counts"],
                external_source_call_sites=22177, summary=summary, all14_limits=C["limits"],
                complete52_unit_facts=unit_facts, original_function_ownership=actual_owners,
                unchanged_aggregate_functions=4204, changed_aggregate_functions=7,
                changed_source_files=I["changed_source_files"], changed_owner_units=list(UNITS),
                original_support_functions=10, changed_support_functions=["step_impl"],
                unchanged_source_files=63, unchanged_object_source_units=48, added_functions=0,
                complete_independent_calculations=ancestry,
                whole_aggregate_units_support_builder_and_manifest_inverses=True,
                all_four_packages_calculated_from_one_original_source70_and_client14=True,
                all_original_source70_and_client14_read=True,
                complete_original_SOURCE_controls=controls, complete_original_native_case_rosters=cases,
                original_SOURCE33_four_runtime_failures_not_claimed_closed=True,
                original_truth79_runtime_failure_not_claimed_closed=True,
                original_native_image_expectation_not_transferred=True,
                actual_CPython_source_execution=True, actual_HIA_compilation=False,
                actual_HIA_execution=False, actual_Torch_execution=False,
                physical_relocation_verification=False, native_numeric_qualification=False,
                public_frontend_qualification=False, full_PyTorch_qualification=False)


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
