#!/usr/bin/env python3
"""Seal full33 metadata from two actual complete1009 cold builds.

This writes a new target only after the common physical/source reader admits
both builds. It grants no numeric matrix credit and reconstructs no lost report.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE_PROJECT = "tools/current_runtime/canonical1009_activations/project.py"
SOURCE_CONTRACT = "tools/current_runtime/canonical1009_activations/source-contract.json"
PROFILE_READER = "tools/current_runtime/successor_admission/profile.py"
PROFILE_INPUTS = "tools/current_runtime/successor_admission/frozen-inputs.json"
TAIL_READER = "tools/current_runtime/empty_saved_view_lifetime/validation/threshold_tail_readback_v2.py"
TAIL_READER_SHA256 = "27ed2235939e27eb4d85a39a89f4c4c00ea6342e8599b633b8c073a67ac9f23d"
TAIL_REPLAY = "tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
TAIL_REPLAY_SHA256 = "fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea"
PROFILE_SHA256 = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
PROFILE_INPUTS_SHA256 = "352ed86b0ce08eb9c7cd3cd433d8222ac382c292397c59a72c35e89e892c15bd"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def load(path, name, expected):
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1,
         "single-link physical source implementation")
    raw = path.read_bytes()
    need(sha(raw) == expected, "explicit entire implementation SHA256")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def run(args):
    need(sys.flags.isolated and not sys.flags.optimize, "isolated unoptimized source admission")
    need(not (HERE / "target.json").exists(), "a fresh target is required; no existing target is overwritten")
    need(not args.output.exists() and not args.output.is_relative_to(ROOT),
         "new physical configuration evidence outside the checkout")
    need(args.expected_profile_reader_sha256 == PROFILE_SHA256,
         "the complete frozen common physical reader is required")
    reader = load(ROOT / PROFILE_READER, "successor_extensions_configure_reader",
                  args.expected_profile_reader_sha256)
    inputs = reader.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(ROOT / PROFILE_READER, PROFILE_SHA256)
    inputs.bind(ROOT / PROFILE_INPUTS, PROFILE_INPUTS_SHA256)
    inputs.bind(ROOT / SOURCE_PROJECT, args.expected_source_project_sha256)
    inputs.bind(ROOT / SOURCE_CONTRACT, args.expected_source_contract_sha256)
    core = load(ROOT / SOURCE_PROJECT, "successor_extensions_configure_source",
                args.expected_source_project_sha256)
    profile, admission = reader.admit_pair(args.first, args.second, core.verify_source,
        expected_build_sha256=(args.expected_first_build_sha256, args.expected_second_build_sha256),
        bind=inputs.bind)
    need(profile["functions"] == 1009 and profile["units"] == 21
         and admission["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
         and admission["native_tool_processes"] == 44 and len(admission["full_byte_comparisons"]) == 44
         and admission["source_inverse"]["whole_actual_to_original800_source_chain_verified"] is True
         and admission["numerical_qualification_transferred"] is False,
         "the complete actual1009-to800 inverse and both real21-object cold builds")
    manifest_raw = inputs.bind(Path(profile["source_manifest"]), profile["manifest_sha256"])
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.complete-runtime-source.v1"
         and manifest["runtime"]["sha256"] == profile["source_sha256"]
         and manifest["runtime"]["functions"] == 1009 and len(manifest["units"]) == 21
         and "expected_native_sha256" not in manifest
         and all("expected_object_sha256" not in unit for unit in manifest["units"]),
         "the configuration first build uses the original unpinned complete source partition")
    partition = admission["source_partition_proof"]
    need(partition["all_unit_sources_reconstructed_byte_exact"] is True
         and partition["source_sha256"] == profile["source_sha256"],
         "independently replayed complete original partition")
    local_files = sorted(path for path in HERE.iterdir() if path.suffix in {".py", ".json", ".md"})
    required = {"project.py", "configure.py", "build_admission.py", "source_controls.py",
        "restore_wrappers.py", "metadata_controls.py", "threshold_source_admission.py",
        "threshold_readback.py", "legacy-inputs.json", "successor-derivations.json",
        "derivations.json", "runner-derivation.json", "README.md", "ci.py"}
    need(required <= {path.name for path in local_files} and all(path.name != "target.json" for path in local_files),
         "complete explicit adapter package before sealing")
    local = {path.name: sha(inputs.bind(path)) for path in local_files}
    repository = {
        SOURCE_PROJECT: args.expected_source_project_sha256,
        SOURCE_CONTRACT: args.expected_source_contract_sha256,
        PROFILE_READER: PROFILE_SHA256,
        PROFILE_INPUTS: PROFILE_INPUTS_SHA256,
        TAIL_READER: TAIL_READER_SHA256,
        TAIL_REPLAY: TAIL_REPLAY_SHA256,
    }
    for relative, digest in repository.items():
        inputs.bind(ROOT / relative, digest)
    # Every physical input is re-read before writing a new configuration.
    inputs.recheck()
    args.output.mkdir(parents=True, exist_ok=False)
    profile_raw, admission_raw = encoded(profile), encoded(admission)
    (args.output / "profile.json").write_bytes(profile_raw)
    (args.output / "admission.json").write_bytes(admission_raw)
    target = dict(schema="heptatorch.successor-extensions.target.v2", pin_index_version=2,
        functions=1009, objects=21, source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
        source_project=SOURCE_PROJECT, source_project_sha256=args.expected_source_project_sha256,
        source_contract=SOURCE_CONTRACT, source_contract_sha256=args.expected_source_contract_sha256,
        profile_reader=PROFILE_READER, profile_reader_sha256=PROFILE_SHA256,
        partition_name=manifest["name"], module_prefix=partition["module_prefix"],
        configuration_profile=profile, configuration_profile_sha256=sha(profile_raw),
        configuration_admission_path=str(args.output / "admission.json"),
        configuration_admission_sha256=sha(admission_raw),
        configuration_physical_admission_completed=True, source_manifest=manifest,
        object_order=profile["object_order"], object_sha256=profile["object_sha256"],
        local_inputs=local, repository_inputs=repository,
        old_absolute_build_dependencies_required=False,
        original33_numeric_matrices_executed=False, earlier_lost_execution_reports_reconstructed=False,
        every_pinned_target_reopened_and_hashed=True, numerical_qualification_transferred=False,
        canonical_credit=False, full_pytorch_rewrite_complete=False)
    with (HERE / "target.json").open("xb") as stream:
        stream.write(encoded(target))
    inputs.recheck()
    need((args.output / "profile.json").read_bytes() == profile_raw
         and (args.output / "admission.json").read_bytes() == admission_raw,
         "complete actual configuration evidence unchanged")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "output"):
        parser.add_argument("--" + name, type=lambda value:Path(value).resolve(), required=True)
    for name in ("source-project", "source-contract", "profile-reader", "first-build", "second-build"):
        parser.add_argument("--expected-" + name + "-sha256", required=True)
    args = parser.parse_args()
    target = run(args)
    print(json.dumps(dict(status="PASS_ACTUAL_CONFIGURATION_ONLY", functions=target["functions"],
        source_sha256=target["source_sha256"], native_sha256=target["native_sha256"],
        pin_index_version=2, numerical_qualification_transferred=False)), flush=True)


if __name__ == "__main__":
    main()
