"""Actual F64 global mean AD observations using the supplied real native/Torch APIs.

No numerical model substitutes for either backend. The paired observations retain
strict finite, infinity and signed-zero IEEE words. Only NaN class is projected;
every original NaN payload remains in the complete observations. Local success is
not a claim of cross-backend equivalence: the caller must compare every paired row.
"""
import math
import struct
import traceback


SCHEMA = "heptatorch.f64.mean-ad.actual-suite.v1"
PLAN_SCHEMA = "heptatorch.f64.mean-ad.actual-plan.v1"
LOCAL_PASS = "PASS_F64_MEAN_AD_LOCAL_CHECKS"
LOCAL_FAIL = "FAIL_F64_MEAN_AD_LOCAL_CHECKS"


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


def ad_input(api, report, case, owned):
    raw = bytes.fromhex(case["input_hex"])
    need(len(raw) == product(case["shape"]) * 8, "complete fixed F64 AD input bytes")
    values = [item[0] for item in struct.iter_unpack("<d", raw)]
    base = own(owned, "ad-base", api.make(
        case["shape"], values, "float64", case.get("requires_grad", True)))
    before = snapshot(api, report, case["name"], "ad-base-created", base)
    need(before["raw"] == raw and before["common"]["dtype"] == "float64"
         and before["common"]["shape"] == case["shape"]
         and before["common"]["requires_grad"] is case.get("requires_grad", True),
         "actual F64 AD base preserves all fixed bits and metadata")
    value = base
    view = case.get("view")
    if view is not None:
        if view["kind"] == "permute":
            value = own(owned, "ad-input-view", base.permute(tuple(view["axes"])))
        else:
            need(view["kind"] == "as_strided", "fixed actual AD view")
            value = own(owned, "ad-input-view", base.as_strided(
                tuple(view["shape"]), tuple(view["strides"]), view["offset"]))
    if case.get("upstream") == "square":
        value = own(owned, "ad-input-square", value.square())
    else:
        need(case.get("upstream") is None, "fixed original upstream operation")
    return base, value, before


def ad_seed(api, report, case_name, specification, owned, label):
    if specification is None:
        return None, None
    raw = bytes.fromhex(specification["input_hex"])
    need(len(raw) == product(specification["shape"]) * 8,
         "complete fixed original seed bytes")
    values = [item[0] for item in struct.iter_unpack("<d", raw)]
    tensor = own(owned, label, api.make(
        specification["shape"], values, "float64", False))
    observed = snapshot(api, report, case_name, label, tensor)
    need(observed["raw"] == raw and observed["common"]["dtype"] == "float64"
         and not observed["common"]["requires_grad"],
         "real seed preserves original F64 bits")
    return tensor, observed


def ad_gradient(api, report, name, label, target, owned):
    first = target.grad
    need(first is not None, "actual backward publishes the requested first-order gradient")
    own(owned, label, first)
    second = target.grad
    if second is not None:
        own(owned, label + "-second-get", second)
    need(second is first, "two live gradient getters return the same wrapper")
    result = snapshot(api, report, name, label, first)
    need(result["common"]["dtype"] == "float64"
         and not result["common"]["requires_grad"] and result["common"]["is_leaf"],
         "original first-order gradient metadata")
    return first, result


def ad_result(api, source, result):
    separate = source["storage_key"] != result["storage_key"]
    need(separate, "tracked mean result owns independent Storage")
    if api.side == "native":
        need(source["version_key"] != result["version_key"],
             "tracked mean result owns independent Version")
    common = result["common"]
    need(common["shape"] == [] and common["strides"] == []
         and common["numel"] == 1 and common["storage_offset_bytes"] == 0
         and common["dtype"] == "float64", "actual global F64 mean scalar geometry")
    need(common["requires_grad"] == source["common"]["requires_grad"]
         and common["is_leaf"] is (not source["common"]["requires_grad"]),
         "tracked result follows the actual original requires-grad edge")
    return separate


def run_ad_case(api, report, case):
    name = case["name"]
    row = dict(name=name, status="ENTERED", observed={})
    report["paired"].append(row)
    observed = row["observed"]
    owned, attempted = [], set()
    primary = None
    try:
        save(api, report)
        base, value, base_created = ad_input(api, report, case, owned)
        observed["base_created"] = base_created["common"]
        value_before = snapshot(api, report, name, "ad-input-before", value)
        observed["input_before"] = value_before["common"]
        output = own(owned, "ad-mean", api.mean_direct(value))
        output_before = snapshot(api, report, name, "ad-mean-before", output)
        observed["mean_output"] = output_before["common"]
        observed["output_storage_independent"] = ad_result(api, value_before, output_before)
        input_after = snapshot(api, report, name, "ad-input-after-forward", value)
        observed["input_after_forward"] = input_after["common"]
        observed["forward_input_unchanged"] = input_after["local"] == value_before["local"]
        need(observed["forward_input_unchanged"],
             "tracked mean preserves original input values and metadata")
        target = output
        if case.get("second_mean", False):
            target = own(owned, "outer-mean", api.mean_direct(output))
            outer = snapshot(api, report, name, "outer-mean-before", target)
            observed["outer_mean"] = outer["common"]
            observed["outer_storage_independent"] = ad_result(api, output_before, outer)
        mode = case["mode"]
        retain_output = mode in ("retained_output", "clear_retained")
        if retain_output:
            returned = output.retain_grad()
            observed["retain_grad_returns_none"] = returned is None
            need(returned is None, "real retain_grad returns None")
            observed["retained_grad_initially_none"] = output.grad is None
            need(observed["retained_grad_initially_none"],
                 "new retained output has no fabricated initial gradient")
        if mode in ("input_copy", "square_mutation_refusal"):
            replacement = own(owned, "input-copy-source", api.make(
                case["shape"], [9.0] * product(case["shape"]), "float64", False))
            returned = api.copy_into(base, replacement)
            observed["input_copy_returns_destination"] = returned is base
            need(returned is base, "original no-grad input copy returns destination")
            changed = snapshot(api, report, name, "base-after-copy", base)
            observed["base_after_copy"] = changed["common"]
            observed["input_version_delta"] = changed["common"]["version"] - base_created["common"]["version"]
            need(observed["input_version_delta"] == 1, "one actual input copy increments Version once")
        elif mode == "output_copy":
            replacement = own(owned, "output-copy-source", api.make([], [9.0], "float64", False))
            returned = api.copy_into(output, replacement)
            observed["output_copy_returns_destination"] = returned is output
            need(returned is output, "original no-grad output copy returns destination")
            changed = snapshot(api, report, name, "mean-after-output-copy", output)
            observed["mean_after_output_copy"] = changed["common"]
            observed["output_version_delta"] = changed["common"]["version"] - output_before["common"]["version"]
            need(observed["output_version_delta"] == 1, "one actual output copy increments Version once")
        elif mode == "close_intermediate":
            need(target is not output, "held intermediate mean has an actual downstream mean")
            close_one(api, report, name, "intermediate-mean-explicit-close", output, attempted)
            # Torch has no equivalent explicit public-handle release. The original
            # API close remains a no-op and its complete cleanup row states this.
            report.setdefault("lifetime_scope", []).append(dict(
                case=name, actual_native_intermediate_release=api.side == "native",
                Torch_explicit_handle_release_equivalence_claimed=False))
        seeds = case["seeds"]
        need(len(seeds) in (1, 2), "fixed one or two actual backward calls")
        observations = []
        observed["backward_calls"] = observations
        first_leaf_gradient = first_leaf_snapshot = None
        first_retained_gradient = first_retained_snapshot = None
        for ordinal, seed_spec in enumerate(seeds):
            call_row = dict(ordinal=ordinal, status="ENTERED", observed={})
            observations.append(call_row)
            call_observed = call_row["observed"]
            seed, seed_before = ad_seed(
                api, report, name, seed_spec, owned, "seed-%d" % ordinal)
            call_observed["seed_before"] = None if seed_before is None else seed_before["common"]
            call_observed["implicit_scalar_seed"] = seed is None
            retain_graph = ordinal + 1 < len(seeds)
            call_observed["retain_graph"] = retain_graph
            base_before_backward = snapshot(api, report, name, "base-before-backward-%d" % ordinal, base)
            call_observed["base_before_backward"] = base_before_backward["common"]
            refusal = mode in ("square_mutation_refusal", "seed_shape_refusal", "nongrad_refusal")
            if refusal:
                need(len(seeds) == 1, "a refusal case has one original backward attempt")
                diagnostic = dict(case=name, ordinal=ordinal, status="ENTERED")
                report.setdefault("backward_refusals", []).append(diagnostic)
                owner_before = None
                if api.side == "native":
                    owner_before = checkpoint(api, report, name, "before-backward-refusal")
                    diagnostic["complete_original_Owner_before"] = owner_before
                actual_error = None
                try:
                    returned = target.backward(seed, retain_graph=retain_graph)
                    diagnostic["unexpected_return_repr"] = repr(returned)
                except BaseException as error:
                    actual_error = error
                    diagnostic["complete_original_error"] = error_record(error)
                need(actual_error is not None, "original backend must reject this fixed backward call")
                if api.side == "native":
                    need(type(getattr(actual_error, "status", None)) is int
                         and actual_error.status != 0,
                         "real native refusal carries the original nonzero status")
                    owner_after = checkpoint(api, report, name, "after-backward-refusal")
                    diagnostic["complete_original_Owner_after"] = owner_after
                    diagnostic["whole_owner_unchanged"] = owner_before["owner"] == owner_after["owner"]
                    need(diagnostic["whole_owner_unchanged"],
                         "rejected backward preserves complete original Owner bytes and identity")
                else:
                    need(type(actual_error) is RuntimeError, "actual original Torch backward RuntimeError")
                    diagnostic["Torch_original_Owner_equivalence_claimed"] = False
                diagnostic["status"] = "EXPECTED_ORIGINAL_REFUSAL"
                call_observed["backward_refused"] = True
                call_observed["leaf_grad_remains_none"] = base.grad is None
                need(call_observed["leaf_grad_remains_none"],
                     "refused backward must not install a leaf gradient")
            else:
                returned = target.backward(seed, retain_graph=retain_graph)
                call_observed["backward_returns_none"] = returned is None
                need(returned is None, "original backward returns None")
                gradient, grad_snapshot = ad_gradient(
                    api, report, name, "leaf-gradient-%d" % ordinal, base, owned)
                call_observed["leaf_gradient"] = grad_snapshot["common"]
                call_observed["leaf_gradient_getter_reuses_live_wrapper"] = True
                need(grad_snapshot["common"]["shape"] == case["shape"],
                     "leaf pullback preserves the original base shape, including empty dimensions")
                if ordinal == 0:
                    first_leaf_gradient, first_leaf_snapshot = gradient, grad_snapshot
                if retain_output:
                    retained, retained_snapshot = ad_gradient(
                        api, report, name, "retained-mean-gradient-%d" % ordinal, output, owned)
                    call_observed["retained_mean_gradient"] = retained_snapshot["common"]
                    call_observed["retained_gradient_getter_reuses_live_wrapper"] = True
                    need(retained_snapshot["common"]["shape"] == [],
                         "retained global mean gradient keeps the scalar seed shape")
                    if ordinal == 0:
                        first_retained_gradient, first_retained_snapshot = retained, retained_snapshot
                if ordinal == 0 and mode in ("clear_leaf", "clear_retained"):
                    cleared_target = base if mode == "clear_leaf" else output
                    old_gradient = first_leaf_gradient if mode == "clear_leaf" else first_retained_gradient
                    old_snapshot = first_leaf_snapshot if mode == "clear_leaf" else first_retained_snapshot
                    cleared_target.grad = None
                    call_observed["cleared_binding_is_none"] = cleared_target.grad is None
                    need(call_observed["cleared_binding_is_none"], "original grad=None clears the selected binding")
                    held = snapshot(api, report, name, "held-gradient-after-clear", old_gradient)
                    call_observed["held_gradient_after_clear"] = held["common"]
                    call_observed["held_gradient_unchanged"] = held["local"] == old_snapshot["local"]
                    need(call_observed["held_gradient_unchanged"],
                         "clearing a binding preserves the previously obtained public gradient")
                if ordinal == 1 and mode in ("clear_leaf", "clear_retained"):
                    old_gradient = first_leaf_gradient if mode == "clear_leaf" else first_retained_gradient
                    old_snapshot = first_leaf_snapshot if mode == "clear_leaf" else first_retained_snapshot
                    current_snapshot = grad_snapshot if mode == "clear_leaf" else retained_snapshot
                    held = snapshot(api, report, name, "held-old-gradient-after-new-backward", old_gradient)
                    call_observed["old_gradient_after_new_backward"] = held["common"]
                    call_observed["old_gradient_still_unchanged"] = held["local"] == old_snapshot["local"]
                    call_observed["new_gradient_storage_independent"] = current_snapshot["storage_key"] != held["storage_key"]
                    need(call_observed["old_gradient_still_unchanged"]
                         and call_observed["new_gradient_storage_independent"],
                         "new accumulation after clear cannot overwrite the old public gradient")
            base_after_backward = snapshot(api, report, name, "base-after-backward-%d" % ordinal, base)
            call_observed["base_after_backward"] = base_after_backward["common"]
            call_observed["backward_preserves_input"] = base_after_backward["local"] == base_before_backward["local"]
            need(call_observed["backward_preserves_input"], "backward preserves actual input values and metadata")
            if seed is not None:
                seed_after = snapshot(api, report, name, "seed-after-backward-%d" % ordinal, seed)
                call_observed["seed_after"] = seed_after["common"]
                call_observed["seed_unchanged"] = seed_after["local"] == seed_before["local"]
                need(call_observed["seed_unchanged"], "backward preserves every original seed bit and its Version")
            call_row["status"] = "PASS"
            save(api, report)
        checkpoint(api, report, name, "after-complete-ad-case")
    except BaseException as error:
        primary = error
        row["status"] = "FAIL"
        report["errors"].append(dict(case=name, phase="paired-mean-AD", error=error_record(error)))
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


def run_ad_native_control(api, report, case):
    name = case["name"]
    row = dict(name=name, status="ENTERED", observed={})
    report["native_only"].append(row)
    observed = row["observed"]
    owned, attempted = [], set()
    primary = None
    try:
        save(api, report)
        need(api.side == "native", "original native-only AD transaction control")
        value = own(owned, "tracked-control-input", api.make(
            case["shape"], case["values"], "float64", True))
        commands = [(4, 8, int(value._handle))]
        if case["kind"] == "tracked_mean_bad":
            commands.append((4, 999, int(value._handle)))
        elif case["kind"] == "bad_tracked_mean":
            commands.insert(0, (4, 999, int(value._handle)))
        elif case["kind"] == "tracked_retain_two":
            output = own(owned, "tracked-control-output", api.mean_direct(value))
            seed = own(owned, "tracked-control-seed", api.make([], [5.0], "float64", False))
            commands = [(57, int(output._handle), int(seed._handle), 2)]
        else:
            need(case["kind"] == "tracked_count", "fixed exact AD control")
        observed["commands"] = [list(command) for command in commands]
        observed["expected_status"] = case["status"]
        runtime = api.runtime
        actual_error = None
        with runtime._lock:
            runtime._check_open()
            runtime._drain_locked()
            before = checkpoint(api, report, name, "before-ad-rejected-frame")
            observed["complete_original_Owner_before"] = before
            try:
                records = runtime._exchange_locked(commands)
            except BaseException as error:
                actual_error = error
                observed["complete_original_error"] = error_record(error)
            else:
                observed["unexpected_success_records_repr"] = repr(records)
                # Only actual successful create records may be adopted for cleanup.
                # A backward acknowledgement is never a new Tensor handle.
                for index, (command, record) in enumerate(zip(commands, records)):
                    if command[:2] == (4, 8):
                        own(owned, "unexpected-output-%d" % index,
                            runtime._adopt_locked(record))
            try:
                after = checkpoint(api, report, name, "after-ad-rejected-frame")
                observed["complete_original_Owner_after"] = after
            except BaseException as error:
                observed["after_checkpoint_error"] = error_record(error)
                if actual_error is not None:
                    actual_error.add_note("Original Owner checkpoint also failed: " + repr(error))
                    raise actual_error from error
                raise
        need(actual_error is not None and type(getattr(actual_error, "status", None)) is int
             and actual_error.status == case["status"], "exact original public native refusal status")
        observed["whole_owner_unchanged"] = before["owner"] == after["owner"]
        need(observed["whole_owner_unchanged"],
             "rejected AD frame preserves whole original Owner bytes and identity")
    except BaseException as error:
        primary = error
        row["status"] = "FAIL"
        report["errors"].append(dict(case=name, phase="native-AD-control", error=error_record(error)))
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
         and plan["paired_case_count"] == 71 and plan["native_only_case_count"] == 14
         and plan["empty_owner_proofs_per_native"] == 1,
         "fixed 71 paired, 14 native-only and one final original Owner proof")
    need(len(plan["cases"]) == 71 and len(plan["native_only"]) == 14
         and [case["name"] for case in plan["cases"]] == plan["expected_case_names"]
         and [case["name"] for case in plan["native_only"]] == plan["expected_native_only_names"]
         and len(set(plan["expected_case_names"] + plan["expected_native_only_names"])) == 85,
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
            (run_ad_case if case.get("ad_case", False) else run_case)(api, report, case)
        except BaseException:
            # The case has retained its complete original error and attempted every close.
            continue
    if api.side == "native":
        for case in plan["native_only"]:
            try:
                (run_ad_native_control if case.get("ad_control", False) else run_native_control)(api, report, case)
            except BaseException:
                continue
        try:
            report["empty_after_all_cases"] = api.assert_empty("f64-mean-ad-after-all-cases")
        except BaseException as error:
            report["errors"].append(dict(case=None, phase="final-original-empty-Owner",
                                         error=error_record(error)))
    else:
        report["empty_after_all_cases"] = None
        report["Torch_original_Owner_equivalence_claimed"] = False
    good = (len(report["paired"]) == 71
            and all(row["status"] == "PASS" for row in report["paired"])
            and len(report["native_only"]) == (14 if api.side == "native" else 0)
            and all(row["status"] == "PASS" for row in report["native_only"])
            and not report["errors"] and not report["progress_errors"])
    report["status"] = LOCAL_PASS if good else LOCAL_FAIL
    save(api, report)
    if not good:
        raise RuntimeError("F64 mean AD local checks failed; complete actual suite progress is retained")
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
    need(len(native_rows) == len(torch_rows) == 71, "complete actual paired population")
    comparisons = []
    for index, name in enumerate(plan["expected_case_names"]):
        left, right = native_rows[index], torch_rows[index]
        need(set(left) == set(right) == {"name", "status", "observed"}
             and left["name"] == right["name"] == name
             and left["status"] == right["status"] == "PASS",
             "complete original paired row shape and order")
        comparisons.append(dict(ordinal=index, name=name, equal=left == right,
                                complete_native=left, complete_Torch=right))
    return dict(schema="heptatorch.f64.mean-ad.strict-paired-comparison.v1",
                status=("PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES"
                        if all(row["equal"] for row in comparisons)
                        else "FAIL_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES"),
                complete_comparisons=comparisons,
                finite_infinity_signed_zero_original_bits_compared=True,
                NaN_class_only_in_comparison_original_payloads_retained_in_reports=True,
                tolerance_used=False, source_predictions_used_as_oracle=False,
                full_F64_mean_equivalence_claimed=False)
