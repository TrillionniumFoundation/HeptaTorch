#!/usr/bin/env python3
"""Read the complete physical SOURCE domain and derive original-object gates.

This module does not build or inspect objects. It is a supplement to the
caller's complete parent SOURCE read, not a replacement for that read.
"""
import hashlib
import json
import os
import re
import stat
from pathlib import Path

CONTRACT = {
    "path": "continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json",
    "blob_sha": "8adae94bd83449453d4b1a5d626de087443f9568",
    "bytes": 70548,
    "sha256": "fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"
}
INPUT_SCHEMA = "heptatorch.original-object-domain.input.v1"
REPORT_SCHEMA = "heptatorch.original-object-domain.admission.v1"
SOURCE_ROOT = "tools/current_runtime/source"
UNIT_PREFIX = SOURCE_ROOT + "/units/"
MANIFEST = SOURCE_ROOT + "/manifest.json"
RUNTIME = SOURCE_ROOT + "/runtime.hepta"
IDENTITY_KEYS = ("blob_sha", "bytes", "sha256")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def identity(raw):
    require(type(raw) is bytes, "complete raw bytes")
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            require(key not in out, "duplicate JSON key")
            out[key] = value
        return out
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(
                          AssertionError("non-finite JSON value")))


def id2(value):
    require(type(value) is dict and type(value.get("bytes")) is int
            and value["bytes"] >= 0
            and type(value.get("sha256")) is str
            and re.fullmatch(r"[0-9a-f]{64}", value["sha256"]) is not None,
            "complete length and SHA256 identity")
    return {"bytes": value["bytes"], "sha256": value["sha256"]}


def pin3(value):
    result = id2(value)
    require(type(value.get("blob_sha")) is str
            and re.fullmatch(r"[0-9a-f]{40}", value["blob_sha"]) is not None,
            "complete Git blob identity")
    return {"blob_sha": value["blob_sha"], **result}


def relative(value):
    require(type(value) is str and value and "\\" not in value
            and not value.startswith("/") and value == Path(value).as_posix()
            and all(part not in ("", ".", "..") for part in value.split("/")),
            "exact repository-relative path")
    return value


def source_roster(source82, manifest):
    require(type(source82) is dict and len(source82) == 82,
            "entire fixed82 SOURCE identity table")
    for path, pin in source82.items():
        relative(path)
        require(type(pin) is dict and set(pin) == set(IDENTITY_KEYS)
                and pin3(pin) == pin, "every SOURCE entry retains all three identities")
    require(type(manifest) is dict
            and set(manifest) == {"name", "schema", "runtime", "units"}
            and manifest["schema"] == "heptatorch.complete-runtime-source.v1"
            and type(manifest["name"]) is str and manifest["name"]
            and type(manifest["units"]) is list and len(manifest["units"]) == 64,
            "complete current64 manifest")
    runtime = manifest["runtime"]
    require(type(runtime) is dict
            and set(runtime) == {"blocks", "functions", "instructions", "path", "sha256"}
            and runtime["path"] == "runtime.hepta"
            and runtime["sha256"] == source82[RUNTIME]["sha256"]
            and all(type(runtime[key]) is int and runtime[key] > 0
                    for key in ("functions", "blocks", "instructions")),
            "manifest binds the complete aggregate identity and declared counts")
    rows, names, paths = [], set(), set()
    for unit in manifest["units"]:
        require(type(unit) is dict and set(unit) == {"name", "path", "sha256"},
                "entire manifest unit record")
        name = unit["name"]
        require(type(name) is str
                and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) is not None
                and name not in names and unit["path"] == "units/" + name + ".hepta",
                "unique original unit naming and exact physical source path")
        path = SOURCE_ROOT + "/" + relative(unit["path"])
        require(path in source82 and path not in paths
                and source82[path]["sha256"] == unit["sha256"],
                "every manifest unit matches its complete SOURCE identity")
        names.add(name)
        paths.add(path)
        rows.append({"name": name, "source_path": path, "source": source82[path]})
    require(paths == {path for path in source82 if path.startswith(UNIT_PREFIX)},
            "all and only64 complete unit files belong to the manifest")
    return rows


def original_roster(contract):
    require(type(contract) is dict
            and contract["build_counts"] == {
                "complete_core_bodies_matched": 4211,
                "functions": 4211, "units_planned": 52},
            "original4211 function and52 unit contract remains fixed")
    source70, products = contract["after_source70"], contract["products"]
    require(type(source70) is dict and len(source70) == 70
            and type(products) is dict and len(products) == 56,
            "complete original70 SOURCE and56 product tables")
    for table in (source70, products):
        for path, pin in table.items():
            relative(path)
            require(type(pin) is dict and set(pin) == {"bytes", "sha256"}
                    and id2(pin) == pin, "every original identity is retained")
    units = {}
    for path, pin in source70.items():
        if not path.startswith(UNIT_PREFIX):
            continue
        name = path[len(UNIT_PREFIX):]
        require(name.endswith(".hepta") and "/" not in name,
                "complete original physical unit path")
        name = name[:-6]
        require(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) is not None
                and name not in units, "unique original source unit")
        units[name] = {"source_path": path, "source": pin,
                       "object": products[name + ".o"]}
    require(len(units) == 52
            and set(products) == {name + ".o" for name in units}
                | {"heptatorch", "link.request.bin", "manifest.json", "runtime.hepta"},
            "all52 original objects correspond bijectively to all52 original units")
    require(type(contract["limits"]) is dict and len(contract["limits"]) == 14
            and contract["limits"]["objects"] == 64,
            "all14 original limits and64 object bound")
    for role in ("compiler", "linker"):
        require(set(contract[role]) == {"bytes", "sha256"}
                and id2(contract[role]) == contract[role],
                "complete original tool identity")
    return units


def derive_domain(contract, source82, manifest):
    """Derive expectations only; this function itself does not read physical files."""
    original = original_roster(contract)
    rows = source_roster(source82, manifest)
    names = {row["name"] for row in rows}
    require(set(original) <= names,
            "no original source unit or original-object gate may be omitted")
    require({path for path in source82 if not path.startswith(UNIT_PREFIX)}
            == {path for path in contract["after_source70"]
                if not path.startswith(UNIT_PREFIX)},
            "exact original18 non-unit SOURCE paths are preserved")
    unchanged, changed, added = {}, {}, {}
    for row in rows:
        name, path, current = row["name"], row["source_path"], row["source"]
        if name not in original:
            added[name] = {"source_path": path, "source": current,
                           "original_object_expectation": None}
            continue
        prior = original[name]
        require(path == prior["source_path"], "original unit keeps its exact source path")
        if id2(current) == prior["source"]:
            unchanged[name] = {"source_path": path, "source": current,
                               "object": prior["object"]}
        else:
            changed[name] = {
                "source_path": path, "source": current,
                "original_source": prior["source"],
                "historical_original_object": prior["object"],
                "original_object_expectation": None}
    require(set(unchanged).isdisjoint(changed)
            and set(unchanged) | set(changed) == set(original)
            and set(added) == names - set(original)
            and set(unchanged) | set(changed) | set(added) == names,
            "disjoint exhaustive original-unchanged/original-changed/new domain")
    changed_units = [row["name"] for row in rows if row["name"] not in unchanged]
    require(len(unchanged) + len(changed_units) == 64
            and len(changed) + len(added) == len(changed_units)
            and len(unchanged) + len(changed) == 52,
            "all original gates survive the exhaustive current64 partition")
    return {
        "manifest_unit_order": [row["name"] for row in rows],
        "all_original_source52": original,
        "unchanged_original_objects": unchanged,
        "changed_original_units": changed, "new_units": added,
        "original_object_names": [row["name"] for row in rows if row["name"] in unchanged],
        "changed_units": changed_units,
        "counts": {
            "original_units": 52, "current_units": 64,
            "unchanged_original_objects": len(unchanged),
            "changed_original_units": len(changed),
            "new_units": len(added),
            "without_original_object_equality": len(changed_units),
            "omitted_original_units": 0},
        "all_eligible_original_object_gates_retained": True,
        "original_compiler": contract["compiler"], "original_linker": contract["linker"],
        "original14_limits": contract["limits"],
        "new_object_sizes_inferred": False, "native_image_size_inferred": False,
        "compiled_objects_observed": False, "qualification_transferred": False}


def regular_tree(root):
    require(root.is_dir() and not root.is_symlink(), "physical SOURCE directory")
    found = set()
    for base, directories, files in os.walk(root, followlinks=False):
        for name in directories:
            path = Path(base) / name
            require(not path.is_symlink() and path.is_dir(), "physical SOURCE subdirectory")
        for name in files:
            path = Path(base) / name
            require(not path.is_symlink() and stat.S_ISREG(path.lstat().st_mode),
                    "regular physical SOURCE file")
            found.add(path.relative_to(root).as_posix())
    return found


def read_fixed(custody, root, pin):
    path = root / relative(pin["path"])
    raw = custody.read(path, pin3(pin))
    require(identity(raw) == pin3(pin), "complete fixed file all-three-identity read")
    return raw


def admit_original_object_domain(custody, repository, candidate, input_path, input_sha256):
    """Read all82 physical files with the existing caller's custody, then derive.

    The caller must first finish its unchanged complete SOURCE parent read.
    The caller must retain this whole result before either cold build starts.
    It must also retain the original65-process/68-product,14-limit,tool,
    physical relocation,stack and both-cold equality checks.
    """
    require(not Path(repository).is_symlink() and not Path(candidate).is_symlink()
            and not Path(input_path).is_symlink(), "explicit real roots and input")
    repository, candidate = Path(repository).resolve(), Path(candidate).resolve()
    input_path = Path(input_path).resolve()
    require(repository.is_dir() and candidate.is_dir()
            and input_path.is_file() and input_path.is_relative_to(repository)
            and candidate != repository,
            "complete current checkout, distinct physical candidate and fixed input")
    require(type(input_sha256) is str
            and re.fullmatch(r"[0-9a-f]{64}", input_sha256) is not None,
            "externally fixed complete input SHA256")
    input_raw = custody.read(input_path)
    require(identity(input_raw)["sha256"] == input_sha256,
            "complete fixed original-object-domain input")
    spec = decode(input_raw)
    require(type(spec) is dict and set(spec) == {
                "schema", "program", "original_contract", "source_input",
                "source_derivation", "source_ready", "source82",
                "manifest_runtime", "original14_limits", "qualification_transferred"}
            and spec["schema"] == INPUT_SCHEMA
            and spec["original_contract"] == CONTRACT
            and spec["qualification_transferred"] is False,
            "exact explicit candidate authority contract")
    program_raw = read_fixed(custody, repository, spec["program"])
    require(Path(__file__).resolve() == repository / spec["program"]["path"]
            and identity(program_raw) == pin3(spec["program"]),
            "actual helper is the complete fixed helper")
    contract_raw = read_fixed(custody, repository, CONTRACT)
    contract = decode(contract_raw)
    authority_raw = {
        role: read_fixed(custody, repository, spec[role])
        for role in ("source_input", "source_derivation", "source_ready")}
    authority = {role: decode(raw) for role, raw in authority_raw.items()}
    require(authority["source_input"]["source82"] == spec["source82"]
            and authority["source_input"]["derivation"] == spec["source_derivation"]
            and authority["source_derivation"]["source82_after"] == spec["source82"],
            "entire candidate82 table is bound to the fixed producer input and derivation")
    require(authority["source_ready"]["input"] == spec["source_input"]
            and authority["source_ready"]["derivation"] == spec["source_derivation"]
            and authority["source_ready"]["program"] == authority["source_input"]["program"]
            and authority["source_derivation"]["program"] == authority["source_input"]["program"],
            "the complete READY, input and derivation name the same producer")
    require(authority["source_input"]["source_runtime"] == spec["source82"][RUNTIME]
            == authority["source_derivation"]["after_runtime"]
            == authority["source_ready"]["after_runtime"],
            "complete candidate aggregate identity agrees across all authority files")
    require(authority["source_input"]["original14_limits"] == spec["original14_limits"]
            == authority["source_derivation"]["original14_limits"]
            == authority["source_ready"]["original14_limits"] == contract["limits"]
            and authority["source_input"]["qualification_transferred"] is False,
            "all14 limits and qualification boundary remain original")
    require(regular_tree(candidate) == set(spec["source82"]),
            "entire physical file set equals the fixed82-file table")
    observed, manifest_raw = {}, None
    for relative_path, expected in sorted(spec["source82"].items()):
        relative(relative_path)
        require(set(expected) == set(IDENTITY_KEYS),
                "no identity field of any candidate SOURCE file is dropped")
        raw = custody.read(candidate / relative_path, pin3(expected))
        actual = identity(raw)
        require(actual == expected, "complete actual SOURCE bytes match every fixed identity")
        observed[relative_path] = actual
        if relative_path == MANIFEST:
            manifest_raw = raw
    require(manifest_raw is not None and observed == spec["source82"],
            "all82 complete files, including all64 physical units and the manifest, were read")
    manifest = decode(manifest_raw)
    require(manifest["runtime"] == spec["manifest_runtime"],
            "exact candidate manifest runtime record")
    domain = derive_domain(contract, observed, manifest)
    require(regular_tree(candidate) == set(observed),
            "complete physical SOURCE inventory remains unchanged")
    custody.stable()
    return {
        "schema": REPORT_SCHEMA,
        "status": "PASS_COMPLETE_PHYSICAL_ORIGINAL_OBJECT_DOMAIN_READ",
        "repository": str(repository), "candidate_root": str(candidate),
        "input": {"path": str(input_path), **identity(input_raw)},
        "program": spec["program"], "original_contract": CONTRACT,
        "source_authorities": {
            role: {"path": spec[role]["path"], **identity(authority_raw[role])}
            for role in ("source_input", "source_derivation", "source_ready")},
        "source82": observed, "manifest": {
            "path": str(candidate / MANIFEST), **identity(manifest_raw)},
        "manifest_declared_runtime": manifest["runtime"],
        "domain": domain, "physical_source82_whole_read": True,
        "physical_unit64_whole_read": True, "original_contract_whole_read": True,
        "source_semantic_gates_reexecuted_by_this_helper": False,
        "original_parent_SOURCE_read_still_required": True,
        "admission_must_be_saved_before_first_cold": True,
        "cold_processes_required_per_build": 65,
        "whole_products_required_per_build": 68,
        "two_independent_cold_builds_required": True,
        "new_object_sizes_inferred": False, "native_image_size_inferred": False,
        "compiler_executed": False, "linker_executed": False,
        "native_executed": False, "qualification_transferred": False}
