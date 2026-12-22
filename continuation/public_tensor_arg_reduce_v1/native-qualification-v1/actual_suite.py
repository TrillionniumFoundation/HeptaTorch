"""Fixed argmin/argmax cases executed by actual native Tensor or pinned Torch."""
import math
import struct
import traceback

PLAN_SCHEMA = "heptatorch.public-arg-reduce.actual-cases.v1"
SUITE_SCHEMA = "heptatorch.public-arg-reduce.actual-suite.v1"
KINDS = {"forward": 54, "layout": 30, "special": 24, "i64_exact": 8,
         "tracked": 12, "empty": 10, "mutation": 10, "refusal": 16}
NATIVE_CONTROLS = [
    "argmin-closed-output-live-input", "argmax-closed-output-live-input",
    "argmin-closed-input-live-output", "argmax-closed-input-live-output",
]
WIDTHS = {"float32": 4, "float64": 8, "float16": 2, "bfloat16": 2,
          "int64": 8, "bool": 1}


def need(ok, message):
    if not ok:
        raise AssertionError("actual public arg-reduction suite: " + message)


def decode_values(case, key="values"):
    dtype, source = case["dtype"], case[key]
    need(dtype in WIDTHS and type(source) is list, "fixed typed input values")
    if dtype == "int64":
        need(all(type(value) is int or (type(value) is str
                 and value.lstrip("-").isdigit()) for value in source),
             "int64 inputs are exact decimal integers, never floating point")
        result = [int(value) for value in source]
        need(all(-(1 << 63) <= value < (1 << 63) for value in result),
             "every exact int64 input is representable")
    elif dtype == "bool":
        need(all(type(value) is bool for value in source), "explicit bool input")
        result = list(source)
    else:
        need(all(type(value) in (int, float) or value in ("nan", "inf", "-inf", "-0.0")
                 for value in source), "fixed finite or named special floating input")
        result = [float(value) for value in source]
    need(len(result) == math.prod(case["shape"]), "complete fixed input population")
    return result


def flatten(value):
    if type(value) is list:
        return [element for child in value for element in flatten(child)]
    need(type(value) in (bool, int, float), "actual scalar returned by Tensor.tolist")
    return [value]


def floating_word(value):
    need(type(value) is float, "the already observed floating value remains floating")
    return "nan" if math.isnan(value) else "binary64le:" + struct.pack("<d", value).hex()


def decode_original_bytes(data, dtype):
    width = WIDTHS[dtype]
    need(len(data) % width == 0, "complete original logical dtype words")
    words = [data[index:index + width] for index in range(0, len(data), width)]
    if dtype == "bfloat16":
        return [struct.unpack("<f", b"\x00\x00" + word)[0] for word in words]
    code = {"float32": "f", "float64": "d", "float16": "e", "int64": "q", "bool": "?"}[dtype]
    return [struct.unpack("<" + code, word)[0] for word in words]


def snapshot(api, tensor, dtype, report, label):
    entry = dict(name=label, kind="tensor-snapshot", status="READING", raw={})
    report["observations"].append(entry)
    raw = entry["raw"]
    try:
        need(dtype in WIDTHS, "explicit observed dtype")
        expected = (getattr(api.runtime.dtypes, dtype) if api.side == "native"
                    else getattr(api.torch, dtype))
        raw["actual_dtype"] = str(tensor.dtype)
        raw["dtype_matches_expected"] = bool(tensor.dtype == expected)
        raw["shape"] = list(tensor.shape)
        raw["stride"] = list(tensor.stride())
        raw["numel"] = tensor.numel()
        raw["requires_grad"] = bool(tensor.requires_grad)
        raw["is_leaf"] = bool(tensor.is_leaf)
        raw["version"] = tensor._version
        logical = tensor.tolist()
        raw["complete_logical_values_repr"] = repr(logical)
        flat = flatten(logical)
        if api.side == "native":
            data = tensor.to_bytes()
        else:
            data = bytes(tensor.detach().contiguous().reshape(-1).view(api.torch.uint8).tolist())
        need(type(data) is bytes, "complete original logical bytes")
        raw["complete_original_dtype_bytes_hex"] = data.hex()
        raw["byte_length"] = len(data)
        need(raw["dtype_matches_expected"], "actual dtype equals the fixed dtype")
        need(all(type(value) is int and value >= 0 for value in raw["shape"])
             and all(type(value) is int for value in raw["stride"])
             and len(raw["shape"]) == len(raw["stride"])
             and type(raw["numel"]) is int
             and raw["numel"] == math.prod(raw["shape"]) == len(flat)
             and len(data) == len(flat) * WIDTHS[dtype],
             "complete observed shape, stride, count and original bytes agree")
        need(type(raw["version"]) is int and raw["version"] >= 0,
             "actual original input or result Version")
        decoded = decode_original_bytes(data, dtype)
        if dtype == "int64":
            need(all(type(value) is int for value in flat) and flat == decoded,
                 "exact int64 logical values equal all original int64 words")
            encoded, encoding = flat, "signed-int64-exact"
        elif dtype == "bool":
            need(all(type(value) is bool for value in flat) and flat == decoded,
                 "exact bool values equal all original bool bytes")
            encoded, encoding = flat, "bool"
        else:
            encoded = [floating_word(value) for value in flat]
            need(encoded == [floating_word(value) for value in decoded],
                 "every logical floating value agrees with its original dtype word")
            encoding = "exact-binary64-expansion-or-nan-class"
        actual = dict(dtype=dtype, shape=raw["shape"], stride=raw["stride"],
                      numel=raw["numel"], requires_grad=raw["requires_grad"],
                      is_leaf=raw["is_leaf"], version=raw["version"],
                      logical_encoding=encoding, logical_values=encoded)
        if dtype in ("int64", "bool"):
            actual["complete_original_dtype_bytes_hex"] = data.hex()
        entry["value"] = actual
        entry["status"] = "READ"
        return actual
    except BaseException:
        entry["status"] = "FAILED"
        entry["error"] = traceback.format_exc()
        raise


def dim_argument(spec):
    kind = spec["kind"]
    if kind == "none":
        return None
    if kind == "int":
        return int(spec["value"])
    if kind == "float":
        return float(spec["value"])
    if kind == "bool":
        need(type(spec["value"]) is bool, "fixed bool argument")
        return spec["value"]
    if kind == "tuple":
        return tuple(spec["values"])
    if kind == "list":
        return list(spec["values"])
    raise AssertionError("unknown fixed dimension argument")


def checkpoint(api, report, label):
    receipt = api.checkpoint(label)
    report["checkpoints"].append(dict(name=label, receipt=receipt))
    return receipt


def owner_unchanged(api, before, after):
    if api.side == "native":
        left, right = before["owner"], after["owner"]
        need(left["identity"] == right["identity"]
             and left["length"] == right["length"]
             and left["live"] == right["live"] == 1,
             "complete original Owner bytes remain unchanged after a refused request")
    else:
        need(before is None and after is None, "Torch has no synthetic Owner receipt")


def close_all(api, tensors):
    seen = set()
    failures = []
    for tensor in reversed(tensors):
        if id(tensor) in seen:
            continue
        seen.add(id(tensor))
        try:
            api.close(tensor)
        except BaseException as error:
            failures.append(error)
    if failures:
        for error in failures[1:]:
            failures[0].add_note("another actual Tensor close failed: " + repr(error))
        raise failures[0]


def capture_refusal(api, case, report, label, call, held):
    before = checkpoint(api, report, label + "/before-refusal")
    caught = None
    try:
        unexpected = call()
    except BaseException as error:
        caught = error
        report["diagnostics"].append(dict(
            name=label, exception_type=type(error).__name__,
            message=str(error), traceback=traceback.format_exc(),
            native_status=getattr(error, "status", None)))
    else:
        if unexpected is not None:
            held.append(unexpected)
    after = checkpoint(api, report, label + "/after-refusal")
    need(caught is not None, "the declared invalid actual Tensor call refuses")
    if api.side == "native":
        if "expected_native_status" in case:
            need(type(caught).__name__ == "NativeError"
                 and getattr(caught, "status", None) == case["expected_native_status"],
                 "the original native refusal carries the fixed status")
        else:
            need(type(caught).__name__ == case["expected_native_error"],
                 "the front-end refusal has the declared actual exception class")
    else:
        need(isinstance(caught, (TypeError, ValueError, RuntimeError, IndexError, OverflowError)),
             "the actual Torch call raises a public argument or backward error")
    owner_unchanged(api, before, after)
    return True



def arg_call(value, case):
    need(case["action"] in ("argmin", "argmax") and type(case["keepdim"]) is bool,
         "fixed actual public index-reduction call")
    return getattr(value, case["action"])(dim=dim_argument(case["dim"]),
                                          keepdim=case["keepdim"])


def expected_result_shape(input_shape, case):
    if case["dim"]["kind"] == "none":
        return [1] * len(input_shape) if case["keepdim"] else []
    need(case["dim"]["kind"] == "int", "valid actual axis has integer kind")
    rank, axis = max(len(input_shape), 1), int(case["dim"]["value"])
    axis = axis + rank if axis < 0 else axis
    need(0 <= axis < rank, "valid expected output geometry")
    if case["keepdim"]:
        return [1 if index == axis else size for index, size in enumerate(input_shape)]
    return [size for index, size in enumerate(input_shape) if index != axis]


def check_output(observed, input_shape, case, expected_key="expected_indices"):
    shape = expected_result_shape(input_shape, case)
    need(observed["dtype"] == "int64" and observed["shape"] == shape
         and observed["numel"] == math.prod(shape)
         and observed["is_leaf"] and not observed["requires_grad"]
         and observed["version"] == 0,
         "independent actual int64 leaf output with the complete expected geometry")
    if expected_key in case:
        expected = case[expected_key][case["action"]]
        need(observed["logical_values"] == expected,
             "the explicit fixed tie, empty or extreme-integer witness agrees")


def run_case(api, case, report, row):
    held, primary = [], None
    name, dtype = case["name"], case["dtype"]
    observed = row["observed"]
    try:
        base = api.make(case["shape"], decode_values(case), dtype, case["requires_grad"])
        held.append(base)
        target = base
        transform = case.get("transform")
        if transform:
            if transform["kind"] == "permute":
                target = base.permute(*transform["dims"])
            elif transform["kind"] == "as_strided":
                target = base.as_strided(transform["shape"], transform["strides"],
                                         transform["storage_offset"])
            elif transform["kind"] == "square":
                target = base.square()
            else:
                raise AssertionError("unknown actual input transform")
            held.append(target)
        base_before = snapshot(api, base, dtype, report, name + "/base-before")
        target_before = snapshot(api, target, dtype, report, name + "/target-before")
        observed["base_before"] = base_before
        observed["target_before"] = target_before
        need(base_before["requires_grad"] == case["requires_grad"]
             and target_before["requires_grad"] == case["requires_grad"],
             "the original input gradient state is preserved by preparation")
        if case["kind"] == "tracked":
            need(base_before["is_leaf"] and target_before["is_leaf"] ==
                 (not transform or transform["kind"] != "square"),
                 "both tracked leaf and genuine operation-created nonleaf inputs are exercised")
        if case["kind"] == "refusal":
            observed["refused"] = capture_refusal(
                api, case, report, name, lambda: arg_call(target, case), held)
        else:
            result = arg_call(target, case)
            held.append(result)
            result_before = snapshot(api, result, "int64", report, name + "/complete-result")
            observed["result"] = result_before
            check_output(result_before, target_before["shape"], case)
        observed["base_after_call"] = snapshot(api, base, dtype, report, name + "/base-after-call")
        observed["target_after_call"] = snapshot(api, target, dtype, report, name + "/target-after-call")
        need(observed["base_after_call"] == base_before
             and observed["target_after_call"] == target_before,
             "actual index reduction or refusal preserves complete original input observations")
        if case["kind"] == "mutation":
            need(target is base, "the fixed independent-output mutation targets its actual base")
            replacement = api.make(case["shape"], decode_values(case, "updated_values"), dtype, False)
            held.append(replacement)
            observed["replacement"] = snapshot(api, replacement, dtype, report, name + "/replacement")
            api.copy_into(base, replacement)
            updated = snapshot(api, base, dtype, report, name + "/mutated-input")
            old_result = snapshot(api, result, "int64", report, name + "/old-result-after-copy")
            observed["updated_input"] = updated
            observed["old_result_after_copy"] = old_result
            need(updated["version"] == base_before["version"] + 1,
                 "the actual in-place copy increments the input Version exactly once")
            need(updated["logical_values"] == observed["replacement"]["logical_values"]
                 and updated["shape"] == base_before["shape"]
                 and updated["stride"] == base_before["stride"]
                 and updated["dtype"] == base_before["dtype"]
                 and updated["requires_grad"] == base_before["requires_grad"]
                 and updated["is_leaf"] == base_before["is_leaf"],
                 "the actual in-place copy has complete replacement values and stable metadata")
            need(old_result == result_before, "independent int64 output survives actual input mutation")
            fresh = arg_call(base, case)
            held.append(fresh)
            observed["new_result"] = snapshot(api, fresh, "int64", report, name + "/new-result")
            check_output(observed["new_result"], updated["shape"], case, "expected_updated_indices")
            need(observed["new_result"]["logical_values"] != result_before["logical_values"],
                 "the fresh actual reduction reads the changed input")
            observed["updated_input_after_call"] = snapshot(
                api, base, dtype, report, name + "/updated-input-after-call")
            observed["replacement_after_copy"] = snapshot(
                api, replacement, dtype, report, name + "/replacement-after-copy")
            need(observed["updated_input_after_call"] == updated
                 and observed["replacement_after_copy"] == observed["replacement"],
                 "fresh reduction and in-place copy preserve the complete surviving inputs")
        checkpoint(api, report, name + "/complete-case-before-close")
    except BaseException as error:
        primary = error
        row["status"] = "FAIL"
        report["diagnostics"].append(dict(
            name=name + "/case-failed", exception_type=type(error).__name__,
            message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        cleanup_entry = dict(name=name, status="ENTERED", held_references=len(held),
                             distinct_objects=len({id(value) for value in held}))
        report["cleanup"].append(cleanup_entry)
        try:
            close_all(api, held)
            cleanup_entry["closed_all"] = True
            cleanup_entry["status"] = "PASS"
        except BaseException as cleanup:
            row["status"] = "FAIL"
            cleanup_entry["status"] = "FAIL"
            cleanup_entry["error"] = traceback.format_exc()
            if primary is not None:
                primary.add_note("actual arg-reduction case cleanup failed: " + repr(cleanup))
            else:
                raise


def native_lifetime(api, name, report, row):
    need(api.side == "native" and name in NATIVE_CONTROLS,
         "explicit actual native-only lifetime control")
    held, primary = [], None
    action = name.split("-", 1)[0]
    try:
        base = api.make([2, 3], [3.0, 1.0, 3.0, -2.0, -2.0, 7.0], "float32", False)
        held.append(base)
        result = getattr(base, action)(dim=1, keepdim=False)
        held.append(result)
        original_input = snapshot(api, base, "float32", report, name + "/original-input")
        original_output = snapshot(api, result, "int64", report, name + "/original-output")
        row["original_input"], row["original_output"] = original_input, original_output
        if "-closed-output-" in name:
            api.close(result)
            row["closed_call_rejected"] = capture_refusal(
                api, {"expected_native_error": "RuntimeError"}, report, name,
                lambda: getattr(result, action)(dim=0), held)
            row["complete_survivor"] = snapshot(api, base, "float32", report, name + "/survivor")
            need(row["complete_survivor"] == original_input,
                 "closing an actual index result leaves its original input unchanged and usable")
            recovery = getattr(base, action)(dim=1, keepdim=False)
            held.append(recovery)
            row["recovery"] = snapshot(api, recovery, "int64", report, name + "/recovery")
            need(row["recovery"] == original_output, "the surviving input creates another identical reduction")
        else:
            api.close(base)
            row["closed_call_rejected"] = capture_refusal(
                api, {"expected_native_error": "RuntimeError"}, report, name,
                lambda: getattr(base, action)(dim=0), held)
            row["complete_survivor"] = snapshot(api, result, "int64", report, name + "/survivor")
            row["recovery"] = None
            need(row["complete_survivor"] == original_output,
                 "the independent int64 result survives closing its original input")
    except BaseException as error:
        primary = error
        row["status"] = "FAIL"
        report["diagnostics"].append(dict(
            name=name + "/native-control-failed", exception_type=type(error).__name__,
            message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        cleanup_entry = dict(name=name, status="ENTERED", held_references=len(held),
                             distinct_objects=len({id(value) for value in held}))
        report["cleanup"].append(cleanup_entry)
        try:
            close_all(api, held)
            cleanup_entry["closed_all"] = True
            cleanup_entry["status"] = "PASS"
        except BaseException as cleanup:
            row["status"] = "FAIL"
            cleanup_entry["status"] = "FAIL"
            cleanup_entry["error"] = traceback.format_exc()
            if primary is not None:
                primary.add_note("actual arg-reduction lifetime cleanup failed: " + repr(cleanup))
            else:
                raise
    row["actual_original_empty_Owner"] = api.assert_empty(name + "/complete-empty-Owner")
    row["Torch_close_equivalence_claimed"] = False


def run_suite(api, plan):
    need(api.side in ("native", "torch"), "explicit actual execution backend")
    cases = plan["paired_cases"]
    observed_kinds = {kind: sum(case["kind"] == kind for case in cases) for kind in KINDS}
    need(plan["schema"] == PLAN_SCHEMA and plan["paired_case_count"] == 164
         and len(cases) == len({case["name"] for case in cases}) == 164
         and observed_kinds == KINDS and plan["kind_counts"] == KINDS
         and plan["native_only_controls"] == NATIVE_CONTROLS
         and plan["native_empty_owner_proofs_per_cold_execution"] == 5
         and plan["required_interface"] ==
         "Tensor.argmin(dim=None, keepdim=False) and Tensor.argmax(dim=None, keepdim=False)",
         "exact fixed public arg-reduction population and interface")
    report = dict(schema=SUITE_SCHEMA, status="ENTERED", backend=api.side,
                  paired_cases=[], native_only_controls=[], checkpoints=[], diagnostics=[],
                  observations=[], cleanup=[], error=None,
                  Tensor_methods_simulated=False, full_PyTorch_qualification=False)
    try:
        for case in cases:
            row = dict(name=case["name"], status="ENTERED", observed={})
            report["paired_cases"].append(row)
            run_case(api, case, report, row)
            row["status"] = "PASS"
            api.save_progress(report)
        need([row["name"] for row in report["paired_cases"]] == [case["name"] for case in cases]
             and all(row["status"] == "PASS" for row in report["paired_cases"]),
             "all 164 complete actual paired cases were observed")
        if api.side == "native":
            report["empty_after_all_paired_cases"] = api.assert_empty("paired164/complete-empty-Owner")
            for name in NATIVE_CONTROLS:
                row = dict(name=name, status="ENTERED")
                report["native_only_controls"].append(row)
                native_lifetime(api, name, report, row)
                row["status"] = "PASS"
                api.save_progress(report)
            need([row["name"] for row in report["native_only_controls"]] == NATIVE_CONTROLS
                 and all(row["status"] == "PASS" for row in report["native_only_controls"]),
                 "all four original closed-handle controls were observed")
        else:
            need(report["native_only_controls"] == [], "no invented Torch close or Owner semantics")
        report["status"] = "PASS_ACTUAL_PUBLIC_ARG_REDUCTIONS_ONLY"
        api.save_progress(report)
        return report
    except BaseException as error:
        for row in report["paired_cases"] + report["native_only_controls"]:
            if row["status"] == "ENTERED":
                row["status"] = "FAIL"
        report["status"] = "FAIL_ACTUAL_PUBLIC_ARG_REDUCTIONS"
        report["error"] = traceback.format_exc()
        error.complete_suite_report = report
        try:
            api.save_progress(report)
        except BaseException as retention:
            error.add_note("complete partial actual suite retention failed: " + repr(retention))
        raise
