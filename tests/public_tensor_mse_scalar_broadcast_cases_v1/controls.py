"""Finite SOURCE controls; explicit NON_NATIVE metadata/declared-frame inputs only."""
import copy


def run(prepared):
    S = prepared.modules["scenario"]
    R = prepared.modules["readback"]
    rows = []
    def check(name, callback, rejected=False):
        try:
            value = callback()
        except (ValueError, KeyError, TypeError) as error:
            rows.append(dict(name=name, classification="NON_NATIVE", passed=rejected,
                rejected=True, complete_error=S.error_record(error)))
        else:
            rows.append(dict(name=name, classification="NON_NATIVE", passed=not rejected,
                rejected=False, complete_return=value))
    check("complete61_population", lambda: len(S.check_population(prepared.population)))
    changed = copy.deepcopy(prepared.population)
    changed["cases"][3]["input"]["words"][0] = "0000000000000000"
    check("changed_input_word_refuses", lambda: S.check_population(changed), True)
    missing = copy.deepcopy(prepared.population)
    missing["cases"].pop()
    check("missing_case_refuses", lambda: S.check_population(missing), True)
    check("same_shape_no_size_warning", lambda:
        S.need(S.expected_size_warning([], []) == [], "no size warning") or True)
    exact = ("Using a target size (torch.Size([1])) that is different to the input size "
             "(torch.Size([])). This will likely lead to incorrect results due to broadcasting. "
             "Please ensure they have the same size.")
    check("scalar_is_not_singleton", lambda:
        S.need(S.expected_size_warning([], [1]) == [
            dict(category_module="builtins", category_name="UserWarning", message=exact)],
            "full fixed Torch warning") or True)
    warning = dict(category_module="builtins", category_name="UserWarning", message=exact,
        filename="/NON_NATIVE/source.py", lineno=4, line=None, source_repr="None")
    frozen = copy.deepcopy(warning)
    check("warning_projection_keeps_complete_original", lambda:
        S.need(S.warning_projection([warning]) == [{k: warning[k] for k in
            ("category_module", "category_name", "message")}] and warning == frozen,
            "only bound warning location fields are separate, original retained") or True)
    check("pending_binding_refuses", lambda: prepared._binding(None), True)
    source = dict(bytes=1, sha256="1"*64)
    native = dict(bytes=1, sha256="2"*64)
    profile = dict(prepared.profile_template, source=source)
    binding = dict(source=source, native=native, runtime_profile=profile)
    check("synthetic_profile_metadata_only", lambda:
        prepared._binding(binding)["runtime_profile"] == profile)
    pending = dict(binding, runtime_profile=prepared.profile_template)
    check("pending_profile_source_refuses", lambda: prepared._binding(pending), True)
    wrong = copy.deepcopy(binding)
    wrong["runtime_profile"]["dtype_width"] = 4
    check("wrong_dtype_profile_refuses", lambda: prepared._binding(wrong), True)
    wrong_component = copy.deepcopy(binding)
    wrong_component["runtime_profile"]["function_component"]["sha256"] = "3"*64
    check("wrong_component_refuses", lambda: prepared._binding(wrong_component), True)
    class C:
        @staticmethod
        def need(value, message):
            S.need(value, message)
    left = dict(owner_root="NON_NATIVE", tensor_identity="11",
                query_first_frame=1, query_last_frame=1)
    right = dict(left, tensor_identity="12")
    output = dict(left, tensor_identity="13", query_first_frame=3, query_last_frame=3)
    row = dict(complete_native_mse_window=dict(owner_root="NON_NATIVE",
        first_frame=2,last_frame=2),
        complete_before=dict(input=dict(complete_native_wire=left),
                             target=dict(complete_native_wire=right)),
        forward=dict(complete_native_wire=output), complete_native_mse_result_identity="13")
    owners = {"NON_NATIVE": dict(rows=[{},dict(status=0,
        commands=[(16,11,12,0,0,0,0,0)],records=[dict(value=13,payload=b"")],
        request={"declared_non_native":True},response={"declared_non_native":True})])}
    check("exact_mean16_declared_frame", lambda:
        R._bind_mse(C,row,"mean",owners)["complete_command"])
    check("none_cannot_accept_mean16_frame", lambda: R._bind_mse(C,row,"none",owners), True)
    S.need(len(rows) == 13 and all(row["passed"] for row in rows),
           "all thirteen finite actual-function SOURCE controls")
    return dict(schema="heptatorch.f64-mse.scalar-broadcast.source-controls.v1",
        classification="NON_NATIVE", complete=True, passed=True, cases=len(rows),
        complete_cases=rows, native_executed=False, Torch_executed=False,
        metadata_model_is_not_image_admission=True)
