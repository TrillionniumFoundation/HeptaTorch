#!/usr/bin/env python3
"""Preserve canonical Bool source and add exact finite metadata Owner preservation."""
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
SOURCE_SCHEMA = "heptatorch.dtype-metadata-readonly-owner.composed-source.v1"
SOURCE_STATUS = "PASS_COMPLETE_CANONICAL_BOOL_AND_DTYPE_METADATA_OWNER_SOURCE_ONLY"
SOURCE_ROOT = "tools/current_runtime/source/"
UNITS = ("scan3920v1_08", "owners")
CURRENT_UNITS = ("scan3920v1_01", "scan3920v1_08", "scan3920v1_13", "owners")
RUNTIME_UNITS = CURRENT_UNITS[:3]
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


PREFIX = "continuation/dtype_metadata_readonly_owner_v1/"
FIXED = {
    "joint_program": {
        "path": "continuation/current_core_joint_repairs_v1/apply_composition.py",
        "blob_sha": "2abed1903a0b09a8a26fc2d48de468f98ddcaa59",
        "bytes": 35440,
        "sha256": "f145ba40d470692e01d306c72e657e31e8ecdc5750f276ce21fd03d985d521e0"
    },
    "joint_input": {
        "path": "continuation/joint_classifier_lazy_parse_v1/integrated-joint-input.json",
        "blob_sha": "5cfc6f2946308c27d4ce9b8bf1675a0bc2c501d5",
        "bytes": 48719,
        "sha256": "455bd9c18e4ef56622a262dc414ec73b556d99ba832b01acc423490e0b675520"
    },
    "controls": {
        "path": "continuation/bool_clone_canonical_successor_v1/source_controls.py",
        "blob_sha": "a2232f5eff92fbde1cce153406a4f619b7b47a3b",
        "bytes": 13846,
        "sha256": "13df1b9c17ec1d34d16e988d7f66357c1056102b73ffd6a9e5862337a88c9a3d"
    },
    "before_function": {
        "path": "continuation/bool_clone_raw_preservation_v1/hia/rankn_clone_common_store.after.hepta",
        "blob_sha": "48114d24925f7e37f9d2e368b69fb2b23deb943f",
        "bytes": 1768,
        "sha256": "58f6eaa14fd585f63aeb3cd8410ff0e058886bfd33b4e0d77b59abdd78903796"
    },
    "after_function": {
        "path": "continuation/bool_clone_canonical_successor_v1/hia/rankn_clone_common_store.after.hepta",
        "blob_sha": "d66f99248e4b7d81b9d591f998e6b1a4f2d4ccb8",
        "bytes": 2064,
        "sha256": "fdb633b91886e38b344bd6dd7b00baadbadd28fdabd7a6cf231f095d73bdbcbd"
    }
}


OWNER_METADATA_FIXED = {
    "parent_program": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/source_controls.py",
        "blob_sha": "75e48f5890c1aaef305bcc7066ee110908b02023",
        "bytes": 29342,
        "sha256": "66b1a7eac501b8d52baada5ae1b60be72782bd0bf941f1044263d90833f78f41"
    },
    "parent_input": {
        "blob_sha": "b677e1a5e58168aa85a9dae9cd704e8b53d22e69",
        "bytes": 10741,
        "path": "continuation/truth_owner_readonly_successor_v1/input.json",
        "sha256": "6ac834948767e1a52d55dbaa224e162650781693432326fcc027984bfa3c710d"
    },
    "parent_model": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/classifier_model.py",
        "blob_sha": "68829eda5ae7453806c2ebe8b0a967fde641b8de",
        "bytes": 53914,
        "sha256": "c4bb7cc733a29a4ad647ddf4532d52f898ffc7bb75cebdcf38c6754d2ceff244"
    },
    "parent_derivation": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/complete-derivation.json",
        "blob_sha": "1cc442150d0831e6f5e4a7978df6d8bb3bff1e22",
        "bytes": 342309,
        "sha256": "4d26edf37e7f6745a8c1ed284ad44328a57ad50b98b17a7f78179e9585a485f5"
    },
    "parent_cases": {
        "blob_sha": "b3b00ac5bd5716d8d3cc4c441579ea6a2dcd8da2",
        "bytes": 39409,
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/source-cases.json",
        "sha256": "3f8bae19686d939f130c59978fdf05e52cb548a687548b57837be33c66e9826e"
    },
    "before_owner": {
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/owners.hepta",
        "blob_sha": "d25fde68d8d5c01fb1019b4b9042060949205eb0",
        "bytes": 46466,
        "sha256": "0b28eabfd3b52b4c7f02ef443168cabaadf10fa69c6605ccbc634f17dfad0f02"
    },
    "before_builder": {
        "blob_sha": "57194361a6e4bdcf9c4c812d097b9f90e5559041",
        "bytes": 18797,
        "path": "continuation/i64_heaviside_v1/native-workflow-v1/owner147/build.py",
        "sha256": "94a4608e8711828249980f4605305dbf8ee4e10bd3cad9185ecff39c58184bfb"
    },
    "before_manifest": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/before-owner147/manifest.json",
        "blob_sha": "7a7a31f5a369fa04b3416b0f25ee1981c9071087",
        "bytes": 10052,
        "sha256": "f39afcefa61d29447fadd7fab626ad8e4ef9ac9850b98367d1033baf5edee4d6"
    },
    "after_owner": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/after/owners.hepta",
        "blob_sha": "4d470df15d2276783455ff8dea48e2d51d3073fd",
        "bytes": 49807,
        "sha256": "292ffed9d814c28608c994e2be456cc9b883014fc21b18f2055f23c35dfd6c81"
    },
    "after_builder": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/after/build.py",
        "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a",
        "bytes": 18797,
        "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"
    },
    "after_manifest": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/after/manifest.json",
        "blob_sha": "729e91f977339abbe51072a77d8e5cb2be2747ba",
        "bytes": 10052,
        "sha256": "712a11212ebb981cd0221d19cbe21128badcaf7e4ef6baffa7bdae2143f3d28a"
    },
    "canonical_program": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/canonical/apply_repair.py",
        "blob_sha": "cbfaf1736fa5884496ecd040afa715ce31842faa",
        "bytes": 31493,
        "sha256": "12b5ea34e48d79c54d3bfae795af43ba5db0512f43457865aca63e2b18cf6fbc"
    },
    "canonical_input": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/canonical/input.json",
        "blob_sha": "91a38a2afc5c217c5ae3c6c74000a6ea0f905638",
        "bytes": 40834,
        "sha256": "d94b4660c8972bb8f74cdb4404c6f95b4c2530cce0d27e60e4a6de25a8688236"
    },
    "derivation": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/complete-derivation.json",
        "blob_sha": "e04d05c8517105d54a030d4cda9cc73b915b9fd6",
        "bytes": 798704,
        "sha256": "b3bab05705fb509430d8ad9c33a97b64612d195008c0febf0b85000b0acd99e9"
    },
    "cases": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/source-cases.json",
        "blob_sha": "f730b99eb1537a511fc6a4d6365ecc2f3366f9b0",
        "bytes": 118463,
        "sha256": "50a4534fc624496d5d8b597fd0da2a40ef308f31a13144085cf393041100998f"
    }
}
OWNER_METADATA_CONTROLS = {
    "path": "continuation/dtype_metadata_readonly_owner_v1/source_controls.py",
    "blob_sha": "32f56e85d53691de1e92727be35ae861c9ab7d6a",
    "bytes": 17757,
    "sha256": "9f7b7920ba1117c27e0488c9474e91ad084e3a3f16083d794f01458bda9df1a7"
}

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



def bind_input(repository, input_path, input_sha256, program_role, custody, caller_file):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "actual isolated CPython3.12 -I -B -S")
    repository, input_path = Path(repository).absolute(), Path(input_path).absolute()
    no_links(repository)
    need(repository.resolve(strict=True) == repository and Path.cwd() == repository
         and input_path == repository / PREFIX / "input.json", "exact canonical checkout/input")
    body = custody.read(input_path, limit=1 << 20)
    need(identity(body)["sha256"] == input_sha256, "complete caller-bound canonical input")
    I = decode(body)
    need(I["schema"] == "heptatorch.dtype-metadata-readonly-owner.composed-input.v1"
         and same(I["authority"], AUTHORITY)
         and same(I["fixed"], FIXED)
         and same(I["owner_metadata"], OWNER_METADATA_FIXED)
         and same(I["programs"]["metadata_source_controls"], OWNER_METADATA_CONTROLS)
         and same(I["changed_owner_units"], list(UNITS))
         and same(I["preserved_joint_owner_units"], list(CURRENT_UNITS))
         and I["actual_HIA_qualification"] is False
         and I["historical_diagnostic_qualification_transferred"] is False,
         "fixed canonical Bool correction and bounded metadata Owner successor")
    own = I["programs"][program_role]
    need(relative(repository, own["path"]) == Path(caller_file).absolute(),
         "fixed entire canonical entry program")
    custody.read(Path(caller_file).absolute(), own, 1 << 20)
    paths = {}
    for pin in I["fixed_dependencies"]:
        need(pin["path"] not in paths, "one source identity per path")
        paths[pin["path"]] = pin
        custody.read(relative(repository, pin["path"]), pin, 1 << 20)
    need(list(paths) == sorted(paths), "complete fixed dependency order")
    return repository, I


def joint_context(repository, I, custody):
    pin = FIXED["joint_program"]
    J = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                    relative(repository, pin["path"]), "canonical_exact_prior_joint")
    pin = FIXED["joint_input"]
    root, JI = J.bind_input(repository, relative(repository, pin["path"]), pin["sha256"],
                            "apply", custody, relative(repository, FIXED["joint_program"]["path"]))
    need(root == repository and same(JI["original_contract"], I["original_contract"])
         and same(JI["original_source_proof"], I["original_source_proof"])
         and same(JI["original_counts"], I["original_counts"]),
         "unchanged complete joint ancestry and original toolchain contract")
    return J, JI


def calculate(repository, I, parent_source, parent_client, custody):
    J, JI = joint_context(repository, I, custody)
    C, original, client, prior, prior_routes, old_summary, ancestry = J.calculate(
        repository, JI, parent_source, parent_client, custody)
    need(len(original) == len(prior) == 70 and len(client) == 14
         and same({name: identity(body) for name, body in client.items()}, JI["expected_client14"]),
         "whole original70, current composed70, and current derived14")
    before_pin, after_pin = FIXED["before_function"], FIXED["after_function"]
    before = custody.read(relative(repository, before_pin["path"]), before_pin, 1 << 20)
    after = custody.read(relative(repository, after_pin["path"]), after_pin, 1 << 20)
    route = I["whole_function_route"]
    need(route["name"] == "rankn_clone_common_store"
         and route["owner_unit"] == "scan3920v1_08"
         and same(route["before"], before_pin) and same(route["after"], after_pin),
         "one exact raw-to-original-canonical complete function route")
    rebuilt = before
    for edit in route["edits"]:
        old, new = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(type(edit["count"]) is int and edit["count"] == 1 and rebuilt.count(old) == 1,
             "one complete inverse of the incorrect normalization deletion")
        rebuilt = rebuilt.replace(old, new)
    need(rebuilt == after and before != after, "whole canonical function restored exactly")
    inverse_function = after
    for edit in reversed(route["edits"]):
        old, new = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(inverse_function.count(new) == 1, "unique complete inverse function block")
        inverse_function = inverse_function.replace(new, old)
    need(inverse_function == before, "complete function bidirectional derivation")
    builder = load_module(prior[BUILDER], relative(parent_source, BUILDER), "canonical_current_owner_builder")
    need(same(builder.LIMITS, C["limits"]) and len(builder.LIMITS) == 14,
         "all original builder limits retained")
    prior_parsed = builder.parse_source(prior[RUNTIME])
    original_parsed = builder.parse_source(original[RUNTIME])
    need(prior_parsed["definitions"][route["name"]] == before
         and original_parsed["definitions"][route["name"]] == after,
         "wrong current raw function and exact original canonical function")
    changed = dict(prior)
    unit_path = SOURCE_ROOT + "units/scan3920v1_08.hepta"
    for name in (RUNTIME, unit_path):
        need(changed[name].count(before) == 1, "one complete current replacement site")
        changed[name] = changed[name].replace(before, after)
        need(changed[name].count(after) == 1 and changed[name].replace(after, before) == prior[name],
             "entire current aggregate/unit exact inverse")
    after_parsed = builder.parse_source(changed[RUNTIME])
    differences = [name for name in prior_parsed["definitions"]
                   if prior_parsed["definitions"][name] != after_parsed["definitions"].get(name)]
    need(differences == [route["name"]]
         and list(prior_parsed["definitions"]) == list(after_parsed["definitions"])
         and prior_parsed["signatures"] == after_parsed["signatures"]
         and prior_parsed["calls"] == after_parsed["calls"],
         "only one of4211 bodies changes; every ABI/call and the other4210 bodies remain exact")
    for key, delta in (("functions", 0), ("blocks", 0), ("instructions", 6)):
        need(after_parsed[key] == prior_parsed[key] + delta
             and after_parsed[key] == I["corrected_runtime_counts"][key],
             "exact canonical aggregate population; six original instructions restored")
    need(same(identity(changed[RUNTIME]), I["expected_corrected_runtime"])
         and same(identity(changed[unit_path]), I["expected_corrected_unit"]),
         "complete predetermined corrected aggregate and owner unit")
    for name in (unit_path,):
        before_unit = builder.parse_source(prior[name], unit=True)
        after_unit = builder.parse_source(changed[name], unit=True)
        need(before_unit["imports"] == after_unit["imports"]
             and before_unit["exports"] == after_unit["exports"]
             and before_unit["signatures"] == after_unit["signatures"]
             and before_unit["calls"] == after_unit["calls"]
             and list(before_unit["definitions"]) == list(after_unit["definitions"]),
             "all original unit imports/exports/calls/declaration order retained")
    old_manifest = decode(prior[MANIFEST])
    manifest = copy.deepcopy(old_manifest)
    manifest["name"] += "-canonical-bool-clone-v1"
    manifest["runtime"] = dict(path="runtime.hepta", sha256=identity(changed[RUNTIME])["sha256"],
                               **{key: after_parsed[key] for key in ("functions", "blocks", "instructions")})
    matching = [entry for entry in manifest["units"] if entry["name"] == "scan3920v1_08"]
    need(len(matching) == 1 and "expected_object_sha256" not in matching[0]
         and "expected_native_sha256" not in manifest, "no obsolete compiled expectation transferred")
    matching[0]["sha256"] = identity(changed[unit_path])["sha256"]
    changed[MANIFEST] = encode(manifest)
    need(same(identity(changed[MANIFEST]), I["expected_corrected_manifest"]),
         "complete predetermined corrected manifest")
    restored = copy.deepcopy(manifest)
    restored["name"], restored["runtime"] = old_manifest["name"], old_manifest["runtime"]
    for current, previous in zip(restored["units"], old_manifest["units"]):
        if current["name"] == "scan3920v1_08":
            current["sha256"] = previous["sha256"]
    need(encode(restored) == prior[MANIFEST], "complete manifest inverse; every other field retained")
    changed_paths = sorted(name for name in prior if prior[name] != changed[name])
    need(changed_paths == sorted((RUNTIME, MANIFEST, unit_path))
         and same(changed_paths, sorted((RUNTIME, MANIFEST, unit_path)))
         and prior[OWNER] == changed[OWNER] and prior[BUILDER] == changed[BUILDER],
         "only three files change; full Owner, builder and the other67 files remain exact")
    need(after_parsed["functions"] == 4211
         and sum(original_parsed["definitions"][name] != after_parsed["definitions"][name]
                 for name in original_parsed["definitions"]) == 6,
         "the other six current aggregate repairs remain; original clone is restored")
    custody.stable()
    canonical = dict(changed)
    need(same(I["owner_metadata"], OWNER_METADATA_FIXED), "complete fixed metadata successor")
    metadata = I["owner_metadata"]
    for name, role in ((OWNER, "after_owner"), (BUILDER, "after_builder"), (MANIFEST, "after_manifest")):
        pin = metadata[role]
        changed[name] = custody.read(relative(repository, pin["path"]), pin, 1 << 20)
    need(canonical[RUNTIME] == changed[RUNTIME]
         and same(identity(changed[RUNTIME]), I["expected_corrected_runtime"])
         and sorted(name for name in canonical if canonical[name] != changed[name])
             == sorted((OWNER, BUILDER, MANIFEST)),
         "Owner support changes only; full canonical91b7 runtime preserved")
    need(sorted(name for name in prior if prior[name] != changed[name]) == I["changed_source_files"]
         and len(I["changed_source_files"]) == 5,
         "five exact final source files relative to the current raw baseline")
    manifest = decode(changed[MANIFEST])
    canonical_manifest = decode(canonical[MANIFEST])
    owner_entries = [row for row in manifest["units"] if row["name"] == "owners"]
    old_owner_entries = [row for row in canonical_manifest["units"] if row["name"] == "owners"]
    need(len(owner_entries) == len(old_owner_entries) == 1
         and owner_entries[0]["sha256"] == identity(changed[OWNER])["sha256"],
         "exact final Owner manifest binding")
    reverse_manifest = copy.deepcopy(manifest)
    next(row for row in reverse_manifest["units"] if row["name"] == "owners")["sha256"] = old_owner_entries[0]["sha256"]
    need(encode(reverse_manifest) == canonical[MANIFEST], "whole canonical manifest inverse")
    metadata_builder = load_module(changed[BUILDER], relative(parent_source, BUILDER),
                                   "exact_metadata_owner_builder")
    need(same(metadata_builder.LIMITS, builder.LIMITS) and len(metadata_builder.LIMITS) == 14,
         "all fourteen original compiler and linker limits retained")
    custody.stable()
    return dict(contract=C, original=original, client=client, prior=prior, candidate=changed,
                canonical=canonical, route=route, original_summary=old_summary,
                prior_routes=prior_routes, prior_ancestry=ancestry, joint=J, joint_input=JI)


def verify_calculation(repository, I, parent_source, parent_client, candidate, client14, custody, calculation):
    C, original, client, prior, expected = (calculation[key] for key in
        ("contract", "original", "client", "prior", "candidate"))
    J, JI = calculation["joint"], calculation["joint_input"]
    baseline = candidate.parent / "prior-composed"
    actual_prior = whole_tree(custody, baseline, {name: identity(body) for name, body in prior.items()})
    actual = whole_tree(custody, candidate, {name: identity(body) for name, body in expected.items()})
    actual_client = whole_tree(custody, client14, JI["expected_client14"])
    need(actual_prior == prior and actual == expected and actual_client == client,
         "entire emitted current raw70/corrected70 and unchanged current14")
    builder = load_module(actual[BUILDER], relative(candidate, BUILDER), "canonical_full_candidate_builder")
    runtime, units, summary = builder.check_sources(decode(actual[MANIFEST]),
        relative(candidate, SOURCE_ROOT.rstrip("/")), lambda path, expected=None: custody.read(
            path, None if expected is None else dict(bytes=path.stat().st_size, sha256=expected)))
    old_summary = calculation["original_summary"]
    need(runtime == actual[RUNTIME] and summary["functions"] == 4211 and summary["units_planned"] == 52
         and summary["global_exports"] == old_summary["global_exports"]
         and summary["module_dependencies"] == old_summary["module_dependencies"]
         and summary["complete_core_bodies_matched"] == 4211
         and same(builder.LIMITS, C["limits"]), "all52 complete units/4211 owners/14 original limits")
    actual_owners = {name: entry["name"] for entry, _, unit in units
                     if entry["name"] not in builder.SUPPORT for name in unit["definitions"]}
    pin = I["original_source_proof"]
    proof = decode(custody.read(relative(repository, pin["path"]), pin, 1 << 20))
    need(same(actual_owners, proof["ownership"])
         and JI["composed_external_call_sites"] == 22177
         and external_calls(builder, units) == 22179,
         "all4211 original function owners and exactly two new imported getr callsites")
    parsed = builder.parse_source(runtime)
    prior_parsed = builder.parse_source(prior[RUNTIME])
    original_parsed = builder.parse_source(original[RUNTIME])
    packages = J.package_inputs(repository, JI, custody)
    original_client = whole_tree(custody, parent_client, C["after_client14"])
    repeated_client, client_routes = packages["i64"]["module"].derive_client(
        repository, packages["i64"]["input"], original_client, custody)
    need(repeated_client == client, "complete original14-to-current14 derivation and original396 controls")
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
    pin = I["programs"]["source_controls"]
    clone = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                        relative(repository, pin["path"]), "canonical_bool_clone_SOURCE")
    controls["bool_clone"] = clone.verify_clone_functions(prior_parsed["definitions"], parsed["definitions"])
    need(controls["bool_clone"]["status"] == "PASS_COMPLETE_CANONICAL_BOOL_CLONE_STORE_SOURCE_CONTROLS"
         and controls["bool_clone"]["observation_total"] == 304
         and controls["bool_clone"]["changed_boolean_bytes"] == 254
         and controls["bool_clone"]["all_five_mutations_rejected"] is True
         and controls["bool_clone"]["actual_HIA_execution"] is False,
         "all304 restored canonical Bool source observations and all5 targeted mutations")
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
    pin = I["programs"]["metadata_source_controls"]
    need(same(pin, OWNER_METADATA_CONTROLS), "exact complete metadata SOURCE program")
    owner = load_module(custody.read(relative(repository, pin["path"]), pin, 1 << 20),
                        relative(repository, pin["path"]), "dtype_metadata_owner_SOURCE")
    context = types.SimpleNamespace(need=need, same=same, decode=decode, encode=encode,
                                    identity=identity, relative=relative, load_module=load_module)
    controls["readonly_owner"] = owner.verify_owner_metadata(
        context, dict(fixed=I["owner_metadata"]), repository, custody,
        original, calculation["canonical"], actual, builder)
    need(controls["readonly_owner"]["schema"] == "heptatorch.dtype-metadata-readonly-owner.source-controls.v1"
         and controls["readonly_owner"]["status"] == "PASS_COMPLETE_DTYPE_METADATA_OWNER_SOURCE_ONLY"
         and controls["readonly_owner"]["classifier_execution_total"] == 1438
         and controls["readonly_owner"]["complete_historical_owner147"]["complete_original400"]["source_control_total"] == 400
         and len(controls["readonly_owner"]["complete_current254"]) == 254
         and len(controls["readonly_owner"]["complete_successor153"]) == 153
         and len(controls["readonly_owner"]["complete_new293"]) == 293
         and len(controls["readonly_owner"]["complete_new_mutation_refusals"]) == 21,
         "all historical400/153/11 and every new exact source check execute unchanged")

    unit_facts = {}
    for entry, body, unit in units:
        name = entry["name"]
        unit_facts[name] = dict(identity=identity(body), functions=unit["functions"],
            blocks=unit["blocks"], instructions=unit["instructions"], imports=sorted(unit["imports"]),
            exports=unit["exports"], external_call_sites=external_calls(builder, [(entry, body, unit)]),
            original_source_unchanged=body == original[SOURCE_ROOT + "units/" + name + ".hepta"],
            prior_composed_source_unchanged=body == prior[SOURCE_ROOT + "units/" + name + ".hepta"])
    need(len(unit_facts) == 52
         and sum(row["original_source_unchanged"] for row in unit_facts.values()) == 48
         and sum(row["prior_composed_source_unchanged"] for row in unit_facts.values()) == 50,
         "exact48 original unchanged units and50 current-baseline unchanged units")
    custody.stable()
    return dict(schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
        parent_source=str(parent_source), parent_client14=str(parent_client),
        baseline_source=str(baseline), candidate=str(candidate), client14=str(client14),
        routes=[calculation["route"]], prior_joint_routes=calculation["prior_routes"],
        before_source70={name: identity(body) for name, body in prior.items()},
        after_source70={name: identity(body) for name, body in actual.items()},
        after_client14={name: identity(body) for name, body in actual_client.items()},
        original_client14={name: identity(body) for name, body in original_client.items()},
        complete_client_routes=client_routes, original_counts=C["counts"], summary=summary,
        all14_limits=C["limits"], complete52_unit_facts=unit_facts,
        prior_runtime_counts=JI["composed_runtime_counts"],
        corrected_runtime_counts=I["corrected_runtime_counts"], external_source_call_sites=22179,
        changed_source_files=I["changed_source_files"], changed_owner_units=list(UNITS),
        preserved_joint_owner_units=list(CURRENT_UNITS), unchanged_functions=4210,
        added_functions=0, added_calls=2, aggregate_added_calls=0, instruction_delta=6, blocks_delta=0,
        support_instruction_delta_from_d25=34, support_instruction_delta_from_current902=56,
        unchanged_source_files=65, unchanged_object_source_units=50,
        original_function_ownership=actual_owners,
        complete_prior_joint_calculation=calculation["prior_ancestry"],
        complete_original_SOURCE_controls=controls, complete_original_native_case_rosters=cases,
        finite_SOURCE_controls=controls["bool_clone"],
        whole_aggregate_unit_and_manifest_inverse=True,
        all_original_source70_and_client14_read=True, prior_composed_source70_preserved=True,
        unchanged_current_client14=True, public_clone_route_changed=False,
        original_canonical_store_restored=True, historical_raw_candidate_was_incorrect=True,
        complete_canonical_source70={name: identity(body) for name, body in calculation["canonical"].items()},
        complete_metadata_owner_package=I["owner_metadata"],
        full_canonical91b7_runtime_preserved=True, metadata_owner_scope_expanded_only_as_declared=True,
        historical_diagnostic_qualification_transferred=False,
        original_source_clone_defect_not_claimed=True,
        actual_CPython_source_execution=True, actual_HIA_compilation=False,
        actual_HIA_execution=False, actual_Torch_execution=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)


def verify_candidate(repository, I, parent_source, parent_client, candidate, client14, custody):
    calculated = calculate(repository, I, parent_source, parent_client, custody)
    return verify_calculation(repository, I, parent_source, parent_client,
                              candidate, client14, custody, calculated)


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


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "source", "client", "output"):
        ap.add_argument("--" + name, required=True)
    a = ap.parse_args()
    custody = Custody()
    repository, I = bind_input(a.repository, a.input, a.input_sha256, "apply", custody, __file__)
    parent_source, parent_client = Path(a.source).absolute(), Path(a.client).absolute()
    output = Path(a.output).absolute()
    no_links(output.parent)
    need(not output.exists() and not output.is_symlink(), "fresh correction output")
    for root in (repository, parent_source, parent_client):
        need(output != root and output not in root.parents and root not in output.parents,
             "separate source and output roots")
    calculated = calculate(repository, I, parent_source, parent_client, custody)
    output.mkdir(mode=0o700, parents=True)
    candidate, baseline, client14 = output / "candidate", output / "prior-composed", output / "client14"
    for destination, key in ((baseline, "prior"), (candidate, "candidate"), (client14, "client")):
        for name, body in calculated[key].items():
            put(relative(destination, name), body)
    report = verify_calculation(repository, I, parent_source, parent_client,
                                candidate, client14, custody, calculated)
    custody.stable()
    report["complete_input_custody"] = custody.files
    report["all_input_bytes_and_nine_fields_unchanged"] = True
    pin = put_complete_report(output / "REPORT.json", encode(report))
    print(json.dumps(dict(status=report["status"], report=pin, authority=AUTHORITY),
                     sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
