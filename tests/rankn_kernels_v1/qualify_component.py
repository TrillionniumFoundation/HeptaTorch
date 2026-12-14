#!/usr/bin/env python3
"""Execute complete frozen component gates on the combined native HIA image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPECS = {
    "unary": ("rankn_i64_unary", "run.py", "PASS_RANKN_I64_UNARY_NATIVE", 1295),
    "bitwise": ("rankn_i64_bitwise", "qualify.py", "PASS_RANKN_I64_BITWISE_NATIVE_TORCH_AND_LIFECYCLE", 2559),
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--component", choices=sorted(SPECS), required=True)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not sys.flags.optimize, "all original predicates must execute")
    for name in ("binary", "build_report", "reference", "output"):
        setattr(args, name, getattr(args, name).resolve())
    need(not args.output.exists(), "fresh output directory")
    folder, filename, expected_status, expected_cases = SPECS[args.component]
    original = ROOT / "tests" / folder / filename
    pins = json.loads((HERE / "controllers.json").read_text())["components"][args.component]
    captured = {}
    for relative, expected in pins.items():
        path = ROOT / relative
        raw = path.read_bytes()
        need(sha(raw) == expected, "exact original controller/helper: " + relative)
        captured[path] = raw
    need(original in captured and captured, "complete selected controller population")
    composer_path = ROOT / "tools/current_runtime/rankn_kernels_v1/compose.py"
    composer = load(composer_path, "combined_component_source")
    source, admission = composer.compose()
    need(admission["functions"] == 1466 and admission["complete_parent_inverse"]
         and all(layer["complete_inverse"] for layer in admission["layers"]),
         "complete combined source and all component inverses")
    need((args.build_report.parent / "runtime.hepta").read_bytes() == source,
         "actual compiled source equals reconstructed complete candidate")
    binder = load(HERE / "build_binding.py", "combined_component_binding")
    build = binder.bind_build(args.build_report, args.binary)
    need(build["source_sha256"] == sha(source) and build["functions"] == 1466,
         "exact complete candidate build")
    raw = captured[original]
    prepared = raw
    replacements = []
    if args.component == "bitwise":
        replacements = [
            (b'builder = module(HERE / "build_binding.py", "bitwise_cold_build_binder")',
             b'builder = COMBINED_BINDER'),
            (b'need(build_binding["functions"] == 1440, "complete 1440-function bitwise candidate")',
             b'need(build_binding["functions"] == 1466, "complete 1466-function combined candidate")'),
        ]
        for before, after in replacements:
            need(prepared.count(before) == 1 and after not in prepared, "one exact admission-only substitution")
            prepared = prepared.replace(before, after, 1)
        inverse = prepared
        for before, after in reversed(replacements):
            need(inverse.count(after) == 1, "one exact inverse substitution")
            inverse = inverse.replace(after, before, 1)
        need(inverse == raw, "complete original bitwise controller byte inverse")
        namespace = dict(__name__="combined_bitwise_controller", __file__=str(original), COMBINED_BINDER=binder)
        exec(compile(prepared, str(original), "exec"), namespace)
        execute = namespace["main"]
        delegation = None
    else:
        controller = load(original, "combined_" + args.component.replace("-", "_") + "_controller")
        controller.binding = binder
        delegation = "binding"
        execute = controller.main
    receipt = dict(schema="heptatorch.rankn-kernels.component-execution.v2",
        status="PREPARED_NATIVE_NOT_RUN", component=args.component, build=build,
        controller_original_sha256=sha(raw), controller_executed_sha256=sha(prepared),
        complete_controller_inverse=True, numerical_and_ownership_predicates_unchanged=True,
        full_original_component_population_required=True, delegated_attribute=delegation,
        admission_only_substitutions=[dict(before=a.decode(), after=b.decode()) for a, b in replacements],
        controller_files=pins, composer_sha256=sha(composer_path.read_bytes()),
        binder_sha256=sha((HERE / "build_binding.py").read_bytes()),
        recovered_adapter_revision=True, full_pytorch_rewrite_complete=False)
    old_argv = sys.argv
    sys.argv = [str(original), "--binary", str(args.binary), "--build-report", str(args.build_report),
                "--reference", str(args.reference), "--output", str(args.output)]
    try:
        execute()
        report = json.loads((args.output / "report.json").read_text())
        need(report["status"] == expected_status, "complete original component execution passed")
        need(report["cases"] == expected_cases, "all original component cases executed")
        for path, original_bytes in captured.items():
            need(path.read_bytes() == original_bytes, "original controller/helper stable during execution")
        need(binder.bind_build(args.build_report, args.binary) == build, "complete build stable after execution")
        final_source, _ = composer.compose()
        need(final_source == source, "complete composed source stable after execution")
        receipt.update(status="PASS_COMPLETE_COMPONENT_ON_COMBINED_IMAGE", native_executed_here=True,
                       report_sha256=sha((args.output / "report.json").read_bytes()))
    except BaseException:
        receipt.update(status="FAIL_COMPONENT_ON_COMBINED_IMAGE", traceback=traceback.format_exc())
        raise
    finally:
        sys.argv = old_argv
        if args.output.is_dir():
            (args.output / "controller.original.py").write_bytes(raw)
            (args.output / "controller.executed.py").write_bytes(prepared)
            (args.output / "combined-binding.py").write_bytes((HERE / "build_binding.py").read_bytes())
            (args.output / "combined-admission.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
