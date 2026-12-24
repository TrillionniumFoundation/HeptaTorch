#!/usr/bin/env python3
"""Add exact Heaviside to the complete joint source70 and preserve all original SOURCE controls."""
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
SOURCE_SCHEMA = "heptatorch.joint-heaviside.source.v1"
SOURCE_STATUS = "PASS_COMPLETE_JOINT_SOURCE70_AND_HEAVISIDE_SOURCE_ONLY"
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
    need(I["schema"] == "heptatorch.joint-heaviside.input.v1"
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


def composition_inputs(repository, I, custody):
    bases = {}
    for role in ("joint", "heaviside"):
        spec = I["complete_bases"][role]
        pin = spec["input"]
        value = decode(custody.read(relative(repository, pin["path"]), pin, 1 << 20))
        need(same(value["programs"]["apply"], spec["program"]),
             "complete fixed base input and original apply identity")
        for source in value["fixed_dependencies"]:
            custody.read(relative(repository, source["path"]), source, 1 << 20)
        pin = spec["program"]
        module = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                             relative(repository, pin["path"]), "heaviside_complete_" + role + "_base")
        need(module.RUNTIME == RUNTIME and module.MANIFEST == MANIFEST
             and module.BUILDER == BUILDER and module.SOURCE_ROOT == SOURCE_ROOT,
             "exact original source70 interfaces")
        bases[role] = (module, value)
    J, JI = bases["joint"]
    H, HI = bases["heaviside"]
    need(JI["schema"] == "heptatorch.current-core.joint-repairs.input.v1"
         and HI["schema"] == "heptatorch.i64-heaviside.input.v1",
         "two fixed independently published SOURCE contracts")
    for key in ("authority", "changed_functions", "changed_owner_units", "changed_source_files",
                "expected_client14", "future_unchanged_object_expectations",
                "original_contract", "original_counts", "original_source_proof", "package_order", "packages"):
        need(same(I[key], JI[key]), "every unchanged complete joint contract field")
    need(same(HI["original_contract"], JI["original_contract"])
         and same(HI["original_source_proof"], JI["original_source_proof"])
         and same(HI["original_counts"], JI["original_counts"])
         and same(I["incremental_routes"], HI["incremental_routes"])
         and len(I["incremental_routes"]) == 2,
         "same original70 and two complete Heaviside incremental routes")
    fixed = {row["path"]: row for row in I["fixed_dependencies"]}
    for value in (JI, HI):
        for row in value["fixed_dependencies"]:
            need(same(fixed.get(row["path"]), row), "both complete original fixed source closures")
    for spec in I["complete_bases"].values():
        for row in spec.values():
            need(same(fixed.get(row["path"]), row), "whole base programs and inputs retained")
    extension = I["owner147_extension"]
    need(set(extension) == {"program", "derivation", "cases", "model", "owner", "builder"},
         "exact complete protocol147 extension roles")
    for pin in extension.values():
        need(same(fixed.get(pin["path"]), pin), "every complete147 fixed source role")
    D = decode(custody.read(relative(repository, extension["derivation"]["path"]),
                            extension["derivation"], 1 << 20))
    need(same(D["owner"]["after"], extension["owner"])
         and same(D["builder"]["after"], extension["builder"])
         and same(D["model"]["after"], extension["model"])
         and same(D["cases"], extension["cases"])
         and same({key: D["owner"]["before"][key] for key in ("blob_sha", "bytes", "sha256")}, JI["expected_support_files"][OWNER])
         and same({key: D["builder"]["before"][key] for key in ("blob_sha", "bytes", "sha256")}, JI["expected_support_files"][BUILDER])
         and same(I["expected_support_files"], {
             OWNER: {key: extension["owner"][key] for key in ("blob_sha", "bytes", "sha256")}, BUILDER: {key: extension["builder"][key] for key in ("blob_sha", "bytes", "sha256")}}),
         "whole original support and exact147 successor identities")
    return J, JI, H, HI


def calculate(repository, I, parent_source, parent_client, custody):
    J, JI, H, HI = composition_inputs(repository, I, custody)
    C, original, client, baseline, base_routes, old_summary, base_ancestry = J.calculate(
        repository, JI, parent_source, parent_client, custody)
    need(len(original) == len(baseline) == 70 and len(client) == 14,
         "complete original70 and independently reconstructed joint70/client14")
    builder = load_module(baseline[BUILDER], relative(parent_source, BUILDER), "joint_heaviside_builder")
    need(same(builder.LIMITS, C["limits"]) and len(builder.LIMITS) == 14
         and same(identity(baseline[RUNTIME]), JI["expected_composed_runtime"]),
         "complete joint aggregate and all14 original limits")
    old_parsed = builder.parse_source(baseline[RUNTIME])
    changed, routes, incremental = dict(baseline), copy.deepcopy(base_routes), []
    extension = I["owner147_extension"]
    pin = extension["derivation"]
    owner_derivation = decode(custody.read(relative(repository, pin["path"]), pin, 1 << 20))
    for path, role in ((OWNER, "owner"), (BUILDER, "builder")):
        spec = owner_derivation[role]
        before = custody.read(relative(repository, spec["before"]["path"]), spec["before"], 1 << 20)
        after = custody.read(relative(repository, spec["after"]["path"]), spec["after"], 1 << 20)
        need(baseline[path] == before, "whole unchanged joint support ancestor")
        forward = before
        for edit in spec["edits"]:
            old, new = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            need(type(edit["count"]) is int and edit["count"] == 1 and old and new
                 and old != new and forward.count(old) == 1, "one complete support literal")
            forward = forward.replace(old, new)
        need(forward == after, "complete exact support forward")
        reverse = after
        for edit in reversed(spec["edits"]):
            old, new = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            need(reverse.count(new) == 1, "one complete support inverse")
            reverse = reverse.replace(new, old)
        need(reverse == before, "whole original joint support restored")
        changed[path] = after
    expected_definitions = dict(old_parsed["definitions"])
    for route in I["incremental_routes"]:
        before = custody.read(relative(repository, route["before"]["path"]), route["before"], 1 << 20)
        after = custody.read(relative(repository, route["after"]["path"]), route["after"], 1 << 20)
        name, unit = route["name"], route["owner_unit"]
        need(unit in ("scan3920v1_08", "scan3920v1_13")
             and old_parsed["definitions"][name] == before,
             "whole fixed divrem predecessor in the actual joint source")
        forward = before
        for edit in route["edits"]:
            need(set(edit) == {"before", "after", "count"} and type(edit["count"]) is int
                 and edit["count"] == 1 and type(edit["before"]) is str
                 and type(edit["after"]) is str and edit["before"] and edit["after"]
                 and edit["before"] != edit["after"], "exact complete incremental literal")
            old, new = edit["before"].encode(), edit["after"].encode()
            need(forward.count(old) == 1, "one full incremental literal replacement")
            forward = forward.replace(old, new)
        need(forward == after, "whole Heaviside function equals literal derivation")
        inverse = after
        for edit in reversed(route["edits"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(inverse.count(new) == 1, "one complete literal inverse")
            inverse = inverse.replace(new, old)
        need(inverse == before, "all original actions1-6 restored byte for byte")
        for path in (RUNTIME, SOURCE_ROOT + "units/" + unit + ".hepta"):
            need(changed[path].count(before) == 1, "unique complete joint replacement")
            changed[path] = changed[path].replace(before, after)
        matches = [row for row in routes if row["name"] == name]
        need(len(matches) == 1 and same(matches[0]["after"], route["before"]),
             "increment exactly one of the existing seven joint routes")
        matches[0]["joint_intermediate_after"] = copy.deepcopy(matches[0]["after"])
        matches[0]["after"] = copy.deepcopy(route["after"])
        matches[0]["heaviside_incremental_edits"] = copy.deepcopy(route["edits"])
        expected_definitions[name] = after
        incremental.append(copy.deepcopy(route))
    parsed = builder.parse_source(changed[RUNTIME])
    need(list(parsed["definitions"]) == list(old_parsed["definitions"])
         and parsed["definitions"] == expected_definitions
         and parsed["signatures"] == old_parsed["signatures"]
         and parsed["calls"] == old_parsed["calls"]
         and same(identity(changed[RUNTIME]), I["expected_composed_runtime"]),
         "all4211 ordered complete functions, all ABI/callee sets, exact final aggregate")
    expected_delta = dict(functions=0, blocks=2, instructions=9)
    for key, delta in expected_delta.items():
        need(type(I["composed_runtime_counts"][key]) is int
             and parsed[key] == old_parsed[key] + delta == I["composed_runtime_counts"][key],
             "complete final counts and exact incremental count")
    need(same(I["composed_runtime_counts"], dict(functions=4211, blocks=43201, instructions=198508)),
         "fixed actual full aggregate population")
    inverse = {path: changed[path] for path in (
        RUNTIME, *(SOURCE_ROOT + "units/" + unit + ".hepta" for unit in RUNTIME_UNITS))}
    for route in reversed(incremental):
        before = custody.read(relative(repository, route["before"]["path"]), route["before"])
        after = custody.read(relative(repository, route["after"]["path"]), route["after"])
        for path in (RUNTIME, SOURCE_ROOT + "units/" + route["owner_unit"] + ".hepta"):
            need(inverse[path].count(after) == 1, "unique entire incremental inverse")
            inverse[path] = inverse[path].replace(after, before)
    need(all(inverse[path] == baseline[path] for path in inverse),
         "entire runtime and all three units restore the complete original joint candidate")
    final_inverse = {path: changed[path] for path in inverse}
    for route in reversed(routes):
        before = custody.read(relative(repository, route["before"]["path"]), route["before"])
        after = custody.read(relative(repository, route["after"]["path"]), route["after"])
        for path in (RUNTIME, SOURCE_ROOT + "units/" + route["owner_unit"] + ".hepta"):
            need(final_inverse[path].count(after) == 1, "one whole final-to-original function inverse")
            final_inverse[path] = final_inverse[path].replace(after, before)
    need(all(final_inverse[path] == original[path] for path in final_inverse),
         "all original source70 aggregate and three units restored by seven full functions")
    for unit in RUNTIME_UNITS:
        path = SOURCE_ROOT + "units/" + unit + ".hepta"
        before = builder.parse_source(baseline[path], unit=True)
        after = builder.parse_source(changed[path], unit=True)
        need(before["imports"] == after["imports"] and before["exports"] == after["exports"]
             and before["signatures"] == after["signatures"]
             and before["calls"] == after["calls"]
             and list(before["definitions"]) == list(after["definitions"])
             and same(identity(changed[path]), I["expected_composed_runtime_units"][unit]),
             "whole unit identity, original declaration order and every existing compilation limit")
    old_manifest = decode(baseline[MANIFEST])
    manifest = copy.deepcopy(old_manifest)
    manifest["name"] += "-heaviside-v1-owner147"
    manifest["runtime"] = dict(path="runtime.hepta", sha256=identity(changed[RUNTIME])["sha256"],
                              **{key: parsed[key] for key in ("functions", "blocks", "instructions")})
    for entry in manifest["units"]:
        if entry["name"] in ("scan3920v1_08", "scan3920v1_13", "owners"):
            entry["sha256"] = identity(changed[SOURCE_ROOT + "units/" + entry["name"] + ".hepta"])["sha256"]
    changed[MANIFEST] = encode(manifest)
    need(same(identity(changed[MANIFEST]), I["expected_composed_manifest"]), "whole final canonical manifest")
    restored = copy.deepcopy(manifest)
    restored["name"], restored["runtime"] = old_manifest["name"], old_manifest["runtime"]
    for prior, entry in zip(old_manifest["units"], restored["units"]):
        if entry["name"] in ("scan3920v1_08", "scan3920v1_13", "owners"):
            entry["sha256"] = prior["sha256"]
    need(same(restored, old_manifest) and encode(restored) == baseline[MANIFEST],
         "entire original joint manifest restored with all object expectations retained")
    need(sorted(path for path in baseline if baseline[path] != changed[path]) == sorted(
         [RUNTIME, MANIFEST, SOURCE_ROOT + "units/scan3920v1_08.hepta",
          SOURCE_ROOT + "units/scan3920v1_13.hepta", OWNER, BUILDER]),
         "six exact incremental source files, other64 complete joint files unchanged")
    need(sorted(path for path in original if original[path] != changed[path]) == I["changed_source_files"]
         and len(I["changed_source_files"]) == 7
         and all(same(identity(changed[path]), I["expected_support_files"][path])
                 for path in (OWNER, BUILDER)),
         "all original seven changed paths, exact support successor with whole inverses")
    units = parsed_units(builder, changed, manifest)
    need(external_calls(builder, units) == I["composed_external_call_sites"] == 22177,
         "complete52 actual external callsite count")
    unchanged = sorted(entry["name"] for entry, raw, _ in units
                       if raw == original[SOURCE_ROOT + "units/" + entry["name"] + ".hepta"])
    objects = {name + ".o": C["products"][name + ".o"] for name in unchanged}
    need(len(unchanged) == 48 and same(objects, I["future_unchanged_object_expectations"])
         and same(objects, base_ancestry["future_unchanged_objects"]),
         "all48 original object expectations unchanged and pending actual compilation")
    ancestry = copy.deepcopy(base_ancestry)
    ancestry["complete_joint_baseline"] = dict(
        input=I["complete_bases"]["joint"]["input"],
        after_source70={name: identity(raw) for name, raw in baseline.items()},
        composed_runtime_counts=JI["composed_runtime_counts"], external_source_call_sites=22177)
    ancestry["complete_heaviside_increment"] = dict(
        input=I["complete_bases"]["heaviside"]["input"], routes=incremental,
        count_delta=expected_delta, unchanged_joint_function_count=4209,
        whole_incremental_and_original_inverses=True, same_owner_and_builder=False,
        complete_owner147_increment=dict(derivation=extension["derivation"],
            original_owner=owner_derivation["owner"]["before"],
            current_owner=extension["owner"], original_builder=owner_derivation["builder"]["before"],
            current_builder=extension["builder"], unchanged_external_call_count=True))
    custody.stable()
    return C, original, client, changed, routes, old_summary, ancestry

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
            _, _, H, HI = composition_inputs(repository, I, custody)
            controls["heaviside"] = H.source_controls(builder, parsed, HI, repository, custody)
            controls[family] = controls["heaviside"]["complete_original_divrem_controls"]
            need(controls["heaviside"]["status"] == "PASS_COMPLETE_COMPOSED_HEAVISIDE_AND_ORIGINAL_DIVREM_SOURCE_ONLY"
                 and controls[family]["status"] == "PASS_THREE_WHOLE_FUNCTION_SOURCE_CONTROLS_ONLY"
                 and controls[family]["model_is_SOURCE_only"] is True
                 and controls[family]["recipes"] == 50 and controls[family]["action_observations"] == 183,
                 "all original divrem controls on exact recovered ancestor, all witnesses rerun on final body")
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
    pin = I["owner147_extension"]["program"]
    owner = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                        relative(repository, pin["path"]), "joint_owner147_SOURCE")
    context = types.SimpleNamespace(need=need, same=same, decode=decode, encode=encode,
                                    identity=identity, relative=relative, load_module=load_module)
    controls["owner147"] = owner.verify_owner147(
        context, OI, repository, custody, original, actual, builder)
    controls["readonly_owner"] = controls["owner147"].pop("complete_original400")
    need(controls["owner147"]["status"] == "PASS_COMPLETE_OWNER147_I64_QUERY_READ_SOURCE_ONLY"
         and controls["owner147"]["additional_case_count"] == 153
         and controls["owner147"]["positive_count"] == 19
         and controls["owner147"]["refusal_count"] == 134
         and controls["owner147"]["mutation_count"] == 11
         and controls["owner147"]["provider_count"] == 246
         and same(identity(encode(controls["readonly_owner"])),
                  controls["owner147"]["complete_original400_identity"]),
         "whole153 exact147 classifier controls,11 semantic mutations,246 complete providers")
    need(controls["readonly_owner"]["schema"] == "heptatorch.truth-owner.readonly.source-controls.v1"
         and controls["readonly_owner"]["status"] == "PASS_EXACT_READONLY_HIA_BLOCKS_AND_OWNER_BOUNDARIES_SOURCE_ONLY"
         and controls["readonly_owner"]["source_control_total"] == 400
         and controls["readonly_owner"]["source_model_functions_unchanged"] is False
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
                complete_joint_baseline_input=I["complete_bases"]["joint"]["input"],
                complete_heaviside_input=I["complete_bases"]["heaviside"]["input"],
                complete_heaviside_actions_retained=dict(original_divrem=183, additional_heaviside=52),
                bool_clone_numeric_qualification=False,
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
