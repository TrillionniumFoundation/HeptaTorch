#!/usr/bin/env python3
"""Seal a fresh full35 candidate after resource, sqrt and physical-copy preparations."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
REWRITE = "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
PREPARER = "f3acc0f97249f49a77ece1eb442db0d69be508ee3376b13bfe84ef96ec991a11"
SOURCE = "ec7e4d09a7ad2a04e7615122721ef02bcafab1bb6b669d328aa6c00db3cc2a62"
IMAGE = "5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added"

def need(value, message):
    if not value:
        raise ValueError("unified full35 preparation: " + message)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
def load(path, role, expected=None):
    raw = Path(path).read_bytes()
    need(expected is None or sha(raw) == expected, "complete helper: " + str(path))
    value = types.ModuleType(role)
    value.__file__ = str(path)
    sys.modules[role] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path, required=True)
    for label in ("base", "resource", "f64", "physical"):
        parser.add_argument("--expected-" + label + "-preparation-sha256", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "isolated unoptimized CPython3.12 -I -S -B")
    prepared = args.prepared.resolve(strict=True)
    need(not prepared.is_relative_to(ROOT) and not (prepared / "unified-preparation.json").exists(),
         "one fresh separate candidate sealed exactly once")
    contract_raw = (HERE / "original35-source-contract.json").read_bytes()
    contract = json.loads(contract_raw)
    sealed = {}
    for name, expected in contract["inputs"].items():
        raw = (HERE / name).read_bytes()
        need(sha(raw) == expected, "predeclared source: " + name)
        sealed[name] = raw
    common = load(ROOT / "tools/current_runtime/successor_admission/profile.py", "unified35_inputs", PROFILE)
    rewrite = load(ROOT / "tools/current_runtime/canonical972_admission/metadata/rewrite.py", "unified35_inverse", REWRITE)
    original_preparer = load(ROOT / "tools/current_runtime/canonical972_admission/metadata/prepare.py", "unified35_all206", PREPARER)
    patcher = load(HERE / "patch_original35.py", "unified35_coordinator_patch", contract["inputs"]["patch_original35.py"])
    inputs = common.Inputs()
    inputs.bind(HERE / "original35-source-contract.json", sha(contract_raw))
    for name, raw in sealed.items():
        inputs.bind(HERE / name, sha(raw))
    names = {
        "base":("preparation.json", "PREPARED_ALL206_SOURCE_INVERSES_ONLY"),
        "physical":("unique-reference-preparation.json", "PREPARED_COMPLETE_UNIQUE_FIXED_REFERENCE_INPUTS_ONLY"),
        "f64":("f64-successor-preparation.json", "PREPARED_ALL206_AND_EXACT_ORIGINAL87_SQRT_SOURCE_ONLY"),
        "resource":("resource-preparation.json", "PREPARED_ALL206_INVERSES_AND_ACTUAL_MARKER_SPECIALIZATION_ONLY"),
    }
    predecessors = {}
    for label, (name, status) in names.items():
        expected = getattr(args, "expected_" + label + "_preparation_sha256")
        raw = inputs.bind(prepared / name, expected)
        row = json.loads(raw)
        need(row["status"] == status, "all actual preceding preparations: " + label)
        predecessors[label] = dict(path=str(prepared / name), sha256=sha(raw), bytes=len(raw), status=status)
    base = json.loads(inputs.bind(prepared / "preparation.json"))
    physical = json.loads(inputs.bind(prepared / "unique-reference-preparation.json"))
    f64 = json.loads(inputs.bind(prepared / "f64-successor-preparation.json"))
    resource = json.loads(inputs.bind(prepared / "resource-preparation.json"))
    repository = prepared / "candidate"
    need(base["source_sha256"] == f64["source_sha256"] == resource["source_sha256"] == SOURCE
         and base["native_sha256"] == f64["native_sha256"] == resource["native_sha256"] == IMAGE
         and base["original_files"] == base["whole_file_inverse_files"] == 206,
         "all source preparations refer to one unchanged activation1173 image")
    need(f64["base_preparation_sha256"] == resource["predecessor_preparation_sha256"]
         == physical["predecessor_preparation_sha256"] == args.expected_base_preparation_sha256,
         "all source and physical stages extend this exact original base preparation")
    need(physical["candidate"] == str(repository) and physical["files"] == 12570
         and physical["all_destination_link_counts_one"] is True,
         "the complete unique reference snapshot belongs to this candidate")
    for row in physical["physical_copies"]:
        path = Path(row["destination_path"])
        raw = inputs.bind(path, row["sha256"])
        need(len(raw) == row["bytes"] and stat.S_IMODE(path.stat().st_mode) == row["mode"]
             and path.lstat().st_nlink == 1, "every fixed reference file remains physically unique")
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, "unified35_runtime")
    profile = runtime.profile(inputs.bind)
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    actual = runtime.actual_source(inputs.bind)
    _, inverse = runtime.restore_canonical(actual, inputs.bind)
    current = runtime_path.parent
    need(profile["derived_qualification_sha256"] ==
         sha(inputs.bind(repository / "tools/current_runtime/qualification.py")),
         "the native build reader profile is independent of the full35 coordinator")
    original = inputs.bind(repository / patcher.RELATIVE, patcher.BASE)
    changed, stage = patcher.derive(original, rewrite)
    source_controls = []
    for label, bad in (("truncated", original[:-1]), ("appended", original + b"\n"),
                       ("altered-first-byte", bytes([original[0] ^ 1]) + original[1:])):
        refused = False
        try:
            patcher.derive(bad, rewrite)
        except (ValueError, AssertionError):
            refused = True
        need(refused, "corrupt source must refuse: " + label)
        source_controls.append(dict(control=label, refused=True))
    records_raw = inputs.bind(current / "derivations.json")
    records = json.loads(records_raw)
    need(records["files"][patcher.RELATIVE]["derived_sha256"] == sha(original),
         "complete predecessor coordinator stage identity")
    records["files"][patcher.RELATIVE]["stages"].append(stage)
    records["files"][patcher.RELATIVE]["derived_sha256"] = sha(changed)
    config_raw = inputs.bind(current / "run-config.json")
    config = json.loads(config_raw)
    need(config["derivations_sha256"] == sha(records_raw), "complete preceding source-stage manifest")
    new_records = encoded(records)
    config["derivations_sha256"] = sha(new_records)
    if patcher.RELATIVE in config["helper_inputs"]:
        need(config["helper_inputs"][patcher.RELATIVE] == sha(original), "declared predecessor coordinator")
        config["helper_inputs"][patcher.RELATIVE] = sha(changed)
    changes = {
        repository / patcher.RELATIVE:changed,
        current / "derivations.json":new_records,
        prepared / "derivations.json":new_records,
        current / "run-config.json":encoded(config),
    }
    inputs.recheck()
    snapshots = prepared / "unified-predecessor-inputs"
    snapshots.mkdir()
    transitions = {}
    for path, replacement in changes.items():
        raw = path.read_bytes()
        snapshot = snapshots / (sha(raw) + ".bin")
        if not snapshot.exists():
            snapshot.write_bytes(raw)
        transitions[str(path)] = dict(bytes=len(raw), sha256=sha(raw),
            snapshot=str(snapshot.relative_to(prepared)), replacement_sha256=sha(replacement))
    for path, replacement in changes.items():
        need(path.read_bytes() == (prepared / transitions[str(path)]["snapshot"]).read_bytes(),
             "unchanged predecessor immediately before the declared transition")
        path.write_bytes(replacement)
    for spelling, row in inputs.records.items():
        path = Path(spelling)
        if path not in changes:
            need(sha(path.read_bytes()) == row["sha256"] and
                 stat.S_IMODE(path.stat().st_mode) == row["mode"], "all other predecessor inputs unchanged")
    final = common.Inputs()
    final_runtime = load(runtime_path, "unified35_final_runtime")
    final_profile = final_runtime.profile(final.bind)
    need(final_profile == profile, "unchanged native source, image and build reader")
    final_runtime.bind_actual_build(Path(profile["build_directory"]), final)
    original_inventory = json.loads(final.bind(current / "original-inputs.json"))
    originals = {relative:final.bind(prepared / "original" / relative, digest)
                 for relative, digest in original_inventory["original_files"].items()}
    originals.update({relative:final.bind(prepared / "original" / relative, digest)
                      for relative, digest in config["additional_original_inputs"].items()})
    derived = {relative:final.bind(repository / relative) for relative in originals}
    need(len(originals) == 206, "the complete original source denominator")
    original_preparer.verify_derivations(originals, derived, records)
    complete_inverses = {}
    for relative in (patcher.RELATIVE, "tests/current_runtime_f64_fixtures.py",
                     "tests/current_runtime_f64_readback.py", "tests/current_runtime_resources/adapter.py"):
        restored, proof = final_runtime.restore_observer(relative, derived[relative], final.bind)
        need(restored == originals[relative] and proof["whole_file_inverse_exact"],
             "every prior and new stage restores its entire original observer")
        complete_inverses[relative] = proof
    domain = final_runtime.resource_original_domain(final.bind)
    need(domain == resource["original_resource_domain"], "unchanged complete original7 graph and command domain")
    final.recheck()
    result = dict(schema="heptatorch.unified-original35.preparation.v1",
        status="PREPARED_UNIFIED_ALL206_RESOURCE_F64_AND_UNIQUE_HALF_ONLY",
        source_sha256=SOURCE, native_sha256=IMAGE, actual_profile=profile,
        original_files=206, all206_whole_file_inverses_verified=True,
        predecessor_preparations=predecessors, source_contract_sha256=sha(contract_raw),
        declared_predecessor_transitions=transitions, coordinator_source_stage=stage,
        complete_observer_inverses=complete_inverses, complete_actual_source_inverse=inverse,
        resource_original_domain=domain, source_refusal_controls=source_controls,
        original35_groups=35, original35_cases=16365, mandatory_F64_cases=1124, mandatory_F64_sessions=1175,
        f64_original87_outcomes=dict(retained_refusals=60, numeric_successors=25, view_successors=2,
                                    sqrt_successors=1),
        fixed_reference_unique_files=12570, original_deadlines_and_denominators_changed=False,
        native_hia_or_elf_changed=False, original_numeric_layout_owner_and_rollback_assertions_relaxed=False,
        old_failed_run_rewritten=False, native_executed=False, Torch_executed=False,
        numerical_qualification_granted=False, full_pytorch_rewrite_complete=False,
        predecessor_inputs=inputs.records, final_inputs=final.records)
    with (prepared / "unified-preparation.json").open("xb") as stream:
        stream.write(encoded(result))
    print(json.dumps({key:result[key] for key in ("status", "source_sha256", "native_sha256",
                                                 "original_files", "fixed_reference_unique_files")},
                     sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
