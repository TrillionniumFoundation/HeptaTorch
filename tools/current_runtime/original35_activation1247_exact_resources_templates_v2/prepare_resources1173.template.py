#!/usr/bin/env python3
"""Extend a fresh actual1173 observer preparation with an explicit resource proof.

Only the new isolated candidate's adapter and its declared source-admission
records are derived. Original repository files, native HIA and cold outputs are
read-only. The exact predecessor files are retained before each replacement.
"""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REWRITE = "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
PREPARER = "f3acc0f97249f49a77ece1eb442db0d69be508ee3376b13bfe84ef96ec991a11"
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
ADAPTER = "tests/current_runtime_resources/adapter.py"
HELPER = "tools/current_runtime/successor_resource_allocation/marker_proof.py"


def need(value, message):
    if not value:
        raise ValueError("resource7 source preparation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def load(path, role, expected=None):
    path = Path(path)
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "complete implementation identity: " + str(path))
    value = types.ModuleType(role)
    value.__file__ = str(path)
    sys.modules[role] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def prepare(prepared, expected_base_sha256):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "isolated unoptimized CPython3.12 -I -S -B")
    prepared = Path(prepared).resolve(strict=True)
    need(not prepared.is_relative_to(ROOT) and not (prepared / "resource-preparation.json").exists(),
         "one fresh independent preparation, extended exactly once")
    contract_raw = (HERE / "source-contract.json").read_bytes()
    contract = json.loads(contract_raw)
    local = {}
    for name, digest in contract["inputs"].items():
        raw = (HERE / name).read_bytes()
        need(sha(raw) == digest, "sealed implementation input: " + name)
        local[name] = raw
    marker = load(HERE / "marker_proof.py", "resource7_preparation_marker", contract["inputs"]["marker_proof.py"])
    patcher = load(HERE / "patch_adapter.py", "resource7_preparation_adapter", contract["inputs"]["patch_adapter.py"])
    controls = load(HERE / "source_controls.py", "resource7_preparation_controls", contract["inputs"]["source_controls.py"])
    added_controls = load(HERE / "marker_controls.py", "resource7_additional_marker_controls", contract["inputs"]["marker_controls.py"])
    physical_controls = load(HERE / "physical_controls.py", "resource7_same_owner_controls", contract["inputs"]["physical_controls.py"])
    common = load(ROOT / "tools/current_runtime/successor_admission/profile.py", "resource7_preparation_inputs", PROFILE)
    rewrite = load(ROOT / "tools/current_runtime/canonical972_admission/metadata/rewrite.py",
                   "resource7_frozen_complete_file_derivation", REWRITE)
    old_preparer = load(ROOT / "tools/current_runtime/canonical972_admission/metadata/prepare.py",
                        "resource7_frozen_all206_inverse_reader", PREPARER)
    base_inputs = common.Inputs()
    for path, expected in ((HERE / "source-contract.json", sha(contract_raw)),
                           (ROOT / "tools/current_runtime/successor_admission/profile.py", PROFILE),
                           (ROOT / "tools/current_runtime/canonical972_admission/metadata/rewrite.py", REWRITE),
                           (ROOT / "tools/current_runtime/canonical972_admission/metadata/prepare.py", PREPARER)):
        base_inputs.bind(path, expected)
    for name, raw in local.items():
        base_inputs.bind(HERE / name, sha(raw))
    base_raw = base_inputs.bind(prepared / "preparation.json", expected_base_sha256)
    baseline = json.loads(base_raw)
    need(baseline["status"] == "PREPARED_ALL206_SOURCE_INVERSES_ONLY"
         and baseline["original_files"] == baseline["whole_file_inverse_files"] == 206
         and baseline["source_sha256"] == marker.SOURCE and baseline["native_sha256"] == marker.IMAGE
         and baseline["functions"] == 1247 and baseline["units"] == 25
         and baseline["native_execution_performed"] is False,
         "complete fresh actual1173 predecessor preparation")
    repository = prepared / "candidate"
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, "resource7_base_runtime")
    profile = runtime.profile(base_inputs.bind)
    runtime.bind_actual_build(Path(profile["build_directory"]), base_inputs)
    actual = runtime.actual_source(base_inputs.bind)
    canonical, inverse = runtime.restore_canonical(actual, base_inputs.bind)
    actual_functions, historical_functions = marker.functions(actual), marker.functions(canonical)
    marker.specialize(actual_functions[marker.ALIAS], historical_functions[marker.ALIAS])
    source_controls = controls.run(marker, actual_functions[marker.ALIAS], historical_functions[marker.ALIAS])
    complete_marker_composition = marker.verify_source(actual_functions, historical_functions)
    added_source_controls = added_controls.run(marker, actual_functions, historical_functions)
    actual_owner_control_source = base_inputs.bind(ROOT / "tests/differentiable_view_preserve_resource_review/owner_state.py",
        "e6459b9545b416a95a42b894094754d617c9b6abf5c20c4e4693fc2351674fb1")
    added_physical_controls = physical_controls.run(marker, actual_owner_control_source)
    base_domain = runtime.resource_original_domain(base_inputs.bind)
    current_here = runtime_path.parent
    base_adapter = base_inputs.bind(repository / ADAPTER, patcher.BASE_ADAPTER)
    derived_adapter, stage = patcher.derive(base_adapter, contract["inputs"]["marker_proof.py"], rewrite)
    records_raw = base_inputs.bind(current_here / "derivations.json")
    records = json.loads(records_raw)
    need(records["files"][ADAPTER]["derived_sha256"] == sha(base_adapter), "actual predecessor adapter derivation")
    records["files"][ADAPTER]["stages"].append(stage)
    records["files"][ADAPTER]["derived_sha256"] = sha(derived_adapter)
    new_records = encoded(records)
    config_raw = base_inputs.bind(current_here / "run-config.json")
    config = json.loads(config_raw)
    need(config["derivations_sha256"] == sha(records_raw), "actual predecessor source-stage manifest")
    config["derivations_sha256"] = sha(new_records)
    need(HELPER not in config["helper_inputs"], "new explicit helper is not a replacement")
    config["helper_inputs"][HELPER] = contract["inputs"]["marker_proof.py"]
    if ADAPTER in config["helper_inputs"]:
        need(config["helper_inputs"][ADAPTER] == sha(base_adapter), "declared predecessor adapter helper")
        config["helper_inputs"][ADAPTER] = sha(derived_adapter)
    base_inputs.recheck()
    snapshots = prepared / "resource-predecessor-inputs"
    snapshots.mkdir()
    predecessor = {}
    changed = {
        repository / ADAPTER:derived_adapter,
        current_here / "derivations.json":new_records,
        current_here / "run-config.json":encoded(config),
        prepared / "derivations.json":new_records,
    }
    for path, replacement in changed.items():
        before = path.read_bytes()
        saved = snapshots / (sha(before) + ".bin")
        if not saved.exists():
            with saved.open("xb") as stream:
                stream.write(before)
        predecessor[str(path)] = dict(bytes=len(before), sha256=sha(before),
            snapshot=str(saved.relative_to(prepared)), replacement_sha256=sha(replacement))
    helper_path = repository / HELPER
    need(not helper_path.exists(), "absent new candidate helper")
    helper_path.parent.mkdir(parents=True)
    with helper_path.open("xb") as stream:
        stream.write(local["marker_proof.py"])
    for path, replacement in changed.items():
        need(path.read_bytes() == (prepared / predecessor[str(path)]["snapshot"]).read_bytes(),
             "predecessor still exact before the declared write")
        path.write_bytes(replacement)
    # The prior binding belongs to the explicitly completed source transition.
    # A fresh binding starts for the new candidate. Every other prior input is
    # required to remain byte-for-byte unchanged; old records are never erased.
    for path, row in base_inputs.records.items():
        if Path(path) not in changed:
            need(sha(Path(path).read_bytes()) == row["sha256"]
                 and stat.S_IMODE(Path(path).stat().st_mode) == row["mode"],
                 "all non-derived predecessor inputs remain unchanged")
    final_inputs = common.Inputs()
    final_inputs.bind(HERE / "source-contract.json", sha(contract_raw))
    for name, raw in local.items():
        final_inputs.bind(HERE / name, sha(raw))
    final_runtime = load(runtime_path, "resource7_final_runtime")
    final_profile = final_runtime.profile(final_inputs.bind)
    need(final_profile == profile, "same actual native source/image/build profile")
    final_runtime.bind_actual_build(Path(profile["build_directory"]), final_inputs)
    originals_inventory = json.loads(final_inputs.bind(current_here / "original-inputs.json"))
    originals = {rel:final_inputs.bind(prepared / "original" / rel, digest)
                 for rel, digest in originals_inventory["original_files"].items()}
    originals.update({rel:final_inputs.bind(prepared / "original" / rel, digest)
                      for rel, digest in config["additional_original_inputs"].items()})
    derived = {rel:final_inputs.bind(repository / rel) for rel in originals}
    old_preparer.verify_derivations(originals, derived, records)
    restored, adapter_inverse = final_runtime.restore_observer(ADAPTER, derived_adapter, final_inputs.bind)
    need(restored == originals[ADAPTER] and adapter_inverse["whole_file_inverse_exact"],
         "new adapter and every prior stage restore the exact original800 observer bytes")
    final_domain = final_runtime.resource_original_domain(final_inputs.bind)
    need(final_domain == base_domain, "the full original7 native command-domain proof is unchanged")
    final_inputs.recheck()
    result = dict(schema="heptatorch.successor.resource7-preparation.v1",
        status="PREPARED_ALL206_INVERSES_AND_ACTUAL_MARKER_SPECIALIZATION_ONLY",
        source_sha256=marker.SOURCE, native_sha256=marker.IMAGE, actual_profile=profile,
        original_files=206, all206_complete_source_inverses_verified=True,
        source_contract_sha256=sha(contract_raw), predecessor_preparation_sha256=expected_base_sha256,
        predecessor_inputs=base_inputs.records, declared_source_transitions=predecessor,
        new_adapter_source_derivation=stage, final_adapter_inverse=adapter_inverse,
        final_adapter_sha256=sha(derived_adapter), helper_sha256=contract["inputs"]["marker_proof.py"],
        complete_actual_source_inverse=inverse, original_resource_domain=final_domain,
        source_refusal_controls=source_controls, additional_marker_source_controls=added_source_controls,
        same_owner_physical_controls=added_physical_controls, complete_marker_source_composition=complete_marker_composition,
        final_inputs=final_inputs.records,
        only_original_source_admission_extended=True, native_hia_or_elf_changed=False,
        allocation_thresholds_numeric_expected_values_and_owner_equations_changed=False,
        native_executed=False, Torch_executed=False, original7_runtime_PASS_granted=False,
        full_pytorch_rewrite_complete=False)
    with (prepared / "resource-preparation.json").open("xb") as stream:
        stream.write(encoded(result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--expected-base-preparation-sha256", required=True)
    args = parser.parse_args()
    result = prepare(args.prepared, args.expected_base_preparation_sha256)
    print(json.dumps({k:result[k] for k in ("status", "source_sha256", "native_sha256", "original_files",
                                          "final_adapter_sha256")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
