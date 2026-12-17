#!/usr/bin/env python3
"""Prepare the complete original7 entry against two real image16 cold builds.

This explicitly scoped assembler preserves all206 observer inverses. It does
not replace the original full35 preparer: the complete2829 validation tree,
all33 source gates, F64 1124/1175 and the remaining original35 suites stay open.
The original194 resource sources and all four original reference members are
mandatory. Neither preparation nor a conditional source proof grants PASS.
"""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import tarfile
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
NATIVE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
DERIVE_SHA = "0c35001f07fe7bd0717f5b9aee06b55c162762ee007c8d1e4111e655fc933c23"
RESOURCE_PINS = "863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a"
REFERENCE_PINS = {
    "validation/current-runtime76-reference/complete.tar.xz": "ce4aff6daaf5bb727fa6a520cbecf98dd8e09e67ffffa6cb60171a210b82e490",
    "validation/current-runtime76-reference/manifest.json": "a3d49014e99b68a98a7cc41a787d4fa6102129b63aed720dc857b5d6e862ef4d",
    "validation/view-reshape-r4-native76/archive-location.json": "33df7752cb769610e6c30421e9154bca2168c696a0d67bf5422c8d699a05e444",
}
REFERENCE_MEMBERS = {
    "f3ecc9dd7db2ce8fbd0e424557ad5b95ac2e899a1c09cf38dad47e4fecc2b0c6": 2867710,
    "c0ddafbae6ea81bd98f6066bc867f71e0b6e8d4f73e6c5d7f15f7fe3d29569a3": 17863,
    "f4abe6a750ecc791b3a7bc7aa507b4c77eb0a2fcccf45b0c6a828db0e01490d3": 5680715,
    "cf569335f48624c1edf2f97a649200f2e792ebcef5b6f1df6bac73293ce02efc": 23382,
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("original7 complete image16 preparation: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical input path")
        before = path.stat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one ordinary whole input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, name) == getattr(after, name) for name in fields), "input stable during read")
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode),
                   physical={name:getattr(after, name) for name in fields})
        need(expected is None or row["sha256"] == expected, "fixed whole input: " + str(path))
        need(str(path) not in self.records or self.records[str(path)] == row, "bound input unchanged")
        self.records[str(path)] = row
        return raw

    def recheck(self):
        for path, row in list(self.records.items()):
            self.bind(path, row["sha256"])


def load(path, inputs, name, expected=None):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(inputs.bind(path, expected), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def prepare(admission_path, admission_sha, seed_manifest_path, seed_manifest_sha, output):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12), "CPython3.12 -I -S -B with every original assertion enabled")
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    seed_manifest = json.loads(inputs.bind(seed_manifest_path.resolve(strict=True), seed_manifest_sha))
    need(seed_manifest["schema"] == "heptatorch.original7.fixed-seed-files.v1"
         and seed_manifest["native_execution_performed"] is False, "explicit source-only seed inventory")
    seed = {}
    for relative, row in seed_manifest["files"].items():
        path = Path(relative)
        need(not path.is_absolute() and ".." not in path.parts and relative == path.as_posix(),
             "canonical repository-relative seed member")
        raw = inputs.bind(ROOT / path, row["sha256"])
        need(len(raw) == row["bytes"] and stat.S_IMODE((ROOT / path).stat().st_mode) == row["mode"],
             "entire fixed seed bytes and mode")
        seed[relative] = raw
    actual_members = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()}
    need(actual_members == set(seed), "the complete isolated seed inventory, without extra files")
    resource = json.loads(inputs.bind(ROOT / "tests/current_runtime_resources/sources.json", RESOURCE_PINS))
    need(len(resource["files"]) == 194, "all original194 resource source files")
    for relative, row in resource["files"].items():
        raw = inputs.bind(ROOT / relative, row["sha256"])
        need(len(raw) == row["bytes"] and stat.S_IMODE((ROOT / relative).stat().st_mode) == row["mode"],
             "all original194 source bytes and modes")
    for relative, digest in REFERENCE_PINS.items():
        inputs.bind(ROOT / relative, digest)
    reference_members = {}
    with tarfile.open(fileobj=io.BytesIO(seed["validation/current-runtime76-reference/complete.tar.xz"]), mode="r:xz") as archive:
        for member in archive:
            if member.isfile():
                raw = archive.extractfile(member).read()
                digest = sha(raw)
                if digest in REFERENCE_MEMBERS:
                    need(digest not in reference_members and len(raw) == REFERENCE_MEMBERS[digest],
                         "each entire original reference member once")
                    reference_members[digest] = dict(member=member.name, bytes=len(raw), mode=member.mode)
    need(set(reference_members) == set(REFERENCE_MEMBERS), "both complete original reference/probe pairs")
    admission_path = admission_path.resolve(strict=True)
    admission = json.loads(inputs.bind(admission_path, admission_sha))
    need(admission["schema"] == "heptatorch.successor.image16-two-cold-admission.v1"
         and admission["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
         and admission["numerical_qualification_transferred"] is False,
         "complete two-cold physical admission remains a separate source/build qualification")
    profile = admission["profile"]
    need((profile["source_sha256"], profile["native_sha256"], profile["functions"], profile["units"])
         == (SOURCE, NATIVE, 2831, 54), "one exact actual2831 runtime")
    output = output.absolute()
    need(output.resolve() == output and not output.exists() and not output.is_relative_to(ROOT),
         "new independent output outside the frozen seed")
    output.mkdir(parents=True)
    derive = load(HERE / "derive_sources.py", inputs, "resource7_all206_original_deriver", DERIVE_SHA)
    preparation = derive.derive(admission_path, admission_sha, output / "stage1")
    need(preparation["status"] == "PASS_COMPLETE206_SOURCE_INVERSES_ONLY"
         and preparation["actual_cold_profile_replayed"] is True, "real complete physical replay before adaptation")
    stage = output / "stage1"
    originals = {name:inputs.bind(stage / "original" / name, digest)
                 for name, digest in preparation["original_file_sha256"].items()}
    derived = {name:inputs.bind(stage / "candidate" / name, digest)
               for name, digest in preparation["derived_file_sha256"].items()}
    records = json.loads(inputs.bind(stage / "derivations.json"))
    rewrite = load(stage / "metadata/rewrite.py", inputs, "resource7_complete_whole_inverse")
    preparer = load(stage / "metadata/prepare.py", inputs, "resource7_original206_preparer")
    preparer.verify_derivations(originals, derived, records)
    stages = {}
    for filename, name in (("observer_domains.py", "constructor_observer"),
                           ("resource_owner_sources.py", "complete_owner"),
                           ("resource_source_entries.py", "complete_resource_source"),
                           ("resource_process_sources.py", "complete_original_process_identity"),
                           ("resource_backward_sources.py", "complete_original_backward_source_geometry")):
        helper = load(HERE / filename, inputs, "resource7_explicit_stage_" + name)
        stages[name] = helper.apply(derived, records, rewrite)
        preparer.verify_derivations(originals, derived, records)
    need(len(derived) == 206 and len(records["files"]) == 51
         and sum(derived[name] == originals[name] for name in originals) == 155,
         "all206 complete inverses and every unchanged155 file")
    # The frozen original control composer deliberately replaces one historical
    # import entry and separately retains its complete original module. Consume
    # that full explicit proof before applying the same original composition.
    control_proof = json.loads(inputs.bind(stage / "control-source-derivations.json"))
    compatibility = control_proof["compatibility_entry"]
    compatibility_relative = "tools/current_runtime/canonical933_admission/runtime.py"
    retained_relative = "tools/current_runtime/successor_admission/compatibility_original_runtime.py"
    compatibility_original = seed[compatibility_relative]
    compatibility_entry = seed["tools/current_runtime/successor_admission/compatibility_entry.py"]
    need(inputs.bind(stage / "candidate" / retained_relative) == compatibility_original
         and inputs.bind(stage / "candidate" / compatibility_relative) == compatibility_entry,
         "whole original module and explicit compatibility entry are both retained byte for byte")
    expected_compatibility = dict(schema="heptatorch.successor.explicit-runtime-entry-replacement.v1",
        actual_entry_relative=compatibility_relative, actual_entry_sha256=sha(compatibility_entry),
        actual_entry_bytes=len(compatibility_entry), retained_original_relative=retained_relative,
        original_source_sha256=sha(compatibility_original), original_source_bytes=len(compatibility_original),
        complete_forward_input_sha256=sha(compatibility_original),
        complete_forward_output_sha256=sha(compatibility_entry),
        complete_inverse_input_sha256=sha(compatibility_entry),
        complete_inverse_output_sha256=sha(compatibility_original),
        entire_module_replacement_explicit=True, original_runtime_functions_claimed_unchanged=False,
        historical_profile_or_native_identity_reused=False, numerical_qualification_transferred=False)
    need(compatibility == expected_compatibility, "every original explicit entry inverse field")
    fresh_helper_inputs = {}
    candidate = output / "candidate"
    candidate.mkdir()
    for relative, raw in seed.items():
        if relative not in derived:
            write(candidate / relative, raw, seed_manifest["files"][relative]["mode"])
    for path in sorted((stage / "candidate").rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(stage / "candidate").as_posix()
        if relative in derived:
            continue
        raw = inputs.bind(path)
        destination = candidate / relative
        if destination.exists():
            if relative == compatibility_relative:
                need(destination.read_bytes() == compatibility_original and raw == compatibility_entry,
                     "only the complete explicitly proven historical import entry is replaced")
                destination.unlink()
                write(destination, raw, stat.S_IMODE(path.stat().st_mode))
            else:
                need(destination.read_bytes() == raw, "existing seed and fresh complete helper agree: " + relative)
        else:
            write(destination, raw, stat.S_IMODE(path.stat().st_mode))
        fresh_helper_inputs[relative] = sha(raw)
    for relative, raw in derived.items():
        write(candidate / relative, raw, seed_manifest["files"][relative]["mode"])
    legacy = ROOT / "tools/current_runtime/successor_admission"
    original_prepare = load(legacy / "prepare_execution.py", inputs, "resource7_original_complete_transition_builder")
    transition_path = ROOT / "tools/current_runtime/canonical933_admission/transition.py"
    transition_raw = inputs.bind(transition_path)
    transition = load(transition_path, inputs, "resource7_original_complete_transition_reader")
    canonical = inputs.bind(ROOT / "tools/current_runtime/source/runtime.hepta", CANONICAL)
    actual = inputs.bind(Path(profile["build_directory"]) / "runtime.hepta", SOURCE)
    contract, delta, inverse = original_prepare.source_transition(canonical, actual, profile, transition)
    need(inverse["whole_round_trip_exact"] is True, "complete actual2831 to canonical800 inverse")
    adapted = json.loads(inputs.bind(stage / "profile.json"))
    need(adapted["derived_qualification_sha256"] == sha(derived["tools/current_runtime/qualification.py"]),
         "the actual full image16 reader is the complete derived original qualification")
    runtime_original = inputs.bind(ROOT / "tools/current_runtime/canonical933_admission/runtime.py")
    runtime, runtime_inverse = derive.edits(rewrite, runtime_original, [
        ("actual complete source unit count",
         'and profile["functions"] == contract["functions"] and profile["units"] == contract["units"] == 17,',
         'and profile["functions"] == contract["functions"] and profile["units"] == contract["units"] == 54,'),
        ("actual complete cold reader unit count",
         '(profile["source_sha256"], profile["native_sha256"], profile["functions"], 17),',
         '(profile["source_sha256"], profile["native_sha256"], profile["functions"], 54),'),
        ("actual cold object population description", "all17 objects", "all54 objects"),
        ("actual profile population description", "functions/17-object profile", "functions/54-object profile"),
    ])
    entries = load(HERE / "resource_source_entries.py", inputs, "resource7_final_complete_route_entries")
    command, command_inverse = entries.command_routes(inputs.bind(
        ROOT / "tools/current_runtime/canonical933_admission/command_routes.py"), rewrite)
    domains = load(HERE / "domain_sources.py", inputs, "resource7_full_independent_domain_entries")
    policy, policy_inverse = domains.parameter_policy(inputs.bind(legacy / "source_policy.py"), rewrite)
    fe, fe_inverse = domains.fe_owner(inputs.bind(ROOT / "tools/current_runtime/canonical933_admission/fe_routes.py"), rewrite)
    generated = {
        "runtime.py": runtime, "transition.py": transition_raw,
        "command_routes.py": command, "source_policy.py": policy, "fe_routes.py": fe,
        "original-inputs.json": inputs.bind(ROOT / "tools/current_runtime/canonical972_admission/metadata/original-inputs.json"),
        "actual-profile.json": encoded(adapted), "derivations.json": encoded(records),
        "source-transition.json": encoded(contract), "delta.hepta": delta,
    }
    target = candidate / "tools/current_runtime/successor_admission"
    for name, raw in generated.items():
        path = target / name
        if path.exists():
            old = path.read_bytes()
            need(old == seed.get(path.relative_to(candidate).as_posix()), "only unchanged copied helper may be replaced")
            path.unlink()
        write(path, raw)
    write(stage / "original/tools/current_runtime/source/runtime.hepta", canonical)
    # Declare every actual independent helper, including the full original frozen
    # observer helper population. The full resource194 source inventory remains
    # independently checked by the unchanged original resource qualifier.
    observer_pins = json.loads(inputs.bind(legacy / "frozen-observer-inputs.json"))
    helpers = dict(observer_pins)
    helpers.update(fresh_helper_inputs)
    for path in sorted((candidate / "tools/current_runtime/successor_image16_v1").rglob("*")):
        if path.is_file():
            helpers[path.relative_to(candidate).as_posix()] = sha(path.read_bytes())
    for name, raw in generated.items():
        if name not in ("actual-profile.json", "derivations.json", "source-transition.json", "delta.hepta"):
            helpers["tools/current_runtime/successor_admission/" + name] = sha(raw)
    for relative, expected in helpers.items():
        need(sha((candidate / relative).read_bytes()) == expected, "entire actual configured helper: " + relative)
    component_inputs = {name:row["sha256"] for name, row in admission["inputs"].items()}
    component_inputs[str(admission_path)] = admission_sha
    callback = admission["source_inverse_implementation"]
    component_inputs[callback["path"]] = callback["sha256"]
    for name, expected in component_inputs.items():
        inputs.bind(Path(name), expected)
    config = dict(schema="heptatorch.canonical-current-isolated-admission.v1",
        original_repository=str(stage / "original"), actual_profile_sha256=sha(encoded(adapted)),
        derivations_sha256=sha(encoded(records)), source_transition_sha256=sha(encoded(contract)),
        delta_sha256=sha(delta), runtime_implementation_sha256=sha(runtime),
        transition_implementation_sha256=sha(transition_raw),
        derived_qualification_sha256=adapted["derived_qualification_sha256"], helper_inputs=helpers,
        component_admission_inputs=component_inputs,
        additional_original_inputs={"tests/current_runtime_original35/observer.py":
            "b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"},
        actual_complete_source_admission_sha256=admission_sha,
        actual_source_partition_sha256=profile["source_partition_proof_sha256"],
        native_execution_performed_by_preparation=False, whole_pytorch_rewrite_complete=False,
        preparation_scope="complete original7 only; complete206 source inverses retained",
        full_original35_execution_inputs_complete=False, full_validation2829_materialized=False,
        independently_required_family_observation="PENDING")
    write(target / "run-config.json", encoded(config))
    # Exercise the real complete configuration and every registered observer
    # inverse after writing, without executing or substituting any native output.
    final_runtime = load(target / "runtime.py", inputs, "resource7_written_complete_runtime")
    final_runtime.configuration(inputs.bind)
    for relative in records["files"]:
        restored, proof = final_runtime.restore_observer(relative, inputs.bind(candidate / relative), inputs.bind)
        need(restored == originals[relative] and proof["whole_file_inverse_exact"], "written whole observer inverse")
    final_runtime.restore_canonical(actual, inputs.bind)
    # Execute the entire original37 obligation join before any recipe worker
    # starts. This retains all original recipe-side source checks as well.
    source_domain = load(candidate / "tools/current_runtime/successor_image16_v1/command_route_domain.py",
                         inputs, "resource7_written_complete_original37_source_preflight")
    complete37 = source_domain.resource_original_domain(final_runtime, inputs.bind)
    census = complete37["complete_actual_original37_obligations"]
    need(census["original_obligations"] == 37
         and census["explicitly_admitted_changed_bodies"] == 10
         and census["unchanged_complete_original_bodies"] == 27
         and len(census["every_original_obligation"]) == 37
         and len(complete37["obligations"]) == 10
         and complete37["family_trace_required"] is True
         and complete37["full_resource7_qualification_complete"] is False,
         "complete37 conditional source admission still grants no numerical or family qualification")
    complete37_raw = encoded(complete37)
    need(complete37 == json.loads(complete37_raw), "the entire original37 source proof has the same complete JSON representation")
    complete37_path = output / "complete-original37-conditional-source.json.gz"
    compressed37 = gzip.compress(complete37_raw, compresslevel=6, mtime=0)
    write(complete37_path, compressed37)
    need(gzip.decompress(inputs.bind(complete37_path, sha(compressed37))) == complete37_raw,
         "the complete original37 source proof survives full gzip EOF readback")
    preflight = dict(path=str(complete37_path), gzip_bytes=len(compressed37),
        gzip_sha256=sha(compressed37), json_bytes=len(complete37_raw), json_sha256=sha(complete37_raw),
        original_obligations=37, explicit_complete_relations=10, entire_original_bodies=27,
        full_source_proof_executed=True, all_original_recipe_source_checks_retained=True,
        family_trace_pending=True, native_execution_performed=False, numerical_qualification_transferred=False)
    backward_helper = load(candidate / "tools/current_runtime/successor_image16_v1/resource_backward_integration.py",
                           inputs, "resource7_written_complete_original24_backward_preflight")
    backward_record, _ = backward_helper.source_record(candidate, Path(profile["build_directory"]) / "runtime.hepta", inputs.bind)
    backward_source = backward_record["complete_source_proof"]
    need(backward_source["complete_24_obligations"]["function_count"] == 24
         and backward_source["complete_24_obligations"]["byte_identical_functions"] == 21
         and len(backward_source["complete_24_obligations"]["changed_functions"]) == 3
         and backward_source["complete_runtime_graph_join_executed_here"] is False,
         "all original24 backward obligations remain conditional on complete actual geometry observations")
    backward_raw = encoded(backward_record)
    need(backward_record == json.loads(backward_raw), "the entire backward source proof has the same complete JSON representation")
    backward_gzip = gzip.compress(backward_raw, compresslevel=6, mtime=0)
    backward_path = output / "complete-original24-backward-conditional-source.json.gz"
    write(backward_path, backward_gzip)
    need(gzip.decompress(inputs.bind(backward_path, sha(backward_gzip))) == backward_raw,
         "the complete original24 backward source proof survives full gzip CRC/EOF readback")
    backward_preflight = dict(path=str(backward_path), gzip_bytes=len(backward_gzip), gzip_sha256=sha(backward_gzip),
        json_bytes=len(backward_raw), json_sha256=sha(backward_raw), original_obligations=24,
        entire_original_bodies=21, explicit_complete_relations=3, full_source_proof_executed=True,
        all_original_recipe_source_checks_retained=True, every_original_geometry_observation_required=True,
        complete_runtime_graph_join_pending=True, native_execution_performed=False, numerical_qualification_transferred=False)
    inputs.recheck()
    report = dict(schema="heptatorch.original7.actual-image16-execution-preparation.v1",
        status="PREPARED_COMPLETE_ORIGINAL7_WITH_ALL206_INVERSES_ONLY",
        source_sha256=SOURCE, native_sha256=NATIVE, functions=2831, units=54,
        actual_complete_admission=dict(path=str(admission_path), sha256=admission_sha),
        actual_native_directory=profile["build_directory"], actual_native_build_sha256=profile["build_sha256"],
        candidate=str(candidate), original_files=206, explicit_derivations=51, unchanged_files=155,
        original_resource_source_files=194, original_resource_cases=7, original_resource_suites=3,
        original_reference_members=reference_members, complete206_source_stages=stages,
        runtime_derivation=runtime_inverse, command_derivation=command_inverse,
        parameter_derivation=policy_inverse, FE_derivation=fe_inverse,
        entire_actual_source_inverse=inverse, original_explicit_compatibility_entry=compatibility,
        complete_fresh_helper_inputs=fresh_helper_inputs, all_inputs_unchanged=True, inputs=inputs.records,
        complete_original37_source_preflight=preflight,
        complete_original24_backward_source_preflight=backward_preflight,
        actual_numerical_execution_performed=False, original7_qualified=False,
        complete_independent_native_process_capture_prepared=True,
        complete_case_and_original_process_population_join_prepared=True,
        family_observation_pending=True, all33_source_gates_executed=False,
        full_validation2829_materialized=False, full_original35_qualified=False,
        native_execution_performed=False, Torch_execution_performed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    write(output / "preparation.json", encoded(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--admission", type=Path, required=True)
    parser.add_argument("--expected-admission-sha256", required=True)
    parser.add_argument("--seed-manifest", type=Path, required=True)
    parser.add_argument("--expected-seed-manifest-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = prepare(args.admission, args.expected_admission_sha256, args.seed_manifest,
                     args.expected_seed_manifest_sha256, args.output)
    print(json.dumps({name:result[name] for name in ("status", "candidate", "original_files",
        "explicit_derivations", "original_resource_source_files", "original_resource_cases")}, sort_keys=True))


if __name__ == "__main__":
    main()
