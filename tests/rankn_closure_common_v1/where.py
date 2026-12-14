#!/usr/bin/env python3
"""Run all 48 retained where references on the explicitly bound clone1888 image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def support():
    path = HERE / "adapter.py"
    spec = importlib.util.spec_from_file_location("closure_common_where_adapter", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def run(args):
    a = support()
    a.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
           and not sys.flags.optimize, "original isolated unoptimized observer flags")
    admission = a.Admission(args.build_report, args.binary, args.reference)
    original_args = argparse.Namespace(expected_contract_sha256=a.PROFILE_SHA256,
        expected_native_sha256=admission.NATIVE, output=args.output)
    admission.qualify.main(original_args)
    raw = (args.output / "report.json").read_bytes()
    report = a.document(raw)
    a.need(report["source_sha256"] == admission.SOURCE and report["native_sha256"] == admission.NATIVE
           and report["functions"] == 1888 and report["native_processes"] == 48
           and report["counts"]["cases"] == 47 and report["counts"]["success"] == 45
           and report["counts"]["rejected"] == 2
           and report["counts"]["complete_snapshot_comparisons"] == 1953
           and report["counts"]["protocol_refusals"] == 82
           and report["counts"]["protocol_acceptances"] == 1
           and report["all48_upstream_compatible"] is False,
           "entire original finite controller completed without a weaker aggregate")
    (args.output / "report.json").rename(args.output / "original-predicate-report.json")
    inventory = admission.capture_sources(args.output)
    a.save(args.output / "producer-manifest.json", inventory)
    census = {p.relative_to(args.output).as_posix(): admission.file_digest(p)
              for p in sorted(args.output.rglob("*")) if p.is_file()}
    a.save(args.output / "common-records.json", dict(
        schema="heptatorch.closure-common.where48.complete-records.v1", files=census))
    result = dict(schema="heptatorch.closure-common.where48.native.v1",
        status="PASS_CLONE1888_WHERE48_ORIGINAL_FINITE_POPULATION",
        production_profile=admission.profile["name"], qualification_profile_sha256=a.PROFILE_SHA256,
        build=admission.build, reference_path=str(admission.reference),
        reference_cases=48, native_cases=47, numerical_successes=45, operator_refusals=2,
        reference_only_constructor_indices=[40], protocol_refusals=82, protocol_acceptances=1,
        late_failure_transactions=8, native_processes=48, snapshot_comparisons=1953,
        frames=report["frames"], owner_observations=report["owner_observations"],
        owner_objects=report["owner_objects"], rollback_bytes=report["rollback_bytes"],
        readonly_bytes=report["readonly_bytes"], counts=report["counts"],
        original_predicate_report_sha256=a.sha(raw),
        common_records_sha256=a.sha((args.output / "common-records.json").read_bytes()),
        producer_manifest_sha256=a.sha((args.output / "producer-manifest.json").read_bytes()),
        migrated_route=dict(old=162, new=200, operation="where.self"),
        complete_original_numerical_owner_protocol_predicates=True,
        complete_request_response_and_owner_bytes_retained=True,
        historical_source_admission_reused=False, historical_native_qualification_transferred=False,
        all48_reference_rows_accounted=True, all48_upstream_compatible=False,
        full_thirteen_routes_qualified=False, native_executed=True, torch_executed=False,
        full_pytorch_rewrite_complete=False)
    a.save(args.output / "report.json", result)
    admission.finish_inputs(admission.ledger)
    print(json.dumps({key: result[key] for key in (
        "status", "reference_cases", "native_cases", "numerical_successes", "operator_refusals",
        "protocol_refusals", "protocol_acceptances", "native_processes", "snapshot_comparisons",
        "frames", "owner_observations")}, sort_keys=True))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=lambda p: Path(p).absolute(), required=True)
    parser.add_argument("--reference", type=lambda p: Path(p).absolute())
    args = parser.parse_args()
    run(args)


if __name__ == "__main__":
    main()

