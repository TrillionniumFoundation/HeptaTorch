#!/usr/bin/env python3
"""Replay original131 and check actual Tensor-kind1/Saved-kind5 offset fields."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

SOURCE = "2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a"
IMAGE = "f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e"
COORDINATOR = "14cd9feae305dba25ebc1f59cc44aed7eaa9aa4f7b41d99cec69de98e258f75b"
FROZEN_BINDING = "744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a"
HERE = Path(__file__).resolve().parent

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("source-root", "build", "records", "independent-records", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated assertion-enabled complete pure supplement")
    root, build, records, independent = [p.resolve(strict=True) for p in
        (args.source_root, args.build, args.records, args.independent_records)]
    output = args.output.absolute()
    need(not output.exists() and all(not output.is_relative_to(p) and not p.is_relative_to(output)
        for p in (root, build, records, independent)), "fresh separate supplement output")
    output.mkdir(parents=True, exist_ok=False)
    repository = root / "repository"
    selected = repository / "tests/triangle_write_views_original_generator131_v1"
    sys.path.insert(0, str(repository / "tests"))
    outer_raw = (selected / "coordinator.py").read_bytes()
    need(sha(outer_raw) == COORDINATOR, "whole qualified original131 outer reader")
    spec = importlib.util.spec_from_file_location("generator2350_corrected_domain_outer", selected / "coordinator.py")
    outer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(outer)
    original, outer_inverse, unused = outer.module(repository)
    source_before = original.source_census(root)
    package, tool = root / "qualifier2350-v1", root / "abi16-pair"
    admission = original.load(package / "admission.py", "generator2350_corrected_domain_original_inputs")
    inputs = admission.Inputs()
    inputs.bind(selected / "coordinator.py", COORDINATOR)
    inputs.bind(Path(__file__))
    offset_path = HERE / "offsets.py"
    offset_raw = inputs.bind(offset_path)
    offset_spec = importlib.util.spec_from_file_location("generator2350_original_scanner_derivation", offset_path)
    offset_wrapper = importlib.util.module_from_spec(offset_spec)
    offset_spec.loader.exec_module(offset_wrapper)
    need(inputs.bind(offset_path) == offset_raw, "same entire scanner derivation")
    scanner, scanner_inverse = offset_wrapper.derive(inputs.bind)
    field_controls = scanner.selfcheck()
    source = inputs.bind(build / "runtime.hepta", SOURCE)
    inputs.bind(build / "heptatorch", IMAGE)
    historical = inputs.bind(repository / "tools/current_runtime/source/runtime.hepta", scanner.BASELINE)
    role_contract = scanner.source_contract(source, historical)
    top = json.loads(inputs.bind(records / "report.json"))
    prior = json.loads(inputs.bind(records / "pure-readback.json"))
    raw = json.loads(inputs.bind(records / "native-original131/report.json"))
    independent_report = json.loads(inputs.bind(independent / "report.json"))
    need(top["status"] == "PASS_WRITE_VIEWS2350_ORIGINAL_GENERATOR131"
         and prior["status"] == "PASS_COMPLETE_ORIGINAL131_PURE_READBACK"
         and raw["status"] == "PASS_CURRENT2350_GENERATOR131" and raw["cases"] == 131
         and independent_report["status"] == "PASS_COMPLETE_ORIGINAL131_INDEPENDENT_PURE_READBACK"
         and independent_report["whole_original_pure_report_equal"] is True,
         "all complete actual and independent original131 reports")
    need(source_before == top["source_before"] == top["source_after"],
         "entire actual frozen source-stage population unchanged")
    need(independent_report["original_report"] == outer.identity(inputs.bind(records / "report.json")),
         "independent report bound to this exact native coordinator")
    context = json.loads(inputs.bind(selected / "context.json"))
    stack = Path(context["pair_first"])
    pure = original.load(package / "original_reader.py", "generator2350_corrected_domain_original_pure")
    build_sha = sha(inputs.bind(build / "build.json"))
    counts = pure.qualify_generator131(raw, repository, build, build_sha, records / "native-original131",
        package, root / "candidate712", root / "original26", tool, stack, inputs)
    need(counts == prior["counts"] == top["counts"] == independent_report["counts"]
         and counts["cases"] == 131, "all original numerical, Owner, ABI and dispatch predicates")
    frozen = original.load(repository / "tests/common2019_sum_f32_v1/source_binding.py",
        "generator2350_frozen_original_domain_scanner", FROZEN_BINDING)
    inputs.bind(repository / "tests/common2019_sum_f32_v1/source_binding.py", FROZEN_BINDING)
    observations, old_domains = [], []
    totals = dict(observations=0, empty_owners=0, observations_with_live_Saved=0,
        live_Tensor_rows_across_observations=0, live_Saved_rows_across_observations=0,
        live_Weak_rows_across_observations=0, maximum_Tensor_byte_offset=0,
        maximum_Saved_byte_offset=0, maximum_Tensor_or_Saved_byte_offset=0)
    for group in ("oracle24", "native11", "entry59", "dispatch"):
        for child in raw["groups"][group]["native_children"]:
            for frame in child["frames"]:
                for phase in ("owner_before", "owner_after"):
                    row = frame[phase]
                    if row["family"] != "tensor":
                        continue
                    snapshot = json.loads(pure.payload(records / "native-original131" / group / "native",
                        row["decoded"], inputs, compressed=True))
                    old_domains.append(frozen.verify_observed_domain(snapshot))
                    result = scanner.verify_offsets(snapshot)
                    totals["observations"] += 1
                    totals["empty_owners"] += int(result["empty_owner"])
                    totals["observations_with_live_Saved"] += int(result["saved_rows"] > 0)
                    for role, field in (("Tensor", "tensor_rows"), ("Saved", "saved_rows"), ("Weak", "weak_rows")):
                        totals["live_" + role + "_rows_across_observations"] += result[field]
                    for field in ("maximum_Tensor_byte_offset", "maximum_Saved_byte_offset",
                                  "maximum_Tensor_or_Saved_byte_offset"):
                        totals[field] = max(totals[field], result[field])
                    observations.append(dict(index=len(observations), group=group, phase=phase,
                        complete_original_owner_record=row, corrected_offsets=result))
    need(old_domains == prior["observed_tensor_domains"]
         and len(observations) == top["tensor_domain_observations"]
         == independent_report["tensor_domain_observations"] == 13,
         "all and only thirteen complete original Tensor Owner observations")
    source_after = original.source_census(root)
    checks = inputs.unchanged()
    need(source_before == source_after and checks and all(checks.values()),
         "every complete original source and raw evidence file unchanged")
    report = dict(schema="heptatorch.write-views2350.generator131.corrected-saved-domain.v1",
        status="PASS_ORIGINAL131_FULL_REPLAY_AND_CORRECT_SAVED_DOMAIN",
        source_sha256=SOURCE, native_sha256=IMAGE, counts=counts,
        actual_native_report=outer.identity(inputs.bind(records / "native-original131/report.json")),
        actual_coordinator_report=outer.identity(inputs.bind(records / "report.json")),
        original_pure_report=outer.identity(inputs.bind(records / "pure-readback.json")),
        independent_report=outer.identity(inputs.bind(independent / "report.json")),
        source_stage_manifest=source_before["manifest"], source_stage_files=len(source_before["files"]),
        scanner_derivation=scanner_inverse, source_role_contract=role_contract, field_selection_controls=field_controls,
        corrected_domain=totals, observations=observations, all_original131_predicates_reexecuted=True,
        complete_original_domains_preserved=True, all_true_Saved_fields_checked=True, Weak_used_as_Saved=False,
        no_live_Saved_rows_observed=totals["live_Saved_rows_across_observations"] == 0,
        source_domain_is_observed_finite_scope_only=True,
        inputs=inputs.rows, all_inputs_unchanged=checks, native_executed=False, Torch_executed=False,
        independent_CI_qualified=False, full_pytorch_rewrite_complete=False)
    dump(output / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "counts", "corrected_domain",
        "source_stage_files", "no_live_Saved_rows_observed")}, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
