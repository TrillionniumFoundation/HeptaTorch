#!/usr/bin/env python3
"""Run all31 original F32 sessions and both Bool extensions on fixed common2019."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import adapter as A
P = A.load(HERE / "profile.py", "sumf32_current2019_run_profile")
import read_record as R


def internal(path, expected):
    raw = A.read(path, expected)
    request = json.loads(raw)
    before = A.inventory()
    captures = []
    result, failure = None, None
    source_proof = None
    try:
        original, _, _, source_proof = A.load_fusion(capture_rows=captures)
        result = original.worker(path, expected)
        return result
    except BaseException as exc:
        failure = dict(type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        A.need(A.inventory() == before, "entire producer unchanged around original worker")
        R.dump(Path(path).parent / "current-source-captures.json", dict(
            schema="heptatorch.common2019.sumf32.observed-source-domain.v1",
            status=("FAIL" if failure else "PREPARED_SOURCE_DOMAIN_NOT_EXECUTED" if request["prepare_only"]
                    else "PASS_OBSERVED_SOURCE_DOMAIN_ONLY" if captures
                    else "NO_SOURCE_DOMAIN_OBSERVATIONS"),
            original_worker_exit=result, error=failure, request_sha256=A.sha(raw),
            producer_files=before, source_adaptation=source_proof, captures=captures,
            original_numerical_and_Owner_predicates_changed=False,
            source_domain_report_is_not_runtime_qualification=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "binary", "source", "build-report", "reference", "reader-directory", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    for name in ("source", "native", "build", "reference"):
        parser.add_argument("--expected-" + name + "-sha256", required=True)
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    A.need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
           and sys.dont_write_bytecode, "isolated assertion-enabled actual runner")
    for name, value in vars(args).items():
        if isinstance(value, Path):
            setattr(args, name, value.resolve())
    A.need(args.repository == A.ROOT, "own explicitly selected staged repository")
    A.need(args.expected_source_sha256 == P.SOURCE and args.expected_native_sha256 == P.IMAGE,
           "actual fixed2019 executable and source")
    args.output.mkdir(parents=True, exist_ok=False)
    inventory = A.inventory()
    request = {name: str(value) if isinstance(value, Path) else value for name, value in vars(args).items()}
    R.dump(args.output / "arguments.json", dict(arguments=request, producer_files=inventory, argv=sys.argv))
    custody = R.inputs()
    report = dict(schema="heptatorch.common2019.sumf32.full-run.v1", status="FAIL",
        native_executed=False, Torch_executed=False, prepare_only=args.prepare_only,
        source_sha256=P.SOURCE, native_sha256=P.IMAGE, producer_files=inventory,
        historical_observed_reference_used=True, fresh_Torch_reference_claimed=False,
        original_two_dtype_FAIL_records_retained=False, schema_closure=False, full_project_status="HOLD")
    code = 1
    try:
        _, before = P.complete_binding(args.build_report.parent, custody.bind, args.expected_build_sha256)
        R.dump(args.output / "build-before.json", before)
        original, _, _, adaptation = A.load_fusion()
        argv = [str(A.ROOT / "tests/sum_f32_review/fusion.py")]
        for name, value in request.items():
            if name == "prepare_only":
                if value:
                    argv.append("--prepare-only")
                continue
            if name == "output":
                value = str(args.output / "fusion")
            argv.extend(["--" + name.replace("_", "-"), str(value)])
        sys.argv = argv
        original_exit = original.main()
        inner_path = args.output / "fusion/original/report.json"
        if inner_path.is_file():
            report["native_executed"] = json.loads(custody.bind(inner_path))["native_executed"] is True
        A.need(original_exit == 0, "original complete fusion coordinator exit")
        original_report = json.loads(custody.bind(args.output / "fusion/report.json"))
        if args.prepare_only:
            A.need(original_report["status"] == "PREPARED_NOT_RUN"
                   and original_report["native_executed"] is False,
                   "preparation never transfers an earlier native PASS")
            qualification = None
        else:
            report["native_executed"] = True
            qualification = R.qualify_fusion(args.output, custody)
            R.dump(args.output / "qualification.json", qualification)
        _, after = P.complete_binding(args.build_report.parent, custody.bind, args.expected_build_sha256)
        R.dump(args.output / "build-after.json", after)
        A.need(before == after, "all117 artifacts and full ancestor/child proof unchanged")
        A.need(A.inventory() == inventory and custody.unchanged(), "all bound source and actual evidence unchanged")
        report.update(status="PREPARED_CURRENT2019_ORIGINAL_SUM17_NOT_RUN" if args.prepare_only
                      else "PASS_CURRENT2019_ORIGINAL_SUM17_AND_BOOL2",
            actual_build_sha256=args.expected_build_sha256, counts=qualification["counts"] if qualification else None,
            source_adaptation=adaptation, original_fusion_status=original_report["status"],
            source_transition=original_report["source_transition"],
            original_two_dtype_FAIL_records_retained=not args.prepare_only,
            build_before=before, build_after=after, inputs_unchanged=True, inputs=custody.rows,
            original_full_transition_recomputed_claim_changed=False)
        code = 0
    except BaseException as failure:
        report.update(status="FAIL", error=dict(type=type(failure).__name__, message=str(failure),
                                                traceback=traceback.format_exc()), inputs=custody.rows)
    R.dump(args.output / "report.json", report)
    print(json.dumps({key: report.get(key) for key in ("status", "counts", "native_executed", "error")}))
    return code


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--internal-worker":
        raise SystemExit(internal(sys.argv[2], sys.argv[3]))
    raise SystemExit(main())
