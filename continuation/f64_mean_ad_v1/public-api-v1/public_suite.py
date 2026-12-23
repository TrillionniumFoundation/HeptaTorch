"""Actual public mean routing around the unchanged complete 71-case AD suite.

The caller admits the real candidate package, executes its complete initializer,
and supplies the fixed original AD suite module and plan. All numerical work is
performed by actual native Tensor methods or the fixed Torch module.
"""
SCHEMA = "heptatorch.f64.mean-ad.public-entry-suite.v1"
LOCAL_PASS = "PASS_PUBLIC_MEAN_ENTRY_LOCAL_CHECKS"
LOCAL_FAIL = "FAIL_PUBLIC_MEAN_ENTRY_LOCAL_CHECKS"


class _OriginalSuiteProgress:
    def __init__(self, api, outer):
        self._api, self._outer = api, outer

    def __getattr__(self, name):
        return getattr(self._api, name)

    def save_progress(self, report):
        self._outer["complete_original_AD_suite_report"] = report
        return self._api.save_progress(self._outer)


def _finish_case(api, S, report, row, owned, attempted, primary):
    cleanup = S.close_all(api, report, row["name"], owned, attempted, primary)
    if primary is None and cleanup is not None:
        primary = cleanup
        report["errors"].append(dict(case=row["name"], phase="cleanup",
                                     error=S.error_record(cleanup)))
    row["status"] = "FAIL" if primary is not None else "PASS"
    S.save(api, report, primary)
    if primary is not None:
        raise primary


def _run_f32_case(api, S, report, case):
    row = dict(name=case["name"], status="ENTERED", observed={})
    report["public_paired"].append(row)
    owned, attempted, primary = [], set(), None
    try:
        value = S.own(owned, "input", api.make(
            case["shape"], case["values"], "float32", requires_grad=False))
        before = S.snapshot(api, report, row["name"], "input-before", value)
        dimensions = (tuple(case["dim"]) if case["dim_form"] == "tuple"
                      else case["dim"])
        result = S.own(owned, "result", api.mean_public(
            value, dim=dimensions, keepdim=case["keepdim"]))
        fact = S.snapshot(api, report, row["name"], "result", result)
        after = S.snapshot(api, report, row["name"], "input-after", value)
        row["observed"].update(input_before=before["common"], result=fact["common"],
                               input_after=after["common"],
                               independent_storage=before["storage_key"] != fact["storage_key"])
        S.need(before["local"] == after["local"],
               "public F32 mean preserves complete actual input")
        S.need(row["observed"]["independent_storage"]
               and fact["common"]["dtype"] == "float32"
               and not fact["common"]["requires_grad"] and fact["common"]["is_leaf"],
               "the inherited public F32 operation returns independent no-AD output")
        if api.side == "native":
            S.need(before["version_key"] != fact["version_key"],
                   "public F32 output has independent original Version")
    except BaseException as error:
        primary = error
        report["errors"].append(dict(case=row["name"], phase="public-F32-call",
                                     error=S.error_record(error)))
    _finish_case(api, S, report, row, owned, attempted, primary)


def _run_public_control(api, S, report, case):
    row = dict(name=case["name"], status="ENTERED", observed={})
    report["public_native_only"].append(row)
    owned, attempted, primary = [], set(), None
    try:
        value = S.own(owned, "input", api.make([2], [1.0, 3.0], "float64", False))
        before = S.snapshot(api, report, row["name"], "input-before", value)
        closed = case["operation"] == "closed-input"
        if closed:
            S.close_one(api, report, row["name"], "closed-input", value, attempted)
        owner_before = S.checkpoint(api, report, row["name"], "before-refusal")
        failure = None
        try:
            operation = case["operation"]
            if operation == "dim-int":
                unexpected = api.mean_public(value, dim=0)
            elif operation == "dim-empty-tuple":
                unexpected = api.mean_public(value, dim=())
            elif operation == "dim-list":
                unexpected = api.mean_public(value, dim=[0])
            elif operation == "keepdim-true":
                unexpected = api.mean_public(value, keepdim=True)
            elif operation == "dtype-keyword":
                unexpected = api.mean_public(value, dtype=api.runtime.dtypes.float64)
            elif operation == "out-keyword":
                unexpected = api.mean_public(value, out=value)
            elif operation == "bool-dim":
                unexpected = api.mean_public(value, dim=True)
            elif operation == "integer-keepdim":
                unexpected = api.mean_public(value, keepdim=1)
            elif operation == "functional-input-type":
                unexpected = api.public_mean_package.mean([1.0, 3.0])
            elif operation == "closed-input":
                unexpected = api.mean_public(value)
            else:
                raise AssertionError("unknown fixed public control operation")
            if hasattr(unexpected, "close"):
                S.own(owned, "unexpected-result", unexpected)
            row["observed"]["unexpected_return_repr"] = repr(unexpected)
        except BaseException as error:
            failure = error
            row["observed"]["complete_error"] = S.error_record(error)
        owner_after = S.checkpoint(api, report, row["name"], "after-refusal")
        row["observed"].update(before_checkpoint=owner_before,
                               after_checkpoint=owner_after)
        wanted = {"NotImplementedError": NotImplementedError,
                  "TypeError": TypeError, "RuntimeError": RuntimeError}[case["error_type"]]
        S.need(failure is not None and type(failure) is wanted,
               "the exact public unsupported-argument or closed-input refusal")
        left, right = owner_before["owner"], owner_after["owner"]
        S.need(all(left[name] == right[name] for name in ("identity", "length", "live")),
               "complete original Owner state is unchanged by public refusal")
        if not closed:
            after = S.snapshot(api, report, row["name"], "input-after", value)
            row["observed"].update(input_before=before["common"], input_after=after["common"])
            S.need(before["local"] == after["local"],
                   "refusal preserves all actual input metadata and logical bytes")
    except BaseException as error:
        primary = error
        report["errors"].append(dict(case=row["name"], phase="public-native-control",
                                     error=S.error_record(error)))
    _finish_case(api, S, report, row, owned, attempted, primary)


def run_suite(api, public_plan, original_suite, original_plan):
    S = original_suite
    S.need(public_plan["schema"] == "heptatorch.f64.mean-ad.public-entry-plan.v1"
           and S.SCHEMA == "heptatorch.f64.mean-ad.actual-suite.v1"
           and original_plan["schema"] == S.PLAN_SCHEMA,
           "both complete fixed source-owned plans and the original actual suite")
    S.need(api.public_mean_call_form in public_plan["call_forms"]
           and api.side in ("native", "torch"),
           "one explicit real public call form and backend")
    S.need(len(public_plan["public_paired"]) == 4
           and len(public_plan["public_native_only"]) == 10,
           "the fixed public routing and argument population")
    report = dict(schema=SCHEMA, status="ENTERED", backend=api.side,
                  public_call_form=api.public_mean_call_form,
                  complete_public_plan=public_plan, complete_original_AD_plan=original_plan,
                  public_paired=[], public_native_only=[], observations=[], cleanup=[],
                  checkpoints=[], errors=[], progress_errors=[],
                  complete_original_AD_suite_report=None,
                  actual_public_Tensor_or_package_calls=True,
                  simulated_tensor_execution=False,
                  original_71_case_suite_and_comparator_unchanged=True,
                  cross_backend_comparison_performed=False)
    S.save(api, report)
    for case in public_plan["public_paired"]:
        try:
            _run_f32_case(api, S, report, case)
        except BaseException:
            continue
    if api.side == "native":
        for case in public_plan["public_native_only"]:
            try:
                _run_public_control(api, S, report, case)
            except BaseException:
                continue
    try:
        original = S.run_suite(_OriginalSuiteProgress(api, report), original_plan)
        report["complete_original_AD_suite_report"] = original
    except BaseException as error:
        report["errors"].append(dict(case=None, phase="original-complete-71-case-suite",
                                     error=S.error_record(error)))
    original = report["complete_original_AD_suite_report"]
    good = (len(report["public_paired"]) == 4
            and all(row["status"] == "PASS" for row in report["public_paired"])
            and len(report["public_native_only"]) == (10 if api.side == "native" else 0)
            and all(row["status"] == "PASS" for row in report["public_native_only"])
            and type(original) is dict and original.get("status") == S.LOCAL_PASS
            and not report["errors"] and not report["progress_errors"])
    report["status"] = LOCAL_PASS if good else LOCAL_FAIL
    S.save(api, report)
    if not good:
        raise RuntimeError("public mean checks failed; complete public and original suite progress is retained")
    return report


def compare_paired(native_report, torch_report, public_plan, original_plan, original_suite):
    S = original_suite
    S.need(native_report["schema"] == torch_report["schema"] == SCHEMA
           and native_report["status"] == torch_report["status"] == LOCAL_PASS
           and native_report["backend"] == "native" and torch_report["backend"] == "torch"
           and native_report["public_call_form"] == torch_report["public_call_form"],
           "completed real public observations from the same explicit call form")
    S.need(native_report["complete_public_plan"] == torch_report["complete_public_plan"] == public_plan
           and native_report["complete_original_AD_plan"] == torch_report["complete_original_AD_plan"] == original_plan,
           "the same two complete fixed plans")
    original = S.compare_paired(native_report["complete_original_AD_suite_report"],
                                torch_report["complete_original_AD_suite_report"], original_plan)
    left, right = native_report["public_paired"], torch_report["public_paired"]
    S.need(len(left) == len(right) == 4, "all public F32 routing observations")
    comparisons = []
    for index, case in enumerate(public_plan["public_paired"]):
        a, b = left[index], right[index]
        S.need(set(a) == set(b) == {"name", "status", "observed"}
               and a["name"] == b["name"] == case["name"]
               and a["status"] == b["status"] == "PASS",
               "complete public row fields and fixed ordering")
        comparisons.append(dict(ordinal=index, name=case["name"], equal=a == b,
                                complete_native=a, complete_Torch=b))
    for row in original["complete_comparisons"]:
        comparisons.append(dict(ordinal=len(comparisons), name=row["name"],
                                equal=row["equal"], complete_native=row["complete_native"],
                                complete_Torch=row["complete_Torch"]))
    S.need(len(comparisons) == 75, "all 4 public routing plus 71 unchanged AD comparisons")
    return dict(schema="heptatorch.f64.mean-ad.public-entry-comparison.v1",
                status=("PASS_COMPLETE_EXACT_PUBLIC_MEAN_CASES"
                        if all(row["equal"] for row in comparisons)
                        else "FAIL_COMPLETE_EXACT_PUBLIC_MEAN_CASES"),
                public_call_form=native_report["public_call_form"],
                complete_comparisons=comparisons,
                complete_original_AD_comparison=original,
                original_71_case_comparator_unchanged=True,
                tolerance_used=False, source_predictions_used_as_oracle=False,
                NaN_class_only_original_payloads_retained=True,
                full_F64_mean_equivalence_claimed=False)
