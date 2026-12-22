"""Actual F64 permute/clone seed-alias observations for an independent sibling gate.

This module calls real Tensor APIs only. It never modifies the original 54-case
plan, comparator, or report. Mathematical snapshot predictions are diagnostic
annotations; the fixed actual Torch outcome remains the reference observation.
A completed observation report is not a numerical or native qualification.
"""
import gc
import math
import struct
import traceback


SCHEMA = "heptatorch.f64.permute-version.seed-alias-pressure.actual-observations.v1"
PLAN_SCHEMA = "heptatorch.f64.permute-version.seed-alias-pressure-plan.v1"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def error_record(error):
    result = dict(module=type(error).__module__, type=type(error).__qualname__,
                  message=str(error), representation=repr(error),
                  traceback="".join(traceback.format_exception(
                      type(error), error, error.__traceback__)),
                  notes=list(getattr(error, "__notes__", ())))
    if hasattr(error, "status"):
        result["original_native_status"] = int(error.status)
    if hasattr(error, "opcodes"):
        result["original_native_opcodes"] = list(error.opcodes)
    return result


def product(shape):
    result = 1
    for value in shape:
        need(type(value) is int and value >= 0, "nonnegative concrete shape")
        result *= value
    return result


def flat_values(value):
    if type(value) is list:
        result = []
        for part in value:
            result.extend(flat_values(part))
        return result
    need(type(value) in (float, int), "actual numeric Tensor.tolist scalar")
    return [float(value)]


def json_number(value):
    if math.isnan(value):
        return {"floating_class": "nan"}
    if math.isinf(value):
        return {"floating_class": "positive_infinity" if value > 0 else "negative_infinity"}
    return value


def bits(values):
    return b"".join(struct.pack("<d", value) for value in values).hex()


def save(api, report, primary=None):
    # The supplied original API performs actual atomic file I/O and readback.
    try:
        api.save_progress(report)
    except BaseException as retention_error:
        report.setdefault("progress_errors", []).append(error_record(retention_error))
        if primary is not None:
            primary.add_note("Complete progress retention failed: " + repr(retention_error))
            raise primary from retention_error
        raise


def snapshot(api, report, row, label, tensor):
    observation = dict(label=label, status="ENTERED")
    row["snapshots"].append(observation)
    save(api, report)
    primary = None
    try:
        observation["shape"] = list(tensor.shape)
        observation["strides"] = list(tensor.stride())
        observation["dtype"] = str(tensor.dtype)
        observation["requires_grad"] = bool(tensor.requires_grad)
        observation["is_leaf"] = bool(tensor.is_leaf)
        observation["version"] = int(tensor._version)
        logical = tensor.tolist()
        observation["complete_original_tolist_repr"] = repr(logical)
        values = flat_values(logical)
        observation["logical_values"] = [json_number(value) for value in values]
        observation["logical_f64_hex"] = bits(values)
        if api.side == "native":
            metadata = tensor.metadata()
            observation["complete_original_metadata"] = dict(
                shape=list(metadata.shape), strides=list(metadata.strides),
                numel=int(metadata.numel), dtype=str(metadata.dtype),
                requires_grad=bool(metadata.requires_grad),
                is_leaf=bool(metadata.is_leaf),
                incarnation=int(metadata.incarnation),
                storage_id=int(metadata.storage_id),
                version_id=int(metadata.version_id), version=int(metadata.version),
                storage_offset_bytes=int(metadata.storage_offset_bytes),
                storage_bytes=int(metadata.storage_bytes))
            raw = tensor.to_bytes()
            observation["complete_original_to_bytes_hex"] = raw.hex()
            observation["storage_key"] = int(metadata.storage_id)
            observation["storage_offset_bytes"] = int(metadata.storage_offset_bytes)
            observation["storage_bytes"] = int(metadata.storage_bytes)
            observation["version_counter_identity"] = int(metadata.version_id)
            observation["physical_storage_bytes_source"] = (
                "whole original Owner CAS captured around the actual backward request")
            need(type(raw) is bytes and raw.hex() == observation["logical_f64_hex"],
                 "actual native logical bytes equal actual tolist F64 bytes")
            need(list(metadata.shape) == observation["shape"]
                 and list(metadata.strides) == observation["strides"]
                 and int(metadata.version) == observation["version"],
                 "actual public metadata reads agree")
        else:
            storage = tensor.untyped_storage()
            byte_count = int(storage.nbytes())
            observation["storage_key"] = int(storage._cdata)
            observation["storage_data_pointer"] = int(storage.data_ptr())
            observation["storage_offset_bytes"] = int(tensor.storage_offset()) * 8
            observation["storage_bytes"] = byte_count
            observation["version_counter_identity"] = None
            observation["version_counter_identity_publicly_observable"] = False
            need(0 <= byte_count <= 65536, "small complete actual CPU storage observation")
            physical = bytes(storage)
            observation["complete_original_physical_storage_hex"] = physical.hex()
            need(len(physical) == byte_count, "complete actual Torch CPU storage bytes")
        need(observation["dtype"].split(".")[-1] == "float64",
             "actual F64 tensor throughout this sibling suite")
        need(len(values) == product(observation["shape"]),
             "complete actual logical Tensor values")
        need(all(math.isfinite(value) for value in values),
             "fixed finite seed suite records nonfinite values before refusing them")
        observation["status"] = "OBSERVED"
        return observation
    except BaseException as error:
        primary = error
        observation["status"] = "OBSERVATION_FAILED"
        observation["error"] = error_record(error)
        raise
    finally:
        save(api, report, primary)


def relation(row, label, left, right):
    result = dict(label=label, left=left["label"], right=right["label"],
                  same_storage=left["storage_key"] == right["storage_key"],
                  same_storage_offset=left["storage_offset_bytes"] == right["storage_offset_bytes"],
                  same_shape=left["shape"] == right["shape"],
                  same_strides=left["strides"] == right["strides"],
                  same_logical_bits=left["logical_f64_hex"] == right["logical_f64_hex"],
                  version_values=[left["version"], right["version"]])
    lv, rv = left["version_counter_identity"], right["version_counter_identity"]
    result["same_version_counter"] = (lv == rv) if lv is not None and rv is not None else None
    row["relations"].append(result)
    return result


def backward_observation(api, report, row, label, root, seed, retain_graph):
    operation = dict(label=label, operation="actual Tensor.backward",
                     retain_graph=retain_graph, explicit_seed=True,
                     status="ENTERED", outcome=None,
                     source_prediction_used_as_verdict=False)
    row["backward_operations"].append(operation)
    save(api, report)
    operation["owner_before"] = api.checkpoint(row["name"] + "/" + label + "/before")
    save(api, report)
    caught = None
    try:
        returned = root.backward(seed, retain_graph=retain_graph)
        operation["return_type"] = type(returned).__module__ + "." + type(returned).__qualname__
        operation["return_repr"] = repr(returned)
        operation["outcome"] = "RETURNED"
        need(returned is None, "actual public backward returns None")
    except BaseException as error:
        caught = error
        operation["outcome"] = "RAISED"
        operation["complete_original_error"] = error_record(error)
    try:
        # No Tensor metadata query or wrapper destruction occurs between the
        # actual 57 request and this complete original Owner observation.
        operation["owner_after"] = api.checkpoint(row["name"] + "/" + label + "/after")
        if caught is not None and api.side == "native":
            operation["actual_original_native_57_refusal"] = (
                type(caught).__name__ == "NativeError"
                and tuple(getattr(caught, "opcodes", ())) == (57,)
                and int(getattr(caught, "status", 0)) != 0)
            need(operation["actual_original_native_57_refusal"],
                 "native raised outcome must be an actual complete public57 refusal")
            before = operation["owner_before"]["owner"]
            after = operation["owner_after"]["owner"]
            operation["complete_failed_request_Owner_unchanged"] = before == after
            need(before == after, "failed actual57 preserves pointer, length, live and whole Owner bytes")
        if caught is not None and api.side == "torch":
            need(isinstance(caught, RuntimeError),
                 "unexpected non-RuntimeError is an observation infrastructure failure")
        operation["status"] = "OUTCOME_RECORDED"
        save(api, report, caught)
    except BaseException as followup:
        operation["status"] = "OBSERVATION_FAILED"
        operation["observation_error"] = error_record(followup)
        save(api, report, caught if caught is not None else followup)
        if caught is not None:
            caught.add_note("Additional observation failure: " + repr(followup))
            raise caught
        raise
    caught = None
    return operation


def run_case(api, report, case):
    row = dict(name=case["name"], status="ENTERED", snapshots=[], relations=[],
               setup=[], backward_operations=[], gradient_queries=[], cleanup=[],
               complete_case_plan=case, error=None,
               native_numeric_qualification=False,
               source_prediction_used_as_verdict=False)
    report["cases"].append(row)
    save(api, report)
    owned = []
    by_id = {}
    closed = set()
    fatal = None

    def own(label, value):
        need(value is not None, "actual Tensor creation returned a Tensor")
        key = id(value)
        if key in by_id:
            by_id[key]["labels"].append(label)
        else:
            entry = dict(value=value, labels=[label])
            by_id[key] = entry
            owned.append(entry)
        return value

    def create(label, shape, values, requires_grad=False):
        entry = dict(operation="api.make", label=label, shape=list(shape),
                     values=list(values), dtype="float64",
                     requires_grad=requires_grad, status="ENTERED")
        row["setup"].append(entry)
        save(api, report)
        result = own(label, api.make(list(shape), list(values), "float64",
                                     requires_grad=requires_grad))
        entry["status"] = "RETURNED"
        report["actual_fixed_Torch_execution"] = api.side == "torch"
        report["actual_native_Tensor_execution"] = api.side == "native"
        save(api, report)
        return result

    def mutate(label, destination, shape, values):
        replacement = create(label + "/replacement", shape, values, False)
        entry = dict(operation="api.copy_into", label=label, status="ENTERED")
        row["setup"].append(entry)
        save(api, report)
        result = api.copy_into(destination, replacement)
        entry["returned_original_destination"] = result is destination
        need(result is destination, "actual copy_ returns destination")
        entry["status"] = "RETURNED"
        save(api, report)

    def observe_gradient(label, target):
        query = dict(label=label, status="ENTERED")
        row["gradient_queries"].append(query)
        save(api, report)
        gradient = target.grad
        query["returned_none"] = gradient is None
        if gradient is None:
            query["status"] = "OBSERVED"
            save(api, report)
            return None, None
        gradient = own(label, gradient)
        observed = snapshot(api, report, row, label, gradient)
        query["snapshot_label"] = observed["label"]
        query["status"] = "OBSERVED"
        save(api, report)
        return gradient, observed

    def close_one(entry, phase):
        value, labels = entry["value"], list(entry["labels"])
        if id(value) in closed:
            return
        action = dict(phase=phase, tensor_labels=labels, status="ENTERED",
                      explicit_native_release=api.side == "native",
                      Torch_close_equivalence_claimed=False)
        row["cleanup"].append(action)
        save(api, report)
        primary = None
        try:
            returned = api.close(value)
            action["returned_none"] = returned is None
            need(returned is None, "original API close return")
            closed.add(id(value))
            action["status"] = "RETURNED"
        except BaseException as error:
            primary = error
            action["status"] = "FAILED"
            action["error"] = error_record(error)
            raise
        finally:
            save(api, report, primary)

    try:
        shape, axes = list(case["shape"]), list(case["axes"])
        need(len(axes) == len(shape) and sorted(axes) == list(range(len(shape))),
             "complete concrete permutation")
        mode = case["seed_mode"]
        xvalues = ([value / 2 for value in case["seed_values"]]
                   if mode == "self" and case.get("mutate_seed")
                   else list(case["seed_values"]) if mode == "self"
                   else [float(8 + index) for index in range(product(shape))])
        x = create("leaf", shape, xvalues, True)
        parent = x
        if case.get("clone_parent"):
            row["setup"].append(dict(operation="Tensor.clone", label="clone-parent", status="ENTERED"))
            save(api, report)
            parent = own("clone-parent", x.clone())
            row["setup"][-1]["status"] = "RETURNED"
        row["setup"].append(dict(operation="Tensor.permute", label="root", axes=axes, status="ENTERED"))
        save(api, report)
        root = own("root", parent.permute(tuple(axes)))
        row["setup"][-1]["status"] = "RETURNED"
        root_before = snapshot(api, report, row, "root-before", root)
        need(root_before["shape"] == case["output_shape"], "actual root output shape")
        if case.get("retain_root"):
            row["setup"].append(dict(operation="Tensor.retain_grad", label="root", status="ENTERED"))
            save(api, report)
            need(root.retain_grad() is None, "actual root retain_grad")
            row["setup"][-1]["status"] = "RETURNED"

        seed_base = None
        if mode == "self":
            seed = seed_base = x
        elif mode == "prior_leaf_gradient":
            prime = create("prime-seed", shape, case["seed_values"], False)
            priming = backward_observation(api, report, row, "prime-leaf", x, prime, True)
            need(priming["outcome"] == "RETURNED", "actual priming leaf backward must complete")
            seed, prior = observe_gradient("prior-leaf-grad", x)
            need(seed is not None, "priming produced an actual existing leaf gradient")
            seed_base = seed
            row["existing_leaf_gradient_before_target"] = prior
        elif mode in ("direct", "inverse_view", "saved_square"):
            base_shape = shape if mode == "inverse_view" else case["output_shape"]
            initial = [value / 2 for value in case["seed_values"]] if case.get("mutate_seed") else case["seed_values"]
            seed_base = create("seed-base", base_shape, initial, bool(case.get("seed_requires_grad", False)))
            if mode == "inverse_view":
                row["setup"].append(dict(operation="Tensor.permute", label="seed-view", axes=axes, status="ENTERED"))
                save(api, report)
                seed = own("seed-view", seed_base.permute(tuple(axes)))
                row["setup"][-1]["status"] = "RETURNED"
            elif mode == "saved_square":
                row["setup"].append(dict(operation="Tensor.square", label="seed-square", status="ENTERED"))
                save(api, report)
                seed = own("seed-square", seed_base.square())
                row["setup"][-1]["status"] = "RETURNED"
            else:
                seed = seed_base
        else:
            raise ValueError("unknown fixed seed mode")

        if case.get("bind_seed_gradient"):
            one = create("seed-binding-gradient", list(seed_base.shape),
                         [1.0] * product(list(seed_base.shape)), False)
            binding = backward_observation(api, report, row, "bind-seed-gradient", seed_base, one, True)
            need(binding["outcome"] == "RETURNED", "actual seed leaf gradient binding")
            bound_seed_gradient, bound_seed_before = observe_gradient("seed-own-grad-before", seed_base)
            need(bound_seed_gradient is not None, "seed has a complete existing gradient binding")
            row["seed_gradient_binding_before_target"] = bound_seed_before

        if case.get("mutate_seed"):
            mutate("mutate-seed-base", seed_base, list(seed_base.shape), case["seed_values"])
        if case.get("mutate_seed_parent_after_forward"):
            mutate("mutate-saved-seed-parent", seed_base, list(seed_base.shape),
                   [value + 1 for value in case["seed_values"]])

        before = snapshot(api, report, row, "seed-before-target", seed)
        leaf_before = snapshot(api, report, row, "leaf-before-target", x)
        need(before["shape"] == case["output_shape"], "actual explicit seed shape")
        need(before["logical_f64_hex"] == bits([float(value) for value in case["expected_seed_logical_values"]]),
             "actual seed logical values match fixed construction")
        if case.get("mutate_seed"):
            need(before["version"] > 0, "actual shared seed Version has been bumped")
        relation(row, "seed-versus-leaf-before", before, leaf_before)
        if seed_base is not seed:
            base_before = snapshot(api, report, row, "seed-base-before-target", seed_base)
            relation(row, "seed-versus-base-before", before, base_before)
        if "existing_leaf_gradient_before_target" in row:
            relation(row, "existing-grad-is-seed", row["existing_leaf_gradient_before_target"], before)
        save(api, report)

        count = 2 if case.get("repeat_backward") else 1
        held_leaf_gradient = held_root_gradient = None
        for index in range(count):
            label = "target-backward-" + str(index + 1)
            operation = backward_observation(api, report, row, label, root, seed, index + 1 < count)
            seed_after = snapshot(api, report, row, "seed-after-" + str(index + 1), seed)
            leaf_after = snapshot(api, report, row, "leaf-after-" + str(index + 1), x)
            held_leaf_gradient, gradient = observe_gradient("leaf-grad-after-" + str(index + 1), x)
            if gradient is not None:
                relation(row, "leaf-grad-versus-seed-" + str(index + 1), gradient, seed_after)
                if index == 0:
                    prediction = [float(value) for value in case["immutable_mathematical_existing_plus_pullback"]]
                    operation["immutable_snapshot_prediction_f64_hex"] = bits(prediction)
                    operation["observed_leaf_grad_matches_immutable_snapshot_prediction"] = (
                        gradient["logical_f64_hex"] == bits(prediction))
                    operation["prediction_is_not_an_allowed_reference_outcome"] = True
            relation(row, "seed-versus-leaf-after-" + str(index + 1), seed_after, leaf_after)
            if case.get("retain_root"):
                held_root_gradient, root_gradient = observe_gradient("root-grad-after-" + str(index + 1), root)
                if root_gradient is not None:
                    relation(row, "root-grad-versus-seed-" + str(index + 1), root_gradient, seed_after)
            if operation["outcome"] == "RAISED":
                # Preserve the actual refusal and stop this dependent repeat.
                operation["dependent_repeat_skipped"] = index + 1 < count
                break

        if case.get("bind_seed_gradient"):
            unused, bound_seed_after = observe_gradient("seed-own-grad-after", seed_base)
            row["seed_gradient_binding_after_target"] = bound_seed_after
            if bound_seed_after is not None:
                old = row["seed_gradient_binding_before_target"]
                row["existing_seed_gradient_value_and_storage_unchanged"] = (
                    old["logical_f64_hex"] == bound_seed_after["logical_f64_hex"]
                    and old["storage_key"] == bound_seed_after["storage_key"]
                    and old["version"] == bound_seed_after["version"])
        if case.get("probe_seed_own_backward"):
            one = create("saved-seed-probe-gradient", list(seed.shape),
                         [1.0] * product(list(seed.shape)), False)
            probe = backward_observation(api, report, row, "seed-own-saved-backward", seed, one, False)
            row["actual_saved_seed_probe_outcome"] = probe["outcome"]
            observe_gradient("saved-seed-parent-grad-after-probe", seed_base)
            if held_leaf_gradient is not None:
                snapshot(api, report, row, "leaf-grad-after-saved-probe", held_leaf_gradient)
        if case.get("close_seed_after_backward"):
            close_one(by_id[id(seed)], "explicit-seed-close-before-gradient-read")
            if held_leaf_gradient is not None:
                snapshot(api, report, row, "leaf-grad-survives-seed-close", held_leaf_gradient)
            if held_root_gradient is not None:
                snapshot(api, report, row, "root-grad-survives-seed-close", held_root_gradient)
        row["status"] = "ACTUAL_OUTCOMES_RECORDED"
    except BaseException as error:
        fatal = error
        row["error"] = error_record(error)
        row["status"] = "OBSERVATION_FAILED"
    finally:
        for entry in reversed(owned):
            try:
                close_one(entry, "final-cleanup")
            except BaseException as cleanup_error:
                row.setdefault("cleanup_errors", []).append(error_record(cleanup_error))
                if fatal is None:
                    fatal = cleanup_error
                    row["error"] = error_record(cleanup_error)
                else:
                    fatal.add_note("Additional complete cleanup error: " + repr(cleanup_error))
                row["status"] = "OBSERVATION_FAILED"
        try:
            if api.side == "native":
                row["empty_after_case"] = api.assert_empty("seed-alias-pressure/" + case["name"] + "/empty")
            else:
                row["empty_after_case"] = dict(
                    native_Owner_predicate_executed=False,
                    Torch_close_equivalence_claimed=False,
                    api_close_is_noop=True,
                    wrapper_release_phase="after case return and gc.collect; not a Torch Owner proof")
        except BaseException as cleanup_error:
            row.setdefault("cleanup_errors", []).append(error_record(cleanup_error))
            if fatal is None:
                fatal = cleanup_error
                row["error"] = error_record(cleanup_error)
            else:
                fatal.add_note("Original empty Owner check failed: " + repr(cleanup_error))
            row["status"] = "OBSERVATION_FAILED"
        if fatal is not None:
            row["complete_final_primary_error"] = error_record(fatal)
        save(api, report, fatal)
        # No native Tensor finalizer is used as a substitute for explicit close.
        by_id.clear()
        owned.clear()
    return row


def run_suite(api, plan):
    need(api.side in ("native", "torch"), "actual native or actual fixed Torch API")
    need(plan["schema"] == PLAN_SCHEMA
         and plan["original_54_cases_and_comparator_modified"] is False
         and plan["numerical_snapshot_prediction_is_not_an_allowed_Torch_outcome"] is True,
         "independent observation plan preserves the frozen original comparison")
    names = [case["name"] for case in plan["cases"]]
    need(len(names) == 16 and len(set(names)) == 16
         and names == plan["expected_case_names"]
         and plan["expected_native_empty_owner_proofs"] == 16,
         "complete fixed sibling population")
    report = dict(schema=SCHEMA, status="ENTERED", backend=api.side,
                  complete_case_plan=plan, cases=[], errors=[],
                  Tensor_methods_simulated=False,
                  actual_fixed_Torch_execution=False,
                  actual_native_Tensor_execution=False,
                  original_54_cases_and_comparator_modified=False,
                  native_numeric_qualification=False,
                  full_PyTorch_qualification=False,
                  strict_cross_backend_comparison_performed=False,
                  numerical_snapshot_prediction_used_as_verdict=False,
                  actual_backend_identity_admission="performed by the original external caller",
                  actual_fixed_Torch_source_commit=plan["actual_fixed_Torch_source_commit"],
                  observation_scope="real operation outcomes, raw values, Storage, Version, exceptions and lifecycle")
    save(api, report)
    for case in plan["cases"]:
        row = run_case(api, report, case)
        if row["status"] != "ACTUAL_OUTCOMES_RECORDED":
            report["errors"].append(dict(name=row["name"], error=row.get("complete_final_primary_error", row["error"])))
        gc.collect()
        save(api, report)
    report["actual_backward_call_count"] = sum(len(row["backward_operations"]) for row in report["cases"])
    report["actual_backward_raised_count"] = sum(
        operation["outcome"] == "RAISED"
        for row in report["cases"] for operation in row["backward_operations"])
    report["complete_population_recorded"] = [row["name"] for row in report["cases"]] == names
    report["status"] = ("FAILED_TO_RECORD_COMPLETE_ACTUAL_OBSERVATIONS" if report["errors"]
                        else "COMPLETE_ACTUAL_VERSION_SEED_ALIAS_OBSERVATIONS")
    save(api, report)
    if report["errors"]:
        raise RuntimeError("one or more actual seed/alias observations failed; complete progress retained")
    return report
