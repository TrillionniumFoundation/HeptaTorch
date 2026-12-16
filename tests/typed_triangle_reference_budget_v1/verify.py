#!/usr/bin/env python3
"""Read the exact new host deadline receipt together with every original private-reference custody input."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_path = HERE / "admission.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "81642691d401b75a71db21082b4aad3a64f886790b1d0bff87c319bfda99fe3f":
    raise ValueError("complete host deadline successor admission")
_spec = importlib.util.spec_from_file_location("typed3104_budget_readback_admission", _path)
admission = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("host deadline admission changed during readback import")
need, canonical = admission.need, admission.canonical


def bind_stream(path, expected, inputs):
    path = Path(path).resolve(strict=True)
    fact = admission.reference.identity(path)
    need(fact == expected and (str(path) not in inputs.rows or inputs.rows[str(path)] == fact),
         "every complete old and new custody input remains byte-identical")
    inputs.rows[str(path)] = fact
    return fact


def bind(collection_directory, custody_path):
    directory = Path(collection_directory).resolve(strict=True)
    custody_path = Path(custody_path).resolve(strict=True)
    inputs = admission.Inputs()
    sources = admission.source_inventory(inputs)
    original, derived, proof = admission.prepare(inputs)
    wrapper = inputs.json(directory / "budget-collection.json")
    collection = inputs.json(directory / "report.json")
    report = inputs.json(directory / "observed/report.json")
    readback = inputs.json(directory / "readback.json")
    receipt = inputs.json(directory / "execution/runner.json")
    custody = inputs.json(custody_path)
    process = admission.completed(receipt, directory / "execution", inputs)
    counts = dict(success=3104, error=0, backward_success=24832, backward_error=0)
    need(wrapper["schema"] == "heptatorch.typed3104-reference-host-budget.collection.v1"
         and wrapper["status"] == "PASS_COMPLETE_TYPED3104_REFERENCE_HOST_BUDGET7200"
         and wrapper["original_failed_run"] == 49707258197 and wrapper["diagnostic_run"] == 49719827196
         and wrapper["original_timeout_seconds"] == 3600
         and wrapper["actual_timeout_seconds"] == receipt["timeout_seconds"] == 7200
         and wrapper["cases"] == collection["cases"] == report["cases"] == 3104
         and wrapper["counts"] == collection["counts"] == report["counts"] == custody["counts"] == counts
         and wrapper["actual_supervisor_receipt"] == receipt
         and wrapper["actual_supervisor_receipt_identity"] == collection["process"] == process,
         "complete real new7200 deadline receipt and unchanged original3104 population")
    need(wrapper["original_collection"] == admission.identity(inputs.read(directory / "report.json"))
         and wrapper["original_reference_report"] == collection["reference_report"] ==
             admission.identity(inputs.read(directory / "observed/report.json"))
         and wrapper["original_complete_readback"] == collection["reference_readback"] ==
             admission.identity(inputs.read(directory / "readback.json")),
         "the whole original collection, actual-reference and readback reports are the same retained files")
    expected_argv = [collection["selected_private_python"], "-I", "-B",
        str(admission.REFERENCE_DIR / "reference.py"), "--wheel",
        str(Path(collection["selected_private_prefix"]) / "pytorch-reference-wheel.whl"), "--lock",
        str(Path(collection["selected_private_prefix"]) / "strict-oracle.lock"),
        "--output", str(directory / "observed")]
    need(receipt["argv"] == collection["argv"] == report["process"]["argv"] ==
             wrapper["actual_torch_argv"] == expected_argv
         and receipt["pid"] == collection["actual_process_pid"] == report["process"]["pid"] ==
             wrapper["actual_torch_process_pid"]
         and collection["status"] == "PASS_FRESH_PRIVATE_ACTUAL_TYPED_TRIANGLE_LIFECYCLE3104_REFERENCE"
         and report["status"] == "PASS_ACTUAL_PINNED_TORCH_TYPED_TRIANGLE_LIFECYCLE3104_REFERENCE"
         and custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_TRIANGLE_LIFECYCLE3104_REFERENCE"
         and custody["reference"] == readback
         and readback["status"] == "PASS_COMPLETE_ACTUAL_TORCH_TYPED_TRIANGLE_LIFECYCLE3104_REFERENCE_READBACK"
         and custody["actual_torch_collected_by_bound_producer"] is True
         and custody["all_complete_inputs_unchanged"] is True
         and custody["actual_torch_executed_by_reader"] is False
         and custody["native_executed_by_reader"] is False,
         "entire original actual public graph reader and private custody, with unchanged genuine child argv and PID")
    need(wrapper["complete_derivation"] == proof
         and wrapper["complete_sources_before"] == wrapper["complete_sources_after"] == sources
         and wrapper["all_inputs_and_actual_CodeTypes_unchanged"] is True
         and wrapper["native_executed"] is wrapper["Torch_executed_by_wrapper"] is False
         and wrapper["original_reference_files_modified"] is wrapper["original_failed_run_reclassified"] is False,
         "actual executed collector source, full19-field CodeTypes and complete old/new producer census")
    collector = admission.reference.load(HERE / "collect.py", "typed3104_whole_budget_collector_readback",
        sources[(HERE / "collect.py").relative_to(admission.ROOT).as_posix()]["sha256"])
    need(admission.predicates.assert_actual_module(collector) == wrapper["actual_wrapper_code"]
         and admission.predicates.assert_actual_module(admission) == wrapper["actual_admission_code"]
         and admission.collector_census(original, derived, proof) == proof["actual_collector_code"],
         "all actual wrapper, budget admission and entire derived collector predicates remain unchanged")
    for table in (collection["complete_inputs"], wrapper["complete_inputs"], custody["inputs"]):
        for path, expected in table.items():
            bind_stream(path, expected, inputs)
    for relative, expected in wrapper["retained_original_outputs"].items():
        path = (directory / relative).resolve(strict=True)
        need(path.is_relative_to(directory), "complete bounded original output identity")
        bind_stream(path, expected, inputs)
    need(admission.source_inventory(inputs) == sources,
         "entire source inventory unchanged after complete original private custody readback")
    complete = inputs.recheck()
    return dict(schema="heptatorch.typed3104-reference-host-budget.readback.v1",
        status="PASS_COMPLETE_TYPED3104_REFERENCE_HOST_BUDGET7200_READBACK",
        cases=3104, counts=counts, actual_timeout_seconds=7200, original_timeout_seconds=3600,
        actual_process_pid=receipt["pid"], actual_process_argv=receipt["argv"],
        actual_supervisor_receipt=process, complete_collector_derivation=proof,
        complete_collection_wrapper=admission.reference.identity(directory / "budget-collection.json"),
        complete_original_private_custody=admission.reference.identity(custody_path),
        reference=readback, complete_inputs=complete, all_inputs_unchanged=True,
        original_reference_files_modified=False, original_failed_run_reclassified=False,
        native_executed=False, Torch_executed=False, old_qualification_transferred=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collection", type=Path, required=True)
    parser.add_argument("--custody", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated unoptimized host reader")
    result = bind(args.collection, args.custody)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(result) + "\n")
    print(canonical({key:result[key] for key in
        ("status", "cases", "counts", "actual_timeout_seconds", "original_failed_run_reclassified")}),
        flush=True)


if __name__ == "__main__":
    main()
