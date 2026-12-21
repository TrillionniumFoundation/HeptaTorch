"""Strict SOURCE loader for a future exact scalar-image execution declaration.

The published pending profile is never execution authority. The coordinator
must bind a complete new public installation and all unchanged predecessor
gates before any worker can construct an Owner or import Torch.
"""
import hashlib
import json
import stat
import types
from pathlib import Path

ENTRY = {"path":"tests/public_tensor_mse_scalar_broadcast_cases_v1/entry.py","blob_sha":"f0e2b8f0a5739b5c411028ee5e85d13d99a48f3b","bytes":11555,"sha256":"1988e0cf0178829585a0036505f2ad38fb89ec06af23d9f692109fd6cf2a996c"}
OBSERVERS_PATH = "tools/public_tensor_mse_scalar_broadcast_cases_v1/observers-contract.json"
EXECUTION_PATH = "tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json"
COUNTS = dict(reference_cases=61, native_per_cold=61, comparisons=122,
              MSE_calls_per_cold=63, backward_calls_per_cold=62, Saved_refusals_per_cold=3)


def need(value, message):
    if not value:
        raise ValueError(message)


def _raw_sha(path, expected):
    need(type(expected) is str and len(expected) == 64
         and all(c in "0123456789abcdef" for c in expected), "explicit whole-source digest")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink()
         and before.st_size <= 900000, "bounded regular declaration")
    with path.open("rb") as stream:
        raw = stream.read(900001)
        need(stream.read(1) == b"", "complete declaration EOF")
    after = path.lstat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) ==
         (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
         and len(raw) == before.st_size
         and hashlib.sha256(raw).hexdigest() == expected,
         "complete unchanged declaration digest")
    return raw


def load(repository, expected_public_sha256, expected_execution_sha256, reference):
    root = Path(repository).resolve(strict=True)
    entry_path = root/ENTRY["path"]
    entry_raw = _raw_sha(entry_path, ENTRY["sha256"])
    entry = types.ModuleType("scalar61_source_entry")
    entry.__file__ = str(entry_path)
    exec(compile(entry_raw, entry.__file__, "exec", dont_inherit=True, optimize=0), entry.__dict__)
    need(entry.identity(entry_raw) == {k: ENTRY[k] for k in ("bytes", "sha256", "blob_sha")},
         "complete fixed entry three identities")
    eraw = _raw_sha(entry.relative(root, EXECUTION_PATH), expected_execution_sha256)
    E = json.loads(eraw)
    need(E["schema"] == "heptatorch.f64-mse.scalar61.execution-source.v1"
         and E["status"] == "SOURCE_ONLY_ACTUAL_SCALAR61_PENDING"
         and E["actual_native_qualified"] is False and E["actual_Torch_qualified"] is False
         and E["old_populations_replaced"] is False and E["process_seconds"] == 600
         and E["counts"] == COUNTS, "fixed separate population and original process limit")
    need(type(E["public_installation_contract"]) is dict
         and type(E["candidate_source"]) is dict and type(E["native_contract"]) is dict
         and type(E["runtime_profile"]) is dict,
         "pending null bindings refuse before importing any installation code")
    need(set(E["production_files"]) == {"worker", "supervisor"}
         and set(E["basis_files"]) == {"installation_common", "entry", "observer_contract",
             "backends", "parent_execution_contract", "parent_mse_gate",
             "parent_reductions19_execution", "parent_reductions19_gate"},
         "complete exact execution-source roles")
    op = E["basis_files"]["observer_contract"]
    need(op["path"] == OBSERVERS_PATH and E["basis_files"]["entry"] == ENTRY,
         "this complete independent observer/entry pair")
    prepared = entry.prepare(root, op["path"], op["sha256"])
    need(entry.identity(entry.whole(entry.relative(root, op["path"]), op)) ==
         prepared.contract_identity, "full original observer contract")
    expected_profile = dict(prepared.profile_template, source=E["candidate_source"])
    need(E["runtime_profile"] == expected_profile, "all exact new-image scalar profile fields")
    for role in ("worker", "supervisor"):
        need(E["production_files"][role] == prepared.contract["production_files"][role],
             "the exact compiled independent " + role)
    for group in ("production_files", "basis_files"):
        for role, pin in E[group].items():
            entry.whole(entry.relative(root, pin["path"]), pin)
    pp = E["public_installation_contract"]
    public_raw = entry.whole(entry.relative(root, pp["path"]), pp)
    need(pp["sha256"] == expected_public_sha256, "explicit installed-public contract identity")
    public = json.loads(public_raw)
    need(public["schema"] == "heptatorch.training-unified.source-contract.v1"
         and public["native_execution_enabled"] is False
         and public["actual_native_qualification"] is None
         and public["actual_Torch_qualification"] is None
         and public["old_image_qualification_transferred"] is False,
         "SOURCE declarations never substitute for actual image admission")
    need(public["candidate_source"] == E["candidate_source"]
         and public["native_contract"] == E["native_contract"]
         and public["f64_mse_scalar_broadcast"] == E["runtime_profile"],
         "same exact installed source/native template and new scalar profile")
    need(E["native_contract"]["path"] not in public["production_files"]
         and E["native_contract"]["path"] not in public["basis_files"],
         "active native contract is excluded from immutable SOURCE maps")
    cp = E["basis_files"]["installation_common"]
    need(public["production_files"].get(cp["path"], public["basis_files"].get(cp["path"])) == cp,
         "installation loader is itself an exact installed-public source dependency")
    craw = entry.whole(entry.relative(root, cp["path"]), cp)
    C = types.ModuleType("scalar61_actual_installation_common")
    C.__file__ = str(entry.relative(root, cp["path"]))
    exec(compile(craw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)
    if not reference:
        spec, inputs = C.sources(expected_public_sha256)
        need(spec == public, "actual installation SOURCE loader returned the entire same contract")
    else:
        spec, inputs = public, C.Inputs()
        for group in ("production_files", "basis_files"):
            for path, pin in spec[group].items():
                inputs.read(C.relative(root, path), pin)
    need(inputs.read(C.relative(root, pp["path"]), pp) == public_raw
         and inputs.read(C.relative(root, EXECUTION_PATH)) == eraw,
         "full contract bytes retained by the actual installation input reader")
    for group in ("production_files", "basis_files"):
        for role, pin in E[group].items():
            body = inputs.read(C.relative(root, pin["path"]), pin)
            need(entry.identity(body) == {k: pin[k] for k in ("bytes", "sha256", "blob_sha")},
                 "full actual execution input " + role)
    return C, spec, inputs, E
