#!/usr/bin/env python3
"""Pin all three complete fresh Half references after their explicit metadata-only readers."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
spec = importlib.util.spec_from_file_location("half_reference_metadata_pinning", HERE / "reference_metadata.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
q = m.q
g = q.load(BASE / "pin_reference.py", "half_complete_capsule_file_reader")
FAMILIES = ("half_compare", "half_classify", "half_unary")
MANIFEST = HERE / "reference-pins.json"


def producer():
    paths = [HERE / "pin_reference.py", HERE / "reference_metadata.py", BASE / "pin_reference.py",
             BASE / "reference.py", BASE / "support.py", BASE / "worker.py", BASE / "frozen.json"]
    return {str(path.relative_to(q.ROOT)):q.record(path) for path in paths}


def capture(family, directory):
    directory = Path(directory).resolve(strict=True)
    custody, original = m.reference_context(family, directory)
    before = g.files(directory)
    reader, proof, derived = m.selected_native(family, directory)
    samples, rows, report = reader.reference_rows(original)
    fixed = q.frozen()["families"][family]
    field = "half_results" if family == "half_unary" else "bool_results"
    q.need(len(samples) == len(rows) == fixed["reference_cases"] == report["cases"]
           and report["calls"] == fixed["reference_calls"] and report[field] == fixed["result_elements"],
           "complete fixed original Half reference and exact result census")
    q.need(g.files(directory) == before and m.reference_context(family, directory) == (custody, original),
           "all original reference and complete custody bytes unchanged through the metadata reader")
    inputs = q.document(q.read(directory / "inputs.json"))
    outer = directory.parent / "processes" / family
    process_files = g.outer_process(outer, family, inputs)
    return dict(directory=str(directory), files=before, outer_process=dict(directory=str(outer), files=process_files),
                cases=report["cases"], calls=report["calls"], result_elements=report[field],
                complete_inventory_counts=custody["complete_inventory_counts"], metadata_inverse=proof,
                complete_original_numerical_reference_reader_executed=True)


def verify_selected(family, directory):
    value = q.document(q.read(MANIFEST))
    q.need(value["schema"] == "heptatorch.clone-half-extended.observed-reference-pins.v1"
           and value["status"] == "PASS_THREE_COMPLETE_ACTUAL_HALF_REFERENCE_PINS"
           and set(value["families"]) == set(FAMILIES) and value["producer"] == producer(),
           "same full three-family observed manifest and actual pin producers")
    selected = value["families"][family]
    directory = Path(directory).resolve(strict=True)
    q.need(str(directory) == selected["directory"] and g.files(directory) == selected["files"],
           "all bytes of the complete fixed fresh Half reference capsule")
    custody, original = m.reference_context(family, directory)
    inputs = q.document(q.read(directory / "inputs.json"))
    outer = selected["outer_process"]
    q.need(g.outer_process(Path(outer["directory"]), family, inputs) == outer["files"],
           "exact complete actual outer Half custody process and dual streams")
    unused, proof, derived = m.selected_native(family, directory)
    q.need(proof == selected["metadata_inverse"] and selected["complete_original_numerical_reference_reader_executed"] is True,
           "same closed exact source inverse and independently executed original numerical reader")
    q.need(custody["cases"] == selected["cases"] and custody["calls"] == selected["calls"]
           and custody["complete_inventory_counts"] == selected["complete_inventory_counts"],
           "same complete original Half population and independently derived private file sets")
    return custody, original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=MANIFEST)
    args = parser.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "pure source-only saved-evidence reader with assertions")
    q.need(not args.output.exists(), "fresh observed Half manifest without replacing historical evidence")
    sources = producer()
    records = {family:capture(family, args.reference_root / family) for family in FAMILIES}
    q.need(producer() == sources, "all complete actual pin sources unchanged")
    value = dict(schema="heptatorch.clone-half-extended.observed-reference-pins.v1",
                 status="PASS_THREE_COMPLETE_ACTUAL_HALF_REFERENCE_PINS", producer=sources, families=records,
                 original_source_files_modified=False, original_reference_files_rewritten=False,
                 historical_counts_or_inode_fabrication=False, private_environment_scanned_here=False,
                 torch_executed_here=False, native_executed_here=False, runtime_qualified=False,
                 full_pytorch_rewrite_complete=False)
    q.save(args.output, value)
    print(json.dumps(dict(status=value["status"], families={name:dict(cases=row["cases"], calls=row["calls"],
                     result_elements=row["result_elements"]) for name,row in records.items()},
                     manifest=q.record(args.output)), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
