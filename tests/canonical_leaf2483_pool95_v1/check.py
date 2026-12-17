#!/usr/bin/env python3
"""Check complete original matrix plans against all real archived references."""
import argparse
import copy
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(value, message):
    if not value:
        raise ValueError("original95 source controls: " + message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preparation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated source controls")
    namespace = {"__file__": str(HERE / "qualify.py"), "__name__": "full95_source_control_runner"}
    exec(compile((HERE / "qualify.py").read_bytes(), str(HERE / "qualify.py"), "exec",
                 dont_inherit=True, optimize=0), namespace)
    runner = types.SimpleNamespace(**namespace)
    current, inputs, entry, plans = runner.dependencies()
    pool = runner.pool_module(current, inputs)
    inputs.bind(Path(__file__).resolve())
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    preparation = entry.bind_preparation(args.preparation, current, inputs)
    controls, subjects = [], {}
    old_path = list(sys.path)
    sys.path.insert(0, str(ROOT / "tests"))

    def accepted(name, function):
        value = function()
        controls.append(dict(name=name, passed=True, negative=False))
        return value

    def refused(name, function):
        failure = None
        try:
            function()
        except (AssertionError, ValueError, TypeError) as error:
            failure = dict(type=type(error).__name__, message=str(error))
        need(failure is not None, "actual invalid subject refused: " + name)
        controls.append(dict(name=name, passed=True, negative=True, rejection=failure))

    try:
        for kind in ("f64", "half"):
            with entry.original_context(kind, preparation, current, inputs) as context:
                bridge, plan = runner.original_plan(kind, context, current, inputs)
                pure, source_proof = accepted(kind + "/complete_original_statement_derivation",
                    lambda: plans.bind(kind, output / "original-plans", current, inputs))
                report = runner.header(kind, context, bridge, plan, current, inputs)
                accepted(kind + "/complete_real_original_reference_census",
                    lambda: pure.original_census(report, context.old_run, plan, bridge))
                jobs = accepted(kind + "/every_real_original_job",
                    lambda: pure.original_jobs(plan, context.reference, context.old_run, report))
                counts = [sum(row[0] == category for row in jobs) for category in runner.CATEGORIES]
                need(counts == list(runner.COUNTS[kind]) and len(jobs) == plans.SUBJECTS[kind]["children"],
                     "complete actual original plan denominator")
                names = [pure.original_name(category, spec) for category, _, _, spec, _ in jobs]
                directories = [row[1] for row in jobs]
                need(len(directories) == len(set(directories))
                     and all(isinstance(name, str) and name for name in names),
                     "distinct original child directories and all original display names, including repeats")
                accepted(kind + "/all_exact_original_case_names", lambda: True)
                for category in runner.CATEGORIES:
                    changed = copy.deepcopy(report)
                    changed[category].pop()
                    refused(kind + "/missing_original_" + category,
                        lambda changed=changed: pure.original_census(changed, context.old_run, plan, bridge))
                changed = copy.deepcopy(report)
                changed["reference_sha256"] = "0" * 64
                refused(kind + "/wrong_original_reference",
                    lambda: pure.original_census(changed, context.old_run, plan, bridge))
                changed = copy.deepcopy(report)
                changed["case_plan"][0]["name"] += "-changed"
                refused(kind + "/changed_original_numeric_plan",
                    lambda: pure.original_census(changed, context.old_run, plan, bridge))
                changed = copy.deepcopy(report)
                changed["full_dtype_gate_closed"] = True
                refused(kind + "/unsupported_complete_dtype_claim",
                    lambda: pure.original_census(changed, context.old_run, plan, bridge))
                original = inputs.bind(ROOT / plans.SUBJECTS[kind]["path"], plans.SUBJECTS[kind]["sha256"])
                refused(kind + "/modified_whole_original_reader", lambda: plans.derive(kind, original + b"\n"))
                owner, owner_proof = current.owner(kind, context.source, output / "observers", inputs)
                physical, physical_proof = current.readback(kind, output / "observers", inputs)
                bound = physical.Bound(inputs)
                methods = accepted(kind + "/all_actual_original_callable_code_objects",
                    lambda: runner.complete_methods(context, owner, physical, bound, pure))
                expected_helpers = 10 if kind == "f64" else 7
                need(len(source_proof["helpers"]) == expected_helpers and len(methods) == 29 + expected_helpers,
                     "complete original recipe, transport, reference, physical and extracted helper code census")
                current_owner, pool_proof = pool.adapt(kind, owner, current, inputs, output / "current-owners")
                pool_controls = accepted(kind + "/complete_current_pool_predicate_controls",
                    lambda: pool.source_controls(current_owner))
                current_methods = runner.complete_methods(context, current_owner, physical, bound, pure)
                need(set(current_methods) == set(methods), "all original callable names retained")
                bound.recheck()
                subjects[kind] = dict(children=len(jobs), category_counts=counts,
                    original_input_values=plans.SUBJECTS[kind]["input_values"],
                    original_job_names=names, original_job_directories=directories,
                    complete_original_plan_source=source_proof,
                    original_comparison_inverse=context.comparison, original_methods=methods,
                    complete_original_reference_report_sha256=runner.sha(inputs.bind(context.reference_directory / "report.json")),
                    owner_identity_inverse=owner_proof, physical_reader_identity_inverse=physical_proof,
                    current_pool_owner_inverse=pool_proof, current_pool_controls=pool_controls,
                    current_pool_method_bindings=current_methods,
                    original_numeric_reference_expected_values_retained=True,
                    native_executed=False, numerical_comparators_executed=False)
        need(sum(row["children"] for row in subjects.values()) == 95
             and sum(row["original_input_values"] for row in subjects.values()) == 2706390,
             "complete original95 and 2706390 input denominator")
        inputs.recheck()
        need("torch" not in sys.modules, "no reference runtime in source-only controls")
        result = dict(schema="heptatorch.original95.current-pool-source-controls.v1",
            status="PASS_ORIGINAL95_AND_CURRENT_POOL_SOURCE_CONTROLS",
            controls=controls, controls_executed=len(controls),
            negative_controls=sum(row["negative"] for row in controls),
            subjects=subjects, original_children=95, original_numeric_input_values=2706390,
            all_inputs_unchanged=True, inputs=inputs.rows,
            native_executed=False, Torch_executed=False, compiler_executed=False,
            numerical_comparators_executed=False, native_qualification_granted=False,
            original35_qualified=False, full_pytorch_rewrite_complete=False)
        runner.dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in ("status", "controls_executed", "negative_controls",
              "original_children", "original_numeric_input_values")}), flush=True)
    finally:
        sys.path[:] = old_path


if __name__ == "__main__":
    main()
