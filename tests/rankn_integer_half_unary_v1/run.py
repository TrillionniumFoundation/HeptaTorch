#!/usr/bin/env python3
"""Execute unchanged original integer populations on a completely bound successor image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("integer_half_unary1660_explicit_adapter", HERE / "adapters.py")
a = importlib.util.module_from_spec(_spec)
exec(compile((HERE / "adapters.py").read_bytes(), str(HERE / "adapters.py"), "exec"), a.__dict__)


def write(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--component", choices=sorted(a.SPECS), required=True)
    parser.add_argument("--mode", choices=sorted({m for s in a.SPECS.values() for m in s["modes"]}), required=True)
    parser.add_argument("--execution", type=Path)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    a.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "run with Python -I -S -B and assertions enabled")
    for name in ("binary", "build_report", "reference"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    args.output = args.output.resolve()
    a.need(not args.output.exists(), "fresh original execution directory or replay report")
    a.need(args.mode in a.SPECS[args.component]["modes"], "existing original controller mode")
    native = args.mode in a.NATIVE_MODES
    a.need((args.execution is None) == native, "reader modes require one exact previous execution")
    if args.execution is not None:
        args.execution = args.execution.resolve(strict=True)
    captured = a.capture()
    reference = a.fixed_reference(args.component, args.reference)
    binder = a.binding(args.profile)
    build = binder.bind_build(args.build_report, args.binary)
    prepared = a.prepare(args.component, args.mode, binder)
    previous = None
    if not native:
        native_mode = a.expected_native_mode(args.mode)
        old_raw = a.read(args.execution / "report.json")
        previous_report = json.loads(old_raw)
        previous = json.loads(a.read(args.execution / "adapter.json"))
        a.need(previous["status"] == "PASS_INTEGER_REGRESSION_NATIVE_ON1660"
               and previous["component"] == args.component and previous["mode"] == native_mode,
               "successful actual original native producer of this reader input")
        a.need(previous["build"] == a.result_build(previous_report) == build
               and previous["reference"] == reference and previous["source_files"] == captured,
               "same actual complete native image, unchanged sources and exact original references")
        a.need(previous["result_sha256"] == a.sha(old_raw), "complete actual native report identity")
        a.check_result(args.component, native_mode, previous_report)
        prior_controller = a.prepare(args.component, native_mode, binder)
        a.need(a.read(args.execution / "controller.original.py") == prior_controller["original"]
               and a.read(args.execution / "controller.executed.py") == prior_controller["prepared"],
               "the exact admitted original producer and its full-source reversible adaptation")
    receipt = dict(schema="heptatorch.integer-half-unary1660.execution.v1",
        status="PREPARED_NOT_EXECUTED", component=args.component, mode=args.mode, profile=args.profile,
        build=build, reference=reference, source_files=captured,
        controller_original_sha256=a.sha(prepared["original"]),
        controller_executed_sha256=a.sha(prepared["prepared"]),
        complete_original_controller_byte_inverse=True,
        unchanged_function_and_class_bodies=prepared["unchanged_function_and_class_bodies"],
        delegated_build_binding=prepared["delegated"],
        substitutions=[dict(before=x.decode(), after=y.decode()) for x, y in prepared["substitutions"]],
        original_numerical_lifetime_resource_and_error_predicates_unchanged=True,
        full_original_population_required=True,
        parent_native_acceptance_inherited=False, full_pytorch_rewrite_complete=False,
        previous_native_receipt_sha256=a.sha(a.read(args.execution / "adapter.json")) if not native else None)
    argv = [str(prepared["path"])]
    if native:
        argv += ["--binary", str(args.binary), "--build-report", str(args.build_report)]
    else:
        argv += ["--native", str(args.execution)]
    if not (args.component == "dim_reduce" and args.mode == "resources-replay"):
        argv += ["--reference", str(args.reference)]
    argv += ["--output", str(args.output)]
    if args.component.startswith("index_select") and args.mode in ("native", "replay"):
        argv += ["--case-set", a.SPECS[args.component]["case_set"]]
    receipt["original_program_argv"] = argv
    old_argv = sys.argv
    sys.argv = argv
    try:
        prepared["execute"]()
        result_path = args.output / "report.json" if native else args.output
        result = json.loads(a.read(result_path))
        a.check_result(args.component, args.mode, result)
        if native:
            a.need(a.result_build(result) == build, "original report contains actual complete successor identity")
        a.need(binder.bind_build(args.build_report, args.binary) == build, "entire build remains unchanged")
        a.need(a.fixed_reference(args.component, args.reference) == reference, "all original reference bytes remain unchanged")
        a.need(a.capture() == captured, "the entire fixed original and adapter source population remains unchanged")
        receipt.update(status="PASS_INTEGER_REGRESSION_NATIVE_ON1660" if native else "PASS_INTEGER_REGRESSION_READER_ON1660",
                       native_executed_here=native, torch_executed_here=False,
                       result_sha256=a.sha(a.read(result_path)),
                       cases=a.SPECS[args.component]["cases"] if args.mode in ("native", "replay") else None,
                       frames=result.get("frames", result.get("original_frames")))
    except BaseException:
        receipt.update(status="FAIL_INTEGER_REGRESSION_ON1660", traceback=traceback.format_exc())
        raise
    finally:
        sys.argv = old_argv
        if native and args.output.is_dir():
            for name, raw in (("controller.original.py", prepared["original"]), ("controller.executed.py", prepared["prepared"])):
                with (args.output / name).open("xb") as stream:
                    stream.write(raw)
            write(args.output / "adapter.json", receipt)
        else:
            write(args.output.with_name(args.output.name + ".adapter.json"), receipt)
    print(json.dumps({k: receipt[k] for k in ("status", "component", "mode", "cases", "frames")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
