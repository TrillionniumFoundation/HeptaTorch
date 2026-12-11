#!/usr/bin/env python3
"""Extend one fresh actual1173 preparation with exact original87 sqrt success."""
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
        raise ValueError("F64 original87 preparation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def load(path, role, expected=None):
    raw = Path(path).read_bytes()
    need(expected is None or sha(raw) == expected, "complete input identity: " + str(path))
    value = types.ModuleType(role)
    value.__file__ = str(path)
    sys.modules[role] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--expected-base-preparation-sha256", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "isolated unoptimized CPython3.12 -I -S -B")
    prepared = args.prepared.resolve(strict=True)
    need(not prepared.is_relative_to(ROOT) and not (prepared / "f64-successor-preparation.json").exists(),
         "one fresh separate preparation extended exactly once")
    contract_raw = (HERE / "f64-source-contract.json").read_bytes()
    contract = json.loads(contract_raw)
    sealed = {}
    for name, expected in contract["inputs"].items():
        raw = (HERE / name).read_bytes()
        need(sha(raw) == expected, "predeclared complete helper " + name)
        sealed[name] = raw
    common = load(ROOT / "tools/current_runtime/successor_admission/profile.py", "f64_successor_inputs", PROFILE)
    rewrite = load(ROOT / "tools/current_runtime/canonical972_admission/metadata/rewrite.py",
                   "f64_successor_original_inverse", REWRITE)
    original_preparer = load(ROOT / "tools/current_runtime/canonical972_admission/metadata/prepare.py",
                            "f64_successor_all206_inverse", PREPARER)
    patcher = load(HERE / "patch_f64.py", "f64_successor_patch", contract["inputs"]["patch_f64.py"])
    inputs = common.Inputs()
    inputs.bind(HERE / "f64-source-contract.json", sha(contract_raw))
    for name, raw in sealed.items():
        inputs.bind(HERE / name, sha(raw))
    base = json.loads(inputs.bind(prepared / "preparation.json", args.expected_base_preparation_sha256))
    need(base["status"] == "PREPARED_ALL206_SOURCE_INVERSES_ONLY"
         and base["original_files"] == base["whole_file_inverse_files"] == 206
         and base["source_sha256"] == SOURCE and base["native_sha256"] == IMAGE,
         "all206 exact predecessor observer inverses and unchanged actual1173 source/image")
    repository = prepared / "candidate"
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, "f64_successor_actual_runtime")
    profile = runtime.profile(inputs.bind)
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    actual = runtime.actual_source(inputs.bind)
    _, whole_source_inverse = runtime.restore_canonical(actual, inputs.bind)
    current = runtime_path.parent
    prior_records = inputs.bind(current / "derivations.json")
    records = json.loads(prior_records)
    config_raw = inputs.bind(current / "run-config.json")
    config = json.loads(config_raw)
    need(config["derivations_sha256"] == sha(prior_records), "exact predecessor derivation list")
    changes, stages = {}, {}
    refusal_controls = []
    for relative, digest in patcher.PINS.items():
        original = inputs.bind(repository / relative, digest)
        changed, proof = patcher.derive(relative, original, rewrite)
        need(records["files"][relative]["derived_sha256"] == sha(original),
             "current observer matches its complete predecessor record")
        records["files"][relative]["stages"].append(proof)
        records["files"][relative]["derived_sha256"] = sha(changed)
        changes[repository / relative] = changed
        stages[relative] = proof
        if relative in config["helper_inputs"]:
            need(config["helper_inputs"][relative] == sha(original), "pinned predecessor helper identity")
            config["helper_inputs"][relative] = sha(changed)
        for label, bad in (("truncated", original[:-1]), ("appended", original + b"\n"),
                           ("altered-first-byte", bytes([original[0] ^ 1]) + original[1:])):
            refused = False
            try:
                patcher.derive(relative, bad, rewrite)
            except (ValueError, AssertionError):
                refused = True
            need(refused, "source corruption must refuse: " + label)
            refusal_controls.append(dict(path=relative, control=label, refused=True))
    helper_names = ("f64_sqrt_successor.py", "f64-overlay-contract.json")
    for name in helper_names:
        relative = "tools/current_runtime/original35_activation1173_dtype_bound_controls_only/" + name
        need(relative not in config["helper_inputs"] and not (repository / relative).exists(),
             "new explicit helper without replacing frozen sources")
        config["helper_inputs"][relative] = contract["inputs"][name]
    new_records = encoded(records)
    config["derivations_sha256"] = sha(new_records)
    changes[current / "derivations.json"] = new_records
    changes[current / "run-config.json"] = encoded(config)
    changes[prepared / "derivations.json"] = new_records
    inputs.recheck()
    snapshots = prepared / "f64-successor-predecessor-inputs"
    snapshots.mkdir()
    transitions = {}
    for path, replacement in changes.items():
        old = path.read_bytes()
        saved = snapshots / (sha(old) + ".bin")
        if not saved.exists():
            with saved.open("xb") as stream:
                stream.write(old)
        transitions[str(path)] = dict(bytes=len(old), sha256=sha(old),
            snapshot=str(saved.relative_to(prepared)), replacement_sha256=sha(replacement))
    for name in helper_names:
        path = repository / "tools/current_runtime/original35_activation1173_dtype_bound_controls_only" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(sealed[name])
    for path, replacement in changes.items():
        need(path.read_bytes() == (prepared / transitions[str(path)]["snapshot"]).read_bytes(),
             "exact predecessor bytes immediately before the declared transition")
        path.write_bytes(replacement)
    for spelling, row in inputs.records.items():
        path = Path(spelling)
        if path not in changes:
            need(sha(path.read_bytes()) == row["sha256"] and
                 stat.S_IMODE(path.stat().st_mode) == row["mode"], "all non-derived inputs unchanged")
    final = common.Inputs()
    final_runtime = load(runtime_path, "f64_successor_final_runtime")
    final_profile = final_runtime.profile(final.bind)
    need(final_profile == profile, "unchanged actual source and both original cold-build identities")
    final_runtime.bind_actual_build(Path(profile["build_directory"]), final)
    original_inventory = json.loads(final.bind(current / "original-inputs.json"))
    originals = {relative:final.bind(prepared / "original" / relative, digest)
                 for relative, digest in original_inventory["original_files"].items()}
    originals.update({relative:final.bind(prepared / "original" / relative, digest)
                      for relative, digest in config["additional_original_inputs"].items()})
    derived = {relative:final.bind(repository / relative) for relative in originals}
    original_preparer.verify_derivations(originals, derived, records)
    inverses = {}
    for relative in stages:
        restored, proof = final_runtime.restore_observer(relative, derived[relative], final.bind)
        need(restored == originals[relative] and proof["whole_file_inverse_exact"],
             "complete original800 observer bytes recovered through every stage")
        inverses[relative] = proof
    helper_path = repository / "tools/current_runtime/original35_activation1173_dtype_bound_controls_only/f64_sqrt_successor.py"
    helper = load(helper_path, "f64_successor_exact_overlay_source", contract["inputs"]["f64_sqrt_successor.py"])
    overlay = helper.overlay_inverse(final)
    final.recheck()
    result = dict(schema="heptatorch.original87.f64-sqrt-source-preparation.v1",
        status="PREPARED_ALL206_AND_EXACT_ORIGINAL87_SQRT_SOURCE_ONLY",
        actual_profile=profile, source_sha256=SOURCE, native_sha256=IMAGE,
        original_files=206, all206_whole_file_inverses_verified=True,
        base_preparation_sha256=args.expected_base_preparation_sha256,
        source_contract_sha256=sha(contract_raw), new_source_stages=stages,
        declared_predecessor_transitions=transitions, complete_final_observer_inverses=inverses,
        complete_actual_source_inverse=whole_source_inverse, overlay_source_inverse=overlay,
        source_refusal_controls=refusal_controls, predecessor_inputs=inputs.records, final_inputs=final.records,
        native_hia_or_elf_changed=False, original87_recipe_bytes_changed=False,
        original48_numeric_boundary_and_allocation_recipes_changed=False,
        original_physical_unique_file_predicates_changed=False,
        original_sqrt_refusal_credited=False, strict_actual_Torch_reference_still_required=True,
        native_executed=False, Torch_executed=False, numerical_qualification_granted=False,
        full_pytorch_rewrite_complete=False)
    with (prepared / "f64-successor-preparation.json").open("xb") as stream:
        stream.write(encoded(result))
    print(json.dumps({key:result[key] for key in ("status", "source_sha256", "native_sha256", "original_files")}),
          flush=True)


if __name__ == "__main__":
    main()
