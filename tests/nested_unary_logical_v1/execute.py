"""Append the full seven-dtype logical populations to an admitted same-image qualification."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REQUIRED = {
    "reference-int32-logical230", "native-int32-logical230", "replay-int32-logical230",
    "reference-int32-axes231", "native-int32-axes231", "replay-int32-axes231",
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source_check(inputs=None):
    checker = load(HERE / "native_check.py", "logical2371_complete_source_only_preflight")
    proof = checker.check()
    if inputs is not None:
        for path, fact in proof["complete_inputs"].items():
            inputs.read(path, fact)
    return proof


def execute(stage, inputs, application, prefix, wheel, binary, baseline, references, native, output):
    need(__debug__ and len(REQUIRED) == 6, "all six added complete logical stages required")
    checker = load(HERE / "native_check.py", "int32_logical_full_source_preflight_for_execution")
    preflight = checker.check()
    adapter = load(HERE / "native_adapters.py", "int32_logical_full_execution_adapter")
    _, derivation = adapter.derive()
    for path, fact in preflight["complete_python_sources"].items():
        inputs.read(path, fact)
    for path, fact in derivation["complete_inputs"].items():
        inputs.read(path, fact)
    expected_image = baseline["artifacts"]["heptatorch"]
    need(binary == application / "native/heptatorch"
         and expected_image["sha256"] == baseline["native_sha256"]
         and baseline["functions"] == 2371, "one exact complete native2371 image")
    completed, results = set(), {}
    def selected(label, *args, **kwargs):
        need(label in REQUIRED and label not in completed, "exact complete extended stage census")
        result = stage(label, *args, **kwargs)
        completed.add(label)
        return result
    for family, label, total, added, calls, gradients, structural in (
        (230, "int32-logical230", 568, 79, 1704, 30, 24),
        (231, "int32-axes231", 330, 45, 13960, 530, 330),
    ):
        package = "rankn_int32_logical" + str(family) + "_v1"
        ref, target = references / label, native / label
        for name in ("cases.py", "reference.py", "collect_reference.py", "native.py", "replay.py"):
            inputs.read(ROOT / "tests" / package / name)
        reference = selected("reference-" + label, "tests/" + package + "/collect_reference.py",
            ["--python", prefix / "bin/python3.12", "--wheel", wheel, "--output", ref],
            ref / "report.json", "PASS_PINNED_TORCH_REFERENCE",
            {"cases": total, "reduction_calls": 2*calls,
             "grad_input_cases": 5, "grad_input_reduction_calls": gradients,
             "torch_version": "2.15.0+cpu", "torch_git": "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
             "complete_installed_members_unchanged": True, "installed_members": 12567,
             "native_executed": False})
        executor = adapter.program(family, "native")
        rows, reference_binding = executor.bind_reference(ref)
        need(len(rows) == total and sum(row["input"]["dtype"] == 7 for row in rows) == added
             and reference_binding["grad_input_cases"] == 5,
             "all original and added actual inputs pass the complete original reference reader")
        fields = dict(cases_planned=total, cases_completed=total, reduction_calls=calls,
            grad_input_cases=5, grad_input_reduction_calls=gradients,
            native_executed=True, finite_gate_passed=True, actual_torch_in_native_process=False)
        if family == 230:
            fields.update(lifetimes=7)
        else:
            fields.update(normalized_axis_refusals=105, alias_lifetimes=7, alias_reduction_calls=35)
        actual = selected("native-" + label, "tests/nested_unary_logical_v1/native_adapters.py",
            ["--family", family, "--mode", "native", "--build", application,
             "--reference", ref, "--output", target],
            target / "report.json", "PASS_FINITE_NATIVE_DIFFERENTIAL", fields, image_path="native.sha256")
        need(actual["native"] == expected_image and actual["source_sha256"] == baseline["source_sha256"],
             "every native logical case uses the complete receiving2371 source and image")
        replay = output / ("int32-logical-readback-" + str(family))
        replay_fields = dict(cases=total, reduction_results=calls, grad_input_cases=5,
            grad_input_reduction_results=gradients, structural_numerical_cases=structural,
            native_executed_in_replay=False,
            **{"native.sha256": baseline["native_sha256"], "source_sha256": baseline["source_sha256"]})
        if family == 231:
            replay_fields.update(normalized_axis_refusals=105, alias_lifetimes=7, alias_reduction_results=35)
        replayed = selected("replay-" + label, "tests/nested_unary_logical_v1/native_adapters.py",
            ["--family", family, "--mode", "replay", "--build", application,
             "--reference", ref, "--native", target, "--output", replay],
            replay / "report.json", "PASS_RETAINED_FINITE_EVIDENCE", replay_fields)
        need(replayed["native"] == expected_image
             and replayed["native_report_sha256"] ==
                 inputs.records[str((target / "report.json").resolve())]["sha256"],
             "all original transport, complete Owner, numeric and refusal replays bind this actual run")
        results[str(family)] = dict(cases=total, added_Int32_cases=added, reduction_calls=calls,
            original_grad_input_cases=5, original_grad_input_reduction_calls=gradients,
            full_actual_reference=reference, full_native_result=actual, full_raw_replay=replayed)
    need(completed == REQUIRED and adapter.derive()[1] == derivation
         and checker.check() == preflight, "every extended stage and original whole-source inverse retained")
    return dict(required=sorted(completed), complete_source_preflight=preflight,
        complete_original_source_derivation=derivation, populations=results,
        functions=2371, native=expected_image, source_sha256=baseline["source_sha256"],
        native_logical_input_cases=908, fresh_logical_input_cases=908,
        added_Int32_inputs=124, native_logical_reduction_results=16224,
        fresh_source_and_alias_reduction_results=31328, original_grad_reduction_results=560,
        original_axis_refusals=105, all_original_six_dtype_inputs_retained=True,
        complete_native_and_raw_replay_passed=True, old_image_evidence_transferred=False,
        full_pytorch_rewrite_complete=False)
