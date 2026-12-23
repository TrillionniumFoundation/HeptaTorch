"""Run actual F32 mean integer-axis successor with all original 151 call specifications."""
import math
import struct
import traceback

PLAN_SCHEMA = "heptatorch.public4019-integer-axis.current161.actual-cases.v1"
SUITE_SCHEMA = "heptatorch.public4019-integer-axis.current161.actual-suite.v1"
MEAN_KINDS = {"forward": 42, "layout": 8, "backward": 26,
              "backward_mutated": 4, "backward_refusal": 2, "refusal": 25}
MULTI_AXIS_KINDS = {"forward": 22, "layout": 4, "backward": 14,
                   "backward_mutated": 2, "backward_refusal": 1, "refusal": 18}
LEGACY_MEAN_NATIVE_CONTROLS = [
    "mean-output-closed-input-live", "mean-input-closed-output-live",
    "mean-f64-global-supported-axis-refused",
]
MULTI_AXIS_NATIVE_CONTROLS = [
    "mean-multi-tuple-output-closed-input-live",
    "mean-multi-list-input-closed-output-live",
    "mean-multi-tracked-output-closed-input-live",
    "mean-multi-f64-unsupported",
]
MEAN_NATIVE_CONTROLS = LEGACY_MEAN_NATIVE_CONTROLS + MULTI_AXIS_NATIVE_CONTROLS


def need(ok, message):
    if not ok:
        raise AssertionError("actual public mean suite: " + message)


def flatten(value):
    if isinstance(value, list):
        return [element for child in value for element in flatten(child)]
    need(type(value) in (int, float), "every actual logical element is a number")
    return [float(value)]


def json_values(value):
    if isinstance(value, list):
        return [json_values(child) for child in value]
    need(type(value) in (int, float), "complete actual logical numerical tree")
    value = float(value)
    if math.isnan(value):
        return {"ieee754": "NaN"}
    if math.isinf(value):
        return {"ieee754": "+Infinity" if value > 0 else "-Infinity"}
    return value


def bits(values, dtype):
    need(dtype in ("float32", "float64"), "explicit floating element encoding")
    return b"".join(struct.pack("<f" if dtype == "float32" else "<d", value)
                    for value in values).hex()


def nan_comparison_bits(values, dtype):
    need(dtype in ("float32", "float64"), "explicit floating comparison encoding")
    canonical_nan = bytes.fromhex("0000c07f" if dtype == "float32"
                                  else "000000000000f87f")
    return b"".join(canonical_nan if math.isnan(value)
                    else struct.pack("<f" if dtype == "float32" else "<d", value)
                    for value in values).hex()


def nan_count(value):
    raw = bytes.fromhex(value["complete_ieee754_little_endian"])
    if value["dtype"] == "float32":
        return sum((word & 0x7f800000) == 0x7f800000
                   and (word & 0x007fffff) != 0
                   for (word,) in struct.iter_unpack("<I", raw))
    need(value["dtype"] == "float64", "known actual snapshot dtype")
    return sum((word & 0x7ff0000000000000) == 0x7ff0000000000000
               and (word & 0x000fffffffffffff) != 0
               for (word,) in struct.iter_unpack("<Q", raw))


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
                      requires_grad=requires_grad, logical_values=json_values(logical),
                      complete_ieee754_little_endian=bits(flat, dtype))
        entry["value"] = actual
        comparison = dict(actual)
        comparison["complete_ieee754_little_endian"] = nan_comparison_bits(flat, dtype)
        entry["comparison_value"] = comparison
        entry["nan_elements"] = sum(math.isnan(value) for value in flat)
        entry["infinite_elements"] = sum(math.isinf(value) for value in flat)
        need(raw["dtype_matches_expected"], "actual dtype object matches the fixed case")
        need(all(type(size) is int and size >= 0 for size in shape)
             and all(type(step) is int for step in stride)
             and len(shape) == len(stride) and type(count) is int
             and count == math.prod(shape) == len(flat),
             "complete actual logical metadata and element count")
        need(entry["infinite_elements"] == 0,
             "unexpected Infinity is retained and then rejected")
        entry["status"] = "READ"
        return comparison
    except BaseException:
        entry["status"] = "FAILED"
        entry["error"] = traceback.format_exc()
        raise


def mean_call(tensor, case, retained):
    spec = case["dim"]
    if "integer_decimal_values" in spec:
        need(set(spec) == {"kind", "integer_decimal_values"}
             and spec["kind"] in ("tuple", "list")
             and all(type(value) is str for value in spec["integer_decimal_values"]),
             "explicit exact integer-boundary dimension arguments")
        values = [int(value, 10) for value in spec["integer_decimal_values"]]
        dimensions = tuple(values) if spec["kind"] == "tuple" else values
    else:
        dimensions = retained.dim_argument(spec)
    return tensor.mean(dim=dimensions, keepdim=case["keepdim"])


def check_gradient(api, tensor, case, multiplier, report, label, gradients):
    actual = snapshot(api, tensor, case["dtype"], report, label)
    gradients.append(actual)
    wanted = [multiplier * value for value in case["expected_first_gradient"]]
    need(actual["shape"] == case["shape"]
         and actual["numel"] == len(wanted)
         and actual["requires_grad"] is False
         and nan_count(actual) == 0
         and actual["complete_ieee754_little_endian"] == bits(wanted, case["dtype"]),
         "every actual leaf-gradient element equals the fixed F32 derivative")


def run_mean_case(api, case, report, row, retained):
    held, primary = [], None
    name, kind, dtype = case["name"], case["kind"], case["dtype"]
    observed = row["observed"]

    def observe(tensor, suffix):
        return snapshot(api, tensor, dtype, report, name + "/" + suffix)

    def observe_version(tensor, suffix):
        return retained.version(tensor, report, name + "/" + suffix)

    try:
        retained.checkpoint(api, report, name + "/before")
        tracked = kind in ("backward", "backward_mutated", "backward_refusal")
        base = api.make(case["shape"], retained.input_values(math.prod(case["shape"])), dtype, tracked)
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
             and before["requires_grad"] == tracked and nan_count(before) == 0,
             "actual finite logical input and autograd state")
        if kind == "refusal":
            observed["rejected"] = retained.capture_refusal(
                api, case, report, name, lambda: mean_call(tensor, case, retained), held)
            after = observe(tensor, "input-after-refusal")
            observed["input_after"] = after
            observed["input_version_delta"] = observe_version(
                tensor, "input-version-after-refusal") - before_version
            need(after == before and observed["input_version_delta"] == 0,
                 "invalid reduction preserves all input values, metadata, and Version")
            recovery = tensor.mean(dim=0, keepdim=False)
            held.append(recovery)
            observed["recovery"] = observe(recovery, "recovery-output")
            recovery_version = observe_version(recovery, "recovery-output-version")
            need(observed["recovery"]["shape"] == case["shape"][1:]
                 and observed["recovery"]["requires_grad"] is False
                 and recovery_version == 0 and nan_count(observed["recovery"]) == 0,
                 "a valid actual mean succeeds after the refused call")
            return

        result = mean_call(tensor, case, retained)
        held.append(result)
        output = observe(result, "output")
        observed["output"] = output
        output_version = observe_version(result, "output-version")
        observed["output_version"] = output_version
        need(output["shape"] == case["expected_shape"]
             and output["requires_grad"] == tracked and output_version == 0
             and nan_count(output) == case["expected_nan_elements"],
             "actual mean shape, gradient flag, Version, and exact empty-denominator NaN population")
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
                                   retained.input_values(math.prod(case["shape"]), updated=True), dtype, False)
            held.append(replacement)
            retained.checkpoint(api, report, name + "/before-copy")
            api.copy_into(tensor, replacement)
            retained.checkpoint(api, report, name + "/after-copy")
            after_copy = observe(tensor, "input-after-copy")
            observed["input_after_copy"] = after_copy
            copy_version = observe_version(tensor, "input-version-after-copy")
            output_after_copy = observe(result, "output-after-input-copy")
            need(after_copy["complete_ieee754_little_endian"]
                 == bits(retained.input_values(math.prod(case["shape"]), updated=True), dtype)
                 and copy_version - before_version == 1 and output_after_copy == output,
                 "actual input copy advances its Version and leaves the independent mean result intact")

        if kind == "backward_refusal":
            rejected = retained.capture_refusal(api, case, report, name + "/missing-seed",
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
            retained.checkpoint(api, report, name + "/before-backward-" + str(iteration + 1))
            if seed is None:
                result.backward(retain_graph=retain)
            else:
                result.backward(seed, retain_graph=retain)
            observed["backward_calls"] = iteration + 1
            retained.checkpoint(api, report, name + "/after-backward-" + str(iteration + 1))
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
            retained.close_all(api, held)
            cleanup_entry["closed_all"] = True
            retained.checkpoint(api, report, name + "/after-release")
            cleanup_entry["status"] = "PASS"
        except BaseException as cleanup:
            row["status"] = "FAIL"
            cleanup_entry["status"] = "FAIL"
            cleanup_entry["error"] = traceback.format_exc()
            if primary is not None:
                primary.add_note("actual mean case cleanup/checkpoint failed: " + repr(cleanup))
            else:
                raise


def native_mean_control(api, name, report, row, retained):
    need(api.side == "native" and name in LEGACY_MEAN_NATIVE_CONTROLS,
         "explicit current native-only mean control with one versioned globalF64 domain")
    held, primary = [], None
    dtype = "float64" if name == "mean-f64-global-supported-axis-refused" else "float32"
    observed = row["observed"]

    def observe(tensor, suffix):
        return snapshot(api, tensor, dtype, report, name + "/" + suffix)

    try:
        retained.checkpoint(api, report, name + "/before")
        base = api.make([2, 3], retained.input_values(6), dtype, False)
        held.append(base)
        original_input = observe(base, "original-input")
        original_version = retained.version(base, report, name + "/input-version-before")
        need(nan_count(original_input) == 0 and original_version == 0,
             "fresh finite untracked input for the actual native control")
        observed["input"] = original_input
        if name in MEAN_NATIVE_CONTROLS[:2]:
            result = base.mean(dim=None, keepdim=True)
            held.append(result)
            original_output = observe(result, "original-output")
            observed["output"] = original_output
            need(original_output["shape"] == [1, 1]
                 and not original_output["requires_grad"] and nan_count(original_output) == 0,
                 "actual kept global mean owns a live view of its mean scalar storage")
            if name == "mean-output-closed-input-live":
                api.close(result)
                observed["closed_call_rejected"] = retained.capture_refusal(
                    api, {"expected_native_error": "RuntimeError"},
                    report, name, lambda: result.mean(dim=0), held)
                survivor = observe(base, "complete-survivor")
                observed["complete_survivor"] = survivor
                need(survivor == original_input
                     and retained.version(base, report, name + "/survivor-version") == original_version,
                     "closing the kept mean preserves its original input and Version")
                recovery = base.mean(dim=0, keepdim=True)
                held.append(recovery)
                recovery_value = observe(recovery, "recovery-output")
                observed["recovery"] = recovery_value
                need(recovery_value["shape"] == [1, 3]
                     and nan_count(recovery_value) == 0
                     and retained.version(recovery, report, name + "/recovery-version") == 0,
                     "live input creates another actual mean after closing the kept output")
            else:
                api.close(base)
                observed["closed_call_rejected"] = retained.capture_refusal(
                    api, {"expected_native_error": "RuntimeError"},
                    report, name, lambda: base.mean(dim=0), held)
                survivor = observe(result, "complete-survivor")
                observed["complete_survivor"] = survivor
                observed["recovery"] = None
                need(survivor == original_output,
                     "the kept mean storage remains usable after closing its original input")
        else:
            refusal = {"expected_native_error": "NotImplementedError"}
            if name == "mean-f64-global-supported-axis-refused":
                retained.checkpoint(api, report, name + "/global-before")
                result = base.mean()
                held.append(result)
                actual_mean = observe(result, "global-supported-output")
                result_version = retained.version(result, report, name + "/global-output-version")
                observed["global_supported"] = actual_mean
                observed["global_output_version"] = result_version
                need(actual_mean["shape"] == [] and actual_mean["stride"] == []
                     and actual_mean["numel"] == 1 and actual_mean["dtype"] == "float64"
                     and actual_mean["requires_grad"] is False and nan_count(actual_mean) == 0
                     and actual_mean["complete_ieee754_little_endian"] == bits([0.875], "float64")
                     and result_version == 0,
                     "globalF64 mean of the six original exact binary-quarter values is exactly0.875")
                survivor = observe(base, "input-after-supported-global")
                observed["input_after_supported_global"] = survivor
                need(survivor == original_input
                     and retained.version(base, report, name + "/input-version-after-global") == original_version,
                     "successful globalF64 mean preserves every input element and Version")
                retained.checkpoint(api, report, name + "/global-after")
                api.close(result)
                observed["closed_global_output_rejected"] = retained.capture_refusal(
                    api, {"expected_native_error": "RuntimeError"}, report,
                    name + "/closed-global-output", lambda: result.mean(), held)
                survivor = observe(base, "input-after-global-output-close")
                observed["input_after_global_output_close"] = survivor
                need(survivor == original_input
                     and retained.version(base, report, name + "/input-version-after-global-close") == original_version,
                     "closing the actual globalF64 mean preserves the complete live input")
                observed["axis_rejected"] = retained.capture_refusal(
                    api, refusal, report, name + "/axis",
                    lambda: base.mean(dim=0, keepdim=False), held)
            else:
                dimensions = (0, 1) if name == "mean-tuple-unsupported" else [0, 1]
                observed["multi_axis_rejected"] = retained.capture_refusal(
                    api, refusal, report, name, lambda: base.mean(dim=dimensions), held)
            after = observe(base, "input-after-refusal")
            version_after = retained.version(base, report, name + "/input-version-after-refusal")
            observed["input_after"] = after
            observed["input_version_delta"] = version_after - original_version
            need(after == original_input and version_after == original_version,
                 "unsupported actual mean preserves the full input and Version")
            recovery = base.sum() if dtype == "float64" else base.mean(dim=0, keepdim=True)
            held.append(recovery)
            recovery_value = observe(recovery, "recovery-output")
            observed["recovery"] = recovery_value
            need(recovery_value["shape"] == ([] if dtype == "float64" else [1, 3])
                 and not recovery_value["requires_grad"] and nan_count(recovery_value) == 0
                 and retained.version(recovery, report, name + "/recovery-version") == 0,
                 "an already supported actual reduction succeeds after unsupported mean")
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
            retained.close_all(api, held)
            cleanup_entry["closed_all"] = True
            retained.checkpoint(api, report, name + "/after-release")
            cleanup_entry["status"] = "PASS"
        except BaseException as cleanup:
            row["status"] = "FAIL"
            cleanup_entry["status"] = "FAIL"
            cleanup_entry["error"] = traceback.format_exc()
            if primary is not None:
                primary.add_note("native mean control cleanup/checkpoint failed: " + repr(cleanup))
            else:
                raise
    row["actual_original_empty_Owner"] = api.assert_empty(name + "/complete-empty-Owner")
    row["Torch_close_equivalence_claimed"] = False


def native_multi_axis_control(api, name, report, row, retained):
    need(api.side == "native" and name in MULTI_AXIS_NATIVE_CONTROLS,
         "explicit actual native-only multi-axis mean control")
    held, primary = [], None
    dtype = "float64" if name == "mean-multi-f64-unsupported" else "float32"
    tracked = name == "mean-multi-tracked-output-closed-input-live"
    observed = row["observed"]

    def observe(tensor, suffix):
        return snapshot(api, tensor, dtype, report, name + "/" + suffix)

    def version(tensor, suffix):
        return retained.version(tensor, report, name + "/" + suffix)

    try:
        retained.checkpoint(api, report, name + "/before")
        base = api.make([2, 3, 2], retained.input_values(12), dtype, tracked)
        held.append(base)
        before = observe(base, "input-before")
        before_version = version(base, "input-version-before")
        observed["input"] = before
        need(before["requires_grad"] == tracked and before_version == 0
             and nan_count(before) == 0, "fresh actual complete control input")
        if dtype == "float64":
            refusal = {"expected_native_error": "NotImplementedError"}
            observed["tuple_rejected"] = retained.capture_refusal(
                api, refusal, report, name + "/tuple",
                lambda: base.mean(dim=(0, 2), keepdim=False), held)
            observed["list_rejected"] = retained.capture_refusal(
                api, refusal, report, name + "/list",
                lambda: base.mean(dim=[-1, -3], keepdim=True), held)
            after = observe(base, "input-after-refusals")
            observed["input_after"] = after
            observed["input_version_delta"] = version(base, "input-version-after") - before_version
            need(after == before and observed["input_version_delta"] == 0,
                 "both F64 multi-axis refusals preserve the exact original input")
            recovery = base.sum()
            held.append(recovery)
            observed["recovery"] = observe(recovery, "supported-f64-recovery")
            need(observed["recovery"]["shape"] == []
                 and observed["recovery"]["complete_ieee754_little_endian"] == bits([19.5], dtype)
                 and version(recovery, "recovery-version") == 0,
                 "actual F64 global sum remains usable after both refusals")
        else:
            dimensions = [-1, -3] if name == "mean-multi-list-input-closed-output-live" else (0, 2)
            result = base.mean(dim=dimensions, keepdim=True)
            held.append(result)
            output = observe(result, "output-before-close")
            observed["output"] = output
            need(output["shape"] == [1, 3, 1] and output["requires_grad"] == tracked
                 and output["complete_ieee754_little_endian"] == bits([1.125, 1.625, 2.125], dtype)
                 and version(result, "output-version-before") == 0,
                 "actual native joint mean owns the complete expected output")
            retained.checkpoint(api, report, name + "/before-close")
            if name == "mean-multi-list-input-closed-output-live":
                api.close(base)
                retained.checkpoint(api, report, name + "/after-close-input")
                observed["closed_call_rejected"] = retained.capture_refusal(
                    api, {"expected_native_error": "RuntimeError"}, report, name,
                    lambda: base.mean(dim=[0, 2]), held)
                survivor = observe(result, "output-after-input-close")
                observed["complete_survivor"] = survivor
                need(survivor == output and version(result, "survivor-version") == 0,
                     "the original multi-axis output remains usable after closing input")
            else:
                api.close(result)
                retained.checkpoint(api, report, name + "/after-close-output")
                observed["closed_call_rejected"] = retained.capture_refusal(
                    api, {"expected_native_error": "RuntimeError"}, report, name,
                    lambda: result.mean(dim=(0,)), held)
                survivor = observe(base, "input-after-output-close")
                observed["complete_survivor"] = survivor
                need(survivor == before and version(base, "survivor-version") == before_version,
                     "closing the composite output preserves its full original input")
                if tracked:
                    initial_gradient = base.grad
                    report["observations"].append(dict(
                        name=name + "/gradient-after-output-close", kind="gradient-presence",
                        present=initial_gradient is not None))
                    if initial_gradient is not None:
                        held.append(initial_gradient)
                        observe(initial_gradient, "unexpected-gradient-after-output-close")
                    need(initial_gradient is None,
                         "closing a tracked mean publishes no spurious leaf gradient")
                recovery = base.mean(dim=(0, 2), keepdim=False)
                held.append(recovery)
                recovered = observe(recovery, "recovery-output")
                observed["recovery"] = recovered
                need(recovered["shape"] == [3] and recovered["requires_grad"] == tracked
                     and recovered["complete_ieee754_little_endian"] == output["complete_ieee754_little_endian"]
                     and version(recovery, "recovery-version") == 0,
                     "the live input creates a second actual composite mean")
                if tracked:
                    seed = api.make([3], [1.0, -0.5, 2.0], dtype, False)
                    held.append(seed)
                    seed_before = observe(seed, "seed-before-backward")
                    seed_version_before = version(seed, "seed-version-before-backward")
                    need(seed_version_before == 0, "fresh actual seed version")
                    retained.checkpoint(api, report, name + "/before-recovery-backward")
                    recovery.backward(seed)
                    retained.checkpoint(api, report, name + "/after-recovery-backward")
                    gradient = base.grad
                    report["observations"].append(dict(
                        name=name + "/gradient-after-recovery-backward",
                        kind="gradient-presence", present=gradient is not None))
                    need(gradient is not None, "the second tracked graph publishes a real gradient")
                    held.append(gradient)
                    observed["leaf_gradient"] = observe(gradient, "leaf-gradient")
                    wanted = [0.25, 0.25, -0.125, -0.125, 0.5, 0.5] * 2
                    need(observed["leaf_gradient"]["shape"] == [2, 3, 2]
                         and not observed["leaf_gradient"]["requires_grad"]
                         and observed["leaf_gradient"]["complete_ieee754_little_endian"] == bits(wanted, dtype)
                         and observe(base, "input-after-backward") == before
                         and version(base, "input-version-after-backward") == before_version
                         and observe(recovery, "output-after-backward") == recovered
                         and version(recovery, "output-version-after-backward") == 0
                         and observe(seed, "seed-after-backward") == seed_before
                         and version(seed, "seed-version-after-backward") == seed_version_before,
                         "actual Saved-backed backward preserves values and versions and produces every expected derivative")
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
            retained.close_all(api, held)
            cleanup_entry["closed_all"] = True
            retained.checkpoint(api, report, name + "/after-release")
            cleanup_entry["status"] = "PASS"
        except BaseException as cleanup:
            row["status"] = "FAIL"
            cleanup_entry["status"] = "FAIL"
            cleanup_entry["error"] = traceback.format_exc()
            if primary is not None:
                primary.add_note("actual multi-axis control cleanup failed: " + repr(cleanup))
            else:
                raise
    row["actual_original_empty_Owner"] = api.assert_empty(name + "/complete-empty-Owner")
    row["Torch_close_equivalence_claimed"] = False


def run_suite(api, plan, retained_sum_suite):
    need(api.side in ("native", "torch"), "explicit actual execution backend")
    cases = plan["paired_cases"]
    sum_plan = plan["retained_sum"]["plan"]
    mean_cases = cases[54:]
    observed_kinds = {kind: sum(case["kind"] == kind for case in mean_cases)
                      for kind in MEAN_KINDS}
    need(plan["schema"] == PLAN_SCHEMA and plan["paired_case_count"] == 161
         and plan["retained_sum_case_count"] == 54 and plan["mean_case_count"] == 107
         and plan["multi_axis_case_count"] == 61
         and plan["multi_axis_case_kinds"] == MULTI_AXIS_KINDS
         and {kind: sum(case["kind"] == kind for case in cases[100:])
              for kind in MULTI_AXIS_KINDS} == MULTI_AXIS_KINDS
         and cases[54:100] == plan["retained_mean"]["paired_cases"]
         and plan["retained_mean"]["paired_case_count"] == 46
         and len(cases) == len({case["name"] for case in cases}) == 161
         and cases[:54] == sum_plan["paired_cases"]
         and len(mean_cases) == 107 and observed_kinds == MEAN_KINDS
         and plan["mean_case_kinds"] == MEAN_KINDS
         and plan["native_only_controls"] == sum_plan["native_only_controls"] + MEAN_NATIVE_CONTROLS
         and sum_plan["native_only_controls"] == retained_sum_suite.NATIVE_CONTROLS
         and plan["native_empty_owner_proofs_per_cold_execution"] == 11
         and plan["required_interface"]
             == "Tensor.sum(dim=None, keepdim=False) + Tensor.mean(dim=None|int|tuple|list, keepdim=False)",
         "exact retained Sum54, retained Mean46 and successor multi-axis61 population")
    retained_multi = plan["retained_multi_axis"]
    need(retained_multi["paired_case_count"] == 151
         and retained_multi["unchanged_complete_case_rows"] == 150
         and retained_multi["ordered_original_case_names"] == [case["name"] for case in cases[:151]]
         and retained_multi["reclassified_case"]["ordinal_zero_based"] == 142
         and retained_multi["reclassified_case"]["after"] == cases[142]
         and retained_multi["reclassified_case"]["name"] == "mean-multi-tuple-bool-axis"
         and retained_multi["appended_case_count"] == 10
         and retained_multi["appended_case_names"] == [case["name"] for case in cases[151:]]
         and retained_multi["historical_original_plan_modified"] is False
         and retained_multi["historical_actual_verdict_transferred"] is False,
         "all original151 calls retained with one explicit refusal-to-forward correction")
    report = dict(schema=SUITE_SCHEMA, status="ENTERED", backend=api.side,
                  retained_sum_report=None, paired_cases=[], native_only_controls=[],
                  checkpoints=[], diagnostics=[], observations=[], cleanup=[],
                  error=None, Tensor_methods_simulated=False, full_PyTorch_qualification=False)
    try:
        try:
            sum_report = retained_sum_suite.run_suite(api, sum_plan)
        except BaseException as original_error:
            sum_report = getattr(original_error, "complete_suite_report", None)
            report["retained_sum_report"] = sum_report
            if isinstance(sum_report, dict):
                report["paired_cases"] = list(sum_report.get("paired_cases", []))
                report["native_only_controls"] = list(sum_report.get("native_only_controls", []))
            raise
        report["retained_sum_report"] = sum_report
        report["paired_cases"] = list(sum_report["paired_cases"])
        report["native_only_controls"] = list(sum_report["native_only_controls"])
        need(sum_report["schema"] == retained_sum_suite.SUITE_SCHEMA
             and sum_report["status"] == "PASS_ACTUAL_PUBLIC_F32_DIM_SUM_ONLY"
             and sum_report["backend"] == api.side
             and len(report["paired_cases"]) == 54 and sum_report["error"] is None
             and sum_report["Tensor_methods_simulated"] is False
             and sum_report["full_PyTorch_qualification"] is False,
             "the whole unchanged actual sum suite succeeded before any new mean case")
        api.save_progress(report)
        for case in mean_cases:
            row = dict(name=case["name"], status="ENTERED", observed={})
            report["paired_cases"].append(row)
            run_mean_case(api, case, report, row, retained_sum_suite)
            row["status"] = "PASS"
            api.save_progress(report)
        need([row["name"] for row in report["paired_cases"]]
             == [case["name"] for case in cases]
             and all(row["status"] == "PASS" for row in report["paired_cases"])
             and report["paired_cases"][:54] == sum_report["paired_cases"],
             "all161 actual cases completed with original sum54 rows retained exactly")
        if api.side == "native":
            report["empty_after_all_paired_cases"] = api.assert_empty("mean107/complete-empty-Owner")
            for name in MEAN_NATIVE_CONTROLS:
                row = dict(name=name, status="ENTERED", observed={})
                report["native_only_controls"].append(row)
                if name in MULTI_AXIS_NATIVE_CONTROLS:
                    native_multi_axis_control(api, name, report, row, retained_sum_suite)
                else:
                    native_mean_control(api, name, report, row, retained_sum_suite)
                row["status"] = "PASS"
                api.save_progress(report)
            need([row["name"] for row in report["native_only_controls"]]
                 == plan["native_only_controls"]
                 and all(row["status"] == "PASS" for row in report["native_only_controls"])
                 and report["native_only_controls"][:2] == sum_report["native_only_controls"],
                 "original Sum2, two unchanged mean lifetime controls, one current globalF64 control and four unchanged multi-axis controls completed")
        else:
            need(not report["native_only_controls"], "no synthetic native lifecycle assertions in Torch")
        report["status"] = "PASS_CURRENT4019_INTEGER161_WITH_VERSIONED_GLOBAL_F64_CONTROL"
        api.save_progress(report)
        return report
    except BaseException as error:
        for row in report["paired_cases"][54:] + report["native_only_controls"][2:]:
            if row["status"] == "ENTERED":
                row["status"] = "FAIL"
        report["status"] = "FAIL_CURRENT4019_INTEGER161_WITH_VERSIONED_GLOBAL_F64_CONTROL"
        report["error"] = traceback.format_exc()
        error.complete_suite_report = report
        try:
            api.save_progress(report)
        except BaseException as retention:
            error.add_note("complete partial mean and retained sum suite retention failed: " + repr(retention))
        raise
