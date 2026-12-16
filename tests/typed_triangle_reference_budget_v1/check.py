#!/usr/bin/env python3
"""Source-only controls for the complete original collector and exact new host deadline."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_path = HERE / "admission.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "81642691d401b75a71db21082b4aad3a64f886790b1d0bff87c319bfda99fe3f":
    raise ValueError("complete budget admission source")
_spec = importlib.util.spec_from_file_location("typed3104_budget_source_controls", _path)
admission = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("budget admission source changed during import")
need = admission.need


def workflow_inverse(inputs):
    record = inputs.json(HERE / "workflow-edits.json")
    original_path = admission.ROOT / ".github/workflows/hia-typed-triangle-reference.yml"
    original = inputs.read(original_path, admission.FROZEN[original_path.relative_to(admission.ROOT).as_posix()])
    current = inputs.read(admission.WORKFLOW)
    need(record["schema"] == "heptatorch.typed3104-reference-host-budget.workflow-inverse.v1"
         and record["original"] == admission.identity(original)
         and record["current"] == admission.identity(current)
         and len(record["edits"]) == 12,
         "entire original and actual budget successor workflows with exactly12 explicit integration edits")
    changed = original.decode()
    for edit in record["edits"]:
        need(changed.count(edit["before"]) == edit["count"], "whole workflow forward edit census")
        changed = changed.replace(edit["before"], edit["after"])
    need(changed.encode() == current, "entire actual successor workflow reconstructed")
    for edit in reversed(record["edits"]):
        need(changed.count(edit["after"]) == edit["count"], "whole workflow inverse edit census")
        changed = changed.replace(edit["after"], edit["before"])
    need(changed.encode() == original, "every original private preparation, custody and archive byte recovered")
    return dict(original=admission.identity(original), current=admission.identity(current),
                explicit_edits=12, whole_original_workflow_inverse=True)


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "host source-only Python -I -S -B")
    inputs = admission.Inputs()
    sources = admission.source_inventory(inputs)
    ledger = inputs.json(HERE / "source-edits.json")
    workflow = workflow_inverse(inputs)
    need(set(ledger["new_producers"]) == {"admission.py", "collect.py", "verify.py", "check.py"},
         "complete fixed new budget implementation source population")
    for name, expected in ledger["new_producers"].items():
        raw = inputs.read(HERE / name, expected)
        compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    original, derived, proof = admission.prepare(inputs)
    need(proof["actual_timeout_seconds"] == 7200 and proof["complete_original_source_inverse"] is True,
         "actual derived collector preserves the entire original source inverse")
    controls = []
    for kind in ("original-byte-identity", "different-deadline", "derived-byte-identity"):
        damaged = copy.deepcopy(ledger)
        if kind == "original-byte-identity":
            damaged["original"]["sha256"] = "0" * 64
        elif kind == "different-deadline":
            damaged["edit"]["after"] = damaged["edit"]["after"].replace("7200", "7201")
        else:
            damaged["derived"]["sha256"] = "0" * 64
        try:
            admission.rederive(inputs, damaged)
        except ValueError:
            controls.append(kind)
        else:
            raise ValueError("corrupt complete original collector derivation was accepted")
    before = original.main.__code__
    original.main.__code__ = before.replace(co_name="actual_replaced_collector_main")
    try:
        try:
            admission.collector_census(original, derived, proof)
        except ValueError:
            controls.append("real-actual-collector-CodeType-replacement")
        else:
            raise ValueError("actual replaced collector CodeType accepted")
    finally:
        original.main.__code__ = before
    try:
        admission.completed(dict(timeout_seconds=3600), HERE, inputs)
    except ValueError:
        controls.append("old-deadline-receipt-precondition")
    else:
        raise ValueError("old3600 deadline accepted by successor receipt condition")
    need(len(controls) == 5
         and admission.collector_census(original, derived, proof) == proof["actual_collector_code"],
         "all five source/actual-CodeType/receipt-precondition controls rejected and actual entry restored")
    constants = admission.predicates.code_constant_controls()
    stability = admission.predicates.code_reference_stability()
    need(admission.source_inventory(inputs) == sources, "all complete source inputs unchanged after controls")
    return dict(status="PASS_COMPLETE_TYPED3104_HOST_BUDGET7200_SOURCE_CONTROLS",
        original_failed_run=49707258197, diagnostic_run=49719827196,
        source_only=True, cases=3104, original_timeout_seconds=3600, actual_timeout_seconds=7200,
        complete_original_collector_derivation=proof, rejected_controls=controls,
        complete_typed_CodeType_controls=constants, complete_CodeType_stability=stability,
        complete_sources=sources, complete_workflow_inverse=workflow, complete_inputs=inputs.recheck(),
        original_reference_files_modified=False, actual_reference_or_native_executed=False,
        original_failed_run_reclassified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(admission.canonical(result) + "\n")
    print(admission.canonical({key:result[key] for key in
        ("status", "source_only", "cases", "actual_timeout_seconds", "rejected_controls",
         "original_reference_files_modified")}), flush=True)


if __name__ == "__main__":
    main()
