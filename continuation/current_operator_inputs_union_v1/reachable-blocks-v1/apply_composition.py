#!/usr/bin/env python3
"""Compose the complete operator Union and backward(inputs) into one SOURCE tree."""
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

PREFIX = "continuation/current_operator_inputs_union_v1/reachable-blocks-v1/"
SOURCE_ROOT = "tools/current_runtime/source/"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
OWNER = SOURCE_ROOT + "units/owners.hepta"
BUILDER = "tools/current_runtime/build.py"
TENSOR = "heptatorch/_tensor.py"
NEW_UNIT = "public_backward_inputs_v1"
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
SOURCE_SCHEMA = "heptatorch.current-operator-inputs-union.source.v1"
SOURCE_STATUS = "PASS_COMPLETE_CURRENT_OPERATOR_INPUTS_UNION_SOURCE_ONLY"
EXPECTED_RUNTIME_COUNTS = dict(functions=4230, blocks=43415, instructions=199420)
AUTHORITY = dict(actual_CPython=True, actual_HIA_compilation=False, actual_HIA_execution=False,
                 actual_Torch_execution=False, native_numeric_qualification=False,
                 full_PyTorch_qualification=False)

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
    rows = []
    for entry in manifest["units"]:
        raw = source[SOURCE_ROOT + entry["path"]]
        rows.append((entry, raw, builder.parse_source(raw, unit=True)))
    need(len(rows) == 53 and len({entry["name"] for entry, _, _ in rows}) == 53,
         "complete53 source units with unchanged original52 and one added module")
    return rows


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
         and path == root / PREFIX / "input.json", "fixed canonical checkout and composition input")
    body = custody.read(path, limit=1 << 20)
    need(identity(body)["sha256"] == input_sha256, "complete externally bound input")
    I = decode(body)
    need(I["schema"] == "heptatorch.current-operator-inputs-union.input.v1"
         and same(I["authority"], AUTHORITY)
         and same(I["runtime_counts"], EXPECTED_RUNTIME_COUNTS)
         and I["external_source_call_sites"] == 22398
         and I["unchanged_original_object_sources"] == 46
         and I["new_unit"] == NEW_UNIT, "fixed finite complete composition scope")
    need(relative(root, I["programs"]["apply"]["path"]) == Path(__file__).absolute(),
         "complete executing composition producer")
    registry, compiled = {}, []
    for pin in I["files"]:
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and pin["path"] not in registry, "one exact complete pin per fixed path")
        raw = custody.read(relative(root, pin["path"]), pin, 1 << 20)
        registry[pin["path"]] = pin
        if pin["path"].endswith(".py"):
            compile(raw, str(relative(root, pin["path"])), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin["path"])
    need(list(registry) == sorted(registry) and len(registry) == I["file_count"]
         and len(compiled) == I["python_count"]
         and sum(pin["bytes"] for pin in registry.values()) == I["full_file_bytes"],
         "entire fixed closure and every Python body compiled before producer import")
    UI = read_json(custody, root, I["parents"]["operator"]["input"])
    BI = read_json(custody, root, I["parents"]["inputs"]["input"])
    OI = read_json(custody, root, I["parents"]["ordered_client"]["input"])
    need(same(OI["programs"]["apply"], I["parents"]["ordered_client"]["program"]),
         "explicit ordered-target successor producer")
    need(same(UI["program"], I["parents"]["operator"]["program"])
         and same(BI["programs"]["apply"], I["parents"]["inputs"]["program"]),
         "both original inputs still bind their complete original producers")
    expected = {}
    direct = [*I["programs"].values(), I["manifest"], I["derivation"], I["composition_predecessor"]]
    for family in I["parents"].values():
        direct.extend(family.values())
    direct.extend(I["reachable_block_predecessor"].values())
    prior = read_json(custody, root, I["reachable_block_predecessor"]["input"])
    need(same(prior["programs"]["apply"], I["reachable_block_predecessor"]["program"]),
         "complete frozen070 predecessor program and original closure")
    for pin in [*prior["files"], *UI["files"], *BI["fixed_dependencies"], *OI["fixed_dependencies"], *direct]:
        need(pin["path"] not in expected or same(expected[pin["path"]], pin),
             "no conflicting identity in complete two-parent closure")
        expected[pin["path"]] = pin
    need(same(registry, expected)
         and same(I["budgets"], UI["budgets"])
         and same(I["future_original46_objects"], BI["future_original46_objects"]),
         "exact complete closure, unchanged limits and complete original46 object expectations")
    custody.stable()
    return root, I, dict(files=len(registry), python=len(compiled),
        complete_compiled_modules=compiled, complete_file_bytes=I["full_file_bytes"])


def emit_tree(destination, values):
    for name, raw in values.items():
        put(relative(destination, name), raw)


def replace_whole(raw, before, after, label):
    need(type(raw) is bytes and type(before) is bytes and type(after) is bytes
         and before and after and before != after and raw.count(before) == 1,
         "one complete distinct body replacement: " + label)
    result = raw.replace(before, after)
    need(result.count(after) == 1 and result.replace(after, before) == raw,
         "whole body replacement restores every original byte: " + label)
    return result


def execute_baselines(root, I, parent_source, parent_client, output, custody, publish, *, write):
    UI = read_json(custody, root, I["parents"]["operator"]["input"])
    BI = read_json(custody, root, I["parents"]["inputs"]["input"])
    U = module(custody, root, I["parents"]["operator"]["program"], "composition_frozen_operator_union")
    B = module(custody, root, I["parents"]["inputs"]["program"], "composition_frozen_backward_inputs")
    OI = read_json(custody, root, I["parents"]["ordered_client"]["input"])
    O = module(custody, root, I["parents"]["ordered_client"]["program"], "composition_explicit_ordered_client")
    O.read_all(root, OI, custody)
    changed_keys = {"programs", "client_delta", "final_tensor", "expected_client14",
                    "fixed_dependencies", "file_count", "python_count", "complete_file_bytes"}
    need(set(OI) == set(BI) | {"predecessor_controls", "predecessor_tensor"}
         and all(same(BI[key], OI[key]) for key in BI if key not in changed_keys)
         and same(OI["predecessor_controls"], BI["programs"]["controls"])
         and same(OI["predecessor_tensor"], BI["final_tensor"]),
         "explicit ordered successor changes only client/control bindings; all HIA/source contracts remain exact")
    _, strict_UI, union_compile = U.bind_input(root, relative(root, I["parents"]["operator"]["input"]["path"]),
        I["parents"]["operator"]["input"]["sha256"], custody)
    need(same(strict_UI, UI), "original Union input exact identity and original compile preflight")
    union_path = output / "operator-baseline"
    if write:
        need(not union_path.exists() and not union_path.is_symlink(), "fresh original Union projection")
        union_path.mkdir(mode=0o700)
    union_readback = U.run_or_read(root, UI, I["parents"]["operator"]["input"],
        parent_source, parent_client, union_path, custody, union_compile, write=write)
    need(union_readback["status"] == "PASS_COMPLETE_OPERATOR_UNION_SOURCE_READBACK_ONLY"
         and union_readback["report"]["status"] == U.SOURCE_STATUS
         and union_readback["actual_HIA"] is False and union_readback["actual_Torch"] is False
         and union_readback["native_numeric_qualification"] is False,
         "complete unmodified Union producer and all original strict gates")
    publish("operator-complete-readback.json", union_readback)
    operator = whole_tree(custody, union_path / "candidate",
                          union_readback["report"]["complete_final_source70"])
    operator_client = whole_tree(custody, union_path / "client14", UI["final_client14"])
    evidence = union_readback["report"]["complete_evidence_reports"]
    client_pin = evidence["client-final-exercises.json"]["pin"]
    operator_client_report = decode(custody.read(Path(client_pin["path"]), client_pin, 64 << 20))
    metadata_pin = evidence["metadata-source.json"]["pin"]
    metadata_report = decode(custody.read(Path(metadata_pin["path"]), metadata_pin, 64 << 20))
    need(metadata_report["status"] == "PASS_COMPLETE_CANONICAL_BOOL_AND_DTYPE_METADATA_OWNER_SOURCE_ONLY"
         and metadata_report["complete_original_SOURCE_controls"]["readonly_owner"]["classifier_execution_total"] == 1438,
         "whole actual strict metadata1438 report produced on its original exact physical source70")
    C, original, inputs_client, inputs_source, routes, original_summary, ancestry = B.calculate(
        root, BI, parent_source, parent_client, custody)
    shared = whole_tree(custody, union_path / "metadata-stage" / "prior-composed",
                        {name: identity(raw) for name, raw in ancestry["joint_source70"].items()})
    shared_client = whole_tree(custody, union_path / "metadata-stage" / "client14",
                               {name: identity(raw) for name, raw in ancestry["joint_client14"].items()})
    need(shared == ancestry["joint_source70"] and shared_client == ancestry["joint_client14"],
         "all70 common ancestor files and all14 build-client files are identical before composition")
    inputs_path = output / "inputs-baseline"
    if write:
        for directory, values in (("joint-source70", shared), ("joint-client14", shared_client),
                                  ("candidate", inputs_source), ("client14", inputs_client)):
            emit_tree(inputs_path / directory, values)
    inputs_report = B.verify_candidate(root, BI, parent_source, parent_client,
        inputs_path / "candidate", inputs_path / "client14", custody)
    need(inputs_report["status"] == B.SOURCE_STATUS
         and inputs_report["actual_HIA_execution"] is False
         and inputs_report["native_numeric_qualification"] is False
         and set(inputs_report["complete_original_joint_SOURCE"]["complete_original_SOURCE_controls"])
             == {"shift", "divrem", "bool_clone", "geometry", "readonly_owner"},
         "entire unmodified inputs verifier and all five original families on their strict physical baseline")
    publish("inputs-complete-source.json", inputs_report)
    packet = read_json(custody, root, BI["function_packet"])
    need(identity(shared[RUNTIME]) == packet["before_runtime"]
         and identity(operator[RUNTIME]) == UI["final_runtime"]
         and identity(inputs_source[RUNTIME]) == BI["expected_runtime"],
         "all three complete aggregate ancestors")
    return dict(U=U, UI=UI, B=B, BI=BI, O=O, OI=OI, packet=packet, contract=C, original=original,
        original_summary=original_summary, shared=shared, shared_client=shared_client,
        operator=operator, operator_client=operator_client, inputs=inputs_source,
        inputs_client=inputs_client, ancestry=ancestry, operator_client_report=operator_client_report,
        inputs_report=inputs_report, metadata_report=metadata_report,
        union_readback=union_readback, union_path=union_path, inputs_path=inputs_path)


def original070_reachability_projection(root, I, custody, bases, D, E, final):
    lineage = I["reachable_block_predecessor"]
    need(set(lineage) == {"input", "program"}, "exact original070 producer lineage")
    prior = read_json(custody, root, lineage["input"])
    need(same(prior["programs"]["apply"], lineage["program"])
         and same(prior["parents"]["operator"], I["parents"]["operator"])
         and same(prior["final_client14"], I["final_client14"])
         and same(prior["budgets"], I["budgets"])
         and prior["runtime_counts"] == dict(functions=4230, blocks=43417, instructions=199422)
         and prior["external_source_call_sites"] == I["external_source_call_sites"] == 22398,
         "whole original070 public endpoint, operator branch, limits and call population")
    old_D = read_json(custody, root, prior["composition_predecessor"])
    old_E = read_json(custody, root, prior["derivation"])
    need(same(old_E["original_composition"], old_D)
         and same(old_E["original_composition_pin"], prior["composition_predecessor"])
         and same(old_D["final_runtime"], prior["final_runtime"]),
         "complete original ordered and unordered derivations retained unchanged")
    BI, OI = bases["BI"], bases["OI"]
    repair = BI["reachability_repair"]
    delta = read_json(custody, root, repair["function_delta"])
    need(same(old_D["inputs_runtime"], repair["original_runtime"])
         and same(old_D["inputs_function_packet"], repair["original_packet"])
         and old_D["final_units"][NEW_UNIT] == repair["original_unit"],
         "both original failed module and entire d570 ancestor remain bound")
    restored_runtime, restored_unit = final[RUNTIME], final[SOURCE_ROOT + "units/" + NEW_UNIT + ".hepta"]
    for row in reversed(delta["changes"]):
        restored_runtime = replace_whole(restored_runtime, row["body"].encode("ascii"),
            row["before_body"].encode("ascii"), "complete original070 aggregate inverse")
        restored_unit = replace_whole(restored_unit, row["body"].encode("ascii"),
            row["before_body"].encode("ascii"), "complete original070 new-module inverse")
    need(identity(restored_runtime) == old_D["final_runtime"]
         and identity(restored_unit) == {key: repair["original_unit"][key]
                                        for key in ("blob_sha", "bytes", "sha256")}
         and len(restored_runtime) - len(final[RUNTIME]) == 112,
         "entire070 and complete original module restored only by the two exact56-byte blocks")
    old_manifest = read_json(custody, root, prior["manifest"])
    inverse_manifest = decode(final[MANIFEST])
    inverse_manifest["runtime"] = old_manifest["runtime"]
    next(row for row in inverse_manifest["units"] if row["name"] == NEW_UNIT)["sha256"] = repair["original_unit"]["sha256"]
    need(same(inverse_manifest, old_manifest)
         and encode(inverse_manifest) == old_D["manifest"]["final"]["body"].encode("ascii"),
         "whole original070 manifest inverse with every other unit record unchanged")
    expected = copy.deepcopy(old_D)
    expected["inputs_runtime"] = BI["expected_runtime"]
    expected["inputs_function_packet"] = BI["function_packet"]
    expected["final_runtime"] = I["final_runtime"]
    expected["final_runtime_counts"] = EXPECTED_RUNTIME_COUNTS
    expected["final_units"][NEW_UNIT] = BI["new_unit_sources"][NEW_UNIT]
    for key in ("SSA", "blocks", "instructions", "returns"):
        expected["complete_global_structural_counts"][key] -= 2
    expected["manifest"]["inputs"] = dict(body=bases["inputs"][MANIFEST].decode("ascii"),
                                          pin=BI["final_manifest_source"])
    expected["manifest"]["final"] = dict(body=final[MANIFEST].decode("ascii"), pin=I["manifest"])
    need(same(expected, D) and same(I["structural_counts"], expected["complete_global_structural_counts"]),
         "complete original composition changes only two full bodies and derived whole identities")
    ordered = copy.deepcopy(old_E)
    ordered["original_composition"] = D
    ordered["original_composition_pin"] = I["composition_predecessor"]
    ordered["entire_HIA_070_and53_manifest_unchanged"] = False
    ordered["ordered_client"]["controls"] = OI["programs"]["controls"]
    ordered["ordered_client"]["input"] = I["parents"]["ordered_client"]["input"]
    ordered["ordered_client"]["producer"] = I["parents"]["ordered_client"]["program"]
    need(same(ordered, E), "entire ordered derivation changes only explicit reachability producer bindings")
    return dict(original_producer=lineage, original_runtime=identity(restored_runtime),
        candidate_runtime=identity(final[RUNTIME]), original_module=identity(restored_unit),
        candidate_module=identity(final[SOURCE_ROOT + "units/" + NEW_UNIT + ".hepta"]),
        original_manifest=identity(encode(inverse_manifest)), candidate_manifest=identity(final[MANIFEST]),
        complete_function_delta=delta, exact_whole_070_module_manifest_and_derivation_inverses=True,
        all_reachable_bodies_and_all14_client_bytes_unchanged=True,
        actual_HIA_compilation=False, actual_HIA_execution=False, native_numeric_qualification=False)


def compose(root, I, custody, bases):
    U, UI, B, BI, packet = (bases[key] for key in ("U", "UI", "B", "BI", "packet"))
    shared, operator, inputs = (bases[key] for key in ("shared", "operator", "inputs"))
    E = read_json(custody, root, I["derivation"])
    D = read_json(custody, root, I["composition_predecessor"])
    need(E["schema"] == "heptatorch.current-operator-inputs-union.ordered-derivation.v1"
         and same(E["original_composition"], D)
         and same(E["original_composition_pin"], I["composition_predecessor"]),
         "entire frozen unordered composition retained as an explicit predecessor")
    need(D["schema"] == "heptatorch.current-operator-inputs-union.complete-derivation.v1"
         and D["shared_runtime"] == identity(shared[RUNTIME])
         and D["operator_runtime"] == identity(operator[RUNTIME])
         and D["inputs_runtime"] == identity(inputs[RUNTIME])
         and D["final_runtime"] == I["final_runtime"]
         and D["final_runtime_counts"] == EXPECTED_RUNTIME_COUNTS,
         "complete independently fixed three-way derivation")
    builder = load_module(operator[BUILDER], relative(bases["union_path"] / "candidate", BUILDER),
                          "composition_current_metadata_builder")
    need(identity(operator[OWNER]) == UI["metadata_support"]["owner"]
         and identity(operator[BUILDER]) == UI["metadata_support"]["builder"]
         and same(builder.LIMITS, bases["contract"]["limits"]) and len(builder.LIMITS) == 14,
         "whole current metadata Owner and builder; no changed compiler/linker limits")
    shared_parsed, operator_parsed, inputs_parsed = (
        builder.parse_source(values[RUNTIME]) for values in (shared, operator, inputs))
    actual_operator_changes = [name for name, body in shared_parsed["definitions"].items()
        if operator_parsed["definitions"].get(name) != body]
    routes = D["operator_three_complete_routes"]
    need(actual_operator_changes == [row["name"] for row in routes]
         == ["rankn_i64_binary_combine", "rankn_i64_default_command", "rankn_clone_common_store"]
         and list(operator_parsed["definitions"]) == list(shared_parsed["definitions"]),
         "only three entire operator bodies change over the complete common runtime")
    need(not (set(actual_operator_changes) &
              {row["name"] for row in packet["changed_functions"] + packet["new_functions"]}),
         "two branches have disjoint complete function edits")
    final = dict(inputs)
    for route in routes:
        name, before, after = route["name"], route["before"]["body"].encode("ascii"), route["after"]["body"].encode("ascii")
        need(identity(before) == {key: route["before"][key] for key in ("blob_sha", "bytes", "sha256")}
             and identity(after) == {key: route["after"][key] for key in ("blob_sha", "bytes", "sha256")}
             and shared_parsed["definitions"][name] == inputs_parsed["definitions"][name] == before
             and operator_parsed["definitions"][name] == after
             and packet["complete_function_ownership"][name] == route["owner_unit"],
             "exact shared and branch bodies, whole identities and original owner")
        for path in (RUNTIME, SOURCE_ROOT + "units/" + route["owner_unit"] + ".hepta"):
            final[path] = replace_whole(final[path], before, after, path + ":" + name)
    final[OWNER], final[BUILDER] = operator[OWNER], operator[BUILDER]
    need(identity(final[RUNTIME]) == I["final_runtime"], "exact final complete070 aggregate")
    derived_units = B.derive_units(builder, operator, final[RUNTIME], packet)
    for path, raw in derived_units.items():
        need(final[path] == raw, "the complete original unit derivation and full inverses also hold over Union")
    op_manifest, in_manifest = decode(operator[MANIFEST]), decode(inputs[MANIFEST])
    manifest = copy.deepcopy(op_manifest)
    manifest["name"] += "-public-backward-inputs-v1"
    manifest["runtime"] = dict(path="runtime.hepta", sha256=identity(final[RUNTIME])["sha256"],
                               **EXPECTED_RUNTIME_COUNTS)
    in_records = {row["name"]: row for row in in_manifest["units"]}
    for index, row in enumerate(manifest["units"]):
        if row["name"] in B.CHANGED_UNITS:
            manifest["units"][index] = copy.deepcopy(in_records[row["name"]])
    need(manifest["units"][-1]["name"] == "owners", "unchanged final support-unit position")
    manifest["units"].insert(len(manifest["units"]) - 1, copy.deepcopy(in_records[NEW_UNIT]))
    final[MANIFEST] = encode(manifest)
    carrier = custody.read(relative(root, I["manifest"]["path"]), I["manifest"], 1 << 20)
    need(final[MANIFEST] == carrier == D["manifest"]["final"]["body"].encode("ascii")
         and operator[MANIFEST] == D["manifest"]["operator"]["body"].encode("ascii")
         and inputs[MANIFEST] == D["manifest"]["inputs"]["body"].encode("ascii"),
         "three entire canonical manifest byte strings with no approximate merge")
    reachability_projection = original070_reachability_projection(root, I, custody, bases, D, E, final)
    inverse_inputs = dict(final)
    for route in reversed(routes):
        for path in (RUNTIME, SOURCE_ROOT + "units/" + route["owner_unit"] + ".hepta"):
            inverse_inputs[path] = replace_whole(inverse_inputs[path],
                route["after"]["body"].encode("ascii"), route["before"]["body"].encode("ascii"),
                "complete inputs inverse " + path)
    inverse_inputs[OWNER], inverse_inputs[BUILDER] = inputs[OWNER], inputs[BUILDER]
    manifest_inputs = copy.deepcopy(manifest)
    manifest_inputs["name"], manifest_inputs["runtime"] = in_manifest["name"], in_manifest["runtime"]
    for index, row in enumerate(manifest_inputs["units"]):
        if row["name"] in ("scan3920v1_08", "scan3920v1_13", "owners"):
            manifest_inputs["units"][index] = copy.deepcopy(in_records[row["name"]])
    inverse_inputs[MANIFEST] = encode(manifest_inputs)
    need(inverse_inputs == inputs, "every byte of all71 files restores the exact frozen inputs projection")
    inverse_operator = dict(final)
    added = b"".join(row["body"].encode("ascii") for row in packet["new_functions"])
    need(added and inverse_operator[RUNTIME].endswith(added), "whole19 appended definitions in original order")
    inverse_operator[RUNTIME] = inverse_operator[RUNTIME][:-len(added)]
    for row in reversed(packet["changed_functions"]):
        inverse_operator[RUNTIME] = replace_whole(inverse_operator[RUNTIME],
            row["body"].encode("ascii"), row["before_body"].encode("ascii"), "complete operator aggregate inverse")
    for name in B.CHANGED_UNITS:
        path = SOURCE_ROOT + "units/" + name + ".hepta"
        need(final[path] == derived_units[path], "full proved unit inverse endpoint")
        inverse_operator[path] = operator[path]
    need(inverse_operator.pop(SOURCE_ROOT + "units/" + NEW_UNIT + ".hepta") ==
         derived_units[SOURCE_ROOT + "units/" + NEW_UNIT + ".hepta"], "whole new unit removed by exact identity")
    manifest_operator = copy.deepcopy(manifest)
    manifest_operator["name"], manifest_operator["runtime"] = op_manifest["name"], op_manifest["runtime"]
    op_records = {row["name"]: row for row in op_manifest["units"]}
    manifest_operator["units"] = [row for row in manifest_operator["units"] if row["name"] != NEW_UNIT]
    for index, row in enumerate(manifest_operator["units"]):
        if row["name"] in B.CHANGED_UNITS:
            manifest_operator["units"][index] = copy.deepcopy(op_records[row["name"]])
    inverse_operator[MANIFEST] = encode(manifest_operator)
    need(inverse_operator == operator, "all70 complete files restore the exact frozen operator projection")
    need(len(final) == 71 and len(inverse_operator) == 70
         and sorted(name for name in inputs if final[name] != inputs[name]) == I["changed_inputs_source_paths"]
         and sorted(name for name in operator if final[name] != operator[name]) == I["changed_operator_source_paths"]
         and sorted(set(final) - set(operator)) == BI["added_source_paths"],
         "only declared complete source files differ along each branch")
    before14, client14 = bases["operator_client"], dict(bases["operator_client"])
    delta = read_json(custody, root, BI["client_delta"])
    need(identity(before14[TENSOR]) == {key: delta["before"][key] for key in ("blob_sha", "bytes", "sha256")}
         and same({name: identity(raw) for name, raw in before14.items()}, D["client"]["shared_before14"]),
         "full shared fourteen-file public endpoint, not a line-based Tensor guess")
    client14[TENSOR] = B.checked_delta(before14[TENSOR], delta["edits"])
    need(client14 == bases["inputs_client"]
         and same({name: identity(raw) for name, raw in client14.items()}, BI["expected_client14"]),
         "entire frozen e810 endpoint remains the exact three-literal intermediate")
    ordered_delta = read_json(custody, root, bases["OI"]["client_delta"])
    need(same(ordered_delta, E["ordered_client"]["complete_client_delta"])
         and same(ordered_delta["edits"][:-1], delta["edits"])
         and same(ordered_delta["edits"][-1], ordered_delta["ordered_target_edit"]),
         "original three literals plus exactly one declared ordered-target literal")
    previous_tensor = client14[TENSOR]
    client14[TENSOR] = B.checked_delta(previous_tensor, [ordered_delta["ordered_target_edit"]])
    need(client14[TENSOR] == B.checked_delta(before14[TENSOR], ordered_delta["edits"])
         and client14[TENSOR] == custody.read(relative(root, bases["OI"]["final_tensor"]["path"]),
                                               bases["OI"]["final_tensor"], 1 << 20)
         and same({name: identity(raw) for name, raw in client14.items()}, I["final_client14"])
         and same(I["final_client14"], bases["OI"]["expected_client14"])
         and all(client14[name] == before14[name] for name in client14 if name != TENSOR),
         "complete None/e810/ordered9bf three-way Tensor merge; all13 other files unchanged")
    custody.stable()
    report = dict(schema="heptatorch.current-operator-inputs-union.whole-three-way-source.v1",
        status="PASS_COMPLETE_THREE_WAY_SOURCE_COMPOSITION_ONLY", derivation=I["derivation"],
        shared_source70={name: identity(raw) for name, raw in shared.items()},
        operator_source70={name: identity(raw) for name, raw in operator.items()},
        inputs_source71={name: identity(raw) for name, raw in inputs.items()},
        final_source71={name: identity(raw) for name, raw in final.items()},
        complete_operator_inverse70={name: identity(raw) for name, raw in inverse_operator.items()},
        complete_inputs_inverse71={name: identity(raw) for name, raw in inverse_inputs.items()},
        final_client14={name: identity(raw) for name, raw in client14.items()},
        whole_Tensor_derivation=bases["OI"]["client_delta"],
        complete_original070_reachability_projection=reachability_projection,
        complete_frozen_intermediate14=BI["expected_client14"],
        disjoint_complete_function_names=True, all_support_builder_limits_unchanged=True,
        historical_ordered_retains_grad_blocker_preserved=True,
        ordered_target_actual_native_validation_pending=True,
        actual_HIA=False, actual_Torch=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False)
    return dict(candidate=final, client14=client14, builder=builder, report=report,
                inverse_operator=inverse_operator, inverse_inputs=inverse_inputs)


def verify_final_hia(root, I, custody, bases, composed, candidate, client14):
    U, UI, B, BI, packet = (bases[key] for key in ("U", "UI", "B", "BI", "packet"))
    actual = whole_tree(custody, candidate, {name: identity(raw)
                         for name, raw in composed["candidate"].items()})
    actual_client = whole_tree(custody, client14, I["final_client14"])
    need(actual == composed["candidate"] and actual_client == composed["client14"],
         "all71 final source files and all14 public files physically whole-read")
    builder = load_module(actual[BUILDER], relative(candidate, BUILDER), "composition_final_metadata_builder")
    def bind(path, expected_sha=None):
        pin = None if expected_sha is None else dict(bytes=Path(path).stat().st_size, sha256=expected_sha)
        return custody.read(path, pin, 32 << 20)
    runtime, units, summary = builder.check_sources(decode(actual[MANIFEST]),
        relative(candidate, SOURCE_ROOT.rstrip("/")), bind)
    need(runtime == actual[RUNTIME] and identity(runtime) == I["final_runtime"]
         and all(summary[key] == value for key, value in EXPECTED_RUNTIME_COUNTS.items())
         and summary["units_planned"] == 53 and summary["complete_core_bodies_matched"] == 4230
         and summary["global_exports"] == bases["original_summary"]["global_exports"] + 19
         and same(summary["module_dependencies"], packet["complete_module_dependencies"])
         and same(builder.LIMITS, bases["contract"]["limits"]) and len(builder.LIMITS) == 14,
         "all53 complete modules/4230 bodies and exact original ABI/dependency/limit contracts")
    ownership = {name: entry["name"] for entry, _, unit in units
                 if entry["name"] not in builder.SUPPORT for name in unit["definitions"]}
    need(same(ownership, packet["complete_function_ownership"])
         and external_calls(builder, units) == 22398, "complete4230 ownership and22398 actual external call sites")
    MI = read_json(custody, root, UI["inputs"]["metadata_owner"])
    source_proof = read_json(custody, root, MI["original_source_proof"])
    need(len(source_proof["ownership"]) == 4211
         and all(ownership[name] == owner for name, owner in source_proof["ownership"].items()),
         "every original4211 function keeps its complete original module owner")
    layers, resolved = [], set()
    while len(resolved) < len(summary["module_dependencies"]):
        ready = sorted(name for name, dependencies in summary["module_dependencies"].items()
                       if name not in resolved and set(dependencies) <= resolved)
        need(ready, "complete final module graph is acyclic")
        layers.append(ready)
        resolved.update(ready)
    need(len(resolved) == 53 and same(layers, packet["complete_topological_layers"]),
         "all53 nodes and all34 exact module dependency layers")
    parsed, shared_parsed, original_parsed = (
        builder.parse_source(values[RUNTIME]) for values in (actual, bases["shared"], bases["original"]))
    allowed = {row["name"] for row in packet["changed_functions"]} | set(I["operator_changed_functions"])
    need(list(parsed["definitions"]) == list(shared_parsed["definitions"]) +
         [row["name"] for row in packet["new_functions"]]
         and {name for name, body in shared_parsed["definitions"].items()
              if parsed["definitions"][name] != body} == allowed
         and all(parsed["signatures"][name] == signature
                 for name, signature in shared_parsed["signatures"].items()),
         "exact five original complete function changes,19 appends,and every original ABI")
    controls = module(custody, root, I["programs"]["controls"], "composition_final_complete_SOURCE_controls")
    original_controls = module(custody, root, BI["programs"]["controls"], "composition_original_inputs_controls")
    typed = original_controls.complete_hia_controls(
        api(), packet, shared_parsed, parsed, units,
        read_json(custody, root, BI["reachability_repair"]["original_packet"]),
        read_json(custody, root, BI["reachability_repair"]["function_delta"]))
    external_definitions = {}
    for entry, _, unit in units:
        if entry["name"] in builder.SUPPORT:
            for name in unit["exports"]:
                need(name not in external_definitions and name not in parsed["definitions"],
                     "distinct complete support export")
                external_definitions[name] = unit["definitions"][name]
    structural = controls.global_structure(parsed["definitions"], external_definitions, I["structural_counts"])
    JI = read_json(custody, root, BI["joint"]["input"])
    J = module(custody, root, BI["joint"]["program"], "composition_original_five_family_producer")
    packages = J.package_inputs(root, JI, custody)
    i64 = packages["i64"]
    families = i64["module"].family_inputs(root, i64["input"], custody)
    FI = families["shift"]["input"]
    shift = module(custody, root, FI["programs"]["source_controls"], "composition_final_shift_controls")
    observed = dict(shift=shift.verify_shift_functions(original_parsed["definitions"], parsed["definitions"]))
    need(observed["shift"]["status"] == "PASS_COMPLETE_HIA_SOURCE_FINITE_SHIFT_CONTROLS"
         and observed["shift"]["actual_HIA_execution"] is False, "all original finite shift controls on final4230")
    HI = read_json(custody, root, UI["inputs"]["heaviside"])
    heaviside = module(custody, root, HI["programs"]["apply"], "composition_final_heaviside_controls")
    observed["heaviside_with_divrem"] = heaviside.source_controls(builder, parsed, HI, root, custody)
    need(observed["heaviside_with_divrem"]["status"] == UI["heaviside_source_status"],
         "complete original divrem and Heaviside populations on final complete functions")
    canonical = module(custody, root, MI["programs"]["source_controls"], "composition_final_canonical_bool_controls")
    observed["canonical_bool"] = canonical.verify_clone_functions(shared_parsed["definitions"], parsed["definitions"])
    need(observed["canonical_bool"]["observation_total"] == 304
         and observed["canonical_bool"]["changed_boolean_bytes"] == 254
         and observed["canonical_bool"]["all_five_mutations_rejected"] is True
         and observed["canonical_bool"]["actual_HIA_execution"] is False,
         "all304 canonical Bool observations and every original refusal on final bodies")
    GI = packages["geometry"]["input"]
    geometry = module(custody, root, GI["programs"]["geometry_proof"], "composition_final_geometry_controls")
    guard = custody.read(relative(root, GI["original_guard"]["path"]), GI["original_guard"], 1 << 20)
    G = geometry.r45_load_original_guard(guard, relative(root, GI["original_guard"]["path"]))
    original_C = module(custody, root, GI["original_command_routes"], "composition_original_geometry_parser")
    definitions = original_C.functions(runtime)
    need(definitions == parsed["definitions"], "two whole parsers agree on final4230 functions")
    observed["geometry"] = geometry.r45_source_controls(definitions, G, guard)
    need(observed["geometry"]["status"] == "PASS_ORIGINAL_G_GEOMETRY_REPAIR_AND_REFUSALS_SOURCE_ONLY"
         and observed["geometry"]["rejection_control_count"] == 10,
         "complete original geometry controls and10 refusals on final functions")
    protected = U.protected_functions(root, UI, custody, runtime, parsed, bases["original"])
    unit_facts, unchanged = {}, []
    for entry, raw, unit in units:
        name, path = entry["name"], SOURCE_ROOT + entry["path"]
        original_equal = path in bases["original"] and raw == bases["original"][path]
        if original_equal:
            unchanged.append(name)
        unit_facts[name] = dict(identity=identity(raw), functions=unit["functions"],
            signatures=len(unit["signatures"]), blocks=unit["blocks"], instructions=unit["instructions"],
            imports=sorted(unit["imports"]), exports=unit["exports"],
            external_source_calls=external_calls(builder, [(entry, raw, unit)]),
            original_source_unchanged=original_equal)
    original_objects = {name + ".o": bases["contract"]["products"][name + ".o"] for name in sorted(unchanged)}
    need(len(unchanged) == 46 and same(original_objects, I["future_original46_objects"]),
         "all46 original object expectations retain their exact complete original source")
    for record in packet["unit_stats"]:
        fact = unit_facts[record["name"]]
        need(fact["functions"] == record["functions"] and fact["signatures"] == record["signatures"]
             and fact["blocks"] == record["blocks"] and fact["instructions"] == record["instructions"]
             and fact["identity"]["bytes"] == record["bytes"] and len(fact["imports"]) == record["imports"],
             "exact original three inputs-module counters under every original limit")
    need(unit_facts["scan3920v1_22"]["signatures"] == 252 < builder.LIMITS["functions"],
         "same252 unit22 signatures and unchanged256 bound")
    custody.stable()
    return dict(schema="heptatorch.current-operator-inputs-union.final-hia-source.v1",
        status="PASS_COMPLETE_FINAL53_HIA_SOURCE_ONLY", complete_source71={name: identity(raw) for name, raw in actual.items()},
        runtime=identity(runtime), runtime_counts=EXPECTED_RUNTIME_COUNTS, source_summary=summary,
        complete53_units=unit_facts, complete4230_function_ownership=ownership, complete53_module_layers=layers,
        complete_original4211_owner_map=source_proof["ownership"], external_source_call_sites=22398,
        complete_global_structure=structural, complete21_typed_and_eight_mutants=typed,
        complete_final_operator_SOURCE_controls=observed, complete_protected_functions=protected,
        unchanged_original46_objects=original_objects, all14_limits=builder.LIMITS,
        metadata1438_scope="unmodified strict original physical metadata70 projection",
        five_family_scope="unmodified strict original joint70 projection plus repeated applicable final-function controls",
        full_final_inverse_projections_verified=True, historical_ordered_retains_grad_blocker_preserved=True,
        ordered_target_actual_native_validation_pending=True,
        actual_CPython_SOURCE=True, actual_HIA_compilation=False, actual_HIA_execution=False,
        actual_Torch_execution=False, native_numeric_qualification=False, full_PyTorch_qualification=False)


def run_or_read(root, I, input_pin, parent_source, parent_client, output, custody,
                compile_report, *, write):
    root, output = Path(root), Path(output)
    evidence = {}
    def publish(name, value):
        need(name in I["report_roles"] and name not in evidence, "one complete declared report per role")
        raw, path = encode(value), output / name
        need(len(raw) <= 64 << 20, "unchanged complete report64MiB bound")
        if write:
            put_complete_report(path, raw)
        retained = custody.read(path, identity(raw), 64 << 20)
        need(retained == raw and encode(decode(retained)) == raw,
             "full independently recomputed report value and canonical byte readback")
        evidence[name] = dict(pin=dict(path=str(path), **identity(raw)),
                             fact=decode(encode(custody.files[str(path)])))
    bases = execute_baselines(root, I, parent_source, parent_client, output, custody, publish, write=write)
    composition = compose(root, I, custody, bases)
    publish("whole-composition.json", composition["report"])
    if write:
        emit_tree(output / "candidate", composition["candidate"])
        emit_tree(output / "client14", composition["client14"])
    hia = verify_final_hia(root, I, custody, bases, composition, output / "candidate", output / "client14")
    publish("final-hia-source.json", hia)
    controls = module(custody, root, I["programs"]["controls"], "composition_final_public_SOURCE")
    client = controls.final_client_controls(api(), bases["U"], root, bases["UI"], bases["BI"], bases["OI"], custody,
        bases["operator_client"], composition["client14"], bases["operator_client_report"],
        bases["inputs_report"]["complete_final_client_SOURCE"])
    publish("final-client-source.json", client)
    need(set(evidence) == set(I["report_roles"]) and len(evidence) == 5,
         "all five complete newly produced reports, in addition to every original Union report")
    expected_files = ["REPORT.json", *I["report_roles"]]
    expected_files.extend("operator-baseline/" + name for name in inventory(bases["union_path"]))
    for directory, values in (("joint-source70", bases["shared"]), ("joint-client14", bases["shared_client"]),
                              ("candidate", bases["inputs"]), ("client14", bases["inputs_client"])):
        expected_files.extend("inputs-baseline/" + directory + "/" + name for name in values)
    expected_files.extend("candidate/" + name for name in composition["candidate"])
    expected_files.extend("client14/" + name for name in composition["client14"])
    need(len(expected_files) == len(set(expected_files)) == 506
         and bases["union_readback"]["complete_final_file_count"] == 246,
         "all506 complete final files and unchanged246-file original Union output")
    fixed, physical = {}, {}
    for pin in I["files"] + [input_pin]:
        path = str(relative(root, pin["path"]))
        need(path in custody.files, "complete fixed composition input custody")
        fixed[path] = decode(encode(custody.files[path]))
    for name in sorted(set(expected_files) - {"REPORT.json"}):
        path = str(relative(output, name))
        need(path in custody.files, "every complete output file was read before admission")
        physical[path] = decode(encode(custody.files[path]))
    custody.stable()
    report = dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
        fixed_input=input_pin, compile_preflight=compile_report,
        original_operator_producer=I["parents"]["operator"],
        original_inputs_producer=I["parents"]["inputs"],
        explicit_ordered_client_producer=I["parents"]["ordered_client"],
        parent_source=str(parent_source), parent_client14=str(parent_client),
        candidate=str(output / "candidate"), client14=str(output / "client14"),
        build_client14=str(bases["union_path"] / "metadata-stage" / "client14"),
        original_operator_projection=str(bases["union_path"]),
        original_inputs_projection=str(bases["inputs_path"]),
        complete_final_source71=hia["complete_source71"],
        complete_final_client14=client["complete_final14"],
        complete_evidence_reports=evidence, complete_fixed_input_custody=fixed,
        complete_output_file_custody=physical, final_runtime=I["final_runtime"],
        runtime_counts=EXPECTED_RUNTIME_COUNTS, external_source_call_sites=22398,
        unchanged_original46_object_expectations=I["future_original46_objects"],
        all14_limits=hia["all14_limits"], original_metadata1438_and_five_family_guards_executed=True,
        entire_source71_and_Tensor_three_way_inverses=True,
        all_applicable_public_client_checks_executed_on_final14=True,
        original_independent_cold_and_numeric_workflows_unchanged=True,
        known_unresolved_semantics=I["known_unresolved_semantics"],
        actual_CPython_SOURCE=True, actual_HIA_compilation=False, actual_HIA_execution=False,
        actual_Torch_execution=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False, no_prior_numeric_qualification_transferred=True)
    raw = encode(report)
    if write:
        put_complete_report(output / "REPORT.json", raw)
    retained = custody.read(output / "REPORT.json", identity(raw), 64 << 20)
    need(retained == raw and inventory(output) == sorted(expected_files),
         "full506 output closure and final report exactly match independent recomputation")
    custody.stable()
    return dict(schema="heptatorch.current-operator-inputs-union.complete-readback.v1",
        status="PASS_COMPLETE_OPERATOR_INPUTS_UNION_SOURCE_READBACK_ONLY",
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
        need(not output.exists() and not output.is_symlink(), "fresh operator/input composition output")
        output.mkdir(parents=True, mode=0o700)
    else:
        need(output.is_dir() and output.resolve(strict=True) == output, "canonical existing operator/input composition output")
    input_raw = custody.read(Path(args.input).absolute(), limit=1 << 20)
    input_pin = dict(path=PREFIX + "input.json", **identity(input_raw))
    try:
        report = run_or_read(root, I, input_pin, parent_source, parent_client, output,
                             custody, compiled, write=args.mode == "run")
    except BaseException as error:
        if args.mode == "run":
            failure = dict(schema="heptatorch.current-operator-inputs-union.failure.v1",
                status="FAILED_COMPLETE_OPERATOR_INPUTS_UNION_SOURCE", error_type=type(error).__name__,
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
