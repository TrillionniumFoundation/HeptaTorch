"""Run fixed dim-sum cases using actual HIA Tensor or fixed-version Torch APIs."""
import math
import struct
import traceback

PLAN_SCHEMA = "heptatorch.public-f32-dim-sum.actual-cases.v1"
SUITE_SCHEMA = "heptatorch.public-f32-dim-sum.actual-suite.v1"
KINDS = {"legacy": 8, "forward": 20, "layout": 4, "backward": 10,
         "backward_mutated": 1, "backward_refusal": 1, "refusal": 10}
NATIVE_CONTROLS = ["closed-sum-live-input", "closed-input-sum-refusal"]


def need(ok, message):
    if not ok:
        raise AssertionError("actual public dim-sum suite: " + message)


def input_values(count, updated=False):
    return [(index % 13 + 1) / 4 + (4.0 if updated else 0.0)
            for index in range(count)]


def flatten(value):
    if isinstance(value, list):
        return [element for child in value for element in flatten(child)]
    need(type(value) in (int, float) and math.isfinite(value),
         "every observed floating element is finite")
    return [float(value)]


def bits(values, dtype):
    need(dtype in ("float32", "float64"), "explicit floating element encoding")
    return b"".join(struct.pack("<f" if dtype == "float32" else "<d", value)
                    for value in values).hex()


def snapshot(api, tensor, dtype, report, label):
    entry = dict(name=label, kind="tensor-snapshot", status="READING", raw={})
    report["observations"].append(entry)
    raw = entry["raw"]
    try:
        expected_dtype = (getattr(api.runtime.dtypes, dtype) if api.side == "native"
                          else getattr(api.torch, dtype))
        actual_dtype = tensor.dtype
        raw["actual_dtype"] = str(actual_dtype)
        raw["dtype_matches_expected"] = bool(actual_dtype == expected_dtype)
        shape = list(tensor.shape)
        raw["shape"] = shape
        stride = list(tensor.stride())
        raw["stride"] = stride
        count = tensor.numel()
        raw["numel"] = count
        logical = tensor.tolist()
        raw["complete_logical_values_repr"] = repr(logical)
        requires_grad = bool(tensor.requires_grad)
        raw["requires_grad"] = requires_grad
        flat = flatten(logical)
        actual = dict(shape=shape, stride=stride, numel=count, dtype=dtype,
                      requires_grad=requires_grad, logical_values=logical,
                      complete_ieee754_little_endian=bits(flat, dtype))
        entry["value"] = actual
        need(raw["dtype_matches_expected"], "actual dtype object matches the fixed case")
        need(all(type(size) is int and size >= 0 for size in shape)
             and all(type(step) is int for step in stride)
             and len(shape) == len(stride) and type(count) is int
             and count == math.prod(shape) == len(flat),
             "complete actual logical metadata and element count")
        entry["status"] = "READ"
        return actual
    except BaseException:
        entry["status"] = "FAILED"
        entry["error"] = traceback.format_exc()
        raise


def version(tensor, report, label):
    entry = dict(name=label, kind="tensor-version", status="READING")
    report["observations"].append(entry)
    try:
        value = tensor._version
        entry["raw_repr"] = repr(value)
        entry["value"] = int(value)
        entry["status"] = "READ"
        return entry["value"]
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


def sum_call(tensor, case):
    if case["kind"] == "legacy" or case.get("legacy_call", False):
        return tensor.sum()
    return tensor.sum(dim=dim_argument(case["dim"]), keepdim=case["keepdim"])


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


def check_gradient(api, tensor, case, multiplier, report, label, gradients):
    actual = snapshot(api, tensor, case["dtype"], report, label)
    gradients.append(actual)
    wanted = [multiplier * value for value in case["expected_first_gradient"]]
    need(actual["shape"] == case["shape"]
         and actual["numel"] == len(wanted)
         and actual["requires_grad"] is False
         and actual["complete_ieee754_little_endian"] == bits(wanted, case["dtype"]),
         "every actual leaf-gradient element equals the explicit fixed derivative")


def run_case(api, case, report, row):
    held, primary = [], None
    name, kind, dtype = case["name"], case["kind"], case["dtype"]
    observed = row["observed"]

    def observe(tensor, suffix):
        return snapshot(api, tensor, dtype, report, name + "/" + suffix)

    def observe_version(tensor, suffix):
        return version(tensor, report, name + "/" + suffix)

    try:
        checkpoint(api, report, name + "/before")
        tracked = kind in ("backward", "backward_mutated", "backward_refusal")
        base = api.make(case["shape"], input_values(math.prod(case["shape"])), dtype, tracked)
        held.append(base)
        tensor = base
        if kind == "layout":
            layout = case["layout"]
            if layout["kind"] == "permute":
                tensor = base.permute(*layout["dims"])
            else:
                need(layout["kind"] == "as_strided", "explicit actual strided view")
                tensor = base.as_strided(layout["shape"], layout["strides"],
                                         storage_offset=layout["storage_offset"])
            held.append(tensor)
        before = observe(tensor, "input-before")
        observed["input"] = before
        before_version = observe_version(tensor, "input-version-before")
        need(before["shape"] == case["logical_input_shape"]
             and before["requires_grad"] == tracked, "actual logical input and autograd state")
        if kind == "refusal":
            observed["rejected"] = capture_refusal(
                api, case, report, name, lambda: sum_call(tensor, case), held)
            after = observe(tensor, "input-after-refusal")
            observed["input_after"] = after
            observed["input_version_delta"] = observe_version(
                tensor, "input-version-after-refusal") - before_version
            need(after == before and observed["input_version_delta"] == 0,
                 "invalid reduction preserves all input values, metadata, and Version")
            recovery = tensor.sum(dim=0, keepdim=False)
            held.append(recovery)
            observed["recovery"] = observe(recovery, "recovery-output")
            recovery_version = observe_version(recovery, "recovery-output-version")
            need(observed["recovery"]["shape"] == case["shape"][1:]
                 and observed["recovery"]["requires_grad"] is False
                 and recovery_version == 0,
                 "a valid actual reduction succeeds after the refused call")
            return

        result = sum_call(tensor, case)
        held.append(result)
        output = observe(result, "output")
        observed["output"] = output
        output_version = observe_version(result, "output-version")
        observed["output_version"] = output_version
        need(output["shape"] == case["expected_shape"]
             and output["requires_grad"] == tracked and output_version == 0,
             "actual reduction shape, gradient flag, and new output Version")
        if not tracked:
            after = observe(tensor, "input-after-forward")
            observed["input_after"] = after
            observed["input_version_delta"] = observe_version(
                tensor, "input-version-after-forward") - before_version
            need(after == before and observed["input_version_delta"] == 0,
                 "actual forward reduction preserves its complete input")
            return

        initial_gradient = tensor.grad
        report["observations"].append(dict(
            name=name + "/gradient-before-backward", kind="gradient-presence",
            present=initial_gradient is not None))
        if initial_gradient is not None:
            held.append(initial_gradient)
            observe(initial_gradient, "unexpected-gradient-before-backward")
        need(initial_gradient is None, "tracked leaf has no gradient before the first backward")
        if kind == "backward_mutated":
            replacement = api.make(case["shape"],
                                   input_values(math.prod(case["shape"]), updated=True), dtype, False)
            held.append(replacement)
            checkpoint(api, report, name + "/before-copy")
            api.copy_into(tensor, replacement)
            checkpoint(api, report, name + "/after-copy")
            after_copy = observe(tensor, "input-after-copy")
            observed["input_after_copy"] = after_copy
            copy_version = observe_version(tensor, "input-version-after-copy")
            output_after_copy = observe(result, "output-after-input-copy")
            need(after_copy["complete_ieee754_little_endian"]
                 == bits(input_values(math.prod(case["shape"]), updated=True), dtype)
                 and copy_version - before_version == 1 and output_after_copy == output,
                 "actual input copy advances its Version and leaves the independent sum result intact")

        if kind == "backward_refusal":
            rejected = capture_refusal(api, case, report, name + "/missing-seed",
                                       lambda: result.backward(), held)
            partial_gradient = tensor.grad
            report["observations"].append(dict(
                name=name + "/gradient-after-missing-seed", kind="gradient-presence",
                present=partial_gradient is not None))
            if partial_gradient is not None:
                held.append(partial_gradient)
                observe(partial_gradient, "unexpected-gradient-after-missing-seed")
            refused_output = observe(result, "output-after-missing-seed")
            refused_input = observe(tensor, "input-after-missing-seed")
            refused_version = observe_version(tensor, "input-version-after-missing-seed")
            observed["missing_seed_rejected_without_partial_gradient"] = rejected
            need(partial_gradient is None and refused_output == output
                 and refused_input == before and refused_version == before_version,
                 "missing seed refuses before publishing any partial leaf gradient")

        seed = None
        if case["seed"] is not None:
            seed = api.make(case["expected_shape"], case["seed"], dtype, False)
            held.append(seed)
        observed["seed"] = None if seed is None else observe(seed, "seed")
        need(case["backward_calls"] in (1, 2), "fixed finite backward-call population")
        gradients = []
        observed["leaf_gradients"] = gradients
        observed["backward_calls"] = 0
        for iteration in range(case["backward_calls"]):
            retain = iteration + 1 < case["backward_calls"]
            checkpoint(api, report, name + "/before-backward-" + str(iteration + 1))
            if seed is None:
                result.backward(retain_graph=retain)
            else:
                result.backward(seed, retain_graph=retain)
            observed["backward_calls"] = iteration + 1
            checkpoint(api, report, name + "/after-backward-" + str(iteration + 1))
            gradient = tensor.grad
            report["observations"].append(dict(
                name=name + "/gradient-after-backward-" + str(iteration + 1),
                kind="gradient-presence", present=gradient is not None))
            need(gradient is not None, "actual backward publishes the tracked leaf gradient")
            held.append(gradient)
            check_gradient(api, gradient, case, iteration + 1, report,
                           name + "/leaf-gradient-" + str(iteration + 1), gradients)
        after = observe(tensor, "input-after-backward")
        observed["input_after"] = after
        observed["input_version_delta"] = observe_version(
            tensor, "input-version-after-backward") - before_version
        wanted_after = observed.get("input_after_copy", before)
        wanted_delta = 1 if kind == "backward_mutated" else 0
        output_after_backward = observe(result, "output-after-backward")
        final_output_version = observe_version(result, "output-version-after-backward")
        need(after == wanted_after and observed["input_version_delta"] == wanted_delta
             and output_after_backward == output and final_output_version == output_version,
             "actual backward preserves all forward values and input/output Versions")
        if seed is not None:
            seed_after = observe(seed, "seed-after-backward")
            need(seed_after == observed["seed"], "actual backward preserves the complete user seed")
    except BaseException as error:
        primary = error
        row["status"] = "FAIL"
        report["diagnostics"].append(dict(
            name=name + "/case-failed", exception_type=type(error).__name__,
            message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        cleanup_entry = dict(name=name, status="ENTERED",
                             held_references=len(held),
                             distinct_objects=len({id(tensor) for tensor in held}))
        report["cleanup"].append(cleanup_entry)
        try:
            close_all(api, held)
            cleanup_entry["closed_all"] = True
            checkpoint(api, report, name + "/after-release")
            cleanup_entry["status"] = "PASS"
        except BaseException as cleanup:
            row["status"] = "FAIL"
            cleanup_entry["status"] = "FAIL"
            cleanup_entry["error"] = traceback.format_exc()
            if primary is not None:
                primary.add_note("actual dim-sum case cleanup/checkpoint failed: " + repr(cleanup))
            else:
                raise

def native_lifetime(api, name, report, row):
    need(api.side == "native" and name in NATIVE_CONTROLS,
         "explicit actual native-only lifetime control")
    held, primary = [], None

    def observe(tensor, suffix):
        return snapshot(api, tensor, "float32", report, name + "/" + suffix)

    try:
        base = api.make([2, 3], input_values(6), "float32", False)
        held.append(base)
        result = base.sum(dim=1, keepdim=False)
        held.append(result)
        original_input = observe(base, "original-input")
        original_output = observe(result, "original-output")
        if name == "closed-sum-live-input":
            api.close(result)
            row["closed_call_rejected"] = capture_refusal(
                api, {"expected_native_error": "RuntimeError"},
                report, name, lambda: result.sum(dim=0), held)
            survivor = observe(base, "complete-survivor")
            row["complete_survivor"] = survivor
            need(survivor == original_input, "closing a sum leaves the original input usable")
            recovery = base.sum(dim=0, keepdim=True)
            held.append(recovery)
            recovery_result = observe(recovery, "recovery-output")
            row["recovery"] = recovery_result
            need(recovery_result["shape"] == [1, 3], "live input can create another actual reduction")
        else:
            api.close(base)
            row["closed_call_rejected"] = capture_refusal(
                api, {"expected_native_error": "RuntimeError"},
                report, name, lambda: base.sum(dim=0), held)
            survivor = observe(result, "complete-survivor")
            row["complete_survivor"] = survivor
            row["recovery"] = None
            need(survivor == original_output,
                 "independent sum data survives closing its original public input")
    except BaseException as error:
        primary = error
        row["status"] = "FAIL"
        report["diagnostics"].append(dict(
            name=name + "/native-control-failed", exception_type=type(error).__name__,
            message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        cleanup_entry = dict(name=name, status="ENTERED",
                             held_references=len(held),
                             distinct_objects=len({id(tensor) for tensor in held}))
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
                primary.add_note("native dim-sum lifetime cleanup failed: " + repr(cleanup))
            else:
                raise
    row["actual_original_empty_Owner"] = api.assert_empty(name + "/complete-empty-Owner")
    row["Torch_close_equivalence_claimed"] = False

def run_suite(api, plan):
    need(api.side in ("native", "torch"), "explicit actual execution backend")
    cases = plan["paired_cases"]
    observed_kinds = {kind: sum(case["kind"] == kind for case in cases) for kind in KINDS}
    need(plan["schema"] == PLAN_SCHEMA and plan["paired_case_count"] == 54
         and len(cases) == len({case["name"] for case in cases}) == 54
         and observed_kinds == KINDS and plan["native_only_controls"] == NATIVE_CONTROLS
         and plan["required_interface"] == "Tensor.sum(dim=None, keepdim=False)",
         "exact fixed public dim-sum population and interface")
    report = dict(schema=SUITE_SCHEMA, status="ENTERED", backend=api.side,
                  paired_cases=[], native_only_controls=[], checkpoints=[], diagnostics=[],
                  observations=[], cleanup=[],
                  error=None, Tensor_methods_simulated=False, full_PyTorch_qualification=False)
    try:
        for case in cases:
            row = dict(name=case["name"], status="ENTERED", observed={})
            report["paired_cases"].append(row)
            run_case(api, case, report, row)
            row["status"] = "PASS"
            api.save_progress(report)
        need([row["name"] for row in report["paired_cases"]] == [case["name"] for case in cases]
             and all(row["status"] == "PASS" for row in report["paired_cases"]),
             "every fixed actual paired case completed")
        if api.side == "native":
            report["empty_after_all_paired_cases"] = api.assert_empty("paired54/complete-empty-Owner")
            for name in NATIVE_CONTROLS:
                row = dict(name=name, status="ENTERED")
                report["native_only_controls"].append(row)
                native_lifetime(api, name, report, row)
                row["status"] = "PASS"
                api.save_progress(report)
            need([row["name"] for row in report["native_only_controls"]] == NATIVE_CONTROLS
                 and all(row["status"] == "PASS" for row in report["native_only_controls"]),
                 "both actual closed-handle controls completed")
        else:
            need(not report["native_only_controls"], "no native lifecycle assertion in Torch reference")
        report["status"] = "PASS_ACTUAL_PUBLIC_F32_DIM_SUM_ONLY"
        api.save_progress(report)
        return report
    except BaseException as error:
        for row in report["paired_cases"] + report["native_only_controls"]:
            if row["status"] == "ENTERED":
                row["status"] = "FAIL"
        report["status"] = "FAIL_ACTUAL_PUBLIC_F32_DIM_SUM"
        report["error"] = traceback.format_exc()
        error.complete_suite_report = report
        try:
            api.save_progress(report)
        except BaseException as retention:
            error.add_note("complete partial actual suite retention failed: " + repr(retention))
        raise
