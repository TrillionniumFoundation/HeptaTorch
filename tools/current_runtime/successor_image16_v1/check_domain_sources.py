#!/usr/bin/env python3
"""Execute original206 source inverses and actual FE/parameter domain entries.

This checks source generation and a synthetic empty-Owner capture/readback.
It does not execute native, Torch, original7, F64 or original35 numerical gates.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("complete original source entry check: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "complete ordinary input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, name) == getattr(after, name) for name in fields), "input stable during read")
        row = dict(bytes=len(raw), sha256=sha(raw), physical={name:getattr(after, name) for name in fields})
        need(expected is None or row["sha256"] == expected, "exact input SHA: " + str(path))
        need(str(path) not in self.records or self.records[str(path)] == row, "bound input unchanged")
        self.records[str(path)] = row
        return raw

    def recheck(self):
        for path, row in list(self.records.items()):
            self.bind(Path(path), row["sha256"])


def load(path, bind, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(bind(path), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--stage-one", required=True, type=Path)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--fe-directory", required=True, type=Path)
    parser.add_argument("--owner-domain", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "CPython3.12 -I -S -B with every original assertion")
    out = args.output.absolute()
    need(out.resolve() == out and not out.exists(), "new independent actual source proof output")
    out.mkdir(parents=True)
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    stage = args.stage_one.resolve(strict=True)
    recovered = stage.parent
    original_repo = recovered / "repository"
    metadata = json.loads(inputs.bind(stage / "preparation.json"))
    need(metadata["status"] == "PASS_COMPLETE206_SOURCE_INVERSES_ONLY"
         and metadata["original_files"] == metadata["derived_files"] == 206
         and metadata["original_groups"] == 35 and metadata["original_cases"] == 16365,
         "the complete preceding source-only population")
    original = {name:inputs.bind(stage / "original" / name, expected)
                for name, expected in metadata["original_file_sha256"].items()}
    derived = {name:inputs.bind(stage / "candidate" / name, expected)
               for name, expected in metadata["derived_file_sha256"].items()}
    records = json.loads(inputs.bind(stage / "derivations.json"))
    rewrite = load(stage / "metadata/rewrite.py", inputs.bind, "source_entry_complete_original_rewrite")
    prepare = load(stage / "metadata/prepare.py", inputs.bind, "source_entry_complete_original_preparer")
    prepare.verify_derivations(original, derived, records)
    observer = load(HERE / "observer_domains.py", inputs.bind, "source_entry_actual_observer")
    observer_proof = observer.apply(derived, records, rewrite)
    resources = load(HERE / "resource_owner_sources.py", inputs.bind, "source_entry_actual_resource_owners")
    resource_proof = resources.apply(derived, records, rewrite)
    prepare.verify_derivations(original, derived, records)
    unchanged = set(original) - set(records["files"])
    need(len(original) == len(derived) == 206 and set(records["files"]) <= set(original)
         and all(original[name] == derived[name] for name in unchanged),
         "all complete original206 inverses, including every whole byte-identical file")
    candidate = out / "candidate"
    for name, raw in derived.items():
        write(candidate / name, raw)
    domains = load(HERE / "domain_sources.py", inputs.bind, "source_entry_explicit_domains")
    policy_raw = inputs.bind(original_repo / "tools/current_runtime/successor_admission/source_policy.py")
    fe_raw = inputs.bind(original_repo / "tools/current_runtime/canonical933_admission/fe_routes.py")
    policy, policy_proof = domains.parameter_policy(policy_raw, rewrite)
    fe, fe_proof = domains.fe_owner(fe_raw, rewrite)
    generated = candidate / "tools/current_runtime/successor_admission"
    generated.mkdir(parents=True, exist_ok=True)
    write(generated / "source_policy.py", policy)
    write(generated / "fe_routes.py", fe)
    helper = candidate / "tools/current_runtime/successor_image16_v1"
    helper.mkdir(parents=True, exist_ok=True)
    fixed = {
        "fe_domain.py": "f4d033b5c1ee52746d9206deb2e3c474f88d7452fbe1b8d52669ce76afa1bf70",
        "bounded_guard.py": "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6",
        "fe_partition.py": "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b",
    }
    for name in ("fe_domain.py", "fe_partition.py", "fe_routes_basis.py", "bounded_guard.py"):
        write(helper / name, inputs.bind(args.fe_directory / name, fixed.get(name)))
    for name in ("command_dispatch.py", "command_routes_basis.py", "parameter_domain.py", "resource_owner_binding.py"):
        write(helper / name, inputs.bind(HERE / name))
    write(helper / "resource_owner_domain.py", inputs.bind(args.owner_domain,
        "11343eb90b2482a499f53a2c32d00a04932fd18270df32a24d4dc4ca9dd31cb4"))
    actual = inputs.bind(args.source, "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963")
    canonical = inputs.bind(recovered / "canonical800.hepta",
        "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
    contract = json.loads(inputs.bind(recovered / "inputs/tools/current_runtime/half_addsub_fe_owner_contract.json"))
    tombstone = json.loads(inputs.bind(recovered / "inputs/tools/current_runtime/half_addsub_fe_tombstone_contract.json"))
    support = inputs.bind(original_repo / "tools/current_runtime/source/units/rng03.hepta")
    fe_module = load(generated / "fe_routes.py", inputs.bind, "source_entry_derived_actual_FE")
    actual_fe = fe_module.prove_bodies(actual, canonical, support, contract, tombstone,
                                      fe_module.selected_names(contract, tombstone))
    parameter = load(helper / "parameter_domain.py", inputs.bind, "source_entry_actual_parameter_domain")
    actual_parameter = parameter.prove(actual, canonical, inputs.bind(original_repo /
        "tools/current_runtime/canonical927_integration/native-policy.json"))
    for dependency in parameter.source_paths():
        inputs.bind(dependency)
    complete = dict(FE=actual_fe, parameter125_127=actual_parameter)
    raw_complete = encoded(complete)
    write(out / "complete-actual-domains.json.gz", gzip.compress(raw_complete, 9, mtime=0))
    # Exercise the new complete-byte recorder with the original empty-Owner
    # decoder/verifier. This is an explicit synthetic control, not a native run.
    original_owner = original_repo / "tests/wrapped_scalar_resource_review/portable07b/owner_view05.py"
    owner_raw = inputs.bind(original_owner)
    replacements = [
        ("c436e21c45355891f8423f174a47e7c40fc8e1d6aef9a112043fac8787255d7a", parameter.load(helper / "command_dispatch.py", inputs.bind(helper / "command_dispatch.py"), "empty_owner_subject").SOURCE),
        ("0799496559ffdfb051e34bc7a543db238b81d09c970a5cb4a8235151e0335b74", "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"),
        ("wrapped-scalar07b-658", "current800-resource7-r4"), ("HTVSHP02", "HTSINT02"), ("HTOVSHP2", "HTOSIN02"),
    ]
    current = owner_raw
    edit_rows = []
    for old, new in replacements:
        before, after = old.encode(), new.encode()
        count = current.count(before)
        need(count > 0, "complete original Owner identity anchor")
        current = current.replace(before, after)
        edit_rows.append(dict(label="literal original Owner identity/tag", before_hex=before.hex(),
                              after_hex=after.hex(), count=count))
    evidence = out / "synthetic-empty-owner-control"
    evidence.mkdir()
    owner_path = evidence / "owner_view05.py"
    write(owner_path, current)
    owner_proof = dict(original_path=str(original_owner), original_sha256=sha(owner_raw),
        derived_path=owner_path.name, derived_sha256=sha(current), edits=edit_rows,
        whole_byte_inverse_exact=True, changed_definitions=["pin_profile", "decode_owner"])
    owner = load(owner_path, inputs.bind, "synthetic_empty_complete_original_owner")
    reader = load(helper / "resource_owner_binding.py", inputs.bind, "synthetic_empty_complete_owner_recorder")
    expected_empty = owner.decode_owner(b"", 0)
    capture = reader.install(owner, candidate, evidence, "r4", owner_proof, inputs.bind)
    observed_empty = owner.decode_owner(b"", 0)
    need(observed_empty == expected_empty, "original complete empty snapshot returned unchanged")
    captured = capture.finish()
    replay = reader.readback(evidence / "actual-owner-domains", inputs.bind)
    need(captured == replay and replay["observations"] == 1 and replay["unique_raw_owners"] == 1,
         "complete raw, original decode/verify and domain independently reproduce")
    write(out / "complete206-derivations.json.gz", gzip.compress(encoded(records), 9, mtime=0))
    inputs.recheck()
    report = dict(schema="heptatorch.actual2831.complete-source-domain-entry-check.v1",
        status="PASS_COMPLETE206_SOURCE_INVERSES_AND_ACTUAL_FE_PARAMETER_DOMAINS",
        original_files=206, whole_file_inverses=206, original_groups=35, original_cases=16365,
        explicit_derivation_files=len(records["files"]), whole_byte_identical_files=len(unchanged),
        observer_derivation=observer_proof, original7_owner_derivation=resource_proof,
        parameter_policy_derivation=policy_proof, FE_entry_derivation=fe_proof,
        actual_FE_prove_bodies_executed=True, actual_FE_selected=actual_fe["selected_functions"],
        actual_parameter_opcodes=actual_parameter["original_parameter_admission_opcodes"],
        complete_actual_source_proof=dict(bytes=len(raw_complete), sha256=sha(raw_complete),
                                         gzip_path="complete-actual-domains.json.gz"),
        synthetic_empty_owner_capture_and_independent_readback=replay,
        synthetic_control_is_native_or_original7_observation=False,
        actual_build_bound_entry_executed=False, actual_observer_configure_executed=False,
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False,
        all_inputs_unchanged=True, inputs=inputs.records)
    write(out / "report.json", encoded(report))
    print(json.dumps({name:report[name] for name in ("status", "original_files", "whole_file_inverses",
                                                  "actual_FE_selected", "actual_parameter_opcodes")}, sort_keys=True))


if __name__ == "__main__":
    main()
