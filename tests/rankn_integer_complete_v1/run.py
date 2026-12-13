#!/usr/bin/env python3
"""Run or replay an entire frozen integer component on the fixed complete1646 image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("integer_complete_explicit_adapter", HERE / "adapters.py")
a = importlib.util.module_from_spec(spec)
exec(compile((HERE / "adapters.py").read_bytes(), str(HERE / "adapters.py"), "exec"), a.__dict__)


def write(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--component", choices=sorted(a.SPECS), required=True)
    parser.add_argument("--replay", type=Path)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    a.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "use Python -I -S -B")
    for name in ("binary", "build_report", "reference"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    args.output = args.output.resolve()
    a.need(not args.output.exists(), "fresh execution directory or replay report")
    if args.replay is not None:
        args.replay = args.replay.resolve(strict=True)
    captured = a.capture(args.component)
    reference = a.fixed_reference(args.component, args.reference)
    binder = a.binding()
    build = binder.bind_build(args.build_report, args.binary)
    original_path, execute, original, prepared, substitutions = a.prepare(args.component, bool(args.replay), binder)
    folder, _, count, native_status, replay_status = a.SPECS[args.component]
    if args.replay is not None:
        original_report = json.loads(a.read(args.replay / "report.json"))
        original_receipt = json.loads(a.read(args.replay / "adapter.json"))
        a.need(original_receipt["status"] == "PASS_COMPLETE_INTEGER_COMPONENT_ON1646"
               and original_receipt["build"] == original_report["identity"]["build"] == build,
               "replay binds this actual complete1646 native execution")
        a.need(original_receipt["reference"] == reference
               and original_report["status"] == native_status and original_report["cases"] == count,
               "same original reference and entire native population")
    receipt = dict(schema="heptatorch.rankn-integer-complete.execution.v1",
        status="PREPARED_NOT_EXECUTED", component=args.component, replay=bool(args.replay),
        build=build, reference=reference, source_files=captured,
        controller_original_sha256=a.sha(original), controller_executed_sha256=a.sha(prepared),
        complete_original_controller_byte_inverse=True,
        original_numerical_lifetime_resource_and_error_predicates_unchanged=True,
        full_original_population_required=True, delegated_binding="binding" if args.component == "unary" and not args.replay else None,
        substitutions=[dict(before=x.decode(), after=y.decode()) for x, y in substitutions],
        full_pytorch_rewrite_complete=False, parent_native_acceptance_inherited=False)
    old_argv = sys.argv
    if args.replay is None:
        sys.argv = [str(original_path), "--binary", str(args.binary), "--build-report", str(args.build_report),
                    "--reference", str(args.reference), "--output", str(args.output)]
    else:
        sys.argv = [str(original_path), "--native", str(args.replay), "--reference", str(args.reference),
                    "--output", str(args.output)]
    try:
        execute()
        result_path = args.output if args.replay else args.output / "report.json"
        result = json.loads(a.read(result_path))
        expected_status = replay_status if args.replay else native_status
        a.need(result["status"] == expected_status, "complete original execution or independent replay passed")
        if not args.replay:
            a.need(result["cases"] == count and result["full_matrix"] is True, "all original integer cases executed")
        else:
            a.need(result["reference_cases" if args.component == "unary" else "native_cases"] == count,
                   "all original integer cases independently replayed")
        a.need(binder.bind_build(args.build_report, args.binary) == build, "whole cold build stable after execution")
        a.need(a.fixed_reference(args.component, args.reference) == reference, "all original reference bytes stable")
        for relative, digest in captured.items():
            a.read(a.ROOT / relative, digest)
        receipt.update(status="PASS_COMPLETE_INTEGER_COMPONENT_REPLAY_ON1646" if args.replay else "PASS_COMPLETE_INTEGER_COMPONENT_ON1646",
                       native_executed_here=not bool(args.replay), torch_executed_here=False,
                       result_sha256=a.sha(a.read(result_path)), cases=count, frames=result["frames"])
    except BaseException:
        receipt.update(status="FAIL_INTEGER_COMPONENT_ON1646", traceback=traceback.format_exc())
        raise
    finally:
        sys.argv = old_argv
        if args.replay is not None:
            write(args.output.with_name(args.output.name + ".adapter.json"), receipt)
        elif args.output.is_dir():
            (args.output / "controller.original.py").write_bytes(original)
            (args.output / "controller.executed.py").write_bytes(prepared)
            write(args.output / "adapter.json", receipt)
    print(json.dumps({k: receipt[k] for k in ("status", "component", "replay", "cases", "frames")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
