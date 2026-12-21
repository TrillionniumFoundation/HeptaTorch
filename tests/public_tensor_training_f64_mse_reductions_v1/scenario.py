"""The fixed nineteen none/sum cases, executed only through actual supplied backends.

The original fixed21, public135, cumsum126 and mean shared case remain separate.
This module never imports Torch, installs an image or performs numeric fallback.
A caller retains progress before every operation and must preserve it on failure.
"""
import hashlib
import json
import math
import traceback

SCHEMA = "heptatorch.f64-mse-none-sum.independent-finite-reference-plan.v1"
FIXED_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
POPULATION_CANONICAL_SHA256 = "401cbd93d8610c496c290923140bce438a0f7a12f0043e3ec5d4668a1593aa59"
CASE_IDS = ["none-rank2-both-parents-nonuniform-seed","sum-rank1-three-target-only","none-signed-zero-direction-rank1","sum-scalar-gradient-multiply-order","none-scalar-gradient-multiply-order","none-rank4-singleton-implicit-seed","none-empty-rank3-explicit-empty-seed","sum-empty-rank4-implicit-scalar","sum-lane4-ilp4-boundary-17","none-cumsum-negative-axis-then-sum","none-identical-object-two-edges","none-detached-shared-version-saved-refusal","sum-mutated-untracked-target-saved-refusal","none-nonfinite-complete-words","sum-nonfinite-complete-words","none-two-Linear-shared-Parameters-two-steps","sum-two-Linear-shared-Parameters-two-steps","none-inference-untracked-shape","none-empty-saved-version-refusal"]
SAVED_ORDINALS = (11, 12, 18)
TRAINING_ORDINALS = (15, 16)
PUBLIC_ENTRIES = tuple("module" if i % 2 else "runtime" for i in range(19))
SUCCESS = {
    "observe_forward_no_backward": "OBSERVED_FORWARD_ONLY",
    "observe_forward_and_backward": "OBSERVED_FORWARD_AND_BACKWARD",
    "observe_saved_version_error": "OBSERVED_SAVED_VERSION_ERROR",
    "observe_two_complete_shared_Parameter_training_steps": "OBSERVED_TWO_SHARED_PARAMETER_TRAINING_STEPS",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def error_record(error):
    return dict(type_module=type(error).__module__, type_name=type(error).__qualname__,
                message=str(error), repr=repr(error),
                notes=list(getattr(error, "__notes__", [])),
                complete_traceback="".join(traceback.format_exception(
                    type(error), error, error.__traceback__)))


def check_population(population):
    raw = json.dumps(population, sort_keys=True, separators=(",", ":"),
                     ensure_ascii=True).encode("ascii")
    need(hashlib.sha256(raw).hexdigest() == POPULATION_CANONICAL_SHA256,
         "the entire immutable original nineteen-case plan, including exact word lexemes")
    need(population["schema"] == SCHEMA and population["fixed_Torch_git_commit"] == FIXED_GIT
         and population["case_count"] == 19 and len(population["cases"]) == 19
         and [x["ordinal"] for x in population["cases"]] == list(range(19))
         and [x["id"] for x in population["cases"]] == CASE_IDS,
         "nineteen ordered, independent cases")
    return population["cases"]


def semantic_snapshot(value):
    if value is None:
        return None
    return {key: item for key, item in value.items()
            if key not in ("complete_native_metadata", "complete_native_wire")}


def source_snapshot_without_frame(value):
    return {key: item for key, item in value.items() if key != "complete_native_wire"}


def _snapshot_pair(backend, row, key, left, right):
    row[key] = {}
    row[key]["input"] = backend.observe(left)
    row[key]["target"] = backend.observe(right)


def _backward(backend, row, case, root, seed):
    row["backward_root"] = backend.observe(root)
    row["seed"] = backend.observe(seed)
    row["backward_error"] = None
    try:
        backend.backward(root, seed, row)
    except Exception as error:
        row["backward_error"] = backend.backward_error(error, row)
        expected = case["expected_outcome"] == "observe_saved_version_error"
        row["status"] = ("OBSERVED_SAVED_VERSION_ERROR" if expected and backend.saved_error(error)
                         else "UNEXPECTED_BACKWARD_ERROR")
    else:
        row["status"] = ("MISSING_EXPECTED_SAVED_VERSION_ERROR"
                         if case["expected_outcome"] == "observe_saved_version_error"
                         else "OBSERVED_FORWARD_AND_BACKWARD")


def _single(backend, case, row, progress):
    progress["phase"] = "BEFORE_INPUT"
    left = backend.tensor(case["input"])
    alias = case.get("target_alias")
    progress["phase"] = "BEFORE_TARGET"
    if alias == "same_tensor":
        right = left
    elif alias == "detached_shared_version_leaf":
        right = backend.detach_leaf(left)
    else:
        need(alias is None, "only the two declared alias constructions")
        right = backend.tensor(case["target"])
    row["input_is_target"] = left is right
    row["same_storage_observed"] = backend.same_storage(left, right)
    need(row["input_is_target"] is (alias == "same_tensor"), "exact same-object case")
    need(row["same_storage_observed"] is (alias is not None), "the declared storage-sharing case")
    _snapshot_pair(backend, row, "complete_before", left, right)
    progress["phase"] = "BEFORE_MSE"
    output = backend.mse(left, right, case["reduction"], row["public_entry"], row)
    progress["phase"] = "MSE_RETURNED_BEFORE_OBSERVATIONS"
    row["forward"] = backend.observe(output)
    _snapshot_pair(backend, row, "complete_after", left, right)
    for role in ("input", "target"):
        need(source_snapshot_without_frame(row["complete_before"][role])
             == source_snapshot_without_frame(row["complete_after"][role]),
             "all complete input bytes, metadata and Versions are unchanged by forward")
    expected_shape = case["input"]["shape"] if case["reduction"] == "none" else []
    need(row["forward"]["shape"] == expected_shape
         and row["forward"]["dtype"] == "torch.float64",
         "actual output dtype and reduction-specific shape")
    row["retained_output"] = bool(case.get("retain_output_grad")
        or case.get("post_operations") == [{"op": "retain_grad"}, {"op": "cumsum", "dim": -1}, {"op": "sum"}])
    if row["retained_output"]:
        progress["phase"] = "BEFORE_RETAIN_OUTPUT"
        output.retain_grad()
    row["mutation"] = None
    if "mutation" in case:
        mutation = case["mutation"]
        need(mutation["target"] == "target", "all three declared mutations target the Saved operand")
        progress["phase"] = "BEFORE_MUTATION_SOURCE"
        replacement = backend.tensor(dict(
            shape=case["input"]["shape"], words=mutation["words"], requires_grad=False))
        row["mutation"] = dict(target="target", complete_replacement=backend.observe(replacement))
        mutation_row = row["mutation"]
        mutation_row["complete_before"] = {}
        mutation_row["complete_before"]["input"] = backend.observe(left)
        mutation_row["complete_before"]["target"] = backend.observe(right)
        progress["phase"] = "BEFORE_COPY"
        backend.copy(right, replacement, mutation_row)
        progress["phase"] = "COPY_RETURNED_BEFORE_OBSERVATIONS"
        mutation_row["complete_after"] = {}
        mutation_row["complete_after"]["input"] = backend.observe(left)
        mutation_row["complete_after"]["target"] = backend.observe(right)
        before = mutation_row["complete_before"]
        after = mutation_row["complete_after"]
        need(int(after["target"]["version_decimal"]) == int(before["target"]["version_decimal"]) + 1,
             "the actual mutation must advance target Version once, including empty copy")
        need(int(after["input"]["version_decimal"]) ==
             int(before["input"]["version_decimal"]) + (1 if alias is not None else 0),
             "shared Version propagation is observed, not inferred from a fake alias")
    root = output
    row["post_observations"] = []
    if "post_operations" in case:
        need(case["ordinal"] == 9 and case["post_operations"] ==
             [{"op": "retain_grad"}, {"op": "cumsum", "dim": -1}, {"op": "sum"}],
             "only the declared real scan/sum parent route")
        progress["phase"] = "BEFORE_CUMSUM"
        root = backend.cumsum(output, -1)
        row["post_observations"].append(dict(op="cumsum", dim=-1, value=backend.observe(root)))
        progress["phase"] = "BEFORE_SUM"
        root = backend.sum(root)
        row["post_observations"].append(dict(op="sum", value=backend.observe(root)))
    if case["expected_outcome"] == "observe_forward_no_backward":
        need(not row["forward"]["requires_grad"], "untracked inference is not an AD result")
        row.update(status="OBSERVED_FORWARD_ONLY", seed=None, backward_root=None, backward_error=None)
    else:
        progress["phase"] = "BEFORE_SEED"
        seed = None if case["seed"] is None else backend.tensor(case["seed"])
        progress["phase"] = "BEFORE_BACKWARD"
        _backward(backend, row, case, root, seed)
        progress["phase"] = "BACKWARD_TERMINATED_BEFORE_GRADIENT_READBACK"
    row["input_gradient"] = backend.grad(left)
    row["target_gradient"] = backend.grad(right)
    row["retained_output_gradient"] = backend.grad(output) if row["retained_output"] else None
    if row["status"] == "OBSERVED_SAVED_VERSION_ERROR":
        need(row["input_gradient"] is None and row["target_gradient"] is None
             and row["retained_output_gradient"] is None,
             "no visible gradient survived the actual Saved refusal")
    need(row["status"] == SUCCESS[case["expected_outcome"]], "exact expected case terminal")


def _training(backend, case, row, progress):
    need(case["ordinal"] in TRAINING_ORDINALS
         and case["operation"] == "shared_linear_mse_adamw_two_steps"
         and len(case["steps"]) == 2
         and case["same_weight_object_both_branches"] is True
         and case["same_bias_object_both_branches"] is True, "exact two shared-Parameter steps")
    row["complete_steps"] = []
    row["current_step"] = None
    progress["phase"] = "BEFORE_PARAMETERS"
    weight = backend.parameter(case["weight"])
    bias = backend.parameter(case["bias"])
    progress["phase"] = "BEFORE_OPTIMIZER"
    optimizer = backend.optimizer(weight, bias, case)
    for ordinal, fixed in enumerate(case["steps"]):
        step = dict(ordinal=ordinal, public_entry=row["public_entry"])
        current = dict(ordinal=ordinal, fixed_step=fixed, phase="BEFORE_ZERO_GRAD",
                       optimizer_step_returned=False, complete_row_so_far=step)
        row["current_step"] = current
        optimizer.zero_grad(set_to_none=True)
        current["phase"] = "BEFORE_INPUTS"
        left_input, right_input = backend.tensor(fixed["left"]), backend.tensor(fixed["right"])
        step["parameters_before"] = {}
        step["parameters_before"]["weight"] = backend.observe(weight)
        step["parameters_before"]["bias"] = backend.observe(bias)
        current["phase"] = "BEFORE_LEFT_LINEAR"
        left = backend.linear(left_input, weight, bias)
        current["phase"] = "BEFORE_RIGHT_LINEAR"
        right = backend.linear(right_input, weight, bias)
        need(left is not right, "two distinct actual nonleaf results")
        step["same_weight_object_both_branches"] = True
        step["same_bias_object_both_branches"] = True
        current["phase"] = "BEFORE_RETAIN"
        left.retain_grad()
        right.retain_grad()
        _snapshot_pair(backend, step, "complete_before", left, right)
        current["phase"] = "BEFORE_MSE"
        loss = backend.mse(left, right, case["reduction"], row["public_entry"], step)
        step["forward"] = backend.observe(loss)
        _snapshot_pair(backend, step, "complete_after", left, right)
        for role in ("input", "target"):
            need(source_snapshot_without_frame(step["complete_before"][role]) ==
                 source_snapshot_without_frame(step["complete_after"][role]),
                 "shared nonleaf forward does not mutate either prediction")
        current["phase"] = "BEFORE_SEED"
        seed = None if case["step_seed"] is None else backend.tensor(case["step_seed"])
        step["backward_root"] = backend.observe(loss)
        step["seed"] = backend.observe(seed)
        current["phase"] = "BEFORE_BACKWARD"
        backend.backward(loss, seed, step)
        current["phase"] = "BACKWARD_RETURNED_BEFORE_OBSERVATIONS"
        step["left_input"] = backend.observe(left_input)
        step["right_input"] = backend.observe(right_input)
        step["left_prediction"] = backend.observe(left)
        step["right_prediction"] = backend.observe(right)
        step["left_input_gradient"] = backend.grad(left_input)
        step["right_input_gradient"] = backend.grad(right_input)
        step["retained_left_gradient"] = backend.grad(left)
        step["retained_right_gradient"] = backend.grad(right)
        step["shared_weight_gradient"] = backend.grad(weight)
        step["shared_bias_gradient"] = backend.grad(bias)
        current["phase"] = "BEFORE_OPTIMIZER_STEP"
        optimizer.step()
        current.update(optimizer_step_returned=True, phase="STEP_RETURNED_BEFORE_PARAMETER_READBACK")
        step["parameters_after"] = {}
        step["parameters_after"]["weight"] = backend.observe(weight)
        step["parameters_after"]["bias"] = backend.observe(bias)
        current["phase"] = "BEFORE_STATE_READBACK"
        step["optimizer_state_after"] = {}
        step["optimizer_state_after"]["weight"] = backend.state(optimizer, weight)
        step["optimizer_state_after"]["bias"] = backend.state(optimizer, bias)
        row["complete_steps"].append(step)
        current["phase"] = "STEP_COMPLETE"
        row["current_step"] = None
    row["status"] = SUCCESS[case["expected_outcome"]]


def collect(factory, population, provenance, retained, backend_name):
    need(type(retained) is dict and not retained, "fresh caller-owned entire progress retention")
    retained.update(status="ENTERED", primary_present=False, secondary=[],
                    complete_observations=[], cleanup=[], progress={}, complete_result=None)
    primary = None
    backend = None
    try:
        cases = check_population(population)
        need(backend_name in ("native", "reference"), "explicit actual backend")
        for case in cases:
            row = dict(ordinal=case["ordinal"], id=case["id"], reduction=case["reduction"],
                       public_entry=PUBLIC_ENTRIES[case["ordinal"]], status="ENTERED")
            retained["complete_observations"].append(row)
            progress = dict(ordinal=case["ordinal"], id=case["id"], phase="BEFORE_BACKEND", row=row)
            retained["progress"] = progress
            backend = factory()
            progress["phase"] = "BEFORE_DEFAULT"
            row["default_before"] = backend.default()
            need(row["default_before"] == "torch.float32", "fixed independent scalar default")
            if case["operation"] == "shared_linear_mse_adamw_two_steps":
                _training(backend, case, row, progress)
            else:
                need(case["operation"] == "mse_loss", "only the nineteen declared operations")
                _single(backend, case, row, progress)
            progress["phase"] = "BEFORE_FINAL_DEFAULT"
            row["default_after"] = backend.default()
            need(row["default_after"] == row["default_before"], "unchanged original scalar default")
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
            need(not secondary, "complete clean per-case teardown")
            progress["phase"] = "COMPLETE_CASE"
        result = dict(schema="heptatorch.f64-mse.reductions."+backend_name+"-observations.v1",
                      status="COMPLETE_REDUCTIONS_OBSERVATIONS_ONLY", complete=True,
                      backend=backend_name, complete_population=population,
                      complete_observations=retained["complete_observations"],
                      cleanup=retained["cleanup"], fatal_error=None,
                      complete_parent_environment_provenance=provenance,
                      numeric_qualified_by_observer=False, image_admitted_by_observer=False,
                      original_21_135_126_and_shared_mean_changed=False)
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
                secondary = closing.close(primary)
                retained["secondary"].extend(secondary)
            except BaseException as cleanup:
                retained["secondary"].extend(list(getattr(closing, "cleanup_errors", [])))
                retained["secondary"].append(error_record(cleanup))
                if primary is not None:
                    primary.add_note("reductions cleanup also failed: " + repr(cleanup))
                else:
                    retained.update(status="FAILED_CLEANUP", primary_present=True,
                                    complete_primary=error_record(cleanup))
                    raise
        if primary is not None:
            retained["complete_primary"] = error_record(primary)
