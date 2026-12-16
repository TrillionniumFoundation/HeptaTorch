#!/usr/bin/env python3
"""Execute the complete frozen typed3104 collector with an explicit7200-second host deadline."""
import argparse
import hashlib
import importlib.util
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
_path = HERE / "admission.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "81642691d401b75a71db21082b4aad3a64f886790b1d0bff87c319bfda99fe3f":
    raise ValueError("complete deadline successor source admission")
_spec = importlib.util.spec_from_file_location("typed3104_actual_budget_admission", _path)
admission = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("deadline successor admission changed during import")
need, canonical = admission.need, admission.canonical


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("python", "wheel", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "host Python -I -S -B without optimization")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "original collector receives a new canonical output")
    inputs = admission.Inputs()
    sources = admission.source_inventory(inputs)
    original, derived, proof = admission.prepare(inputs)
    code = proof["actual_collector_code"]
    wrapper_code = admission.predicates.assert_actual_module(sys.modules[__name__])
    admission_code = admission.predicates.assert_actual_module(admission)
    result = dict(schema="heptatorch.typed3104-reference-host-budget.collection.v1",
        status="FAIL", original_failed_run=49707258197, diagnostic_run=49719827196,
        original_timeout_seconds=3600, actual_timeout_seconds=7200,
        wrapper_pid=os.getpid(), wrapper_argv=sys.orig_argv,
        complete_derivation=proof, actual_wrapper_code=wrapper_code,
        actual_admission_code=admission_code, complete_sources_before=sources,
        native_executed=False, Torch_executed_by_wrapper=False,
        original_reference_files_modified=False, original_failed_run_reclassified=False)
    try:
        original.main()
        collection = inputs.json(output / "report.json")
        receipt = inputs.json(output / "execution/runner.json")
        process = admission.completed(receipt, output / "execution", inputs)
        expected_argv = [str(args.python.resolve(strict=True)), "-I", "-B",
            str(admission.REFERENCE_DIR / "reference.py"), "--wheel", str(args.wheel.resolve(strict=True)),
            "--lock", str(args.python.resolve(strict=True).parent.parent / "strict-oracle.lock"),
            "--output", str(output / "observed")]
        need(collection["status"] == "PASS_FRESH_PRIVATE_ACTUAL_TYPED_TRIANGLE_LIFECYCLE3104_REFERENCE"
             and collection["cases"] == 3104
             and collection["counts"] == dict(success=3104, error=0, backward_success=24832, backward_error=0)
             and collection["process"] == process and collection["actual_process_pid"] == receipt["pid"]
             and collection["argv"] == receipt["argv"] == expected_argv
             and collection["all_inputs_unchanged"] is True,
             "entire unchanged original collector and actual frozen public reference succeeded in the real process")
        need(admission.collector_census(original, derived, proof) == code
             and admission.predicates.assert_actual_module(sys.modules[__name__]) == wrapper_code
             and admission.predicates.assert_actual_module(admission) == admission_code
             and admission.source_inventory(inputs) == sources,
             "all complete actual source, derived collector CodeTypes and wrapper predicates unchanged")
        result.update(status="PASS_COMPLETE_TYPED3104_REFERENCE_HOST_BUDGET7200",
            cases=3104, counts=collection["counts"],
            actual_torch_process_pid=receipt["pid"], actual_torch_argv=receipt["argv"],
            actual_supervisor_receipt=receipt, original_collection=admission.identity(inputs.read(output / "report.json")),
            original_reference_report=admission.identity(inputs.read(output / "observed/report.json")),
            original_complete_readback=admission.identity(inputs.read(output / "readback.json")),
            actual_supervisor_receipt_identity=process,
            complete_sources_after=sources, complete_inputs=inputs.recheck(),
            all_inputs_and_actual_CodeTypes_unchanged=True,
            complete_private_reference_custody_requires_separate_after_checks=True)
    except BaseException as exc:
        result.update(exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        if output.is_dir():
            available = {}
            for name in ("report.json", "execution/runner.json", "execution/runner.stdout",
                         "execution/runner.stderr", "observed/report.json"):
                path = output / name
                if path.is_file():
                    available[name] = admission.reference.identity(path)
            result["retained_original_outputs"] = available
            with (output / "budget-collection.json").open("x") as stream:
                stream.write(canonical(result) + "\n")
            print(canonical({key:result[key] for key in
                ("status", "actual_timeout_seconds", "original_failed_run_reclassified", "native_executed")}),
                  flush=True)


if __name__ == "__main__":
    main()
