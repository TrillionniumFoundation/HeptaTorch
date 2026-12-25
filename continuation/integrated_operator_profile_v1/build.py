#!/usr/bin/env python3
"""Explicit F64 private-leaf, I64 Heaviside and power profile with complete source/build readback."""
import argparse
import contextlib
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import traceback
import types

PREFIX = "continuation/integrated_operator_profile_v1/"
PROFILE = "operator-inputs-gc-f64-leaf-heaviside-power-v1"
SOURCE_ROOT = "tools/current_runtime/source/"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
BUILDER = "tools/current_runtime/build.py"
STAGES = ("cold-a", "cold-b")
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
REPORT_LIMIT = 64 << 20
SOURCE_STATUS = "PASS_COMPLETE_OPERATOR_PROFILE_SOURCE_IDENTITY_ONLY"
BUILD_STATUS = "PASS_COMPLETE_OPERATOR_PROFILE_TWO_COLD_BUILD_ONLY"
READ_STATUS = "PASS_COMPLETE_STOPPED_OPERATOR_PROFILE_BUILD_ONLY"
PARENT_RUNTIME = dict(blob_sha="775ed658a4e089c07c87319302018fee264f2f42", bytes=14696970,
    sha256="7b72a21b16ac1bb7b762280b35a8b0605b85f2d124fdaa6beca463596e771e7c")
EXPECTED_RUNTIME = dict(blob_sha="a2bc0a6b6c001b4ec84d220f84dd51704541d3b1", bytes=14698981,
    sha256="19e4bb07b0f2b3d487a07bc83d0e8d1b3cf53ee90063312d4b1220bd2ee4ce03")
EXPECTED_POWER_DELTA = json.loads(r'''{"path":"continuation/i64_tensor_power_v1/complete-source-delta.json","blob_sha":"740db937f47c6d843815531562d13539a62f625b","bytes":82600,"sha256":"4e548580a0881c9adb34c9e99b6c2e71b7a8f97dd23bbac77fc13fea37bcce24"}''')
EXPECTED_PARENT_INPUT = json.loads(r'''{"path":"tools/current_operator_profile_v1/input.json","blob_sha":"e2b89f096a695093e5debce1f51de414647b1eac","bytes":98843,"sha256":"c95c05001e3100f75a4d7c8ed902862737b7569b2f9e88a1a60b5b3d86cf30f2"}''')
EXPECTED_PARENT_BUILD = json.loads(r'''{"path":"tools/current_operator_profile_v1/build.py","blob_sha":"1780d83d7855702f71e535f7e8c2e06c32ff7c90","bytes":61384,"sha256":"4deb594d226a2ddd2396e1a7edc0030e26310acc39f47c2ef19d112e13cd56c3"}''')
EXPECTED_GC_INPUT = dict(
    path="continuation/current_operator_inputs_union_v1/empty-page-reclaim-source-v1/input.json",
    blob_sha="fcdbf6d5bd4dad3694564ea100aa87b8bf425ea2", bytes=143555,
    sha256="3351e1e04f87a2b86e024e97808574de9dc5181e9e00d5b89a029363f7134333")
EXPECTED_COUNTS = dict(functions=4230, blocks=43460, instructions=199784)
QUALIFICATION = dict(native_numeric_qualification=False, full_PyTorch_qualification=False,
    historical_qualification_transferred=False, default_profile_changed=False,
    experimental_GC_behavior=True, original_functional_SOURCE_controls_reexecuted=False,
    actual_native_application_executed=False, actual_Torch=False,
    i64_tensor_power_native_qualification=False,
    i64_public_heaviside_native_qualification=False, f64_private_leaf_native_qualification=False)

INTEGRATED_FIXED = json.loads(r'''{"source_composition":{"path":"continuation/integrated_operator_profile_v1/complete-source-composition.json","blob_sha":"9de03e2305dec899f7b204c74a57fc8ef5fac5db","bytes":147965,"sha256":"72430ad90d5735979095055d0556b12a69db307faf0b16d730f285c3d6d9a95c"},"power_build":{"path":"continuation/i64_tensor_power_v1/source-identity-v1/build.py","blob_sha":"7b54f20e76698a9a0092af3519b3652462708050","bytes":70224,"sha256":"c41a903c9c6a94ce6f43aee73b09e1df56f3656b824a9d1233e124d8af9bb78e"},"power_input":{"path":"continuation/i64_tensor_power_v1/source-identity-v1/input.json","blob_sha":"fc1a5417ad4107f08dd70e3e1ba98a19b2c77756","bytes":125434,"sha256":"cf81ef179a88cef6640fff2c2046cabfb8fea390d4312560b30e047b061a365f"},"original_power_build":{"blob_sha":"05bc6cb5cf459c3a428eccc2ed9eb6301f43da7b","bytes":69885,"path":"continuation/i64_tensor_power_v1/profile-v1/build.py","sha256":"90ccdc871305e79f796cf7726dfa8a24428541b40f8e73f95e18d9432a635086"},"original_power_input":{"blob_sha":"53b7698a1414949b4fc174f88cb4edf866731ee8","bytes":125418,"path":"continuation/i64_tensor_power_v1/profile-v1/input.json","sha256":"70a710e49b9ccb8e9fc7cc06cd875c28c899e3a04df68047519e057f2cbda546"},"f64_source_binding":{"path":"continuation/f64_shared_leaf_gradient_version_v1/complete-source-binding.json","blob_sha":"ac9195f48e15a0cff9fd2456e5bdd407049e97c7","bytes":459166,"sha256":"f71711c928de5378afb7b1523f657b50defc9682413b8603c773d65a2b187734"},"f64_profile_build":{"path":"continuation/f64_shared_leaf_gradient_version_v1/profile-v1/build.py","blob_sha":"c84a5b5b4f264f0144aa239697e24509f5416682","bytes":69544,"sha256":"04a68c7da504f951b7a3a0c746ba3bf87e0d0f67c1c60488464d24b2454af9fb"},"f64_profile_input":{"path":"continuation/f64_shared_leaf_gradient_version_v1/profile-v1/input.json","blob_sha":"7f9a9ec82b98bdce431238481f31f0c401e30e04","bytes":101091,"sha256":"77b41d0c2c4afbb7f30dc4b52c3fe4cc3f794760a30e25b94a898853effd24b8"},"heaviside_delta":{"path":"continuation/public_heaviside_i64_v1/client-delta.json","blob_sha":"66a72eef0355fe1257d3df5d18dd865c474c7f0a","bytes":19525,"sha256":"2d635db329385e3a3e4f853deecfc2e07dfd4af3bcc3c3888a077d16df5076d9"},"heaviside_controls":{"path":"continuation/public_heaviside_i64_v1/source_controls.py","blob_sha":"a6ae3e33014be07bf8ceea3a846c902f8b06bd7a","bytes":11726,"sha256":"a7195e7ab0aefb331c9c312183c6ad1542c18e49afe1cb7d8a0372a767df897c"},"independent_client_composition":{"path":"continuation/i64_tensor_power_v1/peer-public-client-composition.json","blob_sha":"ae5eccde080bdfab49cfa55f317c68889fcbf192","bytes":94177,"sha256":"eb21f6f877044d1f0e91407a064aa24a1161bbb4e7d4635751bbbcd420230af8"}}''')
INTEGRATED_CONTROLS = json.loads(r'''{"path":"continuation/integrated_operator_profile_v1/source_controls.py","blob_sha":"73bdcb893a71123f57fc55c598b28f40f1da3eee","bytes":8454,"sha256":"ac946f69f811cd7023c2c5ed55792802552596489252fa3ccae5d398fcd6b859"}''')
INTEGRATED_SCOPE = json.loads(r'''{"hia_functions":["rankn_i64_binary_combine","rankn_i64_default_command","f64dag_leaf_buffer_v1"],"unit_names":["scan3920v1_08","scan3920v1_13","scan3920v1_18"],"source_files":71,"units":53,"client_files":14,"unchanged_original_objects":44,"external_calls":22463,"source_control_populations":{"power_scalar":437,"power_public":9,"heaviside_public":19,"original_key_and_inverse_counterexamples":5},"explicit_client_composition_order":["power","heaviside"],"original_input_source_and_native_workloads_not_relabelled":true}''')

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


def unit_records(builder, units):
    return {entry["name"]: dict(
        identity=identity(raw), functions=parsed["functions"], blocks=parsed["blocks"],
        instructions=parsed["instructions"], signatures=len(parsed["signatures"]),
        imports=len(parsed["imports"]), exports=parsed["exports"],
        external_call_sites=external_calls(builder, [(entry, raw, parsed)]))
        for entry, raw, parsed in units}


def put_report(path, value):
    raw = encode(value)
    need(len(raw) <= REPORT_LIMIT, "complete SOURCE report exceeds its fixed64MiB contract")
    path = Path(path)
    no_links(path.parent)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "short complete report write")
        stream.flush()
        os.fsync(stream.fileno())
    check = Custody()
    need(check.read(path, identity(raw), REPORT_LIMIT) == raw, "complete report write/readback")
    return dict(path=str(path), **identity(raw))




def check_source(builder, source_root, source, custody):
    root = relative(source_root, SOURCE_ROOT.rstrip("/"))
    manifest = decode(source[MANIFEST])

    def bind(path, expected=None):
        path = Path(path)
        name = path.relative_to(source_root).as_posix()
        need(name in source, "builder requested a file outside the complete source71")
        raw = custody.read(path, identity(source[name]))
        if expected is not None:
            need(type(expected) is str and identity(raw)["sha256"] == expected,
                 "builder expected SHA equals whole physical input")
        return raw

    runtime, units, summary = builder.check_sources(manifest, root, bind)
    need(runtime == source[RUNTIME] and len(units) == summary["units_planned"] == 53
         and summary["functions"] == summary["complete_core_bodies_matched"] == 4230,
         "all53 physical units and4230 complete aggregate bodies checked by the unchanged builder")
    return runtime, units, summary



def api():
    return types.SimpleNamespace(need=need, encode=encode, decode=decode, same=same,
        identity=identity, inventory=inventory, relative=relative, RUNTIME=RUNTIME,
        MANIFEST=MANIFEST, SOURCE_ROOT=SOURCE_ROOT, BUILDER=BUILDER)


def normalized_root(value):
    path = Path(os.path.abspath(value))
    no_links(path)
    return path


def selected_facts(custody, paths):
    names = sorted({str(Path(path)) for path in paths})
    need(all(name in custody.files for name in names), "all selected whole-file facts are present")
    return {name: copy.deepcopy(custody.files[name]) for name in names}


def read_fixed(repository, custody, pin):
    return custody.read(relative(repository, pin["path"]), pin, 64 << 20)


def power_parent(repository, I, bodies):
    fixed = I["integrated_fixed"]
    P = load_module(bodies[fixed["power_build"]["path"]],
                    repository / fixed["power_build"]["path"], "fixed_integrated_power_predecessor")
    PI = decode(bodies[fixed["power_input"]["path"]])
    return P, PI


def bind_inputs(repository, input_path, input_sha256, custody, profile):
    repository = normalized_root(repository)
    input_path = normalized_root(input_path)
    need(profile == PROFILE and input_path == repository / PREFIX / "input.json",
         "explicit integrated profile and exact complete input path")
    need(type(input_sha256) is str and re.fullmatch("[0-9a-f]{64}", input_sha256),
         "explicit complete integrated input SHA-256")
    raw = custody.read(input_path, limit=1 << 20)
    need(identity(raw)["sha256"] == input_sha256, "whole integrated profile input")
    I = decode(raw)
    need(I["schema"] == "heptatorch.integrated-operator-profile.input.v1"
         and I["profile"] == PROFILE and same(I["qualification"], QUALIFICATION)
         and same(I["integrated_fixed"], INTEGRATED_FIXED)
         and same(I["programs"]["source_controls"], INTEGRATED_CONTROLS)
         and same(I["after_runtime"], EXPECTED_RUNTIME)
         and same(I["after_counts"], EXPECTED_COUNTS) and I["external_calls"] == 22463,
         "complete integrated identities, current programs and limited qualification")
    rows = I["files"]
    need(type(rows) is list and [p["path"] for p in rows] == sorted({p["path"] for p in rows})
         and I["file_count"] == len(rows)
         and I["python_count"] == sum(p["path"].endswith(".py") for p in rows)
         and I["full_file_bytes"] == sum(p["bytes"] for p in rows),
         "complete sorted integrated dependency census")
    bodies = {}
    for pin in rows:
        body = read_fixed(repository, custody, pin)
        bodies[pin["path"]] = body
        if pin["path"].endswith(".py"):
            compile(body, str(repository / pin["path"]), "exec", dont_inherit=True, optimize=0)
    own = I["programs"]["build"]
    need(own["path"] == PREFIX + "build.py"
         and normalized_root(__file__) == repository / own["path"]
         and same(identity(bodies[own["path"]]), {k: own[k] for k in ("blob_sha", "bytes", "sha256")}),
         "actual complete integrated builder/reader program")
    for pin in list(INTEGRATED_FIXED.values()) + [INTEGRATED_CONTROLS]:
        need(pin["path"] in bodies and same(identity(bodies[pin["path"]]),
             {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}),
             "every fixed predecessor and current SOURCE program is read in full")
    P, PI = power_parent(repository, I, bodies)
    pp = INTEGRATED_FIXED["power_input"]
    checked_root, checked, parent_input_pin, parent_bodies, C, G, D, F = P.bind_inputs(
        repository, repository / pp["path"], pp["sha256"], custody, PI["profile"])
    need(checked_root == repository and same(checked, PI)
         and same(parent_input_pin, dict(path=str(repository / pp["path"]),
              **{k: pp[k] for k in ("blob_sha", "bytes", "sha256")}))
         and all(bodies[name] == body for name, body in parent_bodies.items()),
         "complete original87-file strict power producer contract executes on its own fixed input")
    S = decode(bodies[INTEGRATED_FIXED["source_composition"]["path"]])
    L = decode(bodies[INTEGRATED_FIXED["f64_source_binding"]["path"]])
    LI = decode(bodies[INTEGRATED_FIXED["f64_profile_input"]["path"]])
    HD = decode(bodies[INTEGRATED_FIXED["heaviside_delta"]["path"]])
    PD = decode(bodies[PI["power_fixed"]["derivation"]["path"]])
    OI = decode(bodies[INTEGRATED_FIXED["original_power_input"]["path"]])
    need(S["schema"] == "heptatorch.integrated-operator-profile.complete-source-composition.v1"
         and S["profile"] == PROFILE and same(S["parent_runtime"], PARENT_RUNTIME)
         and same(S["power_runtime"], PI["after_runtime"])
         and same(S["f64_runtime"], L["candidate_runtime"])
         and same(S["after_runtime"], EXPECTED_RUNTIME)
         and same(S["after_counts"], EXPECTED_COUNTS) and S["external_calls"] == 22463,
         "exact whole three-function composition and all three original runtime identities")
    need(same(S["parent_source71"], PI["parent_source71"])
         and same(S["power_source71"], PI["source71"])
         and same(S["f64_source71"], L["source71_after"])
         and same(L["source71_before"], PI["parent_source71"])
         and same(LI["source71"], L["source71_after"])
         and same(LI["after_runtime"], L["candidate_runtime"])
         and same(S["parent_client14"], PI["parent_client14"])
         and same(HD["before_client14"], PI["parent_client14"])
         and same(S["power_client14"], PI["client14"])
         and same(S["heaviside_client14"], HD["after_client14"])
         and same(LI["client14"], PI["parent_client14"]),
         "independent775ed,2c1c,36fe source/client domains are preserved in full")
    need([row["name"] for row in S["hia_routes"]] ==
         ["rankn_i64_binary_combine", "rankn_i64_default_command", "f64dag_leaf_buffer_v1"]
         and [row["unit"] for row in S["hia_routes"]] ==
         ["scan3920v1_08", "scan3920v1_13", "scan3920v1_18"]
         and same(S["hia_routes"][:2], PD["hia_routes"])
         and all(same(S["hia_routes"][2][key], L["function_change"][key])
                 for key in ("name", "before", "after", "before_body", "after_body", "literal"))
         and S["hia_routes"][2]["unit"] == L["function_change"]["owner_unit"]
         and S["client_composition_order"] == ["power", "heaviside"],
         "three complete disjoint HIA functions and the fixed public-client composition order")
    for route in S["client_routes"]:
        power = next(row for row in PD["client_routes"] if row["name"] == route["name"])
        heaviside = next(row for row in HD["routes"] if row["path"] == route["name"])
        need(same(route["before"], power["before"])
             and same(route["power"], power["after"])
             and same(route["heaviside"], heaviside["after"])
             and same(route["power_literal"], power["literal"])
             and same(route["heaviside_literals"], heaviside["replacements"]),
             "each exact original client edit and whole preimage remains bound")
    objects = copy.deepcopy(PI["unchanged_objects"])
    removed = objects.pop("scan3920v1_18.o")
    need(len(objects) == 44
         and same({"scan3920v1_18.o": removed}, L["original_objects"]["removed_expectation"])
         and same(objects, L["original_objects"]["after"])
         and same(objects, LI["unchanged_objects"])
         and same(objects, S["unchanged_original_objects"])
         and same(PI["limits"], S["builder_limits"])
         and same(PI["budgets"], S["original_phase_and_output_budgets"]),
         "only the changed unit18 original-object expectation is removed; all14 limits and deadlines remain")
    expected = copy.deepcopy(PI)
    expected.update(schema="heptatorch.integrated-operator-profile.input.v1",
        profile=PROFILE, after_runtime=EXPECTED_RUNTIME, after_counts=EXPECTED_COUNTS,
        source71=S["after_source71"], client14=S["after_client14"],
        unchanged_objects=objects, qualification=QUALIFICATION,
        integrated_fixed=INTEGRATED_FIXED, integrated_scope=INTEGRATED_SCOPE,
        programs=dict(build=own, source_controls=INTEGRATED_CONTROLS))
    expected["behavior_changes"] = PI["behavior_changes"] + [
        "Private F64 leaf-buffer merges allocate a fresh unpublished sum; existing public gradient accumulation is unchanged. Original28/46 actual regression is required.",
        "The fixed fourteen-module client additionally exposes untracked I64 Tensor/Tensor Heaviside and pow; no ancestor numerical qualification transfers."]
    expected["known_unresolved_semantics"] = copy.deepcopy(PI["known_unresolved_semantics"])
    expected["known_unresolved_semantics"].update(
        only_two_unreachable_blocks_removed_no_reachable_body_or_ABI_change=False,
        integrated_three_reachable_function_changes_are_explicit=True,
        integrated_profile_requires_its_own_actual_build_and_functional_observation=True)
    required = {}
    def add(pin):
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
             "exact complete file descriptor in integrated closure")
        name = pin["path"]
        need(name not in required or same(required[name], pin), "no same-path input identity conflict")
        required[name] = pin
    for pin in PI["files"] + OI["files"] + list(INTEGRATED_FIXED.values()) + list(expected["programs"].values()):
        add(pin)
    for route in S["hia_routes"] + S["unit_routes"]:
        add(route["before"])
        add(route["after"])
    for route in S["client_routes"]:
        for key in ("before", "power", "heaviside", "after"):
            add(route[key])
    for key in ("before", "power", "f64", "after"):
        add(S["manifest"][key])
    expected["files"] = [required[name] for name in sorted(required)]
    expected["file_count"] = len(required)
    expected["python_count"] = sum(name.endswith(".py") for name in required)
    expected["full_file_bytes"] = sum(pin["bytes"] for pin in required.values())
    need(same(I, expected), "complete integrated input equals its declared full predecessor derivation")
    return repository, I, dict(path=str(input_path), **identity(raw)), bodies, C, G, D, F


def fixed_value(I, bodies, role):
    return decode(bodies[I["fixed"][role]["path"]])


def replace_whole(raw, before, after, label):
    need(type(raw) is bytes and type(before) is bytes and type(after) is bytes
         and before and after and before != after and raw.count(before) == 1
         and raw.count(after) == 0, "one complete replacement preimage: " + label)
    changed = raw.replace(before, after, 1)
    need(changed.count(after) == 1 and changed.replace(after, before, 1) == raw,
         "complete replacement inverse: " + label)
    return changed


def derive_runtime(I, bodies, G, D, F):
    M = fixed_value(I, bodies, "aggregate_parts")
    need(same(M, I["aggregate_parts"]) and M["parts_count"] == 21
         and same({k: M["logical_original"][k] for k in ("blob_sha", "bytes", "sha256")},
                  D["shared_runtime"]) and same(F["before_runtime"], D["shared_runtime"]),
         "complete fixed21-part aggregate, not a logical marker")
    offset, parts = 0, []
    for index, row in enumerate(M["parts"]):
        data = bodies[row["pin"]["path"]]
        need(row["ordinal"] == index and row["byte_offset"] == offset, "contiguous original aggregate parts")
        parts.append(data)
        offset += len(data)
    original = b"".join(parts)
    need(identity(original) == D["shared_runtime"], "complete original6fa aggregate bytes")
    runtime = original
    need(len(F["changed_functions"]) == 2 and len(F["new_functions"]) == 19,
         "whole two replacements and nineteen append operations")
    for row in F["changed_functions"]:
        before, after = row["before_body"].encode("ascii"), row["body"].encode("ascii")
        need(identity(before) == row["before_identity"] and identity(after) == row["identity"],
             "complete inputs function identities")
        runtime = replace_whole(runtime, before, after, row["name"])
    added = b"".join(row["body"].encode("ascii") for row in F["new_functions"])
    for row in F["new_functions"]:
        need(identity(row["body"].encode("ascii")) == row["identity"], "complete added function identity")
    runtime += added
    need(identity(runtime) == D["inputs_runtime"], "complete reachable71ece intermediate")
    for row in D["operator_three_complete_routes"]:
        before, after = row["before"]["body"].encode("ascii"), row["after"]["body"].encode("ascii")
        need(identity(before) == {k: row["before"][k] for k in ("blob_sha", "bytes", "sha256")}
             and identity(after) == {k: row["after"][k] for k in ("blob_sha", "bytes", "sha256")},
             "whole operator function identities")
        runtime = replace_whole(runtime, before, after, row["name"])
    need(identity(runtime) == D["final_runtime"] == G["before_runtime"], "completeacb9 parent bytes")
    before, after = (bodies[I["fixed"][role]["path"]] for role in ("gc_before", "gc_after"))
    runtime = replace_whole(runtime, before, after, "ua2019_entry")
    need(identity(runtime) == PARENT_RUNTIME, "complete775ed parent aggregate bytes")
    inverse = replace_whole(runtime, after, before, "whole GC inverse")
    for row in reversed(D["operator_three_complete_routes"]):
        inverse = replace_whole(inverse, row["after"]["body"].encode("ascii"),
                                row["before"]["body"].encode("ascii"), "operator inverse " + row["name"])
    need(inverse.endswith(added), "exact nineteen appended definitions remain an intact suffix")
    inverse = inverse[:-len(added)]
    for row in reversed(F["changed_functions"]):
        inverse = replace_whole(inverse, row["body"].encode("ascii"),
                                row["before_body"].encode("ascii"), "inputs inverse " + row["name"])
    need(inverse == original, "whole final-to-original aggregate inverse")
    return runtime


def recovery_selection(repository, I, custody, recovery_scope, bodies):
    recovery_scope = normalized_root(recovery_scope)
    recovered = recovery_scope / "recovered"
    RI = fixed_value(I, bodies, "recovery_input")
    report_path = recovered / "report.json"
    report_raw = custody.read(report_path, limit=64 << 20)
    report = decode(report_raw)
    need(report["schema"] == "heptatorch.retained-r46.source-recovery.v1"
         and report["status"] == "PASS_COMPLETE_RETAINED_CURRENT_SOURCE_ONLY"
         and report["actual_HIA_compilation"] is False and report["actual_HIA_execution"] is False
         and report["historical_numerical_qualification_transferred"] is False
         and report["full_PyTorch_complete"] is False
         and report["selected_file_count"] == 86 and report["source70_count"] == 70
         and report["hardsigmoid_client14_count"] == 14 and report["retained_toolchain_count"] == 2
         and report["all_selected_bytes_and_physical_facts_rechecked"] is True,
         "complete fixed original recovery report and source-only boundary")
    source = whole_tree(custody, recovered / RI["source_output_directory"], I["original_source70"])
    whole_tree(custody, recovered / RI["client_output_directory"], RI["hardsigmoid_client14"])
    expected = {str(recovered / RI["source_output_directory"] / name): pin
                for name, pin in I["original_source70"].items()}
    expected.update({str(recovered / RI["client_output_directory"] / name): pin
                     for name, pin in RI["hardsigmoid_client14"].items()})
    for role, pin in RI["toolchain"].items():
        path = recovered / RI["toolchain_output_directory"] / pin["file"]
        custody.read(path, pin, 1 << 20)
        expected[str(path)] = pin
    rows = report["selected_rows"]
    need(type(rows) is list and len(rows) == 86
         and {row["current_source_fact"]["path"] for row in rows} == set(expected),
         "all86 complete selected recovery facts")
    for row in rows:
        fact = row["current_source_fact"]
        path = Path(fact["path"])
        raw = custody.read(path, expected[str(path)])
        need(identity(raw) == fact["identity"]
             and same(custody.files[str(path)]["stat"], fact["physical"]),
             "original selected bytes and all nine physical fields still equal")
    need(same(RI["source70"], I["original_source70"])
         and RI["toolchain"]["compiler"]["sha256"] == I["compiler"]["sha256"]
         and RI["toolchain"]["linker"]["sha256"] == I["linker"]["sha256"],
         "complete retained source and unchanged toolchain contracts")
    return source, dict(path=str(report_path), **identity(report_raw)), selected_facts(custody, expected)


def apply_integrated(repository, I, bodies, parent_source, parent_client):
    P, PI = power_parent(repository, I, bodies)
    S = decode(bodies[INTEGRATED_FIXED["source_composition"]["path"]])
    power_source, power_client = P.apply_power(PI, bodies, parent_source, parent_client)
    source, client = dict(power_source), dict(power_client)
    leaf = S["hia_routes"][2]
    before, after = (bodies[leaf[key]["path"]] for key in ("before", "after"))
    need(before == leaf["before_body"].encode("ascii")
         and after == leaf["after_body"].encode("ascii")
         and before.splitlines()[0] == after.splitlines()[0],
         "complete fixed F64 private leaf function with unchanged ABI")
    source[RUNTIME] = replace_whole(source[RUNTIME], before, after, "integrated F64 private leaf")
    need(identity(source[RUNTIME]) == EXPECTED_RUNTIME, "whole integrated aggregate identity")
    inverse = source[RUNTIME]
    for route in reversed(S["hia_routes"]):
        inverse = replace_whole(inverse, route["after_body"].encode("ascii"),
                                route["before_body"].encode("ascii"), "complete three-function inverse")
    need(inverse == parent_source[RUNTIME], "whole integrated aggregate restores775ed exactly")
    alternate = replace_whole(parent_source[RUNTIME], before, after, "F64-first complete function")
    need(identity(alternate) == S["f64_runtime"], "whole independent2c1c intermediate")
    for route in S["hia_routes"][:2]:
        alternate = replace_whole(alternate, route["before_body"].encode("ascii"),
                                  route["after_body"].encode("ascii"), "power after F64")
    need(alternate == source[RUNTIME], "both complete HIA composition orders produce identical bytes")
    route = S["unit_routes"][2]
    need(route["name"] == SOURCE_ROOT + "units/scan3920v1_18.hepta"
         and source[route["name"]] == bodies[route["before"]["path"]],
         "exact original unit18 after the disjoint power increment")
    source[route["name"]] = replace_whole(source[route["name"]], before, after, "whole unit18 private leaf")
    need(source[route["name"]] == bodies[route["after"]["path"]]
         and replace_whole(source[route["name"]], after, before, "whole unit18 inverse")
             == bodies[route["before"]["path"]],
         "complete unit18 forward/inverse with every other local body unchanged")
    manifest = decode(power_source[MANIFEST])
    manifest["name"] += S["manifest"]["name_suffix_after_power"]
    manifest["runtime"].update(EXPECTED_COUNTS, sha256=EXPECTED_RUNTIME["sha256"])
    for row in manifest["units"]:
        if row["name"] == "scan3920v1_18":
            row["sha256"] = identity(source[route["name"]])["sha256"]
    source[MANIFEST] = encode(manifest)
    need(source[MANIFEST] == bodies[S["manifest"]["after"]["path"]]
         and same(manifest, S["manifest"]["complete_after"])
         and len(manifest["units"]) == 53,
         "entire ordered53-unit manifest derived from the unchanged power manifest")
    for route in S["client_routes"]:
        name = route["name"]
        need(client[name] == bodies[route["power"]["path"]], "whole fixed power client preimage")
        value = client[name]
        for change in route["heaviside_literals"]:
            need(type(change["count"]) is int and change["count"] == 1,
                 "one exact original Heaviside client literal")
            prior, following = change["before"].encode("utf-8"), change["after"].encode("utf-8")
            value = replace_whole(value, prior, following, "Heaviside after power " + name)
        need(value == bodies[route["after"]["path"]], "whole canonical integrated client")
        back = value
        for change in reversed(route["heaviside_literals"]):
            prior, following = change["before"].encode("utf-8"), change["after"].encode("utf-8")
            need(back.count(following) == 1, "unique complete Heaviside inverse literal")
            back = back.replace(following, prior, 1)
        need(back == power_client[name], "whole integrated client inverse restores the frozen power client")
        change = route["power_literal"]
        prior, following = change["before"].encode("utf-8"), change["after"].encode("utf-8")
        need(back.count(following) == 1 and back.replace(following, prior, 1) == parent_client[name],
             "complete second inverse restores original9bf client bytes")
        client[name] = value
    changed = sorted(name for name in source if source[name] != parent_source[name])
    need(changed == S["changed_source_paths"] and len(changed) == 5
         and len(source) == 71 and len(client) == 14
         and sum(client[name] != parent_client[name] for name in client) == 3,
         "exact five source paths and three public-client files changed")
    need(set(source) == set(I["source71"])
         and {name: {key: actual[key] for key in I["source71"][name]}
              for name, actual in ((name, identity(raw)) for name, raw in source.items())}
             == I["source71"]
         and {name: identity(raw) for name, raw in client.items()} == I["client14"],
         "all71 declared identities and all14 complete identities verified on actual derived bytes")
    return source, client


def derive_sources(repository, I, custody, recovery_scope, bodies, C, G, D, F):
    original, recovery_report, original_facts = recovery_selection(
        repository, I, custody, recovery_scope, bodies)
    source = dict(original)
    for row in I["source_overlays"]:
        source[row["name"]] = bodies[row["carrier"]["path"]]
    source[RUNTIME] = derive_runtime(I, bodies, G, D, F)
    need(set(source) == set(I["parent_source71"]) and len(source) == 71,
         "complete final71 source paths, including original embedded client")
    for name, pin in I["parent_source71"].items():
        actual = identity(source[name])
        need(all(actual[key] == value for key, value in pin.items()),
             "entire fixed final source file: " + name)
    client = {name: bodies[pin["path"]] for name, pin in I["client_carriers"].items()}
    need({name: identity(raw) for name, raw in client.items()} == I["parent_client14"],
         "complete final ordered9bf public fourteen-module client")
    source, client = apply_integrated(repository, I, bodies, source, client)
    return source, client, recovery_report, original_facts


def source_value(repository, I, input_pin, custody, output, recovery_scope, bodies, C, G, D, F):
    source, client, recovery_report, original_facts = derive_sources(
        repository, I, custody, recovery_scope, bodies, C, G, D, F)
    source_root, client_root = output / "source71", output / "client14"
    observed = whole_tree(custody, source_root, I["source71"])
    observed_client = whole_tree(custody, client_root, I["client14"])
    need(observed == source and observed_client == client, "all85 emitted files equal full independent derivation")
    builder = load_module(source[BUILDER], source_root / BUILDER, "fixed_operator_profile_builder")
    need(same(builder.LIMITS, C["limits"]) and len(builder.LIMITS) == 14,
         "unchanged original fourteen builder limits")
    _, units, summary = check_source(builder, source_root, source, custody)
    need({key: summary[key] for key in EXPECTED_COUNTS} == EXPECTED_COUNTS
         and summary["source_sha256"] == EXPECTED_RUNTIME["sha256"]
         and external_calls(builder, units) == 22463, "complete source counts and external-call census")
    owners = {}
    for row, raw, parsed in units:
        if row["name"] not in builder.SUPPORT:
            for name in parsed["definitions"]:
                need(name not in owners, "single function owner")
                owners[name] = row["name"]
    need(owners == F["complete_function_ownership"], "complete original4230 function ownership retained")
    actual_objects = {row["name"] + ".o" for row, _, _ in units}
    need(set(I["unchanged_objects"]) <= actual_objects
         and all(same(pin, C["products"][name]) for name, pin in I["unchanged_objects"].items()),
         "exact future44 original-object expectations")
    control_pin = I["programs"]["source_controls"]
    controls_module = load_module(bodies[control_pin["path"]], repository / control_pin["path"],
                                 "integrated_operator_profile_source_controls")
    integrated_controls = controls_module.verify_source(
        api(), I, bodies, source, client, builder, units, repository, custody)
    need(integrated_controls["status"] == "PASS_COMPLETE_INTEGRATED_OPERATOR_PROFILE_SOURCE_ONLY"
         and len(integrated_controls["complete_original_power"]["complete_scalar_power_observations"]) == 437
         and len(integrated_controls["complete_original_power"]["complete_public_client_routes"]) == 9
         and integrated_controls["complete_original_heaviside"]["total"] == 19
         and len(integrated_controls["complete_original_source_counterexamples"]) == 5,
         "all original power and Heaviside controls and exact historical SOURCE counterexamples")
    compiled = []
    for prefix, values in ((source_root, source), (client_root, client)):
        for name, raw in values.items():
            if name.endswith(".py"):
                compile(raw, str(prefix / name), "exec", dont_inherit=True, optimize=0)
                compiled.append(dict(path=str(prefix / name), **identity(raw)))
    chosen = [repository / row["path"] for row in I["files"]] + [Path(input_pin["path"])]
    chosen += list(Path(path) for path in original_facts)
    chosen += [source_root / name for name in source] + [client_root / name for name in client]
    chosen += [Path(recovery_report["path"])]
    custody.stable()
    return dict(schema="heptatorch.integrated-operator-profile.source.v1", status=SOURCE_STATUS,
        profile=PROFILE, input=input_pin, source_root=str(source_root), client_root=str(client_root),
        after_source71={name: identity(raw) for name, raw in source.items()},
        complete_client14={name: dict(path=str(client_root / name), **identity(raw))
                           for name, raw in client.items()},
        summary=summary, runtime=EXPECTED_RUNTIME, ownership=owners,
        unit_records=unit_records(builder, units), external_call_sites=22463,
        unchanged_original_objects=I["unchanged_objects"], all14_limits=C["limits"],
        recovery_report=recovery_report, original_selected86_facts=original_facts,
        complete_selected_input_and_output_facts=selected_facts(custody, chosen),
        complete_compiled_python_files=compiled, complete_source_files=71, complete_client_files=14,
        experimental_behavior_changes=I["behavior_changes"],
        historical_parent_unresolved_semantics=I["known_unresolved_semantics"],
        qualification=QUALIFICATION, complete_integrated_SOURCE_controls=integrated_controls,
        overload="pow.Tensor_Tensor", power_dtype="int64", power_requires_grad=False,
        original506_functional_admission_not_relabelled=True,
        source_identity_and_structure_only=True, actual_HIA_compilation=False)


def read_source(repository, I, input_pin, custody, output, recovery_scope, bodies, C, G, D, F):
    output = normalized_root(output)
    expected = source_value(repository, I, input_pin, custody, output, recovery_scope, bodies, C, G, D, F)
    raw = custody.read(output / "SOURCE.json", limit=64 << 20)
    need(raw == encode(expected), "entire source report equals independent physical reconstruction")
    need(set(inventory(output)) == {"source71/" + name for name in I["source71"]}
         | {"client14/" + name for name in I["client14"]} | {"SOURCE.json"},
         "exact86-file materialized source/client/report tree")
    return dict(path=str(output / "SOURCE.json"), **identity(raw), value=expected)


def materialize(repository, I, input_pin, custody, output, recovery_scope, bodies, C, G, D, F):
    output = normalized_root(output)
    need(not output.exists(), "fresh materialized profile source directory")
    output.mkdir(mode=0o700, parents=True)
    try:
        source, client, _, _ = derive_sources(repository, I, custody, recovery_scope, bodies, C, G, D, F)
        for name, raw in source.items():
            put(output / "source71" / name, raw)
        for name, raw in client.items():
            put(output / "client14" / name, raw)
        report = source_value(repository, I, input_pin, custody, output, recovery_scope, bodies, C, G, D, F)
        put_report(output / "SOURCE.json", report)
        fresh = Custody()
        r, j, ip, rb, rc, rg, rd, rf = bind_inputs(
            repository, input_pin["path"], input_pin["sha256"], fresh, PROFILE)
        result = read_source(r, j, ip, fresh, output, recovery_scope, rb, rc, rg, rd, rf)
        need(same(result["value"], report), "fresh complete materialized source readback")
        return result
    except BaseException as error:
        put_report(output / "FAILURE.json", dict(schema="heptatorch.operator-profile.source-failure.v1",
            profile=PROFILE, status="FAIL_COMPLETE_SOURCE_PRESERVED",
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            qualification=QUALIFICATION))
        raise


def run_process(A, custody, supervisor, argv, directory, seconds, cwd, allowed_exits, empty_stderr):
    directory.mkdir(mode=0o700)
    with (directory / "supervisor-mirror.stdout").open("x", encoding="utf-8") as mirror:
        with contextlib.redirect_stdout(mirror):
            returned = supervisor.execute(argv, directory, seconds, cwd=cwd, mirror_stderr=False)
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    value = A.decode(raw)
    A.need(A.same(value, returned), "entire original supervisor return and saved receipt")
    A.need(value["argv"] == [str(x) for x in argv] and type(value["timeout_seconds"]) is int
           and value["timeout_seconds"] == seconds and value["started"] is True,
           "exact supervised command and original timeout")
    A.need(value["stdout_EOF"] is True and value["stderr_EOF"] is True
           and value["forced_cleanup"] is False and value["stderr_mirrored"] is False
           and not value.get("timed_out") and not value.get("execution_error")
           and not value["cleanup_errors"] and not value["terminated_process_groups"]
           and not value["running_descendants_after_cleanup"], "stopped complete child and exact cleanup")
    A.need(type(value["exit_code"]) is int and value["exit_code"] in allowed_exits,
           "original child exit rule")
    A.need(type(value["pid"]) is int and value["pid"] > 0
           and any(row["pid"] == value["pid"] and type(row["start_ticks"]) is int
                   for row in value["tracked_processes"]), "actual original runner incarnation")
    streams = {}
    for role in ("stdout", "stderr"):
        data = custody.read(directory / ("runner." + role),
            dict(bytes=value[role + "_bytes"], sha256=value[role + "_sha256"]), 64 << 20)
        streams[role] = dict(path=str(directory / ("runner." + role)), **A.identity(data))
    mirror_raw = custody.read(directory / "supervisor-mirror.stdout", limit=64 << 20)
    A.need(mirror_raw == custody.read(directory / "runner.stdout"), "complete original mirrored stdout")
    if empty_stderr:
        A.need(value["stderr_bytes"] == 0, "original empty stderr requirement")
    return dict(receipt=dict(path=str(directory / "runner.json"), **A.identity(raw)),
                value=value, complete_streams=streams)

def elf_header(A, raw, expected_kind):
    A.need(len(raw) >= 64 and raw[:6] == b"\x7fELF\x02\x01"
           and struct.unpack_from("<H", raw, 18)[0] == 62
           and struct.unpack_from("<H", raw, 16)[0] == expected_kind, "complete x86-64 ELF header")

def verify_cold(A, custody, C, candidate, directory, source_report, *, changed_units):
    B = A.decode(custody.read(directory / "build.json", limit=4 << 20))
    A.need(B["schema"] == "heptatorch.complete-runtime-build.v1"
           and B["status"] == "PASS_NATIVE_BUILD_ONLY" and B["objects_reused"] is False
           and B["all_inputs_unchanged"] is True and B["link_exit"] == 0,
           "actual fresh complete native build")
    for key in ("source_sha256", "functions", "blocks", "instructions", "units_planned",
                "complete_core_bodies_matched", "global_exports", "module_dependencies"):
        A.need(A.same(B[key], source_report["summary"][key]),
               "entire current SOURCE summary matches the actual builder report")
    A.need(C["build_counts"] == dict(complete_core_bodies_matched=4211, functions=4211, units_planned=52)
           and B["functions"] == B["complete_core_bodies_matched"] == 4230
           and B["units_planned"] == 53, "original4211/52 and new4230/53 scopes remain distinct")
    A.need(A.same(B["limits"], C["limits"]) and len(B["limits"]) == 14, "all14 unchanged limits")
    A.need(B["compiler_sha256"] == C["compiler"]["sha256"]
           and B["linker_sha256"] == C["linker"]["sha256"], "unchanged original toolchain")
    A.need(B["source_sha256"] == source_report["after_source71"][A.RUNTIME]["sha256"]
           and B["manifest_sha256"] == source_report["after_source71"][A.MANIFEST]["sha256"],
           "exact transformed aggregate and manifest")
    manifest_raw = custody.read(candidate / A.MANIFEST, source_report["after_source71"][A.MANIFEST])
    manifest = A.decode(manifest_raw)
    units = {u["name"]: u for u in B["units"]}
    A.need(len(units) == len(B["units"]) == 53
           and [u["name"] for u in B["units"]] == [u["name"] for u in manifest["units"]],
           "all53 units in the exact final manifest order")
    A.need(len(B["processes"]) == 54
           and [p["name"] for p in B["processes"]] == [u["name"] for u in manifest["units"]] + ["link"],
           "all54 complete original compiler and linker process records")
    for path, pin in B["inputs"].items():
        custody.read(Path(path), pin)
    products, objects, relocations = {}, {}, 0
    for p in B["processes"]:
        name = p["name"]
        A.need(p["started"] is True and p["exit_code"] == 0
               and p["stdout_EOF"] is True and p["stderr_EOF"] is True
               and not p.get("timed_out"), "all54 complete successful tool processes")
        ip = directory / ("link.request.bin" if name == "link" else name + ".hepta")
        op = directory / ("heptatorch" if name == "link" else name + ".o")
        data = custody.read(ip, dict(bytes=p["input_bytes"], sha256=p["input_sha256"]))
        image = custody.read(op, dict(bytes=p["stdout_bytes"], sha256=p["stdout_sha256"]))
        err = custody.read(directory / (name + ".stderr"),
                           dict(bytes=p["stderr_bytes"], sha256=p["stderr_sha256"]))
        A.need(not err, "all original tool stderr remains empty")
        elf_header(A, image, 2 if name == "link" else 1)
        products[op.name] = dict(path=str(op), **A.identity(image))
        if name == "link":
            A.need(len(image) <= C["limits"]["image_bytes"]
                   and B["native_bytes"] == len(image) and B["native_sha256"] == A.identity(image)["sha256"],
                   "whole observed native image and unchanged image cap")
            continue
        u = units[name]
        A.need(u["compiler_exit"] == 0 and u["compiler_stderr_bytes"] == 0
               and u["source_sha256"] == p["input_sha256"]
               and u["object_bytes"] == len(image) and u["object_sha256"] == A.identity(image)["sha256"],
               "complete unit process/object/source correspondence")
        expected_source = candidate / A.SOURCE_ROOT / "units" / (name + ".hepta")
        A.need(data == custody.read(expected_source), "exact whole compiler source input")
        A.need(len(image) <= C["limits"]["object_bytes"], "original object cap")
        if name not in changed_units:
            original = C["products"][name + ".o"]
            A.need(A.identity(image)["bytes"] == original["bytes"]
                   and A.identity(image)["sha256"] == original["sha256"], "all unchanged original object bytes")
        objects[name] = image
        offset = struct.unpack_from("<Q", image, 40)[0]
        entry_size, count = struct.unpack_from("<HH", image, 58)
        A.need(entry_size == 64 and 0 < count and offset + entry_size * count <= len(image),
               "complete ELF section table")
        for index in range(count):
            h = struct.unpack_from("<IIQQQQIIQQ", image, offset + index * entry_size)
            if h[1] == 4:
                A.need(h[9] == 24 and h[5] % 24 == 0 and h[4] + h[5] <= len(image),
                       "complete exact relocation table")
                relocations += h[5] // 24
    A.need(C["counts"]["external_calls"] == 22154
           and type(source_report["external_call_sites"]) is int
           and 0 < relocations == source_report["external_call_sites"] < 32768,
           "all current source external relocations equal actual physical ELF tables; original22154 retained separately")
    packet = b"HIACGS01" + struct.pack("<3Q", 53, 4, 0) + b"step"
    packet += b"".join(struct.pack("<Q", len(objects[u["name"]])) + objects[u["name"]]
                       for u in manifest["units"])
    A.need(len(packet) <= C["limits"]["link_bytes"]
           and custody.read(directory / "link.request.bin") == packet, "entire exact ordered link packet")
    A.need(custody.read(directory / "runtime.hepta") == custody.read(candidate / A.RUNTIME)
           and custody.read(directory / "manifest.json") == manifest_raw, "whole compiler aggregate and manifest")
    for name in ("link.request.bin", "runtime.hepta", "manifest.json"):
        raw = custody.read(directory / name)
        products[name] = dict(path=str(directory / name), **A.identity(raw))
    A.need(len(products) == 57, "all57 whole build products")
    for role, name in (("compiler", "stack-module-compiler"), ("linker", "stack-linker-session")):
        custody.read(directory / "toolchain" / name, C[role])
    A.need(B["stack"]["maximum_path_bytes"] <= C["limits"]["stack_path_bytes"],
           "original complete native stack bound")
    custody.stable()
    return dict(report=dict(path=str(directory / "build.json"), **A.identity(custody.read(directory / "build.json"))),
                products=products, original_counts=C["counts"],
                current_counts=dict(C["counts"], functions=4230, source_files=71, units=53,
                                    cold_processes=54, external_calls=source_report["external_call_sites"]),
                limits=C["limits"], stack=B["stack"],
                all54_started_exit_zero_full_streams=True, all_unchanged_objects_exact=True,
                unchanged_object_count=53 - len(changed_units),
                all_current_source_external_relocations_exact=True, all57_whole_products_read=True,
                native_qualification=False)

def stopped(A, custody, S, directory, argv, seconds, returned, allowed, empty_stderr=True):
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    value = A.decode(raw)
    need(A.same(value, returned) and value["argv"] == argv
            and type(value["timeout_seconds"]) is int and value["timeout_seconds"] == seconds,
            "complete original outer receipt and exact command")
    need(value["started"] is True and type(value["pid"]) is int and value["pid"] > 0
            and type(value["exit_code"]) is int and value["exit_code"] in allowed,
            "original outer start and permitted exit")
    need(value["stdout_EOF"] is True and value["stderr_EOF"] is True
            and value["forced_cleanup"] is False and value["stderr_mirrored"] is False
            and not value.get("timed_out") and not value.get("execution_error")
            and value["cleanup_errors"] == [] and value["terminated_process_groups"] == []
            and value["running_descendants_after_cleanup"] == []
            and value["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
            "whole stopped tree, both EOFs, no cleanup defect")
    tracked = value["tracked_processes"]
    need(type(tracked) is list and len({r["pid"] for r in tracked}) == len(tracked)
            and any(r["pid"] == value["pid"] and type(r["start_ticks"]) is int
                    for r in tracked), "exact outer parent incarnation")
    table = S.process_table()
    for row in tracked:
        now = table.get(row["pid"])
        need(now is None or now["start_ticks"] != row["start_ticks"] or now["state"] in ("Z", "X"),
                "all owned exact PID/starttime descendants stopped")
    streams = {}
    for name in ("stdout", "stderr"):
        data = custody.read(directory / ("runner." + name),
                            dict(bytes=value[name + "_bytes"], sha256=value[name + "_sha256"]),
                            64 << 20)
        streams[name] = dict(path=str(directory / ("runner." + name)), **A.identity(data))
    if empty_stderr:
        need(value["stderr_bytes"] == 0, "original empty stderr requirement")
    return dict(receipt=dict(path=str(directory / "runner.json"), **A.identity(raw)),
                value=value, complete_streams=streams, all_exact_incarnations_stopped=True)



def compare_builds(A, custody, C, builds):
    A.need(len(builds) == 2 and [row["label"] for row in builds] == list(STAGES),
           "both fresh independent current union cold groups")
    left, right = [row["complete_build"] for row in builds]
    A.need(left["unchanged_object_count"] == right["unchanged_object_count"] == 44
           and set(left["products"]) == set(right["products"])
           and len(left["products"]) == 57
           and len([name for name in left["products"] if name.endswith(".o")]) == 53,
           "all44 unchanged original objects and both complete57-product rosters")
    for name in left["products"]:
        a, b = left["products"][name], right["products"][name]
        A.need(custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b),
               "all57 entire products identical across independent backward inputs cold builds")
    A.need(A.same(left["stack"], right["stack"])
           and left["current_counts"]["external_calls"] == right["current_counts"]["external_calls"] == 22463
           and A.same(left["limits"], C["limits"]) and A.same(right["limits"], C["limits"]),
           "same complete stack analyses, exact physical22463 relocations and all original limits")
    return {row["label"]: row["complete_build"]["products"]["heptatorch"] for row in builds}


def observed_terminal(custody, S, directory, argv, seconds):
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    saved = decode(raw)
    need("timed_out" not in saved and "execution_error" not in saved,
         "successful original supervisor omits timeout and execution-error keys")
    result = stopped(api(), custody, S, directory, argv, seconds, saved, {0}, True)
    mirror = directory / "supervisor-mirror.stdout"
    if mirror.exists():
        need(custody.read(mirror, limit=64 << 20)
             == custody.read(directory / "runner.stdout", limit=64 << 20),
             "whole original stdout mirror")
    return result


def commands(repository, I, input_pin, output, interpreter, retained_root):
    source = output / "source"
    recovery = output / "recovery"
    RI = I["fixed"]["recovery_input"]
    driver = [interpreter, "-I", "-S", "-B", str(repository / I["fixed"]["recovery_driver"]["path"]),
        "--repository", str(repository), "--input", str(repository / RI["path"]),
        "--input-sha256", RI["sha256"], "--retained-root", str(retained_root), "--scope", str(recovery)]
    source_command = [interpreter, "-I", "-S", "-B", str(repository / I["programs"]["build"]["path"]),
        "--mode", "source", "--profile", PROFILE, "--repository", str(repository),
        "--input", input_pin["path"], "--input-sha256", input_pin["sha256"],
        "--recovery-scope", str(recovery), "--output", str(source)]
    return driver, source_command


def recovery_terminals(repository, I, custody, output, interpreter, retained_root, bodies, S):
    recovery, recovered = output / "recovery", output / "recovery/recovered"
    RI = fixed_value(I, bodies, "recovery_input")
    command = [interpreter, "-I", "-S", "-B", str(repository / RI["programs"]["recover"]["path"]),
        "--repository", str(repository), "--input", str(repository / I["fixed"]["recovery_input"]["path"]),
        "--input-sha256", I["fixed"]["recovery_input"]["sha256"],
        "--retained-root", str(retained_root), "--output", str(recovered)]
    driver = observed_terminal(custody, S, recovery / "driver", command, 900)
    original_raw = custody.read(recovered / "report.json", limit=64 << 20)
    original = decode(original_raw)
    restore_command = [interpreter, "-I", "-S", "-B", str(retained_root / RI["fixed"]["restore"]["path"]),
        "--archive", "public", "--archive-index-sha256", RI["fixed"]["index"]["sha256"],
        "--output", str(recovered / "original-restore")]
    restored = observed_terminal(custody, S, recovered / "restore-process",
                                 restore_command, RI["retained_restore_timeout_seconds"])
    need(same(restored["value"], original["original_restore"]["receipt"]["value"]),
         "full original restore receipt retained without migration")
    summary = decode(custody.read(recovery / "driver-readback.json", limit=64 << 20))
    need(summary["status"] == "PASS_ACTUAL_SUPERVISED_SOURCE_RECOVERY_ONLY"
         and summary["actual_HIA_execution"] is False
         and same(summary["complete_original_supervisor"]["value"], driver["value"])
         and summary["complete_recovery_report"]["path"] == str(recovered / "report.json")
         and summary["complete_recovery_report"]["identity"] == identity(original_raw),
         "whole original recovery driver report and selected source receipt")
    return dict(driver=driver, restore=restored,
        original_recovery_report=dict(path=str(recovered / "report.json"), **identity(original_raw)),
        original_external_retained_inputs_not_relabelled_as_current_installed_files=True)


def output_tree(custody, output):
    names = inventory(output)
    result, total = {}, 0
    for name in names:
        need(name != "PROFILE.json", "final profile report is written after the complete tree snapshot")
        data = custody.read(relative(output, name), limit=64 << 20)
        total += len(data)
        need(total <= 1 << 30, "fixed complete output-tree budget")
        result[name] = dict(path=str(relative(output, name)), **identity(data))
    need(inventory(output) == names, "stable complete output roster")
    return dict(files=result, count=len(result), bytes=total,
                file_limit_bytes=64 << 20, total_limit_bytes=1 << 30)


def read_output_tree(custody, output, tree):
    need(set(inventory(output)) == set(tree["files"]) | {"PROFILE.json"},
         "complete preserved profile output roster")
    total = 0
    for name, pin in tree["files"].items():
        path = relative(output, name)
        need(pin["path"] == str(path), "literal profile output path")
        total += len(custody.read(path, pin, 64 << 20))
    need(tree["count"] == len(tree["files"]) and type(tree["bytes"]) is int
         and tree["bytes"] == total <= 1 << 30
         and tree["file_limit_bytes"] == 64 << 20 and tree["total_limit_bytes"] == 1 << 30,
         "every retained output byte within the original fixed bounds")


def source_command_summary(source):
    return dict(profile=PROFILE, status=SOURCE_STATUS,
        report={k: source[k] for k in ("path", "blob_sha", "bytes", "sha256")},
        source_identity_and_structure_only=True, native_numeric_qualification=False)


def builder_argv(interpreter, source_root, compiler, linker, directory):
    return [interpreter, "-I", "-B", "-S", str(source_root / BUILDER),
        "--manifest", str(source_root / MANIFEST), "--source-root", str(source_root / SOURCE_ROOT),
        "--compiler", str(compiler), "--linker", str(linker), "--output", str(directory / "native")]


def read_profile(repository, input_path, input_sha256, profile_root, *, profile=PROFILE):
    custody = Custody()
    repository, I, input_pin, bodies, C, G, D, F = bind_inputs(
        repository, input_path, input_sha256, custody, profile)
    output = normalized_root(profile_root)
    raw = custody.read(output / "PROFILE.json", limit=64 << 20)
    report = decode(raw)
    need(report["schema"] == "heptatorch.integrated-operator-profile.build.v1"
         and report["status"] == BUILD_STATUS and report["profile"] == PROFILE
         and report["repository"] == str(repository) and report["profile_root"] == str(output)
         and same(report["input"], input_pin) and same(report["qualification"], QUALIFICATION)
         and report["actual_HIA_compilation"] is True and "error" not in report
         and "retention_error" not in report,
         "complete successful fixed profile build report")
    interpreter = report["interpreter"]
    custody.read(Path(interpreter["path"]), interpreter, 32 << 20)
    retained_root = normalized_root(report["retained_root"])
    need(report["retained_commit"] == I["retained_commit"], "fixed original retained checkout identity")
    SP = I["fixed"]["supervisor"]
    S = load_module(bodies[SP["path"]], repository / SP["path"], "operator_profile_stopped_supervisor")
    driver, source_command = commands(repository, I, input_pin, output, interpreter["path"], retained_root)
    recovery_parent = observed_terminal(custody, S, output / "recovery-parent", driver, 2040)
    source_parent = observed_terminal(custody, S, output / "source-parent", source_command, 600)
    need(same(recovery_parent, report["recovery_parent"])
         and same(source_parent, report["source_parent"]), "both complete stopped original preparation processes")
    recovery = recovery_terminals(repository, I, custody, output, interpreter["path"], retained_root, bodies, S)
    need(same(recovery, report["recovery_terminals"]), "complete original nested recovery processes stopped")
    source = read_source(repository, I, input_pin, custody, output / "source", output / "recovery",
                         bodies, C, G, D, F)
    need(same(source, report["source"]), "whole profile source report rederived without changing old P/Q")
    source_stdout = decode(custody.read(output / "source-parent/runner.stdout", limit=64 << 20))
    need(same(source_stdout, source_command_summary(source)), "complete actual source-child stdout")
    compiler, linker = Path(report["compiler"]["path"]), Path(report["linker"]["path"])
    need(compiler == output / "recovery/recovered/toolchain/stack-module-compiler"
         and linker == output / "recovery/recovered/toolchain/stack-linker-session",
         "exact restored compiler and linker paths")
    custody.read(compiler, C["compiler"], 1 << 20)
    custody.read(linker, C["linker"], 1 << 20)
    need(report["compiler"] == dict(path=str(compiler), **identity(custody.read(compiler)))
         and report["linker"] == dict(path=str(linker), **identity(custody.read(linker))),
         "whole actual toolchain identities")
    source_root = output / "source/source71"
    manifest = decode(custody.read(source_root / MANIFEST, I["source71"][MANIFEST]))
    changed_units = {row["name"] for row in manifest["units"]} - {
        name[:-2] for name in I["unchanged_objects"]}
    need(len(changed_units) == 9 and len(report["cold_builds"]) == 2, "exact53 minus44 and two builds")
    builds = []
    for saved, label in zip(report["cold_builds"], STAGES):
        directory = output / label
        checked = verify_cold(api(), custody, C, source_root, directory / "native",
                              source["value"], changed_units=changed_units)
        argv = builder_argv(interpreter["path"], source_root, compiler, linker, directory)
        terminal = observed_terminal(custody, S, directory / "supervisor", argv, 330)
        row = dict(label=label, source=str(source_root), build_spec=source["value"],
                   complete_build=checked, outer_original_supervisor=terminal)
        need(same(saved, row), "every original build process, stream, object and product rederived")
        builds.append(row)
    images = compare_builds(api(), custody, C, builds)
    need(same(images, report["observed_images"])
         and report["all108_tool_processes_stopped"] is True
         and report["all114_product_instances_read"] is True
         and report["all44_original_objects_exact_each"] is True
         and report["physical_relocations_each"] == 22463
         and report["all57_products_equal"] is True,
         "complete current two-cold result, without numerical promotion")
    read_output_tree(custody, output, report["complete_output_tree"])
    for path, fact in report["complete_input_custody"].items():
        need(fact["path"] == path, "literal original producer custody path")
        custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        need(same(custody.files[path], fact), "all original bound bytes and nine fields unchanged")
    custody.stable()
    result = dict(schema="heptatorch.integrated-operator-profile.readback.v1", status=READ_STATUS,
        profile=PROFILE, repository=str(repository), profile_root=str(output),
        binary=images["cold-a"], client_root=str(output / "source/client14"),
        complete_client14=source["value"]["complete_client14"], source_runtime=EXPECTED_RUNTIME,
        runtime_counts=EXPECTED_COUNTS, units=53, external_calls=22463,
        all44_original_objects_exact_each=True, all108_tool_processes_stopped=True,
        all114_product_instances_read=True, all57_products_equal=True,
        experimental_behavior_changes=I["behavior_changes"], qualification=QUALIFICATION,
        actual_HIA_compilation=True,
        full_report=dict(path=str(output / "PROFILE.json"), **identity(raw), value=report))
    need(same(decode(encode(result)), result), "public reader returns only stable JSON-native values")
    return result


def build_profile(repository, I, input_pin, custody, output, retained_root, bodies, C, G, D, F):
    output, retained_root = normalized_root(output), normalized_root(retained_root)
    need(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
         "original x86-64 toolchain build host")
    need(not output.exists() and retained_root.is_dir() and repository.is_dir(),
         "fresh profile output and real checkout directories")
    for path in (repository, retained_root):
        need(output != path and output not in path.parents and path not in output.parents,
             "profile output outside both source checkouts")
    need(repository != retained_root, "separate original retained checkout")
    output.mkdir(mode=0o700, parents=True)
    report = dict(schema="heptatorch.integrated-operator-profile.build.v1", status="RUNNING",
        profile=PROFILE, repository=str(repository), profile_root=str(output), input=input_pin,
        retained_root=str(retained_root), retained_commit=I["retained_commit"],
        qualification=QUALIFICATION, actual_HIA_compilation=False, cold_builds=[],
        experimental_behavior_changes=I["behavior_changes"])
    try:
        need(custody.read(retained_root / ".git/HEAD", limit=1 << 20)
             == (I["retained_commit"] + "\n").encode(), "exact detached original retained checkout")
        for pin in I["retained_files"]:
            read_fixed(retained_root, custody, pin)
        interpreter = Path(sys.executable).resolve(strict=True)
        report["interpreter"] = dict(path=str(interpreter), **identity(custody.read(interpreter, limit=32 << 20)))
        SP = I["fixed"]["supervisor"]
        S = load_module(bodies[SP["path"]], repository / SP["path"], "operator_profile_original_supervisor")
        recovery = output / "recovery"
        recovery.mkdir(mode=0o700)
        driver, source_command = commands(repository, I, input_pin, output, str(interpreter), retained_root)
        run_process(api(), custody, S, driver, output / "recovery-parent", 2040, repository, {0}, True)
        report["recovery_parent"] = observed_terminal(
            custody, S, output / "recovery-parent", driver, 2040)
        report["recovery_terminals"] = recovery_terminals(
            repository, I, custody, output, str(interpreter), retained_root, bodies, S)
        run_process(api(), custody, S, source_command, output / "source-parent", 600, repository, {0}, True)
        report["source_parent"] = observed_terminal(
            custody, S, output / "source-parent", source_command, 600)
        source = read_source(repository, I, input_pin, custody, output / "source", recovery, bodies, C, G, D, F)
        need(same(decode(custody.read(output / "source-parent/runner.stdout", limit=64 << 20)),
                  source_command_summary(source)), "entire actual source phase stdout")
        report["source"] = source
        source_root = output / "source/source71"
        compiler = output / "recovery/recovered/toolchain/stack-module-compiler"
        linker = output / "recovery/recovered/toolchain/stack-linker-session"
        report["compiler"] = dict(path=str(compiler), **identity(custody.read(compiler, C["compiler"], 1 << 20)))
        report["linker"] = dict(path=str(linker), **identity(custody.read(linker, C["linker"], 1 << 20)))
        manifest = decode(custody.read(source_root / MANIFEST, I["source71"][MANIFEST]))
        changed_units = {row["name"] for row in manifest["units"]} - {
            name[:-2] for name in I["unchanged_objects"]}
        need(len(changed_units) == 9, "all44 exact original objects and nine explicit changed/new units")
        for label in STAGES:
            directory = output / label
            directory.mkdir(mode=0o700)
            argv = builder_argv(str(interpreter), source_root, compiler, linker, directory)
            if report["actual_HIA_compilation"] is False:
                report["actual_HIA_compilation"] = None
            run_process(api(), custody, S, argv, directory / "supervisor", 330, output, {0}, True)
            terminal = observed_terminal(custody, S, directory / "supervisor", argv, 330)
            checked = verify_cold(api(), custody, C, source_root, directory / "native",
                                  source["value"], changed_units=changed_units)
            report["actual_HIA_compilation"] = True
            report["cold_builds"].append(dict(label=label, source=str(source_root),
                build_spec=source["value"], complete_build=checked, outer_original_supervisor=terminal))
        images = compare_builds(api(), custody, C, report["cold_builds"])
        final = read_source(repository, I, input_pin, custody, output / "source", recovery, bodies, C, G, D, F)
        need(same(final, source), "complete source and all inputs remain equal after both fresh cold builds")
        report.update(observed_images=images, all108_tool_processes_stopped=True,
            all114_product_instances_read=True, all57_products_equal=True,
            all44_original_objects_exact_each=True, physical_relocations_each=22463)
        report["complete_output_tree"] = output_tree(custody, output)
        custody.stable()
        report["complete_input_custody"] = copy.deepcopy(custody.files)
        report["status"] = BUILD_STATUS
    except BaseException as error:
        report.update(status="FAIL_COMPLETE_OPERATOR_PROFILE_PRESERVED",
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        try:
            report["complete_output_tree_at_failure"] = output_tree(Custody(), output)
        except BaseException as retention:
            report["retention_error"] = dict(type=type(retention).__name__, message=str(retention))
        put_report(output / "PROFILE.json", report)
        raise
    put_report(output / "PROFILE.json", report)
    return read_profile(repository, input_pin["path"], input_pin["sha256"], output, profile=PROFILE)


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--mode", choices=("build", "read", "source"), default="build")
    for name in ("profile", "repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--retained-root")
    parser.add_argument("--recovery-scope")
    args = parser.parse_args(argv)
    need(__debug__ and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "run the profile CLI under actual CPython3.12 -I -S -B with assertions")
    custody = Custody()
    repository, I, input_pin, bodies, C, G, D, F = bind_inputs(
        args.repository, args.input, args.input_sha256, custody, args.profile)
    need(Path.cwd() == repository, "actual profile CLI checkout working directory")
    output = normalized_root(args.output)
    try:
        if args.mode == "source":
            need(args.recovery_scope is not None and args.retained_root is None,
                 "explicit same-profile original recovery input")
            result = materialize(repository, I, input_pin, custody, output,
                normalized_root(args.recovery_scope), bodies, C, G, D, F)
            summary = source_command_summary(result)
        else:
            need(args.recovery_scope is None, "internal source argument excluded from public build/read")
            if args.mode == "build":
                need(args.retained_root is not None, "fixed detached retained checkout required for build")
                result = build_profile(repository, I, input_pin, custody, output,
                    args.retained_root, bodies, C, G, D, F)
            else:
                need(args.retained_root is None, "read uses original retained root from the complete receipt")
                result = read_profile(repository, input_pin["path"], input_pin["sha256"],
                                      output, profile=args.profile)
            summary = dict(profile=PROFILE, status=result["status"], binary=result["binary"],
                client_root=result["client_root"],
                report={key: result["full_report"][key] for key in ("path", "blob_sha", "bytes", "sha256")},
                qualification=QUALIFICATION)
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
        return 0
    except BaseException as error:
        failure = dict(schema="heptatorch.operator-profile.cli-failure.v1",
            profile=PROFILE, mode=args.mode, status="FAIL_COMPLETE_OPERATOR_PROFILE_PRESERVED",
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            qualification=QUALIFICATION)
        if output.is_dir() and not (output / "CLI-FAILURE.json").exists():
            put_report(output / "CLI-FAILURE.json", failure)
        print(json.dumps(failure, sort_keys=True, allow_nan=False), file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
