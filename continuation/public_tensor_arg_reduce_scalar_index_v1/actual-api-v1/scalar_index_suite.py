"""Additional actual Tensor integer-protocol cases, separate from original arg164.

The caller must admit the complete native candidate or the fixed Torch reference
before constructing the unchanged original API. Use a fresh API/output per hook;
never overwrite original164 progress. This module supplies no native admission.
SOURCE workflows compile this module but never call it with a simulated Tensor.
"""
import hashlib
import json
import operator
from pathlib import Path
import traceback

SELF_PATH = "continuation/public_tensor_arg_reduce_scalar_index_v1/actual-api-v1/scalar_index_suite.py"
FIXED = json.loads("{\"physical_common\":{\"path\":\"tests/public_tensor_training_main3908_v1/common.py\",\"blob_sha\":\"e0977580621dbc7eea905ad0e0aabde87f81ce84\",\"bytes\":5097,\"sha256\":\"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0\"},\"original_suite\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual_suite.py\",\"blob_sha\":\"4c4dd0a17ee27f3f19420ddf1da594cf7b3cc9c8\",\"bytes\":23026,\"sha256\":\"46db9fe44385c09eae9e08e019e80cb0456200adcbce932571ad08f7511e7d20\"},\"original_plan\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual-plan.json\",\"blob_sha\":\"e6427b75a4e8769c7ff49825b47f002ac9389213\",\"bytes\":84916,\"sha256\":\"4b48b29e5a85c9704db941b4e39453b49ef96c5ca6e0b81a015f934fb0fe4a03\"},\"plan\":{\"path\":\"continuation/public_tensor_arg_reduce_scalar_index_v1/actual-api-v1/cases.json\",\"blob_sha\":\"caaf2e73030241933d28c938896e539f5992b1af\",\"bytes\":14767,\"sha256\":\"d081dd77420572b1127b3e2919249e0fc0439a841c65c38b3f15a81d2e814760\"}}")
PLAN_SCHEMA = "heptatorch.public.arg-reduce.scalar-index.actual-cases.v1"
SUITE_SCHEMA = "heptatorch.public.arg-reduce.scalar-index.actual-suite.v1"
PASS = "PASS_ACTUAL_FINITE_SCALAR_INDEX_API_ONLY"
KINDS = {"index-positive": 6, "index-refusal": 7, "dimension-positive": 8, "dimension-refusal": 8}
NATIVE_CONTROLS = ["index-closed-scalar", "argmin-closed-dimension-live-data", "argmax-closed-dimension-live-data"]


def need(ok, message):
    if not ok:
        raise AssertionError("actual scalar integer Tensor API: " + message)


def repository():
    path = Path(__file__).absolute()
    root = path
    for unused in Path(SELF_PATH).parts:
        root = root.parent
    need(root / SELF_PATH == path and path.resolve(strict=True) == path,
         "complete original hook location")
    return root


def fixed_input(inputs, base, root, pin):
    path = base.relative(root, pin["path"])
    raw = inputs.read(path, pin)
    need(hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
         == pin["blob_sha"], "complete original Git blob identity")
    return raw


def validate_plan(plan):
    need(type(plan) is dict and plan["schema"] == PLAN_SCHEMA
         and plan["status"] == "PENDING_ACTUAL_FIXED_REFERENCE_AND_NATIVE"
         and plan["paired_case_count"] == 29
         and plan["original_164_plan"] == FIXED["original_plan"]
         and plan["original_164_cases_and_comparisons_unchanged"] is True
         and plan["native_only_controls"] == NATIVE_CONTROLS
         and plan["native_empty_owner_proofs_per_execution"] == 4
         and plan["whole_case_comparisons_across_two_cold_native_executions"] == 58,
         "complete finite supplement is separate from original164")
    cases = plan["paired_cases"]
    need(len(cases) == len({case["name"] for case in cases}) == 29
         and {kind: sum(case["kind"] == kind for case in cases) for kind in KINDS} == KINDS,
         "fixed complete additional paired population")
    need(plan["fresh_original_API_required"] is True
         and plan["original_progress_output_must_not_be_reused"] is True
         and plan["same_Owner_actual_scope"] is True
         and plan["separate_Owner_lock_order_source_only"] is True
         and plan["actual_execution_here"] is False
         and plan["full_schema_qualification"] is False
         and plan["canonical_native_registry_modified"] is False,
         "finite pending plan grants no native or full-schema qualification")
    return cases


def load_inputs(base):
    root = repository()
    need(Path(base.__file__).absolute() == root / FIXED["physical_common"]["path"],
         "the original physical helper module")
    inputs = base.Inputs()
    raw = {role: fixed_input(inputs, base, root, pin) for role, pin in FIXED.items()}
    hook_raw = inputs.read(root / SELF_PATH)
    original_plan = base.decode(raw["original_plan"])
    need(original_plan["paired_case_count"] == len(original_plan["paired_cases"]) == 164
         and original_plan["whole_case_comparisons_across_two_cold_native_executions"] == 328,
         "complete original164 input remains separately bound")
    plan = base.decode(raw["plan"])
    validate_plan(plan)
    suite = inputs.module(root / FIXED["original_suite"]["path"],
                          FIXED["original_suite"], "scalar_index_original_arg164_suite")
    return root, inputs, suite, plan, dict(
        path=SELF_PATH, bytes=len(hook_raw), sha256=hashlib.sha256(hook_raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(hook_raw)).encode("ascii") + b"\0" + hook_raw).hexdigest())


def make_tensor(api, suite, spec, held):
    value = api.make(spec["shape"], suite.decode_values(spec),
                     spec["dtype"], spec["requires_grad"])
    held.append(value)
    if "view" in spec:
        view = spec["view"]
        value = value.as_strided(view["shape"], view["strides"], view["storage_offset"])
        held.append(value)
    if "permute" in spec:
        value = value.permute(*spec["permute"])
        held.append(value)
    return value


def owner_unchanged(api, before, after):
    if api.side == "native":
        need(set(before["owner"]) == set(after["owner"])
             == {"pointer", "length", "live", "identity"}
             and before["owner"] == after["owner"]
             and after["owner"]["live"] == 1,
             "all original Owner pointer, length, live and complete byte identity remain unchanged")
    else:
        need(before is None and after is None, "no simulated Torch Owner")


def refusal(api, suite, report, label, call, held, expected="TypeError"):
    before = suite.checkpoint(api, report, label + "/before-refusal")
    caught = None
    try:
        unexpected = call()
    except BaseException as error:
        caught = error
        report["diagnostics"].append(dict(
            name=label, exception_type=type(error).__name__, message=str(error),
            traceback=traceback.format_exc(), native_status=getattr(error, "status", None)))
    else:
        if hasattr(unexpected, "shape") and hasattr(unexpected, "dtype"):
            held.append(unexpected)
        report["diagnostics"].append(dict(
            name=label, unexpected_return_type=type(unexpected).__name__,
            unexpected_return_repr=repr(unexpected)))
    after = suite.checkpoint(api, report, label + "/after-refusal")
    need(caught is not None and type(caught).__name__ == expected,
         "the actual argument boundary raises its fixed exception class")
    owner_unchanged(api, before, after)
    return dict(refused=True, exception_type=type(caught).__name__)


def cleanup(api, suite, report, row, held, primary):
    entry = dict(name=row["name"], status="ENTERED", held_references=len(held),
                 distinct_objects=len({id(value) for value in held}))
    report["cleanup"].append(entry)
    try:
        suite.close_all(api, held)
        entry.update(status="PASS", closed_all=True)
    except BaseException as error:
        row["status"] = entry["status"] = "FAIL"
        entry["error"] = traceback.format_exc()
        if primary is not None:
            primary.add_note("complete scalar-index Tensor cleanup failed: " + repr(error))
        else:
            raise


def run_case(api, suite, case, report, row):
    held, primary = [], None
    name, kind, observed = case["name"], case["kind"], row["observed"]
    try:
        target = make_tensor(api, suite, case["tensor"], held)
        dtype = case["tensor"]["dtype"]
        before = suite.snapshot(api, target, dtype, report, name + "/input-before")
        observed["input_before"] = before
        if kind.startswith("index-"):
            if kind == "index-positive":
                owner_before = suite.checkpoint(api, report, name + "/before-index")
                result = operator.index(target)
                owner_after = suite.checkpoint(api, report, name + "/after-index")
                need(type(result) is int and result == int(case["expected_integer"]),
                     "actual Python integer preserves the complete original integral word")
                owner_unchanged(api, owner_before, owner_after)
                observed["integer"] = result
                observed["integer_type"] = type(result).__name__
            else:
                observed["refusal"] = refusal(
                    api, suite, report, name, lambda: operator.index(target), held)
        else:
            axis = make_tensor(api, suite, case["axis"], held)
            axis_before = suite.snapshot(
                api, axis, case["axis"]["dtype"], report, name + "/dimension-before")
            observed["dimension_before"] = axis_before
            call = lambda: getattr(target, case["action"])(dim=axis, keepdim=case["keepdim"])
            if kind == "dimension-positive":
                result = call()
                held.append(result)
                observed["output"] = suite.snapshot(api, result, "int64", report, name + "/output")
                geometry = dict(dim=dict(kind="int", value=case["logical_axis"]),
                                keepdim=case["keepdim"])
                suite.check_output(observed["output"], before["shape"], geometry)
            else:
                observed["refusal"] = refusal(api, suite, report, name, call, held)
            observed["dimension_after"] = suite.snapshot(
                api, axis, case["axis"]["dtype"], report, name + "/dimension-after")
            need(observed["dimension_after"] == axis_before,
                 "complete dimension value, typed bytes, geometry and Version remain unchanged")
        observed["input_after"] = suite.snapshot(
            api, target, dtype, report, name + "/input-after")
        need(observed["input_after"] == before,
             "complete data value, typed bytes, geometry and Version remain unchanged")
    except BaseException as error:
        primary = error
        report["diagnostics"].append(dict(
            name=name + "/failed", exception_type=type(error).__name__,
            message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        cleanup(api, suite, report, row, held, primary)


def native_lifetime(api, suite, name, report, row):
    need(api.side == "native" and name in NATIVE_CONTROLS, "actual native-only closure control")
    held, primary = [], None
    try:
        data = api.make([2, 3], [3, 1, 3, -2, -2, 7], "float32", False)
        axis = api.make([], [-1], "int64", False)
        held.extend((data, axis))
        row["dimension_before_close"] = suite.snapshot(api, axis, "int64", report, name + "/axis")
        before = suite.snapshot(api, data, "float32", report, name + "/data-before")
        row["data_before"] = before
        api.close(axis)
        call = (lambda: operator.index(axis)) if name == "index-closed-scalar" else (
            lambda: getattr(data, name.split("-", 1)[0])(dim=axis, keepdim=False))
        row["refusal"] = refusal(api, suite, report, name, call, held, expected="RuntimeError")
        row["data_after"] = suite.snapshot(api, data, "float32", report, name + "/data-after")
        need(row["data_after"] == before, "closing a scalar argument leaves its data Tensor unchanged")
    except BaseException as error:
        primary = error
        report["diagnostics"].append(dict(
            name=name + "/native-control-failed", exception_type=type(error).__name__,
            message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        cleanup(api, suite, report, row, held, primary)
    row["actual_original_empty_Owner"] = api.assert_empty(name + "/complete-empty-Owner")
    row["Torch_close_equivalence_claimed"] = False


def run_scalar_index_suite(api):
    need(api.side in ("native", "torch"), "explicit admitted actual API backend")
    root, inputs, suite, plan, hook = load_inputs(api.base)
    need(not (api.output / "suite-progress.json").exists(),
         "fresh original API output; original164 progress must remain intact")
    if api.side == "native":
        need(api._progress_number == 0 and api.checkpoints == [] and api.empty_checks == [],
             "fresh original native adapter with no prior suite evidence")
    else:
        need(api.progress_count == 0, "fresh original Torch API")
    report = dict(schema=SUITE_SCHEMA, status="ENTERED", backend=api.side,
        hook=hook, plan=FIXED["plan"], original_164_plan=FIXED["original_plan"],
        original_164_suite=FIXED["original_suite"], paired_cases=[],
        native_only_controls=[], checkpoints=[], observations=[], diagnostics=[],
        cleanup=[], error=None, Tensor_methods_simulated=False,
        original_164_executed_by_this_hook=False, native_admission_owned_by_caller=True,
        same_Owner_actual_scope=True, separate_Owner_actual_qualification=False,
        full_schema_qualification=False, canonical_native_registry_modified=False,
        full_PyTorch_qualification=False)
    try:
        for case in plan["paired_cases"]:
            row = dict(name=case["name"], status="ENTERED", observed={})
            report["paired_cases"].append(row)
            run_case(api, suite, case, report, row)
            row["status"] = "PASS"
            api.save_progress(report)
        if api.side == "native":
            report["empty_after_all_paired_cases"] = api.assert_empty("scalar-index29/complete-empty-Owner")
            for name in NATIVE_CONTROLS:
                row = dict(name=name, status="ENTERED")
                report["native_only_controls"].append(row)
                native_lifetime(api, suite, name, report, row)
                row["status"] = "PASS"
                api.save_progress(report)
        report["complete_fixed_source_readback"] = inputs.recheck()
        report["status"] = PASS
        validate_scalar_index_suite(report, plan)
        api.save_progress(report)
        return report
    except BaseException as error:
        for row in report["paired_cases"] + report["native_only_controls"]:
            if row["status"] == "ENTERED":
                row["status"] = "FAIL"
        report["status"] = "FAIL_ACTUAL_SCALAR_INDEX_API"
        report["error"] = traceback.format_exc()
        error.complete_suite_report = report
        try:
            api.save_progress(report)
        except BaseException as retention:
            error.add_note("complete scalar-index failure retention failed: " + repr(retention))
        raise


def validate_scalar_index_suite(value, plan):
    cases = validate_plan(plan)
    need(value["schema"] == SUITE_SCHEMA and value["status"] == PASS
         and value["backend"] in ("native", "torch")
         and value["plan"] == FIXED["plan"] and value["error"] is None
         and value["original_164_plan"] == FIXED["original_plan"]
         and value["original_164_suite"] == FIXED["original_suite"]
         and value["original_164_executed_by_this_hook"] is False
         and value["Tensor_methods_simulated"] is False
         and value["native_admission_owned_by_caller"] is True
         and value["same_Owner_actual_scope"] is True
         and value["separate_Owner_actual_qualification"] is False
         and value["full_schema_qualification"] is False
         and value["canonical_native_registry_modified"] is False
         and value["full_PyTorch_qualification"] is False,
         "complete finite actual hook scope and status")
    rows = value["paired_cases"]
    need(len(rows) == 29 and [row["name"] for row in rows] == [case["name"] for case in cases]
         and all(set(row) == {"name", "status", "observed"} and row["status"] == "PASS" for row in rows),
         "all complete additional ordered paired observations")
    need(all(row["status"] == "PASS" and row["closed_all"] is True for row in value["cleanup"]),
         "all original Tensor closes completed")
    if value["backend"] == "native":
        controls = value["native_only_controls"]
        need(len(controls) == 3 and [row["name"] for row in controls] == NATIVE_CONTROLS
             and all(row["status"] == "PASS" for row in controls)
             and len(value["cleanup"]) == 32,
             "all three actual closed scalar controls and four complete empty Owner proofs")
        empties = [value["empty_after_all_paired_cases"]] + [
            row["actual_original_empty_Owner"] for row in controls]
        need(all(row["status"] == "PASS_ORIGINAL_EMPTY_PUBLIC_AND_GRAPH"
                 and row["complete_original_observer_proof"] ==
                 {"live_tensor_slots": 0, "live_descriptors": []} for row in empties),
             "every original empty Owner predicate is retained")
    else:
        need(value["native_only_controls"] == [] and len(value["cleanup"]) == 29
             and "empty_after_all_paired_cases" not in value,
             "no invented Torch lifetime or Owner observations")


def compare_scalar_index_suites(native, reference, base):
    root, inputs, unused, plan, hook = load_inputs(base)
    validate_scalar_index_suite(native, plan)
    validate_scalar_index_suite(reference, plan)
    need(native["backend"] == "native" and reference["backend"] == "torch"
         and native["hook"] == reference["hook"] == hook,
         "same complete hook on actual native and fixed reference")
    rows = []
    for left, right in zip(native["paired_cases"], reference["paired_cases"]):
        need(left["name"] == right["name"], "same complete ordered case")
        observed, expected = base.encode(left["observed"]), base.encode(right["observed"])
        rows.append(dict(name=left["name"], equal=observed == expected,
                         native_observed=left["observed"], reference_observed=right["observed"],
                         native_identity=base.identity(observed), reference_identity=base.identity(expected)))
    need(len(rows) == 29, "complete fixed supplemental comparison population")
    return dict(schema="heptatorch.public.arg-reduce.scalar-index.complete-comparison.v1",
                status="PASS" if all(row["equal"] for row in rows) else "FAIL",
                comparisons=rows, complete_fixed_source_readback=inputs.recheck(),
                original_164_comparison_replaced=False, full_schema_qualification=False,
                native_admission_owned_by_caller=True)
