#!/usr/bin/env python3
"""Bind a final native source and the unchanged, separately fixed component gates."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = HERE.parent / "integrated_activation1052"
PARENT_CONTRACT = "1cabec0300948c3b5cb91b2dd8b9e1349612a7179a8ec8707511e27caa9b23ec"
SCHEMA = "heptatorch.activation-ownership.qualification-source-envelope.v1"
OPERATIONS = ("logsigmoid", "softsign", "tanhshrink")
_MODULES = {}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("ownership qualification source: " + message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "canonical single-link complete source")
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size,
                       row.st_mtime_ns, row.st_ctime_ns)
    need(key(before) == key(after), "complete physical source read remained stable")
    need(expected is None or sha(raw) == expected, "complete source pin: " + str(path))
    return raw


BINDINGS = json.loads(read(PARENT / "source-contract.json", PARENT_CONTRACT))["components"]


def role(row):
    need(set(row) == {"path", "sha256"}, "one explicit complete native input role")
    relative = Path(row["path"])
    need(not relative.is_absolute() and relative.as_posix() == row["path"]
         and not {"..", "."} & set(relative.parts), "canonical native source role")
    path = ROOT / relative
    raw = read(path, row["sha256"])
    return path, raw


def contract():
    result = json.loads(read(HERE / "source-contract.json"))
    need(result["schema"] == SCHEMA
         and result["source_inputs_fixed_before_matrix_execution"] is True
         and result["retroactive_pre_cold_sealing_claimed"] is False
         and result["numerical_qualification_transferred"] is False
         and result["original_combined_source_contract_sha256"] == PARENT_CONTRACT
         and result["components"] == BINDINGS
         and result["local_inputs"]["project.py"] == sha(read(Path(__file__).resolve())),
         "independent source envelope with every original component binding")
    return result


def load(path, label, expected):
    raw = read(path, expected)
    key = (str(path), expected)
    if key not in _MODULES:
        spec = importlib.util.spec_from_file_location(label, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[label] = module
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        _MODULES[key] = module
    return _MODULES[key]


def native():
    fixed = contract()
    path, _ = role(fixed["native_project"])
    _, raw = role(fixed["native_source_contract"])
    module = load(path, "ownership_qualification_complete_native_source",
                  fixed["native_project"]["sha256"])
    declared = json.loads(raw)
    need(module.contract() == declared and declared["source_sha256"] == fixed["source_sha256"]
         and declared["functions"] == fixed["functions"] == module.function_count(),
         "the complete native declaration, source and census agree")
    return module


def function_count():
    return native().function_count()


def bodies(raw):
    return native().bodies(raw)


def verify_inputs(repository=ROOT):
    need(repository == ROOT and sys.flags.isolated and not sys.flags.optimize
         and sys.version_info[:2] == (3, 12), "isolated original CPython3.12 source closure")
    fixed = contract()
    module = native()
    watched = dict(module.verify_inputs())
    expected_parent = read(PARENT / "source-contract.json", PARENT_CONTRACT)
    need(watched.get(PARENT / "source-contract.json") == expected_parent,
         "the complete original combined source contract is in native ancestry")
    preparation = load(HERE / "prepare.py", "ownership_complete_original_bridge_preparation",
                       fixed["local_inputs"]["prepare.py"])
    bridge, _ = preparation.verify_materialized()
    for path, raw in bridge.items():
        need(path not in watched or watched[path] == raw, "one original byte sequence per source input")
        watched[path] = raw
    for name, digest in fixed["local_inputs"].items():
        need(Path(name).name == name, "one explicit local source role")
        path = HERE / name
        raw = read(path, digest)
        need(path not in watched or watched[path] == raw, "consistent complete local source pin")
        watched[path] = raw
    for row in (fixed["native_project"], fixed["native_source_contract"]):
        path, raw = role(row)
        need(path not in watched or watched[path] == raw, "native source role matches the full closure")
        watched[path] = raw
    watched[HERE / "source-contract.json"] = read(HERE / "source-contract.json")
    need(all(read(path) == raw for path, raw in watched.items()),
         "every complete native and qualification input remains unchanged")
    return watched


def verify_source(candidate, bind):
    watched = verify_inputs()
    fixed = contract()
    need(sha(candidate) == fixed["source_sha256"]
         and len(bodies(candidate)) == fixed["functions"],
         "complete final native source and its actual function count")
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, "every complete premeasurement input is bound")
    original, proof = native().verify_source(candidate, bind)
    need(proof["whole_actual_to_original800_source_chain_verified"] is True
         and proof["source_sha256"] == fixed["source_sha256"]
         and proof["functions"] == fixed["functions"],
         "unmodified complete native-to-original800 source inverse")
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, "all complete prebound source bytes remain unchanged")
    return original, dict(proof,
        qualification_source_envelope_sha256=sha(read(HERE / "source-contract.json")),
        qualification_inputs_fixed_before_matrix_execution=True,
        retroactive_pre_cold_sealing_claimed=False, numerical_qualification_transferred=False)
