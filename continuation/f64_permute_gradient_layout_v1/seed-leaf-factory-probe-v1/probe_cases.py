"""Actual fixed-Torch leaf/base observations; no native execution or numerical oracle.

Unchanged original run_case calls are separate uninstrumented controls. Every
additional experiment constructs fresh real tensors. No original case, adapter,
comparator, or qualification result is replaced by this diagnostic.
"""
import gc
import warnings

SCHEMA = "heptatorch.permute-version.seed-leaf-factory-probe.actual-observations.v1"
PLAN_SCHEMA = "heptatorch.permute-version.seed-leaf-factory-probe.plan.v1"


def need(condition, message):
    if not condition:
        raise ValueError("seed-leaf factory probe: " + message)


def save(api, report, primary=None):
    try:
        return api.save_progress(report)
    except BaseException as error:
        if primary is not None:
            primary.add_note("complete probe progress retention also failed: " + repr(error))
            raise primary from error
        raise


def tensor_state(suite, tensor, label, references, max_storage):
    """Read the real object; preserve original values, identities and warnings."""
    if not any(value is tensor for value in references):
        references.append(tensor)
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        base = tensor._base
        if base is not None and not any(value is base for value in references):
            references.append(base)
        storage = tensor.untyped_storage()
        size = int(storage.nbytes())
        need(0 <= size <= max_storage, "complete small actual storage extent")
        physical = bytes(storage)
        need(len(physical) == size, "complete physical storage bytes")
        logical = tensor.tolist()
        values = suite.flat_values(logical)
        row = dict(label=label, object_id=id(tensor), type_module=type(tensor).__module__,
                   type_name=type(tensor).__qualname__, shape=list(tensor.shape),
                   strides=list(tensor.stride()), dtype=str(tensor.dtype),
                   requires_grad=bool(tensor.requires_grad), is_leaf=bool(tensor.is_leaf),
                   version=int(tensor._version), storage_key=int(storage._cdata),
                   storage_data_pointer=int(storage.data_ptr()),
                   storage_bytes=size,
                   storage_offset_bytes=int(tensor.storage_offset()) * int(tensor.element_size()),
                   complete_original_tolist_repr=repr(logical),
                   logical_values=[suite.json_number(value) for value in values],
                   logical_f64_hex=suite.bits(values),
                   complete_original_physical_storage_hex=physical.hex(),
                   base_is_none=base is None, base_object_id=None if base is None else id(base))
        gradient = tensor.grad
        row["grad_is_none"] = gradient is None
        if gradient is not None:
            logical_gradient = gradient.tolist()
            grad_values = suite.flat_values(logical_gradient)
            grad_storage = gradient.untyped_storage()
            row["gradient"] = dict(object_id=id(gradient),
                shape=list(gradient.shape), strides=list(gradient.stride()),
                dtype=str(gradient.dtype), requires_grad=bool(gradient.requires_grad),
                is_leaf=bool(gradient.is_leaf), version=int(gradient._version),
                storage_key=int(grad_storage._cdata),
                storage_bytes=int(grad_storage.nbytes()),
                storage_offset_bytes=int(gradient.storage_offset()) * int(gradient.element_size()),
                logical_values=[suite.json_number(value) for value in grad_values],
                logical_f64_hex=suite.bits(grad_values),
                complete_original_tolist_repr=repr(logical_gradient))
    row["complete_warnings"] = [
        dict(category_module=item.category.__module__, category=item.category.__qualname__,
             message=str(item.message), representation=repr(item.message),
             filename=item.filename, lineno=item.lineno, source_repr=repr(item.source))
        for item in captured]
    return row, base


def graph_state(suite, tensor, label, references, plan):
    """Complete bounded traversal of actual grad_fn/next_functions; no hooks."""
    first = tensor.grad_fn
    if first is None:
        return dict(label=label, tensor_object_id=id(tensor), grad_fn_is_none=True,
                    nodes=[], complete=True, grad_fn_objects_retained_between_snapshots=False)
    queue = [first]
    objects = {id(first): first}
    nodes = []
    edge_count = 0
    while queue:
        node = queue.pop(0)
        need(len(nodes) < plan["max_graph_nodes"], "complete graph node bound")
        next_rows = list(node.next_functions)
        edge_count += len(next_rows)
        need(edge_count <= plan["max_graph_edges"], "complete graph edge bound")
        variable = getattr(node, "variable", None)
        variable_row = None
        if variable is not None:
            variable_row, unused = tensor_state(
                suite, variable, label + "/AccumulateGrad-variable", references,
                plan["max_tensor_storage_bytes"])
        edges = []
        for position, pair in enumerate(next_rows):
            need(type(pair) in (tuple, list) and len(pair) == 2,
                 "complete actual next_functions edge")
            child, input_number = pair
            need(type(input_number) is int, "actual graph input number")
            edges.append(dict(position=position, input_number=input_number,
                              target_object_id=None if child is None else id(child)))
            if child is not None and id(child) not in objects:
                need(len(objects) < plan["max_graph_nodes"], "bounded actual graph closure")
                objects[id(child)] = child
                queue.append(child)
        nodes.append(dict(object_id=id(node), type_module=type(node).__module__,
                          type_name=type(node).__qualname__, actual_name=str(node.name()),
                          complete_original_repr=repr(node), next_functions=edges,
                          variable=variable_row))
    need(len(nodes) == len(objects), "all discovered graph nodes recorded")
    return dict(label=label, tensor_object_id=id(tensor), grad_fn_is_none=False,
                root_object_id=id(first), nodes=nodes, edge_count=edge_count,
                complete=True, object_id_scope="this actual snapshot only",
                grad_fn_objects_retained_between_snapshots=False)


def capture(suite, phase, tensors, references, plan):
    rows = []
    known = set()
    for label, tensor in tensors.items():
        key = id(tensor)
        if key in known:
            continue
        known.add(key)
        row, base = tensor_state(suite, tensor, label, references,
                                 plan["max_tensor_storage_bytes"])
        row["grad_fn"] = graph_state(suite, tensor, label, references, plan)
        rows.append(row)
        depth = 0
        parent_label = label
        while base is not None and id(base) not in known:
            depth += 1
            need(depth <= plan["max_base_chain"], "complete actual base chain bound")
            known.add(id(base))
            parent_label += "/_base"
            base_row, next_base = tensor_state(suite, base, parent_label, references,
                                               plan["max_tensor_storage_bytes"])
            base_row["grad_fn"] = graph_state(suite, base, parent_label, references, plan)
            rows.append(base_row)
            base = next_base
    return dict(phase=phase,
                tensor_labels={name:id(value) for name, value in tensors.items()},
                complete_tensor_and_base_rows=rows,
                added_graph_getters_executed=True,
                no_hooks_or_retain_grad_called=True)


def run_instrumented(api, suite, case, variant, instrumentation):
    row = dict(name=variant["name"], original_name=case["name"],
               original_ordinal=variant["original_ordinal"],
               complete_variant=variant, complete_original_case=case,
               status="ENTERED", phases=[], setup=[], backward_operations=[],
               error=None, actual_Torch=True, actual_native=False,
               predicted_outcome_used=False)
    references = []
    primary = None
    tensors = {}
    save(api, row)
    try:
        shape = list(case["shape"])
        initial = [value / 2 for value in case["seed_values"]]
        if variant["factory"] == "original_reshape_leaf":
            leaf = api.make(shape, initial, "float64", requires_grad=True)
            row["factory_source"] = "complete unchanged original TorchAPI.make"
        elif variant["factory"] == "detached_leaf":
            constructed = api.make(shape, initial, "float64", requires_grad=False)
            leaf = constructed.detach().requires_grad_(True)
            references.append(constructed)
            row["factory_source"] = "original make(requires_grad=False), then actual detach().requires_grad_(True)"
            row["factory_intermediate_object_id"] = id(constructed)
        else:
            raise ValueError("unknown exact probe factory")
        references.append(leaf)
        row["setup"].append(dict(operation="factory", returned_object_id=id(leaf)))
        root = leaf.permute(tuple(case["axes"]))
        references.append(root)
        seed = leaf
        tensors = dict(leaf=leaf, root=root, seed=seed)
        need(seed is leaf, "actual explicit seed is the exact leaf object")
        row["phases"].append(capture(suite, "before-copy", tensors, references, instrumentation))
        save(api, row)
        if variant["mutation"] == "original_copy":
            replacement = api.make(shape, list(case["seed_values"]), "float64",
                                   requires_grad=False)
            references.append(replacement)
            returned = api.copy_into(leaf, replacement)
            row["setup"].append(dict(operation="complete original TorchAPI.copy_into",
                replacement_object_id=id(replacement), returned_original_destination=returned is leaf))
            need(returned is leaf, "original copy_ returns destination")
        elif variant["mutation"] == "no_copy":
            row["setup"].append(dict(operation="no_copy", copy_invoked=False))
        else:
            raise ValueError("unknown exact probe mutation")
        row["phases"].append(capture(suite, "after-copy-before-backward", tensors,
                                     references, instrumentation))
        save(api, row)
        operation = dict(label="actual-explicit-self-seed-backward",
                         retain_graph=False, explicit_seed_is_leaf=True,
                         status="ENTERED", outcome=None)
        row["backward_operations"].append(operation)
        save(api, row)
        try:
            result = root.backward(seed, retain_graph=False)
        except BaseException as error:
            operation.update(outcome="RAISED", complete_original_error=suite.error_record(error))
        else:
            operation.update(outcome="RETURNED",
                             return_type=type(result).__module__+"."+type(result).__qualname__,
                             return_repr=repr(result), returned_none=result is None)
            need(result is None, "actual public backward return")
        operation["status"] = "OUTCOME_RECORDED"
        save(api, row)
        row["phases"].append(capture(suite, "after-backward", tensors,
                                     references, instrumentation))
        row["status"] = "COMPLETE_ACTUAL_FACTORY_OBSERVATION"
    except BaseException as error:
        primary = error
        row["error"] = suite.error_record(error)
        row["status"] = "FAILED_TO_RECORD_COMPLETE_FACTORY_OBSERVATION"
    finally:
        save(api, row, primary)
        tensors.clear()
        references.clear()
    if primary is not None:
        raise primary
    return row


def run_probe(api, suite, original_plan, plan):
    need(api.side == "torch" and plan["schema"] == PLAN_SCHEMA,
         "actual fixed Torch only")
    need(plan["original_ordinals"] == [7, 13]
         and plan["complete_original_cases"] ==
             [original_plan["cases"][index] for index in (7, 13)]
         and len(original_plan["cases"]) == 16
         and len(plan["instrumented_cases"]) == 8
         and [row["name"] for row in plan["instrumented_cases"]] ==
             plan["instrumented_case_names"],
         "complete original cases and closed independent eight-variant plan")
    report = dict(schema=SCHEMA, status="ENTERED", backend="torch",
        complete_probe_plan=plan, complete_original_plan=original_plan,
        baseline_cases=[], instrumented_cases=[], errors=[],
        actual_Torch=True, actual_native=False, numerical_qualification=False,
        original_16_suite_modified=False, original_54_suite_modified=False,
        original_adapters_modified=False, original_comparator_modified=False,
        no_predicted_outcome_used=True, factory_defect_or_HIA_defect_determined=False)
    save(api, report)
    for ordinal in (7, 13):
        case = original_plan["cases"][ordinal]
        directory = api.output/"original-baselines"/("%02d"%ordinal)
        directory.mkdir(parents=True, exist_ok=False)
        original_api = type(api)(api.base, directory, api.torch)
        baseline = dict(schema=suite.SCHEMA, status="ENTERED", backend="torch",
                        cases=[], errors=[], selected_original_ordinal=ordinal,
                        original_run_case_unchanged=True, added_graph_getters=False)
        entry = dict(original_ordinal=ordinal, name=case["name"])
        try:
            value = suite.run_case(original_api, baseline, case)
            need(value["status"] == "ACTUAL_OUTCOMES_RECORDED"
                 and baseline["cases"] == [value], "whole unchanged original case observed")
            baseline["status"] = "COMPLETE_UNCHANGED_ORIGINAL_CASE_OBSERVATION"
        except BaseException as error:
            baseline["status"] = "FAILED_UNCHANGED_ORIGINAL_CASE_OBSERVATION"
            baseline["complete_error"] = suite.error_record(error)
            report["errors"].append(dict(stage="original-baseline", ordinal=ordinal,
                                         error=baseline["complete_error"]))
        original_api.save_progress(baseline)
        entry["complete_report"] = baseline
        entry["complete_report_file"] = api.base.write(directory/"complete-baseline.json", baseline)
        entry["complete_progress_file"] = api.base.whole(directory/"suite-progress.json")[1]
        report["baseline_cases"].append(entry)
        save(api, report)
        gc.collect()
    for variant in plan["instrumented_cases"]:
        directory = api.output/"instrumented"/variant["name"]
        directory.mkdir(parents=True, exist_ok=False)
        experiment_api = type(api)(api.base, directory, api.torch)
        case = original_plan["cases"][variant["original_ordinal"]]
        entry = dict(name=variant["name"])
        try:
            value = run_instrumented(experiment_api, suite, case, variant,
                                     plan["instrumentation"])
            entry["complete_report"] = value
            entry["complete_report_file"] = api.base.write(directory/"complete-case.json", value)
            entry["complete_progress_file"] = api.base.whole(directory/"suite-progress.json")[1]
        except BaseException as error:
            entry.update(status="FAILED_TO_RECORD_COMPLETE_FACTORY_OBSERVATION",
                         complete_error=suite.error_record(error),
                         complete_progress_path=str(directory/"suite-progress.json"))
            report["errors"].append(dict(stage="instrumented", name=variant["name"],
                                         error=entry["complete_error"]))
        report["instrumented_cases"].append(entry)
        save(api, report)
        gc.collect()
    report["actual_baseline_case_count"] = len(report["baseline_cases"])
    report["actual_instrumented_case_count"] = len(report["instrumented_cases"])
    report["actual_backward_call_count"] = (
        sum(len(row["complete_report"]["cases"][0]["backward_operations"])
            for row in report["baseline_cases"] if row["complete_report"].get("cases"))
        + sum(len(row.get("complete_report", {}).get("backward_operations", []))
              for row in report["instrumented_cases"]))
    report["status"] = ("FAIL_COMPLETE_FIXED_TORCH_FACTORY_OBSERVATIONS" if report["errors"]
                        else "PASS_COMPLETE_FIXED_TORCH_FACTORY_OBSERVATIONS_ONLY")
    save(api, report)
    if report["errors"]:
        raise RuntimeError("complete factory observations failed; original progress retained")
    need(report["actual_baseline_case_count"] == 2
         and report["actual_instrumented_case_count"] == 8
         and report["actual_backward_call_count"] == 10,
         "exact actual diagnostic population")
    return report
