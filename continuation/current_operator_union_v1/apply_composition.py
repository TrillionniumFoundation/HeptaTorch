#!/usr/bin/env python3
"""Compose current fixed HIA operators and complete public client14; SOURCE only."""
import argparse
import copy
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

PREFIX = "continuation/current_operator_union_v1/"
SOURCE_ROOT = "tools/current_runtime/source/"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
OWNER = SOURCE_ROOT + "units/owners.hepta"
BUILDER = "tools/current_runtime/build.py"
TENSOR = "heptatorch/_tensor.py"
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
AUTHORITY = dict(native_compilation=False, actual_HIA_execution=False, Torch=False,
                 runtime_qualification=False, full_pytorch_rewrite=False)
SOURCE_SCHEMA = "heptatorch.current-operator-union.source.v1"
SOURCE_STATUS = "PASS_COMPLETE_CURRENT_OPERATOR_UNION_SOURCE_ONLY"
EXPECTED_RUNTIME_COUNTS = dict(functions=4211, blocks=43201, instructions=198514)
EXPECTED_CHANGED_FUNCTIONS = (
    "r45_f64leafview_geometry", "rankn_i64_binary_combine", "rankn_i64_bitwise_combine",
    "rankn_i64_bitwise_command", "rankn_i64_default_command", "rankn_i64_default_fill")
CURRENT_UNITS = ("scan3920v1_01", "scan3920v1_08", "scan3920v1_13", "owners")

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



def put_complete_report(path, raw):
    need(type(raw) is bytes and len(raw) <= 64 << 20, "fixed complete report64MiB bound")
    path = Path(path)
    no_links(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "short complete report write")
        stream.flush()
        os.fsync(stream.fileno())
    need(Custody().read(path, identity(raw), 64 << 20) == raw, "entire report write/readback")
    return dict(path=str(path), **identity(raw))


def api():
    names = ("need", "same", "decode", "encode", "identity", "relative", "no_links", "fields",
             "inventory", "whole_tree", "put", "load_module", "Custody")
    return types.SimpleNamespace(**{name: globals()[name] for name in names})


def read_json(custody, root, pin):
    return decode(custody.read(relative(root, pin["path"]), pin, 1 << 20))


def module(custody, root, pin, name):
    path = relative(root, pin["path"])
    return load_module(custody.read(path, pin, 1 << 20), path, name)


def bind_input(repository, input_path, input_sha256, custody):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "actual isolated CPython3.12 -I -S -B")
    root, path = Path(repository).absolute(), Path(input_path).absolute()
    no_links(root)
    need(root.resolve(strict=True) == root and Path.cwd() == root
         and path == root / PREFIX / "input.json", "fixed canonical checkout and union input")
    body = custody.read(path, limit=1 << 20)
    need(identity(body)["sha256"] == input_sha256, "complete externally bound input")
    I = decode(body)
    need(I["schema"] == "heptatorch.current-operator-union.input.v1"
         and same(I["authority"], AUTHORITY)
         and same(I["runtime_counts"], EXPECTED_RUNTIME_COUNTS)
         and I["external_source_call_sites"] == 22179
         and I["unchanged_original_object_sources"] == 48
         and I["changed_original_runtime_functions"] == list(EXPECTED_CHANGED_FUNCTIONS),
         "fixed complete SOURCE composition scope")
    need(relative(root, I["program"]["path"]) == Path(__file__).absolute(),
         "complete executing union program")
    registry, compiled = {}, []
    for pin in I["files"]:
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and pin["path"] not in registry, "one exact complete file per fixed path")
        raw = custody.read(relative(root, pin["path"]), pin, 1 << 20)
        registry[pin["path"]] = pin
        if pin["path"].endswith(".py"):
            compile(raw, str(relative(root, pin["path"])), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin["path"])
    need(list(registry) == sorted(registry) and len(registry) == I["file_count"]
         and len(compiled) == I["python_count"]
         and sum(pin["bytes"] for pin in registry.values()) == I["full_file_bytes"]
         and same(registry[I["program"]["path"]], I["program"]),
         "entire ordered fixed closure and every Python module compiled before import")
    custody.stable()
    return root, I, dict(files=len(registry), python=len(compiled),
                         complete_compiled_modules=compiled,
                         complete_file_bytes=I["full_file_bytes"])


def replace_whole(before, old, new, label):
    need(type(old) is bytes and type(new) is bytes and old and new and old != new
         and before.count(old) == 1, "unique complete before function: " + label)
    after = before.replace(old, new, 1)
    need(after.count(new) == 1 and after.replace(new, old, 1) == before,
         "complete forward and inverse: " + label)
    return after


def calculate(repository, I, parent_source, parent_client, custody):
    root = Path(repository).absolute()
    metadata_input = read_json(custody, root, I["inputs"]["metadata_owner"])
    M = module(custody, root, metadata_input["programs"]["apply"], "union_fixed_metadata_apply")
    need(same(metadata_input["programs"]["apply"], I["programs"]["metadata_owner"]),
         "exact metadata producer and fixed count-repaired input")
    metadata = M.calculate(root, metadata_input, parent_source, parent_client, custody)
    before, changed = metadata["candidate"], dict(metadata["candidate"])
    need(len(before) == 70 and same(identity(before[RUNTIME]), I["canonical_runtime"])
         and identity(before[OWNER]) == I["metadata_support"]["owner"]
         and identity(before[BUILDER]) == I["metadata_support"]["builder"],
         "complete canonical Bool runtime and final metadata Owner basis")
    builder = load_module(before[BUILDER], relative(parent_source, BUILDER), "union_metadata_builder")
    need(same(builder.LIMITS, metadata["contract"]["limits"]) and len(builder.LIMITS) == 14,
         "all fourteen original builder limits")
    old_parsed = builder.parse_source(before[RUNTIME])
    HI = read_json(custody, root, I["inputs"]["heaviside"])
    need(same(HI["incremental_routes"], I["runtime_routes"])
         and [row["name"] for row in I["runtime_routes"]]
             == ["rankn_i64_binary_combine", "rankn_i64_default_command"],
         "only the two exact Heaviside extensions over repaired divrem")
    routes = []
    for route in I["runtime_routes"]:
        old = custody.read(relative(root, route["before"]["path"]), route["before"], 1 << 20)
        new = custody.read(relative(root, route["after"]["path"]), route["after"], 1 << 20)
        name = route["name"]
        need(old_parsed["definitions"][name] == old, "exact complete divrem precursor function")
        positions = {}
        for path in (RUNTIME, SOURCE_ROOT + "units/" + route["owner_unit"] + ".hepta"):
            positions[path] = changed[path].find(old)
            changed[path] = replace_whole(changed[path], old, new, path + ":" + name)
        routes.append(dict(route=route, actual_before_offsets=positions))
    parsed = builder.parse_source(changed[RUNTIME])
    changed_names = [name for name in old_parsed["definitions"]
                     if old_parsed["definitions"][name] != parsed["definitions"].get(name)]
    need(sorted(changed_names) == sorted(row["name"] for row in I["runtime_routes"])
         and list(parsed["definitions"]) == list(old_parsed["definitions"])
         and parsed["signatures"] == old_parsed["signatures"]
         and parsed["calls"] == old_parsed["calls"]
         and same({key: parsed[key] for key in EXPECTED_RUNTIME_COUNTS}, EXPECTED_RUNTIME_COUNTS)
         and same(identity(changed[RUNTIME]), I["final_runtime"]),
         "complete4211 function union, same ABI/callees and exact final aggregate")
    need(parsed["blocks"] == old_parsed["blocks"] + 2
         and parsed["instructions"] == old_parsed["instructions"] + 9,
         "exact two-block/nine-instruction Heaviside addition")
    original = builder.parse_source(metadata["original"][RUNTIME])
    differences = sorted(name for name in original["definitions"]
                         if original["definitions"][name] != parsed["definitions"].get(name))
    need(differences == list(EXPECTED_CHANGED_FUNCTIONS)
         and list(original["definitions"]) == list(parsed["definitions"]),
         "only six original runtime functions differ; other4205 are whole-byte identical")
    need(parsed["definitions"]["rankn_clone_common_store"]
         == original["definitions"]["rankn_clone_common_store"],
         "canonical Bool store is preserved, not the rejected raw-byte deletion")
    projection = before[RUNTIME]
    geometry = "r45_f64leafview_geometry"
    projection = replace_whole(projection, old_parsed["definitions"][geometry],
                               original["definitions"][geometry], "actual-four-family projection")
    need(same(identity(projection), I["actual_four_family"]["runtime"]),
         "whole projected aggregate equals the actual four-family image source")
    manifest_before = decode(before[MANIFEST])
    manifest = copy.deepcopy(manifest_before)
    manifest["name"] += "-operator-union-v1"
    manifest["runtime"] = dict(manifest["runtime"], sha256=identity(changed[RUNTIME])["sha256"],
                               **EXPECTED_RUNTIME_COUNTS)
    for name in ("scan3920v1_08", "scan3920v1_13"):
        records = [row for row in manifest["units"] if row["name"] == name]
        path = SOURCE_ROOT + "units/" + name + ".hepta"
        need(len(records) == 1 and "expected_object_sha256" not in records[0],
             "one changed object and no stale object hash")
        records[0]["sha256"] = identity(changed[path])["sha256"]
    changed[MANIFEST] = encode(manifest)
    carrier = custody.read(relative(root, I["manifest"]["path"]), I["manifest"], 1 << 20)
    need(changed[MANIFEST] == carrier, "whole predetermined combined manifest")
    inverse = copy.deepcopy(manifest)
    inverse["name"], inverse["runtime"] = manifest_before["name"], manifest_before["runtime"]
    for current, prior in zip(inverse["units"], manifest_before["units"]):
        if current["name"] in ("scan3920v1_08", "scan3920v1_13"):
            current["sha256"] = prior["sha256"]
    need(encode(inverse) == before[MANIFEST] and "expected_native_sha256" not in manifest,
         "whole manifest inverse; no historical binary qualification")
    need(sorted(name for name in before if before[name] != changed[name]) == sorted(
        (RUNTIME, MANIFEST, SOURCE_ROOT + "units/scan3920v1_08.hepta",
         SOURCE_ROOT + "units/scan3920v1_13.hepta")),
         "only aggregate/two units/manifest differ from full metadata SOURCE")
    for name, pin in I["final_runtime_units"].items():
        body = changed[SOURCE_ROOT + "units/" + name + ".hepta"]
        need(same(identity(body), pin), "whole final runtime unit " + name)
        if name in I["unit_carriers"]:
            carrier_pin = I["unit_carriers"][name]
            need(custody.read(relative(root, carrier_pin["path"]), carrier_pin, 1 << 20) == body,
                 "complete emitted runtime unit carrier " + name)
    custody.stable()
    return dict(metadata_module=M, metadata_input=metadata_input, metadata=metadata,
                heaviside_input=HI, candidate=changed, builder=builder, parsed=parsed,
                routes=routes, four_family_runtime_projection=identity(projection))


def emit_tree(destination, values):
    for name, raw in values.items():
        put(relative(destination, name), raw)


def protected_functions(repository, I, custody, final_runtime, parsed, original_source):
    root = Path(repository)
    contracts = {}
    metadata_proof = read_json(custody, root, I["metadata_provider_contract"])
    owner_rows = metadata_proof["whole_q6_entry_and_provider_functions"]["functions"]
    kernel = read_json(custody, root, I["dtype_kernel_contract"])
    comparison = read_json(custody, root, I["comparison_hia_contract"])
    inputs = read_json(custody, root, I["unary_source_input"])
    records = []
    for kind, rows in (("metadata_entry_and_finish", owner_rows),
                       ("cast", kernel["functions"]),
                       ("comparison", comparison["original_HIA_bodies"])):
        need(len(rows) == {"metadata_entry_and_finish": 31, "cast": 20, "comparison": 6}[kind],
             "complete original protected population: " + kind)
        selected = []
        for row in rows:
            name = row["name"]
            raw = row["body"].encode("ascii")
            expected = row["identity"] if "identity" in row else {
                key: row[key] for key in ("blob_sha", "bytes", "sha256")}
            at = final_runtime.find(raw)
            need(name in parsed["definitions"] and parsed["definitions"][name] == raw
                 and at >= 0 and final_runtime.count(raw) == 1
                 and same(identity(raw), expected),
                 "whole original provider retained in final aggregate: " + name)
            selected.append(dict(name=name, identity=identity(raw), final_offset_bytes=at))
        contracts[kind] = selected
    unary = []
    for row in inputs["hia_contract"]["functions"]:
        name, unit = row["name"], row["original_unit"]
        source = original_source[SOURCE_ROOT + "units/" + unit + ".hepta"]
        raw = parsed["definitions"][name]
        need(source.count(raw) == 1 and same(identity(raw), row["identity"]),
             "whole original unary function retained: " + name)
        unary.append(dict(name=name, identity=identity(raw), final_offset_bytes=final_runtime.find(raw)))
    need(len(unary) == 7, "all seven original unary functions")
    contracts["unary"] = unary
    return contracts


def verify_hia(repository, I, parent_source, parent_client, output, custody, calculation):
    root, output = Path(repository), Path(output)
    M, MI, original = (calculation[key] for key in ("metadata_module", "metadata_input", "metadata"))
    before = original["candidate"]
    candidate = output / "candidate"
    actual = whole_tree(custody, candidate, {name: identity(raw)
                         for name, raw in calculation["candidate"].items()})
    need(actual == calculation["candidate"], "all final70 emitted bytes")
    builder = load_module(actual[BUILDER], relative(candidate, BUILDER), "union_final_complete_builder")
    runtime, units, summary = builder.check_sources(
        decode(actual[MANIFEST]), relative(candidate, SOURCE_ROOT.rstrip("/")),
        lambda path, expected=None: custody.read(path, None if expected is None else
                                                 dict(bytes=path.stat().st_size, sha256=expected)))
    need(runtime == actual[RUNTIME] and summary["functions"] == 4211
         and summary["units_planned"] == 52 and summary["complete_core_bodies_matched"] == 4211
         and summary["global_exports"] == original["original_summary"]["global_exports"]
         and summary["module_dependencies"] == original["original_summary"]["module_dependencies"]
         and same(builder.LIMITS, original["contract"]["limits"])
         and external_calls(builder, units) == 22179,
         "all52 complete unit bodies/ownership/14limits and22179 source calls")
    parsed, original_parsed = builder.parse_source(runtime), builder.parse_source(original["original"][RUNTIME])
    owner_map = {name: entry["name"] for entry, _, unit in units
                 if entry["name"] not in builder.SUPPORT for name in unit["definitions"]}
    source_proof = read_json(custody, root, MI["original_source_proof"])
    need(same(owner_map, source_proof["ownership"]), "every original4211 function owner")
    projection = dict(actual)
    for route in reversed(I["runtime_routes"]):
        old = custody.read(relative(root, route["before"]["path"]), route["before"], 1 << 20)
        new = custody.read(relative(root, route["after"]["path"]), route["after"], 1 << 20)
        for path in (RUNTIME, SOURCE_ROOT + "units/" + route["owner_unit"] + ".hepta"):
            projection[path] = replace_whole(projection[path], new, old, "complete final inverse projection")
    projected_manifest = decode(actual[MANIFEST])
    prior_manifest = decode(before[MANIFEST])
    projected_manifest["name"], projected_manifest["runtime"] = prior_manifest["name"], prior_manifest["runtime"]
    for current, prior in zip(projected_manifest["units"], prior_manifest["units"]):
        if current["name"] in ("scan3920v1_08", "scan3920v1_13"):
            current["sha256"] = prior["sha256"]
    projection[MANIFEST] = encode(projected_manifest)
    need(projection == before and actual[OWNER] == before[OWNER] and actual[BUILDER] == before[BUILDER],
         "complete final-to-exact-metadata70 inverse; original strict Owner gate not weakened")
    packages = original["joint"].package_inputs(root, original["joint_input"], custody)
    i64 = packages["i64"]
    need(same(i64["input"]["expected_composed_runtime"], I["actual_four_family"]["runtime"]),
         "same complete five-function HIA source as the actual four-family basis")
    families = i64["module"].family_inputs(root, i64["input"], custody)
    FI = families["shift"]["input"]
    shift = module(custody, root, FI["programs"]["source_controls"], "union_original_shift_controls")
    controls = dict(shift=shift.verify_shift_functions(original_parsed["definitions"], parsed["definitions"]))
    need(controls["shift"]["status"] == "PASS_COMPLETE_HIA_SOURCE_FINITE_SHIFT_CONTROLS"
         and controls["shift"]["actual_HIA_execution"] is False,
         "all original shift SOURCE controls on final functions")
    HI = calculation["heaviside_input"]
    heaviside = module(custody, root, HI["programs"]["apply"], "union_original_heaviside_apply")
    controls["heaviside_with_divrem"] = heaviside.source_controls(builder, parsed, HI, root, custody)
    need(controls["heaviside_with_divrem"]["status"] == I["heaviside_source_status"],
         "entire original divrem and Heaviside SOURCE populations on final functions")
    canonical = module(custody, root, MI["programs"]["source_controls"], "union_canonical_bool_controls")
    prior_parsed = builder.parse_source(original["prior"][RUNTIME])
    controls["canonical_bool"] = canonical.verify_clone_functions(
        prior_parsed["definitions"], parsed["definitions"])
    need(controls["canonical_bool"]["observation_total"] == 304
         and controls["canonical_bool"]["changed_boolean_bytes"] == 254
         and controls["canonical_bool"]["all_five_mutations_rejected"] is True
         and controls["canonical_bool"]["actual_HIA_execution"] is False,
         "all304 canonical Bool observations and five original refusals")
    GI = packages["geometry"]["input"]
    geometry = module(custody, root, GI["programs"]["geometry_proof"], "union_original_geometry")
    guard = custody.read(relative(root, GI["original_guard"]["path"]), GI["original_guard"], 1 << 20)
    G = geometry.r45_load_original_guard(guard, relative(root, GI["original_guard"]["path"]))
    original_C = module(custody, root, GI["original_command_routes"], "union_original_geometry_parser")
    definitions = original_C.functions(runtime)
    need(definitions == parsed["definitions"], "two complete original4211 parsers agree")
    controls["geometry"] = geometry.r45_source_controls(definitions, G, guard)
    need(controls["geometry"]["status"] == "PASS_ORIGINAL_G_GEOMETRY_REPAIR_AND_REFUSALS_SOURCE_ONLY"
         and controls["geometry"]["rejection_control_count"] == 10, "original complete geometry proof and10 refusals")
    protected = protected_functions(root, I, custody, runtime, parsed, original["original"])
    unit_facts = {}
    for entry, raw, unit in units:
        name = entry["name"]
        unit_facts[name] = dict(identity=identity(raw), functions=unit["functions"],
            blocks=unit["blocks"], instructions=unit["instructions"], imports=sorted(unit["imports"]),
            exports=unit["exports"], external_source_calls=external_calls(builder, [(entry, raw, unit)]),
            original_source_unchanged=raw == original["original"][SOURCE_ROOT + "units/" + name + ".hepta"])
    need(len(unit_facts) == 52 and sum(row["original_source_unchanged"] for row in unit_facts.values()) == 48
         and sorted(name for name, row in unit_facts.items() if not row["original_source_unchanged"])
             == sorted(CURRENT_UNITS), "four exact changed object sources and48 unchanged original sources")
    custody.stable()
    return dict(schema="heptatorch.current-operator-union.complete-hia-source.v1",
        status="PASS_COMPLETE_OPERATOR_UNION_HIA_SOURCE_ONLY", authority=AUTHORITY,
        complete_source70={name: identity(raw) for name, raw in actual.items()},
        runtime=identity(runtime), runtime_counts={key: parsed[key] for key in EXPECTED_RUNTIME_COUNTS},
        summary=summary, all14_limits=builder.LIMITS, complete52_units=unit_facts,
        original_function_ownership=owner_map, external_source_call_sites=22179,
        complete_final_SOURCE_controls=controls, complete_protected_functions=protected,
        metadata_gate_projection=dict(complete_inverse_source70={name: identity(raw) for name, raw in projection.items()},
            whole70_equal_strict_metadata_stage=True, same_full_owner=True, same_full_builder=True,
            all31_metadata_entry_and_finish_bodies_retained=True,
            original1438_controls_refer_to_metadata_source_report=True,
            original_strict_canonical_aggregate_and_offsets_not_relaxed=True),
        actual_four_family_runtime_projection=calculation["four_family_runtime_projection"],
        original_canonical_bool_store_preserved=True, old_raw_clone_numeric_claim_not_transferred=True,
        actual_CPython_source_execution=True, actual_HIA_compilation=False, actual_HIA_execution=False,
        actual_Torch_execution=False, native_numeric_qualification=False, full_PyTorch_qualification=False)

def replay_client_chain(custody, root, I, before14, final14):
    current = dict(before14)
    records = []
    for stage in I["client_stages"]:
        delta = read_json(custody, root, stage["pin"])
        backward = stage["format"] == "backward_edits"
        old_map, new_map = (delta["before14"], delta["after14"]) if backward else (
            delta["before"], delta["after"])
        target = TENSOR if backward else delta["target"]
        need(target == TENSOR and same({name: identity(raw) for name, raw in current.items()}, old_map),
             "whole immediately preceding fourteen-file client")
        if stage["format"] == "whole_method":
            edits = [dict(before=delta["before_method"], after=delta["after_method"],
                          count=delta["literal_occurrences"])]
        else:
            edits = [dict(before=row["before"], after=row["after"],
                          count=row.get("occurrences", row.get("count", 1))) for row in delta["edits"]]
        need(len(edits) == stage["literal_groups"], "all fixed complete client literal groups")
        original = current[target]
        raw = original
        for edit in edits:
            need(type(edit["count"]) is int and edit["count"] == 1
                 and type(edit["before"]) is str and type(edit["after"]) is str,
                 "exact one-occurrence client literals")
            raw = replace_whole(raw, edit["before"].encode(), edit["after"].encode(), stage["kind"])
        current[target] = raw
        need(same({name: identity(body) for name, body in current.items()}, new_map),
             "whole next fourteen-file endpoint")
        inverse = raw
        for edit in reversed(edits):
            inverse = replace_whole(inverse, edit["after"].encode(), edit["before"].encode(),
                                    "client complete inverse")
        need(inverse == original, "entire previous Tensor bytes recovered")
        records.append(dict(kind=stage["kind"], delta=stage["pin"], literal_groups=len(edits),
                            complete_before14=old_map, complete_after14=new_map))
    need(current == final14 and len(records) == 4
         and [row["literal_groups"] for row in records] == [1, 1, 1, 2],
         "complete truth/clone/dtype/backward lineage")
    return records


def derive_clients(repository, I, custody, publish):
    A, root = api(), Path(repository)
    FI = read_json(custody, root, I["inputs"]["four_family_client"])
    four = module(custody, root, FI["program"], "union_actual_four_source_producer")
    original14 = {name: custody.read(relative(root, pin["path"]), pin, 1 << 20)
                  for name, pin in FI["source_files"].items()}
    passed14, passed, base = four.derive_metadata_client(A, custody, root, FI, original14)
    need(passed["merged_control_total"] == 1623 and passed["metadata_source_controls"] == 214
         and passed["final_source_observation_total"] == 1837
         and same({name: identity(raw) for name, raw in passed14.items()},
                  I["actual_four_family"]["client14"]),
         "whole exact actual-four-family fourteen-file basis and all1837 SOURCE observations")
    publish("client-expanded-base-source.json", base)
    publish("client-four-family-source.json", passed)
    DI = read_json(custody, root, I["inputs"]["dtype_client"])
    dtype = module(custody, root, DI["programs"]["apply"], "union_fixed_dtype_client")
    typed14, typed = dtype.derive_client14(root, DI)
    need(typed["complete_controls"]["whole_observation_total"] == 1337
         and typed["complete_controls"]["all_ten_mutations_rejected"] is True
         and typed["actual_HIA"] is False and typed["actual_Torch"] is False,
         "complete original public-clone and dtype SOURCE gate")
    publish("client-dtype-source.json", typed)
    BI = read_json(custody, root, I["inputs"]["backward_client"])
    backward = module(custody, root, BI["programs"]["apply"], "union_fixed_backward_client")
    final14, backward_controls = backward.derive_client14(A, custody, root, BI)
    need(same({name: identity(raw) for name, raw in typed14.items()},
              {name: {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}
               for name, pin in BI["client_before14"].items()})
         and same({name: identity(raw) for name, raw in final14.items()}, I["final_client14"])
         and backward_controls["whole_before_observations"] == 108
         and backward_controls["whole_after_observations"] == 108
         and backward_controls["mutant_total"] == 5,
         "whole dtype fourteen files feed the original108/108/5 backward gate")
    publish("client-backward-source.json", backward_controls)
    for name, raw in final14.items():
        compile(raw, name, "exec", dont_inherit=True, optimize=0)
    chain = replay_client_chain(custody, root, I, passed14, final14)
    EI = read_json(custody, root, FI["parent_input"])
    families = {name: read_json(custody, root, pin) for name, pin in EI["families"].items()}
    parent = module(custody, root, EI["parent_controls"], "union_final_canonical_loader")
    bodies_before, bodies_after = parent.existing_bodies(passed14), parent.existing_bodies(final14)
    changed = {key for key in bodies_before if bodies_before[key] != bodies_after.get(key)}
    added = set(bodies_after) - set(bodies_before)
    need(set(bodies_before) <= set(bodies_after)
         and changed == {(TENSOR, "Tensor", name, ()) for name in ("__bool__", "clone", "backward")}
         and added == {(TENSOR, "Tensor", name, ()) for name in ("to", "float", "double", "long", "bool")},
         "only three declared methods change and five dtype methods appear; every other callable retained")
    scalar = module(custody, root, families["scalar"]["controls"], "union_final_scalar_controls")
    pairs = module(custody, root, families["scalar"]["tensor_controls"], "union_final_pair_controls")
    unary = module(custody, root, families["unary"]["controls"], "union_final_unary_controls")
    comparison = module(custody, root, families["comparison"]["controls"], "union_final_comparison_controls")
    merged = dict(
        legacy_binary=parent.exercise_routes(final14, "union_final_eight396"),
        tensor_pairs=pairs.exercise(parent, final14, "union_final_pair95", repaired=True),
        scalar=scalar.exercise(parent, final14, "union_final_scalar302", enabled=True),
        unary=unary.exercise(parent, final14, "union_final_unary361", candidate=True),
        comparison=comparison.exercise(parent, final14, "union_final_comparison469"))
    need(same(merged, passed["merged_controls"]),
         "every complete final four-family SOURCE observation equals the original fixed basis")
    metadata = module(custody, root, FI["controls"], "union_final_empty_metadata")
    metadata_final = metadata.exercise(parent, final14, "union_final_metadata214", repaired=True)
    need(same(metadata_final, passed["metadata_repair"]["candidate"]),
         "all214 final metadata observations equal the whole original source result")
    dtype_controls = module(custody, root, DI["programs"]["controls"], "union_final_dtype_controls")
    clone_controls = module(custody, root, DI["programs"]["previous_controls"], "union_final_clone_controls")
    dtype_final = dtype_controls.exercise(final14, parent, "union_final_dtype558")
    clone_final = clone_controls.exercise(final14, parent, True, "union_final_clone277", True)
    need(same(dtype_final, typed["complete_controls"]["complete_dtype_controls"])
         and same(clone_final, typed["complete_controls"]["complete_preserved_clone_controls"]),
         "all558 dtype and277 clone observations reexecuted after backward composition")
    populations = dict(legacy_binary=merged["legacy_binary"]["all_controls"],
        tensor_pairs=merged["tensor_pairs"]["controls"], scalar=merged["scalar"]["controls"],
        unary=merged["unary"]["controls"], comparison=merged["comparison"]["all_controls"],
        metadata=metadata_final["controls"])
    need(populations == dict(legacy_binary=396, tensor_pairs=95, scalar=302,
                              unary=361, comparison=469, metadata=214)
         and sum(populations.values()) == 1837,
         "all original final1837 observations retained")
    custody.stable()
    result = dict(schema="heptatorch.current-operator-union.final-client-source.v1",
        status="PASS_COMPLETE_FINAL_CLIENT14_SOURCE_ONLY",
        complete_before14={name: identity(raw) for name, raw in passed14.items()},
        complete_final14={name: identity(raw) for name, raw in final14.items()},
        whole_client_literal_chain=chain, complete_final_four_family_controls=merged,
        complete_final_metadata_controls=metadata_final, complete_final_dtype_controls=dtype_final,
        complete_final_clone_controls=clone_final, final_four_family_population=populations,
        final_four_family_observations=1837, original_standalone_backward_population=108,
        original_standalone_backward_mutants=5,
        changed_existing_callables=sorted(changed), added_callables=sorted(added),
        whole_other_thirteen_modules_unchanged=True, every_other_callable_unchanged=True,
        exact_runtime_source_and_native_results_not_inferred=True,
        actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)
    publish("client-final-exercises.json", result)
    return final14, result


def run_or_read(repository, I, input_pin, parent_source, parent_client, output, custody,
                compile_report, *, write):
    root, output = Path(repository), Path(output)
    calculation = calculate(root, I, parent_source, parent_client, custody)
    metadata = calculation["metadata"]
    stage = output / "metadata-stage"
    if write:
        for path, values in ((stage / "prior-composed", metadata["prior"]),
                             (stage / "candidate", metadata["candidate"]),
                             (stage / "client14", metadata["client"]),
                             (output / "candidate", calculation["candidate"])):
            emit_tree(path, values)
    evidence = {}
    def publish(name, value):
        need(name in I["report_roles"] and name not in evidence, "one complete fixed report role")
        path, raw = output / name, encode(value)
        need(len(raw) <= 64 << 20, "complete selected SOURCE report64MiB")
        if write:
            put_complete_report(path, raw)
        retained = custody.read(path, identity(raw), 64 << 20)
        need(retained == raw and encode(decode(retained)) == raw,
             "entire original SOURCE report and independent value readback")
        evidence[name] = dict(pin=dict(path=str(path), **identity(raw)),
                             fact=decode(encode(custody.files[str(path)])))
    M = calculation["metadata_module"]
    metadata_report = M.verify_calculation(root, calculation["metadata_input"], parent_source,
        parent_client, stage / "candidate", stage / "client14", custody, metadata)
    need(metadata_report["status"] == "PASS_COMPLETE_CANONICAL_BOOL_AND_DTYPE_METADATA_OWNER_SOURCE_ONLY"
         and metadata_report["complete_original_SOURCE_controls"]["readonly_owner"]["classifier_execution_total"] == 1438,
         "entire original strict metadata gate executes without altered aggregate/offset predicates")
    publish("metadata-source.json", metadata_report)
    hia_report = verify_hia(root, I, parent_source, parent_client, output, custody, calculation)
    publish("final-hia-source.json", hia_report)
    final14, client_report = derive_clients(root, I, custody, publish)
    if write:
        emit_tree(output / "client14", final14)
    actual_client = whole_tree(custody, output / "client14", I["final_client14"])
    need(actual_client == final14 and set(evidence) == set(I["report_roles"])
         and len(evidence) == 7, "all seven complete reports and final physical client14")
    custody.stable()
    fixed_inputs = {}
    for pin in I["files"] + [input_pin]:
        path = str(relative(root, pin["path"]))
        need(path in custody.files, "complete union input custody")
        fixed_inputs[path] = decode(encode(custody.files[path]))
    output_fact_paths = []
    for directory, values in ((stage / "prior-composed", metadata["prior"]),
                              (stage / "candidate", metadata["candidate"]),
                              (stage / "client14", metadata["client"]),
                              (output / "candidate", calculation["candidate"]),
                              (output / "client14", final14)):
        output_fact_paths.extend(str(relative(directory, name)) for name in values)
    physical = {path: decode(encode(custody.files[path])) for path in sorted(output_fact_paths)}
    report = dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
        fixed_input=input_pin, parent_source=str(parent_source), parent_client14=str(parent_client),
        candidate_source=str(output / "candidate"), public_client14=str(output / "client14"),
        build_client14=str(stage / "client14"), compile_preflight=compile_report,
        complete_original_metadata_stage_source70=metadata_report["after_source70"],
        complete_final_source70=hia_report["complete_source70"],
        complete_final_client14=client_report["complete_final14"],
        complete_evidence_reports=evidence, complete_fixed_input_custody=fixed_inputs,
        complete_output_file_custody=physical,
        runtime=I["final_runtime"], runtime_counts=EXPECTED_RUNTIME_COUNTS,
        external_source_call_sites=22179, exact_changed_object_sources=list(CURRENT_UNITS),
        unchanged_original_object_sources=48, original_all14_limits=hia_report["all14_limits"],
        complete_source_projection_and_client_inverse=True,
        all_native_oracles_and_tests_require_fresh_union_execution=True,
        existing_independent_pipelines_and_qualifications_unchanged=True,
        unresolved_numeric_qualification=I["unresolved_numeric_qualification"],
        actual_CPython_source_execution=True, actual_HIA_compilation=False, actual_HIA_execution=False,
        actual_Torch_execution=False, native_numeric_qualification=False, full_PyTorch_qualification=False)
    raw = encode(report)
    if write:
        put_complete_report(output / "REPORT.json", raw)
    retained = custody.read(output / "REPORT.json", identity(raw), 64 << 20)
    need(retained == raw, "complete retained union SOURCE report equals independent computation")
    expected_files = ["REPORT.json"] + list(I["report_roles"])
    for directory, values in (("metadata-stage/prior-composed", metadata["prior"]),
                              ("metadata-stage/candidate", metadata["candidate"]),
                              ("metadata-stage/client14", metadata["client"]),
                              ("candidate", calculation["candidate"]), ("client14", final14)):
        expected_files.extend(directory + "/" + name for name in values)
    need(inventory(output) == sorted(expected_files), "exact complete final output file closure")
    custody.stable()
    return dict(schema="heptatorch.current-operator-union.complete-readback.v1",
        status="PASS_COMPLETE_OPERATOR_UNION_SOURCE_READBACK_ONLY",
        original_report=dict(path=str(output / "REPORT.json"), **identity(retained)),
        report=decode(retained), complete_final_file_count=len(expected_files),
        actual_HIA=False, actual_Torch=False, native_numeric_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("run", "read"))
    for name in ("repository", "input", "input-sha256", "source", "client", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    custody = Custody()
    root, I, compiled = bind_input(args.repository, args.input, args.input_sha256, custody)
    parent_source, parent_client = Path(args.source).absolute(), Path(args.client).absolute()
    output = Path(args.output).absolute()
    for path in (parent_source, parent_client):
        no_links(path)
        need(path.resolve(strict=True) == path, "canonical original source/client roots")
    no_links(output.parent)
    need(output != root and output not in root.parents and root not in output.parents,
         "output outside the fixed checkout")
    for path in (parent_source, parent_client):
        need(output != path and output not in path.parents and path not in output.parents,
             "separate source/client and output roots")
    if args.mode == "run":
        need(not output.exists() and not output.is_symlink(), "fresh union output")
        output.mkdir(parents=True, mode=0o700)
    else:
        need(output.is_dir() and output.resolve(strict=True) == output, "canonical existing union output")
    input_raw = custody.read(Path(args.input).absolute(), limit=1 << 20)
    input_pin = dict(path=PREFIX + "input.json", **identity(input_raw))
    try:
        report = run_or_read(root, I, input_pin, parent_source, parent_client, output,
                             custody, compiled, write=args.mode == "run")
    except BaseException as error:
        if args.mode == "run":
            failure = dict(schema="heptatorch.current-operator-union.failure.v1",
                status="FAILED_COMPLETE_OPERATOR_UNION_SOURCE", error_type=type(error).__name__,
                error=str(error), complete_traceback=traceback.format_exc(),
                fixed_input=input_pin, complete_retained_files=inventory(output),
                actual_HIA=False, actual_Torch=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False)
            put_complete_report(output / "failure.json", encode(failure))
        raise
    print(json.dumps(dict(status=report["status"], original_report=report["original_report"],
                          complete_final_file_count=report["complete_final_file_count"],
                          authority=AUTHORITY), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
