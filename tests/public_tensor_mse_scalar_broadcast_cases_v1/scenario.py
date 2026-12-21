"""Independent fixed scalar-Tensor broadcast observations.

All arithmetic is performed by the supplied actual native Runtime or fixed
Torch backend. This module contains inputs and control flow, never an oracle.
The old 19/135/126/21 and shared-mean populations remain separate.
"""
import hashlib
import json
import traceback
import warnings

SCHEMA = "heptatorch.f64-mse.scalar-broadcast.independent-population.v1"
FIXED_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
POPULATION_CANONICAL_SHA256 = "58971f70cec67fa644caa01c66c8487bbd555a32737938f85a392f1843a386ef"
CASE_IDS = ["same-shape-scalar-none","same-shape-scalar-mean","same-shape-scalar-sum","rank1-n3-scalar-input-none","rank1-n3-scalar-input-mean","rank1-n3-scalar-input-sum","rank1-n3-scalar-target-none","rank1-n3-scalar-target-mean","rank1-n3-scalar-target-sum","rank2-n5-scalar-input-none","rank2-n5-scalar-input-mean","rank2-n5-scalar-input-sum","rank2-n5-scalar-target-none","rank2-n5-scalar-target-mean","rank2-n5-scalar-target-sum","rank3-n17-scalar-input-none","rank3-n17-scalar-input-mean","rank3-n17-scalar-input-sum","rank3-n17-scalar-target-none","rank3-n17-scalar-target-mean","rank3-n17-scalar-target-sum","rank4-n33-scalar-input-none","rank4-n33-scalar-input-mean","rank4-n33-scalar-input-sum","rank4-n33-scalar-target-none","rank4-n33-scalar-target-mean","rank4-n33-scalar-target-sum","true-scalar-to-singleton-negative-zero-input-none","true-scalar-to-singleton-negative-zero-input-mean","true-scalar-to-singleton-negative-zero-input-sum","true-scalar-to-singleton-negative-zero-target-none","true-scalar-to-singleton-negative-zero-target-mean","true-scalar-to-singleton-negative-zero-target-sum","empty-rank1-scalar-input-none","empty-rank2-scalar-target-none","empty-rank3-scalar-input-mean","empty-rank4-scalar-target-mean","empty-rank2-scalar-input-sum","empty-rank4-scalar-target-sum","nonfinite-scalar-input-none","nonfinite-scalar-target-mean","nonfinite-scalar-input-sum","two-independent-graphs-shared-input-none","two-independent-graphs-shared-target-sum","cloned-nonleaf-both-parents-input-mean","cloned-nonleaf-both-parents-target-none","scalar-view-shared-storage-input-none","scalar-view-shared-storage-target-sum","saved-untracked-vector-target-after-broadcast","saved-untracked-vector-input-scalar-target","saved-empty-target-version-after-broadcast","untracked-inference-scalar-target-none","same-object-scalar-original-mean","only-input-scalar-tracked-none","only-target-scalar-tracked-none","only-input-scalar-tracked-mean","only-target-scalar-tracked-mean","only-input-scalar-tracked-sum","only-target-scalar-tracked-sum","untracked-scalar-input-tracked-peer-none","tracked-peer-untracked-scalar-target-sum"]
COUNTS = {"cases":61,"comparisons":122,"MSE_calls_per_cold":63,"backward_calls_per_cold":62,"Saved_refusals_per_cold":3,"mutation_calls_per_cold":3,"accumulation_cases":2}
SAVED_ORDINALS = (48, 49, 50)
ACCUMULATION_ORDINALS = (42, 43)
SUCCESS = {
    "observe_forward_and_backward": "OBSERVED_FORWARD_AND_BACKWARD",
    "observe_saved_version_error": "OBSERVED_SAVED_VERSION_ERROR",
    "observe_forward_no_backward": "OBSERVED_FORWARD_ONLY",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def error_record(error):
    return dict(type_module=type(error).__module__, type_name=type(error).__qualname__,
        message=str(error), repr=repr(error), notes=list(getattr(error, "__notes__", [])),
        complete_traceback="".join(traceback.format_exception(
            type(error), error, error.__traceback__)))


def check_population(population):
    raw = json.dumps(population, sort_keys=True, separators=(",", ":"),
                     ensure_ascii=True).encode("ascii")
    need(hashlib.sha256(raw).hexdigest() == POPULATION_CANONICAL_SHA256,
         "entire independent scalar population and exact binary64 word lexemes")
    need(population["schema"] == SCHEMA and population["fixed_Torch_git_commit"] == FIXED_GIT
         and population["case_count"] == COUNTS["cases"]
         and len(population["cases"]) == COUNTS["cases"]
         and [c["ordinal"] for c in population["cases"]] == list(range(COUNTS["cases"]))
         and [c["id"] for c in population["cases"]] == CASE_IDS
         and population["actual_reference_results_included"] is False
         and population["actual_native_results_included"] is False,
         "all fixed cases in their original order; no predicted results")
    return population["cases"]


def semantic_snapshot(value):
    if value is None:
        return None
    return {k: v for k, v in value.items()
            if k not in ("complete_native_metadata", "complete_native_wire")}


def source_snapshot_without_frame(value):
    return {k: v for k, v in value.items() if k != "complete_native_wire"}


def expected_size_warning(input_shape, target_shape):
    if input_shape == target_shape:
        return []
    def size(shape):
        return "torch.Size([" + ", ".join(str(n) for n in shape) + "])"
    return [dict(category_module="builtins", category_name="UserWarning",
        message="Using a target size (" + size(target_shape)
        + ") that is different to the input size (" + size(input_shape)
        + "). This will likely lead to incorrect results due to broadcasting. "
        + "Please ensure they have the same size.")]


def warning_projection(records):
    return [{k: row[k] for k in ("category_module", "category_name", "message")}
            for row in records]


def _warning_record(record):
    return dict(category_module=record.category.__module__,
        category_name=record.category.__qualname__, message=str(record.message),
        filename=record.filename, lineno=record.lineno, line=record.line,
        source_repr=repr(record.source))


def _mse_with_warnings(backend, case, row, left, right):
    # Only this declared forward call captures warnings. All unexpected records
    # remain in the report and fail the exact count/category/message check.
    caught = []
    row["complete_forward_warnings"] = []
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            result = backend.mse(left, right, case["reduction"], case["public_entry"], row)
    finally:
        row["complete_forward_warnings"] = [_warning_record(w) for w in caught]
    need(warning_projection(row["complete_forward_warnings"]) ==
         expected_size_warning(case["input"]["shape"], case["target"]["shape"]),
         "exact fixed-Torch size warning only; no custody stderr relaxation")
    return result


def _snap_pair(backend, row, key, left, right):
    row[key] = {}
    row[key]["input"] = backend.observe(left)
    row[key]["target"] = backend.observe(right)


def _prepare_pair(backend, case, row, progress):
    graph = case.get("parent_graph")
    progress["phase"] = "BEFORE_INPUT_CONSTRUCTION"
    if graph == "scalar_view_alias":
        side = case["scalar_side"]
        scalar = backend.tensor(case[side])
        other = backend.view(scalar, [1])
        left, right = (scalar, other) if side == "input" else (other, scalar)
        leaves = {"scalar": scalar}
    else:
        left = backend.tensor(case["input"])
        progress["phase"] = "BEFORE_TARGET_CONSTRUCTION"
        right = left if graph == "same_tensor" else backend.tensor(case["target"])
        leaves = {"input": left, "target": right}
        if graph == "clone_both":
            progress["phase"] = "BEFORE_CLONE_INPUT"
            left = backend.clone(left)
            progress["phase"] = "BEFORE_CLONE_TARGET"
            right = backend.clone(right)
        else:
            need(graph in (None, "same_tensor"), "only the explicit original graph constructions")
    row["input_is_target"] = left is right
    row["same_storage_observed"] = backend.same_storage(left, right)
    need(row["input_is_target"] is (graph == "same_tensor")
         and row["same_storage_observed"] is (graph in ("same_tensor", "scalar_view_alias")),
         "actual object/Storage alias relationship")
    row["complete_parent_leaves_before"] = {}
    for role, value in leaves.items():
        row["complete_parent_leaves_before"][role] = backend.observe(value)
    if case.get("retain_operand_grads"):
        progress["phase"] = "BEFORE_RETAIN_OPERANDS"
        left.retain_grad()
        if right is not left:
            right.retain_grad()
    return left, right, leaves


def _round(backend, case, row, progress, left, right, leaves, seed_spec):
    progress["phase"] = "BEFORE_OPERAND_SNAPSHOTS"
    _snap_pair(backend, row, "complete_before", left, right)
    progress["phase"] = "BEFORE_MSE"
    output = _mse_with_warnings(backend, case, row, left, right)
    progress["phase"] = "MSE_RETURNED_BEFORE_OUTPUT_SNAPSHOT"
    row["forward"] = backend.observe(output)
    _snap_pair(backend, row, "complete_after", left, right)
    for role in ("input", "target"):
        need(source_snapshot_without_frame(row["complete_before"][role]) ==
             source_snapshot_without_frame(row["complete_after"][role]),
             "forward preserves all operand bytes, layout and Version")
    shape = (case["target"]["shape"] if not case["input"]["shape"]
             else case["input"]["shape"])
    need(row["forward"]["shape"] == (shape if case["reduction"] == "none" else [])
         and row["forward"]["dtype"] == "torch.float64",
         "actual broadcast output has the exact dtype and reduction shape")
    row["retained_output"] = case["retain_output_grad"]
    if row["retained_output"]:
        progress["phase"] = "BEFORE_RETAIN_OUTPUT"
        output.retain_grad()
    row["mutation"] = None
    if "mutation" in case:
        mutation = case["mutation"]
        role = mutation["role"]
        destination = left if role == "input" else right
        progress["phase"] = "BEFORE_MUTATION_SOURCE"
        replacement = backend.tensor(dict(shape=case[role]["shape"],
            words=mutation["words"], requires_grad=False))
        record = dict(role=role, complete_replacement=backend.observe(replacement))
        row["mutation"] = record
        _snap_pair(backend, record, "complete_before", left, right)
        progress["phase"] = "BEFORE_COPY"
        backend.copy(destination, replacement, record)
        progress["phase"] = "COPY_RETURNED_BEFORE_SNAPSHOTS"
        _snap_pair(backend, record, "complete_after", left, right)
        for operand in ("input", "target"):
            increment = 1 if operand == role or case.get("parent_graph") in (
                "same_tensor", "scalar_view_alias") else 0
            need(int(record["complete_after"][operand]["version_decimal"]) ==
                 int(record["complete_before"][operand]["version_decimal"]) + increment,
                 "actual Saved mutation advances exactly the corresponding Version")
    row["backward_error"] = None
    if case["expected_outcome"] == "observe_forward_no_backward":
        need(row["forward"]["requires_grad"] is False, "inference never claims an AD result")
        row.update(status="OBSERVED_FORWARD_ONLY", backward_root=None, seed=None)
    else:
        progress["phase"] = "BEFORE_SEED"
        seed = None if seed_spec is None else backend.tensor(seed_spec)
        # The last snapshot is the exact seed (or root for implicit seed).
        row["backward_root"] = backend.observe(output)
        row["seed"] = backend.observe(seed)
        progress["phase"] = "BEFORE_BACKWARD"
        try:
            backend.backward(output, seed, row)
        except Exception as error:
            row["backward_error"] = backend.backward_error(error, row)
            row["status"] = ("OBSERVED_SAVED_VERSION_ERROR"
                if case["expected_outcome"] == "observe_saved_version_error"
                and backend.saved_error(error) else "UNEXPECTED_BACKWARD_ERROR")
        else:
            row["status"] = ("MISSING_EXPECTED_SAVED_VERSION_ERROR"
                if case["expected_outcome"] == "observe_saved_version_error"
                else "OBSERVED_FORWARD_AND_BACKWARD")
    progress["phase"] = "BACKWARD_TERMINATED_BEFORE_GRADIENT_READBACK"
    row["input_gradient"] = backend.grad(left)
    row["target_gradient"] = backend.grad(right)
    row["retained_output_gradient"] = backend.grad(output) if row["retained_output"] else None
    row["complete_parent_leaf_gradients"] = {}
    for role, value in leaves.items():
        row["complete_parent_leaf_gradients"][role] = backend.grad(value)
    if row["status"] == "OBSERVED_SAVED_VERSION_ERROR":
        need(row["input_gradient"] is None and row["target_gradient"] is None
             and row["retained_output_gradient"] is None
             and all(value is None for value in row["complete_parent_leaf_gradients"].values()),
             "Saved failure leaves no visible leaf contribution; this core case registers no root retain")
    need(row["status"] == SUCCESS[case["expected_outcome"]], "exact declared terminal")


def collect(factory, population, provenance, retained, backend_name):
    need(type(retained) is dict and not retained, "fresh caller-owned complete retention")
    retained.update(status="ENTERED", primary_present=False, secondary=[], cleanup=[],
                    complete_observations=[], progress={}, complete_result=None)
    backend = None
    primary = None
    try:
        cases = check_population(population)
        need(backend_name in ("native", "reference"), "explicit actual backend")
        for case in cases:
            row = dict(ordinal=case["ordinal"], id=case["id"], reduction=case["reduction"],
                public_entry=case["public_entry"], status="ENTERED", complete_rounds=[])
            retained["complete_observations"].append(row)
            progress = dict(ordinal=case["ordinal"], phase="BEFORE_BACKEND", row=row)
            retained["progress"] = progress
            backend = factory()
            row["default_before"] = backend.default()
            need(row["default_before"] == "torch.float32", "unchanged scalar default")
            left, right, leaves = _prepare_pair(backend, case, row, progress)
            seeds = case["round_seeds"] if case["operation"] == "two_graph_gradient_accumulation" else [case["seed"]]
            need(len(seeds) == (2 if case["ordinal"] in ACCUMULATION_ORDINALS else 1),
                 "two fresh graphs only in the declared accumulation cases")
            for ordinal, seed_spec in enumerate(seeds):
                current = dict(round=ordinal, status="ENTERED")
                row["complete_rounds"].append(current)
                progress.update(round=ordinal, current=current)
                _round(backend, case, current, progress, left, right, leaves, seed_spec)
            row["status"] = SUCCESS[case["expected_outcome"]]
            row["default_after"] = backend.default()
            need(row["default_before"] == row["default_after"], "unchanged final scalar default")
            progress["phase"] = "BEFORE_CASE_CLEANUP"
            closing, backend = backend, None
            try:
                secondary = closing.close(None)
            except BaseException as cleanup:
                retained["cleanup"].append(dict(ordinal=case["ordinal"],
                    secondary=list(getattr(closing, "cleanup_errors", [])),
                    complete_cleanup_failure=error_record(cleanup)))
                raise
            retained["cleanup"].append(dict(ordinal=case["ordinal"], secondary=secondary))
            need(not secondary, "complete per-case cleanup")
            progress["phase"] = "COMPLETE_CASE"
        result = dict(schema="heptatorch.f64-mse.scalar-broadcast."+backend_name+"-observations.v1",
            status="COMPLETE_SCALAR_BROADCAST_OBSERVATIONS_ONLY", complete=True,
            backend=backend_name, complete_population=population,
            complete_observations=retained["complete_observations"], cleanup=retained["cleanup"],
            fatal_error=None, complete_parent_environment_provenance=provenance,
            numeric_qualified_by_observer=False, image_admitted_by_observer=False,
            original_population_19_135_126_21_and_shared_changed=False)
        retained.update(status="COMPLETE_OBSERVATIONS", complete_result=result)
        return result
    except BaseException as error:
        primary = error
        retained.update(status="FAILED", primary_present=True, complete_primary=error_record(error))
        raise
    finally:
        if backend is not None:
            closing, backend = backend, None
            try:
                retained["secondary"].extend(closing.close(primary))
            except BaseException as cleanup:
                retained["secondary"].extend(list(getattr(closing, "cleanup_errors", [])))
                retained["secondary"].append(error_record(cleanup))
                if primary is not None:
                    try:
                        primary.add_note("scalar-broadcast cleanup also failed: " + repr(cleanup))
                    except BaseException as note_error:
                        retained["secondary"].append(error_record(note_error))
                else:
                    retained.update(status="FAILED_CLEANUP", primary_present=True,
                        complete_primary=error_record(cleanup))
                    raise
        if primary is not None:
            retained["complete_primary"] = error_record(primary)
