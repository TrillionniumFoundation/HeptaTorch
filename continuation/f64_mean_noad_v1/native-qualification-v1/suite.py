"""Actual F64 no-AD mean observations using the supplied real native/Torch APIs.

No numerical model substitutes for either backend. The paired observations retain
strict finite, infinity and signed-zero IEEE words. Only NaN class is projected;
every original NaN payload remains in the complete observations. Local success is
not a claim of cross-backend equivalence: the caller must compare every paired row.
"""
import math
import struct
import traceback


SCHEMA = "heptatorch.f64.mean-noad.actual-suite.v1"
PLAN_SCHEMA = "heptatorch.f64.mean-noad.actual-plan.v1"
LOCAL_PASS = "PASS_F64_MEAN_NOAD_LOCAL_CHECKS"
LOCAL_FAIL = "FAIL_F64_MEAN_NOAD_LOCAL_CHECKS"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def product(shape):
    result = 1
    for size in shape:
        need(type(size) is int and size >= 0, "nonnegative exact integer shape")
        result *= size
    return result


def error_record(error):
    value = dict(module=type(error).__module__, type=type(error).__qualname__,
                 message=str(error), representation=repr(error),
                 traceback="".join(traceback.format_exception(
                     type(error), error, error.__traceback__)),
                 notes=list(getattr(error, "__notes__", ())))
    if hasattr(error, "status"):
        value["original_native_status"] = int(error.status)
    if hasattr(error, "opcodes"):
        value["original_native_opcodes"] = list(error.opcodes)
    return value


def save(api, report, primary=None):
    try:
        return api.save_progress(report)
    except BaseException as error:
        report.setdefault("progress_errors", []).append(error_record(error))
        if primary is not None:
            primary.add_note("Complete progress retention failed: " + repr(error))
            raise primary from error
        raise


def flatten(value):
    if isinstance(value, list):
        result = []
        for item in value:
            result.extend(flatten(item))
        return result
    return [value]


def float_words(raw, dtype):
    need(dtype in ("float32", "float64"), "the paired suite uses F32 or F64")
    width, code, exponent_mask, fraction_mask = (
        (4, "f", 0x7f800000, 0x007fffff) if dtype == "float32"
        else (8, "d", 0x7ff0000000000000, 0x000fffffffffffff))
    need(type(raw) is bytes and len(raw) % width == 0, "complete IEEE words")
    projected = []
    values = []
    for at in range(0, len(raw), width):
        word = raw[at:at + width]
        integer = int.from_bytes(word, "little")
        number = struct.unpack("<" + code, word)[0]
        is_nan = (integer & exponent_mask) == exponent_mask and bool(integer & fraction_mask)
        projected.append({"class": "nan"} if is_nan else {"ieee_little_endian": word.hex()})
        if is_nan:
            values.append({"class": "nan", "original_ieee_little_endian": word.hex()})
        elif math.isinf(number):
            values.append({"class": "infinity", "negative": number < 0,
                           "original_ieee_little_endian": word.hex()})
        else:
            values.append(number)
    return width, code, projected, values


def snapshot(api, report, case_name, label, tensor):
    observation = dict(case=case_name, label=label, status="ENTERED")
    report["observations"].append(observation)
    primary = None
    try:
        if api.side == "native":
            metadata = tensor.metadata()
            original = dict(
                shape=list(metadata.shape), strides=list(metadata.strides),
                numel=int(metadata.numel), dtype=str(metadata.dtype),
                requires_grad=bool(metadata.requires_grad), is_leaf=bool(metadata.is_leaf),
                incarnation=int(metadata.incarnation), storage_id=int(metadata.storage_id),
                version_id=int(metadata.version_id), version=int(metadata.version),
                storage_offset_bytes=int(metadata.storage_offset_bytes),
                storage_bytes=int(metadata.storage_bytes))
            observation["complete_original_metadata"] = original
            raw = tensor.to_bytes()
            observation["complete_original_logical_hex"] = raw.hex()
            logical = tensor.tolist()
            observation["complete_original_tolist_repr"] = repr(logical)
            shape, strides, count = original["shape"], original["strides"], original["numel"]
            dtype = original["dtype"].split(".")[-1]
            version, requires, leaf = original["version"], original["requires_grad"], original["is_leaf"]
            storage_key, version_key = original["storage_id"], original["version_id"]
            offset, storage_bytes = original["storage_offset_bytes"], original["storage_bytes"]
        else:
            need(api.side == "torch", "explicit real native or Torch API")
            shape, strides, count = list(tensor.shape), list(tensor.stride()), int(tensor.numel())
            dtype = str(tensor.dtype).split(".")[-1]
            version, requires, leaf = int(tensor._version), bool(tensor.requires_grad), bool(tensor.is_leaf)
            storage = tensor.untyped_storage()
            storage_key, version_key = int(storage._cdata), None
            offset = int(tensor.storage_offset()) * int(tensor.element_size())
            storage_bytes = int(storage.nbytes())
            original = dict(shape=shape, strides=strides, numel=count, dtype=str(tensor.dtype),
                            requires_grad=requires, is_leaf=leaf, version=version,
                            storage_id=storage_key, storage_data_pointer=int(storage.data_ptr()),
                            storage_offset_bytes=offset, storage_bytes=storage_bytes,
                            version_id=None, version_identity_publicly_observable=False)
            observation["complete_original_metadata"] = original
            raw = bytes(tensor.detach().contiguous().reshape(-1).view(api.torch.uint8).tolist())
            observation["complete_original_logical_hex"] = raw.hex()
            logical = tensor.tolist()
            observation["complete_original_tolist_repr"] = repr(logical)
            need(0 <= storage_bytes <= 65536, "bounded complete actual CPU storage")
            physical = bytes(storage)
            observation["complete_original_physical_storage_hex"] = physical.hex()
            need(len(physical) == storage_bytes, "complete original Torch physical storage")
        width, code, words, json_values = float_words(raw, dtype)
        observation["logical_values"] = json_values
        actual_values = flatten(logical)
        need(count == product(shape) and len(actual_values) == count
             and len(raw) == count * width, "complete actual logical geometry")
        for index, value in enumerate(actual_values):
            need(type(value) is float, "actual floating tensor tolist element")
            word = raw[index * width:(index + 1) * width]
            decoded = struct.unpack("<" + code, word)[0]
            if math.isnan(decoded):
                need(math.isnan(value), "original bytes and tolist agree on NaN class")
            else:
                need(struct.pack("<" + code, value) == word,
                     "original bytes and tolist agree exactly, including signed zero and infinity")
        common = dict(shape=shape, strides=strides, numel=count, dtype=dtype,
                      requires_grad=requires, is_leaf=leaf, version=version,
                      storage_offset_bytes=offset, storage_bytes=storage_bytes,
                      logical_words=words)
        local = dict(metadata=original, logical_hex=raw.hex())
        if api.side == "torch":
            local["physical_storage_hex"] = observation["complete_original_physical_storage_hex"]
        observation["comparison_value"] = common
        observation["status"] = "OBSERVED"
        return dict(common=common, local=local, storage_key=storage_key,
                    version_key=version_key, raw=raw)
    except BaseException as error:
        primary = error
        observation["status"] = "OBSERVATION_FAILED"
        observation["error"] = error_record(error)
        raise
    finally:
        save(api, report, primary)


def own(owned, label, tensor):
    owned.append((label, tensor))
    return tensor


def close_one(api, report, case_name, label, tensor, attempted):
    key = id(tensor)
    if key in attempted:
        return
    attempted.add(key)
    row = dict(case=case_name, label=label, status="ENTERED",
               actual_native_close=api.side == "native",
               Torch_close_is_lifetime_observation_only=api.side == "torch")
    report["cleanup"].append(row)
    try:
        result = api.close(tensor)
        row["complete_return_repr"] = repr(result)
        need(result is None, "unchanged API close returns None")
        row["status"] = "RETURNED"
    except BaseException as error:
        row["status"] = "RAISED"
        row["error"] = error_record(error)
        raise


def close_all(api, report, case_name, owned, attempted, primary):
    first_cleanup = None
    for label, tensor in reversed(owned):
        try:
            close_one(api, report, case_name, label, tensor, attempted)
        except BaseException as error:
            if first_cleanup is None:
                first_cleanup = error
            if primary is not None:
                primary.add_note("Cleanup failed for " + label + ": " + repr(error))
    return first_cleanup


def checkpoint(api, report, case_name, label):
    row = dict(case=case_name, label=label, status="ENTERED")
    report["checkpoints"].append(row)
    try:
        result = api.checkpoint(case_name + ":" + label)
        row["complete_original_checkpoint"] = result
        row["status"] = "OBSERVED"
        return result
    except BaseException as error:
        row["status"] = "OBSERVATION_FAILED"
        row["error"] = error_record(error)
        raise


def independent_result(api, source, result):
    separate_storage = source["storage_key"] != result["storage_key"]
    need(separate_storage, "mean/sum output owns independent Storage")
    if api.side == "native":
        need(source["version_key"] != result["version_key"], "output owns independent Version")
    need(result["common"]["shape"] == [] and result["common"]["strides"] == []
         and result["common"]["numel"] == 1 and result["common"]["storage_offset_bytes"] == 0,
         "independent scalar output geometry")
    need(result["common"]["dtype"] == source["common"]["dtype"]
         and not result["common"]["requires_grad"] and result["common"]["is_leaf"],
         "actual dtype-preserving no-AD leaf output")
    return separate_storage


def run_case(api, report, case):
    name = case["name"]
    row = dict(name=name, status="ENTERED", observed={})
    report["paired"].append(row)
    observed = row["observed"]
    owned, attempted = [], set()
    primary = None
    try:
        save(api, report)
        dtype = case["dtype"]
        raw_input = bytes.fromhex(case["input_hex"])
        width, code, unused_words, unused_values = float_words(raw_input, dtype)
        need(len(raw_input) == product(case["shape"]) * width, "fixed complete typed input")
        values = [item[0] for item in struct.iter_unpack("<" + code, raw_input)]
        base = own(owned, "base", api.make(case["shape"], values, dtype, False))
        base_before = snapshot(api, report, name, "base-before", base)
        observed["base_before"] = base_before["common"]
        need(base_before["raw"] == raw_input, "fixed original input bits survive real tensor creation")
        need(base_before["common"]["shape"] == case["shape"]
             and base_before["common"]["dtype"] == dtype
             and not base_before["common"]["requires_grad"], "actual fixed input metadata")
        value = base
        view = case.get("view")
        if view is not None:
            if view["kind"] == "permute":
                value = own(owned, "input-view", base.permute(tuple(view["axes"])))
            else:
                need(view["kind"] == "as_strided", "fixed actual view operation")
                value = own(owned, "input-view", base.as_strided(
                    tuple(view["shape"]), tuple(view["strides"]), view["offset"]))
        input_before = snapshot(api, report, name, "input-before", value)
        observed["input_before"] = input_before["common"]
        if view is not None:
            need(input_before["storage_key"] == base_before["storage_key"], "actual view shares base Storage")
            if api.side == "native":
                need(input_before["version_key"] == base_before["version_key"], "actual view shares base Version")
        operation = case.get("operation", "mean")
        need(operation in ("mean", "sum"), "fixed direct mean or unchanged sum call")
        output = own(owned, "output", value.sum() if operation == "sum" else api.mean_direct(value))
        output_before = snapshot(api, report, name, "output-before", output)
        observed["output"] = output_before["common"]
        observed["output_storage_independent"] = independent_result(api, input_before, output_before)
        input_after = snapshot(api, report, name, "input-after", value)
        observed["input_after"] = input_after["common"]
        observed["input_unchanged"] = input_before["local"] == input_after["local"]
        need(observed["input_unchanged"], "reduction preserves complete original input bits and metadata")
        base_after = snapshot(api, report, name, "base-after", base)
        observed["base_after"] = base_after["common"]
        need(base_before["local"] == base_after["local"], "reduction preserves complete original base")
        checkpoint(api, report, name, "after-reduction")
        kind = case["kind"]
        if kind == "input_copy":
            replacement = own(owned, "input-replacement", api.make(
                input_before["common"]["shape"], [2.0] * input_before["common"]["numel"], dtype, False))
            returned = api.copy_into(value, replacement)
            observed["input_copy_returns_destination"] = returned is value
            need(returned is value, "original copy returns destination")
            changed = snapshot(api, report, name, "input-after-copy", value)
            held = snapshot(api, report, name, "old-output-after-input-copy", output)
            observed["input_after_copy"] = changed["common"]
            observed["old_output_after_input_copy"] = held["common"]
            observed["old_output_unchanged"] = held["local"] == output_before["local"]
            need(observed["old_output_unchanged"], "old mean output remains independent of input mutation")
            second = own(owned, "new-output-after-input-copy", api.mean_direct(value))
            second_snapshot = snapshot(api, report, name, "new-output-after-input-copy", second)
            observed["new_output_after_input_copy"] = second_snapshot["common"]
            observed["new_output_storage_independent"] = independent_result(api, changed, second_snapshot)
        elif kind == "output_copy":
            replacement = own(owned, "output-replacement", api.make([], [7.5], dtype, False))
            returned = api.copy_into(output, replacement)
            observed["output_copy_returns_destination"] = returned is output
            need(returned is output, "original output copy returns destination")
            changed = snapshot(api, report, name, "output-after-copy", output)
            held = snapshot(api, report, name, "input-after-output-copy", value)
            observed["output_after_copy"] = changed["common"]
            observed["input_after_output_copy"] = held["common"]
            observed["input_remains_unchanged"] = held["local"] == input_before["local"]
            need(observed["input_remains_unchanged"], "output mutation leaves original input unchanged")
        elif kind == "close_source":
            close_one(api, report, name, "input-view-explicit-close", value, attempted)
            close_one(api, report, name, "base-explicit-close", base, attempted)
            held = snapshot(api, report, name, "output-after-source-close", output)
            observed["output_after_source_close"] = held["common"]
            observed["output_survives_source_close"] = held["local"] == output_before["local"]
            need(observed["output_survives_source_close"], "independent output survives source closure")
        elif kind == "repeat":
            second = own(owned, "second-output", api.mean_direct(value))
            second_snapshot = snapshot(api, report, name, "second-output", second)
            first_snapshot = snapshot(api, report, name, "first-output-after-second", output)
            observed["second_output"] = second_snapshot["common"]
            observed["first_output_after_second"] = first_snapshot["common"]
            observed["distinct_result_storage"] = second_snapshot["storage_key"] != output_before["storage_key"]
            need(observed["distinct_result_storage"], "repeated reductions create independent results")
            if api.side == "native":
                need(second_snapshot["version_key"] != output_before["version_key"], "repeated independent Version")
            need(first_snapshot["local"] == output_before["local"], "first result unchanged by another reduction")
            independent_result(api, input_before, second_snapshot)
        else:
            need(kind == "forward", "complete fixed case kind")
    except BaseException as error:
        primary = error
        row["status"] = "FAIL"
        report["errors"].append(dict(case=name, phase="paired", error=error_record(error)))
    finally:
        cleanup_error = close_all(api, report, name, owned, attempted, primary)
        if primary is None and cleanup_error is not None:
            primary = cleanup_error
            row["status"] = "FAIL"
            report["errors"].append(dict(case=name, phase="cleanup", error=error_record(primary)))
        if primary is None:
            row["status"] = "PASS"
        save(api, report, primary)
    if primary is not None:
        raise primary


def run_native_control(api, report, case):
    name = case["name"]
    row = dict(name=name, status="ENTERED", observed={})
    report["native_only"].append(row)
    observed = row["observed"]
    owned, attempted = [], set()
    primary = None
    try:
        save(api, report)
        need(api.side == "native", "explicitly native-only legacy and transaction guards")
        value = own(owned, "control-input", api.make(
            case["shape"], case["values"], case["dtype"], case["kind"] == "tracked"))
        handle = int(value._handle)
        kind = case["kind"]
        commands = [(4, 8, handle)]
        if kind in ("released", "released_mean"):
            close_one(api, report, name, "released-input", value, attempted)
        if kind == "bad_operation":
            commands = [(4, 999, handle)]
        elif kind == "mean_bad":
            commands = [(4, 8, handle), (4, 999, handle)]
        elif kind == "bad_mean":
            commands = [(4, 999, handle), (4, 8, handle)]
        elif kind == "released_mean":
            live = own(owned, "second-live-input", api.make([2], [3.0, 4.0], "float64", False))
            commands = [(4, 8, handle), (4, 8, int(live._handle))]
        else:
            need(kind in ("tracked", "count", "dtype", "released", "bad_operation",
                          "mean_bad", "bad_mean"), "fixed native control kind")
        observed["commands"] = [list(command) for command in commands]
        observed["expected_status"] = case["status"]
        runtime = api.runtime
        original_error = None
        with runtime._lock:
            runtime._check_open()
            runtime._drain_locked()
            before = checkpoint(api, report, name, "before-rejected-frame")
            observed["complete_original_Owner_before"] = before
            try:
                records = runtime._exchange_locked(commands)
                observed["unexpected_success_records_repr"] = repr(records)
                for index, record in enumerate(records):
                    own(owned, "unexpected-output-%d" % index, runtime._adopt_locked(record))
            except BaseException as error:
                original_error = error
                observed["complete_original_error"] = error_record(error)
            try:
                after = checkpoint(api, report, name, "after-rejected-frame")
                observed["complete_original_Owner_after"] = after
            except BaseException as checkpoint_error:
                observed["after_checkpoint_error"] = error_record(checkpoint_error)
                if original_error is not None:
                    original_error.add_note("Failure checkpoint failed: " + repr(checkpoint_error))
                    raise original_error from checkpoint_error
                raise
        need(original_error is not None, "native control must return the original refusal")
        need(type(getattr(original_error, "status", None)) is int
             and original_error.status == case["status"], "exact original native refusal status")
        observed["whole_owner_unchanged"] = before["owner"] == after["owner"]
        need(observed["whole_owner_unchanged"],
             "failed raw frame preserves complete Owner bytes, pointer, length and live state")
    except BaseException as error:
        primary = error
        row["status"] = "FAIL"
        report["errors"].append(dict(case=name, phase="native-only", error=error_record(error)))
    finally:
        cleanup_error = close_all(api, report, name, owned, attempted, primary)
        if primary is None and cleanup_error is not None:
            primary = cleanup_error
            row["status"] = "FAIL"
            report["errors"].append(dict(case=name, phase="cleanup", error=error_record(primary)))
        if primary is None:
            row["status"] = "PASS"
        save(api, report, primary)
    if primary is not None:
        raise primary


def run_suite(api, plan):
    need(plan["schema"] == PLAN_SCHEMA
         and plan["paired_case_count"] == 36 and plan["native_only_case_count"] == 12
         and plan["empty_owner_proofs_per_native"] == 1,
         "fixed 36 paired, 12 native-only and one final original Owner proof")
    need(len(plan["cases"]) == 36 and len(plan["native_only"]) == 12
         and [case["name"] for case in plan["cases"]] == plan["expected_case_names"]
         and [case["name"] for case in plan["native_only"]] == plan["expected_native_only_names"]
         and len(set(plan["expected_case_names"] + plan["expected_native_only_names"])) == 48,
         "complete ordered unique fixed plan")
    report = dict(schema=SCHEMA, status="RUNNING", backend=api.side,
                  complete_plan=plan, paired=[], native_only=[], observations=[],
                  cleanup=[], checkpoints=[], errors=[], progress_errors=[],
                  cross_backend_comparison_performed=False,
                  local_status_does_not_claim_Torch_numerical_equivalence=True,
                  runtime_environment=dict(backend=api.side),
                  actual_Tensor_calls=True, simulated_tensor_execution=False)
    if api.side == "torch":
        report["runtime_environment"].update(
            torch_version=str(api.torch.__version__),
            torch_source_commit=str(api.torch.version.git_version),
            cpu_capability=str(api.torch.backends.cpu.get_cpu_capability()),
            num_threads=int(api.torch.get_num_threads()),
            num_interop_threads=int(api.torch.get_num_interop_threads()),
            capability_or_thread_settings_changed=False)
    else:
        need(api.side == "native", "one of the two real backend API families")
        report["runtime_environment"]["cpu_capability_controlled_by_suite"] = False
    save(api, report)
    for case in plan["cases"]:
        try:
            run_case(api, report, case)
        except BaseException:
            # The case has retained its complete original error and attempted every close.
            continue
    if api.side == "native":
        for case in plan["native_only"]:
            try:
                run_native_control(api, report, case)
            except BaseException:
                continue
        try:
            report["empty_after_all_cases"] = api.assert_empty("f64-mean-noad-after-all-cases")
        except BaseException as error:
            report["errors"].append(dict(case=None, phase="final-original-empty-Owner",
                                         error=error_record(error)))
    else:
        report["empty_after_all_cases"] = None
        report["Torch_original_Owner_equivalence_claimed"] = False
    good = (len(report["paired"]) == 36
            and all(row["status"] == "PASS" for row in report["paired"])
            and len(report["native_only"]) == (12 if api.side == "native" else 0)
            and all(row["status"] == "PASS" for row in report["native_only"])
            and not report["errors"] and not report["progress_errors"])
    report["status"] = LOCAL_PASS if good else LOCAL_FAIL
    save(api, report)
    if not good:
        raise RuntimeError("F64 mean local checks failed; complete actual suite progress is retained")
    return report


def compare_paired(native_report, torch_report, plan):
    """Compare complete paired observations; original complete reports remain inputs."""
    need(native_report["schema"] == SCHEMA and torch_report["schema"] == SCHEMA,
         "actual report schema")
    need(native_report["backend"] == "native" and torch_report["backend"] == "torch"
         and native_report["status"] == LOCAL_PASS and torch_report["status"] == LOCAL_PASS,
         "only completed local observations enter strict cross-backend comparison")
    need(native_report["complete_plan"] == plan and torch_report["complete_plan"] == plan,
         "same complete fixed plan")
    native_rows, torch_rows = native_report["paired"], torch_report["paired"]
    need(len(native_rows) == len(torch_rows) == 36, "complete actual paired population")
    comparisons = []
    for index, name in enumerate(plan["expected_case_names"]):
        left, right = native_rows[index], torch_rows[index]
        need(set(left) == set(right) == {"name", "status", "observed"}
             and left["name"] == right["name"] == name
             and left["status"] == right["status"] == "PASS",
             "complete original paired row shape and order")
        comparisons.append(dict(ordinal=index, name=name, equal=left == right,
                                complete_native=left, complete_Torch=right))
    return dict(schema="heptatorch.f64.mean-noad.strict-paired-comparison.v1",
                status=("PASS_COMPLETE_EXACT_FIXED_F64_MEAN_CASES"
                        if all(row["equal"] for row in comparisons)
                        else "FAIL_COMPLETE_EXACT_FIXED_F64_MEAN_CASES"),
                complete_comparisons=comparisons,
                finite_infinity_signed_zero_original_bits_compared=True,
                NaN_class_only_in_comparison_original_payloads_retained_in_reports=True,
                tolerance_used=False, source_predictions_used_as_oracle=False,
                full_F64_mean_equivalence_claimed=False)
