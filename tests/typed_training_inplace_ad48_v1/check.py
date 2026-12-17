#!/usr/bin/env python3
"""Whole source and original-model/control inverses; optional actual physical reference read."""
import argparse
import ast
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding
import derive
import reference
import run
import gate_stage


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--physical-reference", action="store_true")
    args = parser.parse_args()
    binding.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__, "complete isolated source reader")
    args.output.mkdir(parents=True, exist_ok=False)
    before = {str(path): binding.identity(path) for path in binding.source_paths()}
    for path in binding.source_paths():
        if path.suffix == ".py":
            compile(binding.read(path), str(path), "exec")
    old, cold = binding.original_binding(Path("/tmp/HeptaTorch-typed-training2975-source-v1/repository"))
    module, ref = reference.model_module()
    cases = module.recipes()
    binding.need(len(cases) == 48 and {c["dtype"] for c in cases} == {0, 4, 5, 6}
                 and {c["mode"] for c in cases} == set(module.MODES), "whole48 original recipe population")
    run_text, coordinator = run.effective()
    resource_text, resource = gate_stage.effective()
    def definition(path, name):
        tree = ast.parse(binding.read(path))
        return ast.dump(next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name), include_attributes=False)
    binding.need(definition(HERE / "engine.py", "refusal") == definition(binding.ROOT / "tests/common2699_f64_factory_successor_v1/engine.py", "refusal"), "entire original Owner/maps rollback predicate AST")
    for name, text in (("complete-derived-coordinator.py", run_text), ("complete-derived-resource.py", resource_text)):
        with (args.output / name).open("x") as stream:
            stream.write(text)
    proofs = dict(cold=cold, reference=ref, coordinator=coordinator, resource=resource)
    binding.save(args.output / "complete-inverses.json", proofs)
    physical = None
    if args.physical_reference:
        actual_cases, rows, physical = reference.read_reference(reference.REFERENCE)
        binding.need(cases == actual_cases and len(rows) == 48, "whole actual48 physical reference")
        binding.save(args.output / "complete-reference.json", physical)
    after = {path: binding.identity(path) for path in before}
    binding.need(before == after, "every source input unchanged")
    report = dict(schema="heptatorch.typed2990.original48.source-preflight.v1",
        status="PASS_COMPLETE_SOURCE_AND_ACTUAL_H_REFERENCE" if physical is not None else "PASS_COMPLETE_SOURCE_ONLY",
        complete_source_inputs=before, all_complete_inputs_unchanged=True, complete_inverses=proofs,
        cases=48, graphs=288, inplace_calls=96, backwards=384, genuine_saved_errors=96,
        whole_original_rollback_AST_unchanged=True, full_native_or_Torch_executed=False,
        numerical_qualification_granted=False, actual_physical_reference_read=physical is not None)
    binding.save(args.output / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "cases", "backwards", "actual_physical_reference_read")}))


if __name__ == "__main__":
    main()
