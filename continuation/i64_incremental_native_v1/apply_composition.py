#!/usr/bin/env python3
"""Compose disjoint complete I64 functions from the same original source70."""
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
SOURCE_SCHEMA = "heptatorch.i64-incremental.composed-source.v1"
SOURCE_STATUS = "PASS_COMPLETE_SAME_PARENT_I64_COMPOSED_SOURCE_ONLY"
SOURCE_ROOT = "tools/current_runtime/source/"
UNITS = ("scan3920v1_08", "scan3920v1_13")
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
FAMILIES = ("shift", "divrem")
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
    need(I["schema"] == "heptatorch.i64-incremental.input.v1"
         and same(I["authority"], AUTHORITY) and list(I["families"]) == list(FAMILIES)
         and I["changed_owner_units"] == list(UNITS), "exact shared source-only composition contract")
    own = I["programs"][program_role]
    need(relative(repository, own["path"]) == Path(caller_file).absolute(), "fixed current program path")
    custody.read(Path(caller_file).absolute(), own, 1 << 20)
    paths = {}
    for row in I["fixed_dependencies"]:
        need(row["path"] not in paths, "one exact input per physical source path")
        paths[row["path"]] = row
        custody.read(relative(repository, row["path"]), row, 1 << 20)
    return repository, I


def family_inputs(repository, I, custody):
    result = {}
    for family in FAMILIES:
        pin = I["families"][family]["input"]
        value = decode(custody.read(relative(repository, pin["path"]), pin, 1 << 20))
        schema = "heptatorch.i64-shift.input.v1" if family == "shift" else "heptatorch.i64-signed-divrem.input.v1"
        need(value["schema"] == schema
             and same(value["original_contract"], I["original_contract"])
             and same(value["original_source_proof"], I["original_source_proof"])
             and same(value["original_counts"], I["original_counts"]),
             "both complete independent inputs bind the same original70 and client14")
        for source in value["fixed_dependencies"]:
            custody.read(relative(repository, source["path"]), source, 1 << 20)
        program = value["programs"]["apply"]
        module = load_module(custody.read(relative(repository, program["path"]), program, 1 << 20),
                             relative(repository, program["path"]), "i64_original_" + family + "_apply")
        need(module.RUNTIME == RUNTIME and module.MANIFEST == MANIFEST and module.BUILDER == BUILDER
             and module.SOURCE_ROOT == SOURCE_ROOT, "original complete family source interface")
        result[family] = dict(input=value, module=module)
    return result


def external_calls(builder, units):
    return sum(sum(target.decode("ascii") in parsed["imports"] for target in builder.CALL.findall(raw))
               for _, raw, parsed in units)



def derive_client(repository, I, original14, custody):
    pin = I["programs"]["client_derivation"]
    module = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                         relative(repository, pin["path"]), "fixed_joint_I64_client_derivation")
    final14, routes = module.derive_client14(repository, original14, custody)
    need(type(final14) is dict and set(final14) == set(original14) and len(final14) == 14
         and all(type(raw) is bytes for raw in final14.values()), "complete exact14 derived client modules")
    need(same({name: identity(raw) for name, raw in final14.items()}, I["expected_client14"]),
         "all14 predetermined complete client identities")
    need(sorted(name for name in original14 if original14[name] != final14[name]) == I["changed_client_files"],
         "exact intended client changes and every other complete file unchanged")
    need(same(decode(encode(routes)), routes), "full client derivation uses lossless JSON-native fields")
    source = routes["source_controls"]
    need(same({key: source[key] for key in ("all_controls", "successful_route_controls", "public_operations")},
              dict(all_controls=396, successful_route_controls=70, public_operations=8))
         and len(source["controls"]) == 396 and len(source["targeted_mutations"]) == 7
         and source["all7_targeted_mutations_rejected"] is True,
         "all396 actual client SOURCE controls,70 exact routes and7 independent mutants")
    for name, raw in final14.items():
        if name.endswith(".py"):
            compile(raw, name, "exec", dont_inherit=True, optimize=0)
    return final14, routes


def calculate(repository, I, parent_source, parent_client, custody):
    families = family_inputs(repository, I, custody)
    independent = {}
    for family in FAMILIES:
        item = families[family]
        independent[family] = item["module"].calculate(repository, item["input"],
                                                       parent_source, parent_client, custody)
    C, parent, client, _, _, old_summary, old_objects = independent["shift"]
    D, parent2, client2, _, _, summary2, objects2 = independent["divrem"]
    need(same(C, D) and parent == parent2 and client == client2
         and same(old_summary, summary2) and same(old_objects, objects2),
         "whole same-parent source70/client14 and both original object expectations")
    need(len(parent) == 70 and len(client) == 14
         and same(C["counts"], I["original_counts"]), "all original complete source counts")
    builder = load_module(parent[BUILDER], relative(parent_source, BUILDER), "i64_composed_fixed_builder")
    need(builder.sha(parent[BUILDER]) == "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
         and same(builder.LIMITS, C["limits"]) and len(builder.LIMITS) == 14,
         "unchanged original builder and all14 limits")
    old_parsed = builder.parse_source(parent[RUNTIME])
    changed, routes, seen = dict(parent), [], set()
    expected_definitions = dict(old_parsed["definitions"])
    expected_call_graph = copy.deepcopy(old_parsed["calls"])
    deltas = dict(functions=0, blocks=0, instructions=0)
    for family in FAMILIES:
        item, result = families[family], independent[family]
        standalone = result[3]
        standalone_parsed = builder.parse_source(standalone[RUNTIME])
        for key in deltas:
            deltas[key] += standalone_parsed[key] - old_parsed[key]
        for route in item["input"]["whole_function_routes"]:
            name, owner = route["name"], route["owner_unit"]
            need(name not in seen and owner in UNITS, "disjoint exact complete function identities")
            seen.add(name)
            before = custody.read(relative(repository, route["before"]["path"]), route["before"], 1 << 20)
            after = custody.read(relative(repository, route["after"]["path"]), route["after"], 1 << 20)
            need(before == old_parsed["definitions"][name]
                 and after == standalone_parsed["definitions"][name],
                 "family's actual whole standalone derivation supplies exactly this replacement")
            expected_definitions[name] = after
            expected_call_graph[name] = standalone_parsed["calls"][name]
            for path in (RUNTIME, SOURCE_ROOT + "units/" + owner + ".hepta"):
                need(changed[path].count(before) == 1, "one whole same-parent function replacement site")
                changed[path] = changed[path].replace(before, after)
            routes.append(dict(family=family, **copy.deepcopy(route), whole_forward_inverse=True))
    need([row["name"] for row in routes] == I["changed_functions"]
         and len(routes) == len(seen), "complete explicit ordered union of independent routes")
    parsed = builder.parse_source(changed[RUNTIME])
    need(same(identity(changed[RUNTIME]), I["expected_composed_runtime"]),
         "complete independently reconstructed composed aggregate identity")
    need(list(parsed["definitions"]) == list(old_parsed["definitions"])
         and parsed["definitions"] == expected_definitions
         and parsed["signatures"] == old_parsed["signatures"]
         and parsed["calls"] == expected_call_graph,
         "all4211 complete bodies, ABIs, order and exactly the family-approved call graph")
    for key in deltas:
        need(type(I["composed_runtime_counts"][key]) is int
             and parsed[key] == old_parsed[key] + deltas[key] == I["composed_runtime_counts"][key],
             "entire aggregate counts equal exact disjoint family deltas")
    need(parsed["functions"] == 4211 and deltas["functions"] == 0,
         "no new functions or signatures")
    inverse = {path: changed[path] for path in (RUNTIME, *(SOURCE_ROOT + "units/" + u + ".hepta" for u in UNITS))}
    for route in reversed(routes):
        before = custody.read(relative(repository, route["before"]["path"]), route["before"])
        after = custody.read(relative(repository, route["after"]["path"]), route["after"])
        for path in (RUNTIME, SOURCE_ROOT + "units/" + route["owner_unit"] + ".hepta"):
            need(inverse[path].count(after) == 1, "unique complete combined inverse site")
            inverse[path] = inverse[path].replace(after, before)
    need(all(inverse[path] == parent[path] for path in inverse), "entire aggregate and both units inverse")
    for unit in UNITS:
        path = SOURCE_ROOT + "units/" + unit + ".hepta"
        before = builder.parse_source(parent[path], unit=True)
        after = builder.parse_source(changed[path], unit=True)
        need(before["imports"] == after["imports"] and before["exports"] == after["exports"]
             and before["signatures"] == after["signatures"], "whole original unit ABI/import/export closure")
        need(identity(changed[path]) == I["expected_composed_owner_units"][unit],
             "predetermined complete combined owner unit identity")
    old_manifest = decode(parent[MANIFEST])
    manifest = copy.deepcopy(old_manifest)
    old_image = manifest.pop("expected_native_sha256", None)
    manifest["name"] += "-i64-shift-divrem-composition-v1"
    manifest["runtime"] = dict(path="runtime.hepta", sha256=identity(changed[RUNTIME])["sha256"],
                              **{key: parsed[key] for key in ("functions", "blocks", "instructions")})
    for entry in manifest["units"]:
        if entry["name"] in UNITS:
            entry.pop("expected_object_sha256", None)
            entry["sha256"] = identity(changed[SOURCE_ROOT + "units/" + entry["name"] + ".hepta"])["sha256"]
    changed[MANIFEST] = encode(manifest)
    restored = copy.deepcopy(manifest)
    restored["name"], restored["runtime"] = old_manifest["name"], old_manifest["runtime"]
    if old_image is not None:
        restored["expected_native_sha256"] = old_image
    for before, after in zip(old_manifest["units"], restored["units"]):
        if after["name"] in UNITS:
            after.clear()
            after.update(before)
    need(same(restored, old_manifest) and encode(restored) == parent[MANIFEST], "complete manifest inverse")
    expected_changes = {RUNTIME, MANIFEST, *(SOURCE_ROOT + "units/" + u + ".hepta" for u in UNITS)}
    need({path for path in parent if parent[path] != changed[path]} == expected_changes,
         "exactly four complete transformed source files")
    custody.stable()
    final_client, _ = derive_client(repository, I, client, custody)
    custody.stable()
    return C, parent, final_client, changed, routes, old_summary, old_objects


def verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody):
    C, original, client, expected, routes, old_summary, old_objects = calculate(
        repository, I, parent_source, parent_client, custody)
    actual = whole_tree(custody, candidate, {name: identity(raw) for name, raw in expected.items()})
    actual_client = whole_tree(custody, client14, I["expected_client14"])
    need(actual == expected and actual_client == client, "complete combined source70 and derived client14")
    original_client = whole_tree(custody, parent_client, C["after_client14"])
    repeated_client, client_routes = derive_client(repository, I, original_client, custody)
    need(repeated_client == client, "whole independent original14 to final14 client re-derivation")
    builder = load_module(actual[BUILDER], relative(candidate, BUILDER), "fixed_i64_composed_candidate_builder")
    runtime, units, summary = builder.check_sources(decode(actual[MANIFEST]),
        relative(candidate, SOURCE_ROOT.rstrip("/")), lambda path, expected=None: custody.read(
            path, None if expected is None else dict(bytes=path.stat().st_size, sha256=expected)))
    need(runtime == actual[RUNTIME] and summary["functions"] == 4211 and summary["units_planned"] == 52
         and summary["global_exports"] == old_summary["global_exports"]
         and summary["module_dependencies"] == old_summary["module_dependencies"],
         "entire composed 52-unit source graph")
    external = external_calls(builder, units)
    need(type(I["composed_external_call_sites"]) is int and external == I["composed_external_call_sites"],
         "all actual current source external call sites, separate from original22154")
    parsed, original_parsed = builder.parse_source(runtime), builder.parse_source(original[RUNTIME])
    families, controls, cases = family_inputs(repository, I, custody), {}, {}
    for family in FAMILIES:
        FI, module = families[family]["input"], families[family]["module"]
        if family == "shift":
            pin = FI["programs"]["source_controls"]
            control = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                                  relative(repository, pin["path"]), "joint_original_shift_SOURCE")
            controls[family] = control.verify_shift_functions(original_parsed["definitions"], parsed["definitions"])
            need(controls[family]["status"] == "PASS_COMPLETE_HIA_SOURCE_FINITE_SHIFT_CONTROLS"
                 and controls[family]["actual_HIA_execution"] is False,
                 "all original shift controls execute against final composed bodies")
        else:
            controls[family] = module.source_controls(builder, parsed, FI, repository, custody)
            need(controls[family]["status"] == "PASS_THREE_WHOLE_FUNCTION_SOURCE_CONTROLS_ONLY"
                 and controls[family]["model_is_SOURCE_only"] is True,
                 "all original divrem controls execute against final composed bodies")
        pin = FI["programs"]["cases"]
        case_module = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                                  relative(repository, pin["path"]), "joint_original_" + family + "_cases")
        rows = case_module.cases()
        counts = dict(cases=len(rows), attempts=sum(len(row["actions"]) for row in rows))
        need(same(counts, I["native_case_counts"][family]), "complete original finite family input roster")
        cases[family] = dict(source=pin, counts=counts,
                             complete_original_rows_sha256=identity(encode(rows))["sha256"])
    custody.stable()
    return dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
                parent_source=str(parent_source), parent_client14=str(parent_client),
                candidate=str(candidate), client14=str(client14), routes=routes,
                after_source70={name: identity(raw) for name, raw in actual.items()},
                original_client14={name: identity(raw) for name, raw in original_client.items()},
                after_client14={name: identity(raw) for name, raw in actual_client.items()},
                complete_client_routes=client_routes,
                original_counts=C["counts"], composed_runtime_counts=I["composed_runtime_counts"],
                external_call_sites=external, summary=summary, all14_limits=C["limits"],
                unchanged_functions=4211-len(routes), changed_source_files=[RUNTIME, MANIFEST,
                    *(SOURCE_ROOT + "units/" + unit + ".hepta" for unit in UNITS)],
                changed_owner_units=list(UNITS), added_functions=0,
                original_native_expectation_not_transferred=True,
                original_owner_object_expectations=old_objects,
                whole_aggregate_units_and_manifest_inverse=True,
                both_families_calculated_from_the_same_original_source=True,
                all_original_source70_and_client14_read=True,
                complete_family_SOURCE_controls=controls, complete_family_cases=cases,
                same_job_two_cold_and_actual_reference_required=True,
                actual_HIA_execution=False, actual_Torch_execution=False,
                public_frontend_qualification=False, native_numeric_qualification=False,
                full_pytorch_rewrite_complete=False)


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
