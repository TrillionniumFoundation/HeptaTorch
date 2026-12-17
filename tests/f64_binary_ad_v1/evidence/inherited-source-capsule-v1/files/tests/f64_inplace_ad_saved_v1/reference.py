#!/usr/bin/env python3
"""Fresh literal F64 neg/square/constant-mul graphs, Saved errors, gradients and releases."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_minmax_v1/reference.py"
ORIGINAL_SHA = "39c9c306ed9ff2261e51bd9083599bfba9f33ff41bde9d58f69164ed44f65439"


def collect(torch, pin, helper, cases, sample):
    import gc
    recipe = sample["recipe"]
    backing = bytearray.fromhex(recipe["physical_hex"])
    base = torch.frombuffer(backing, dtype=torch.float64)
    leaf = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach().requires_grad_()
    constant = None
    constant_backing = constant_base = None
    if sample["operation"] == "mul":
        constant_backing = bytearray.fromhex(sample["constant"]["physical_hex"])
        constant_base = torch.frombuffer(constant_backing, dtype=torch.float64)
        constant = torch.as_strided(constant_base, [], [], 0).detach()
        target = leaf * constant
    elif sample["operation"] == "neg":
        target = -leaf
    else:
        pin.need(sample["operation"] == "square", "one finite fixed elementary operation")
        target = torch.square(leaf)
    if sample["retained"]:
        target.retain_grad()

    def value(tensor):
        if tensor is None:
            return None
        before = int(tensor._version)
        snapshot = helper.snapshot(tensor, pin)
        identity = helper.identity(tensor)
        identity["retains_grad"] = bool(tensor.retains_grad)
        after = int(tensor._version)
        pin.need(before == after == snapshot["version"] == identity["version"],
                 "all raw Version observations do not mutate the tensor")
        return dict(snapshot=snapshot, identity=identity,
                    raw_version_before_snapshot=before, raw_version_after_snapshot=after)

    def subject():
        if leaf is not None:
            return leaf
        edges = target.grad_fn.next_functions
        pin.need(edges and type(edges[0][0]).__name__ == "AccumulateGrad",
                 "actual surviving direct leaf edge, not a host-created gradient")
        return edges[0][0].variable

    def state():
        current = subject()
        return dict(leaf=value(current), target=value(target), leaf_gradient=value(current.grad),
                    target_gradient=value(target.grad) if sample["retained"] else None)

    initial = dict(leaf=value(leaf), constant=value(constant), target=value(target))
    pin.need(initial["leaf"]["snapshot"]["physical_hex"] == recipe["physical_hex"]
             and initial["leaf"]["snapshot"]["shape"] == recipe["shape"]
             and initial["leaf"]["snapshot"]["strides"] == recipe["strides"]
             and initial["leaf"]["snapshot"]["offset"] == recipe["offset"]
             and initial["leaf"]["identity"]["requires_grad"]
             and initial["leaf"]["identity"]["is_leaf"], "whole actual literal direct-leaf input")
    pin.need(initial["target"]["identity"]["requires_grad"] and not initial["target"]["identity"]["is_leaf"]
             and initial["target"]["identity"]["grad_fn"] in ("NegBackward0", "PowBackward0", "MulBackward0")
             and initial["target"]["identity"]["storage_impl"] != initial["leaf"]["identity"]["storage_impl"],
             "actual fresh F64 graph with independent Storage")
    if constant is not None:
        pin.need(not initial["constant"]["identity"]["requires_grad"]
                 and initial["constant"]["snapshot"]["shape"] == [], "actual held noAD rank-zero constant")

    if sample["seed_mode"] == "implicit":
        pin.need(recipe["numel"] == 1, "literal scalar implicit seed")
        seeds = []
    else:
        pin.need(sample["seed_mode"] in ("explicit", "special-explicit"), "literal explicit seed domain")
        scalars = (float("inf"), float("nan"), -0.) if sample["seed_mode"] == "special-explicit" else (1., -2., 3.)
        seeds = [torch.full_like(target, scalar) for scalar in scalars]
    seeds_before = [value(seed) for seed in seeds]
    results, held_gradients = [], []
    parents_released = False
    constant_released = False
    constant_observations = [value(constant)] if constant is not None else []
    for action in sample["actions"]:
        before = state()
        result = dict(action=action, status="success", before=before)
        if action.startswith("logical-not-"):
            operand = leaf if sample["mutation"] == "left" else constant
            pin.need(operand is not None and not parents_released, "mutate the actual still-held selected operand")
            operand_before = value(operand)
            with torch.no_grad():
                returned = operand.logical_not_()
            operand_after = value(operand)
            pin.need(returned is operand and operand_after["snapshot"]["version"] == operand_before["snapshot"]["version"] + 1,
                     "actual in-place identity and one Version increment")
            result.update(mutated_operand=sample["mutation"], operand_before=operand_before, operand_after=operand_after)
            if sample["mutation"] == "right":
                constant_observations.append(operand_after)
            operand = returned = None
        elif action == "clear":
            current = subject()
            current.grad = None
            if sample["retained"]:
                target.grad = None
            current = None
        elif action == "release-parents":
            pin.need(sample["group"] == "lifetime", "explicit separate parent-first lifetime recipe")
            leaf = None
            constant = None
            parents_released = True
            constant_released = sample["operation"] == "mul"
            gc.collect()
        else:
            pin.need(action.startswith("backward"), "literal complete action")
            index = int(action[len("backward"):])
            if constant is not None:
                constant = None
                constant_released = True
                gc.collect()
            seed = seeds[min(index, 2)] if seeds else None
            try:
                returned = target.backward(seed, retain_graph=index < 2)
            except RuntimeError as error:
                message = str(error)
                if "modified by an inplace operation" in message:
                    native_status, error_kind = 6, "saved-version"
                elif "backward through the graph a second time" in message:
                    native_status, error_kind = 5, "freed-saved"
                else:
                    raise
                result.update(status="error", exception_type=type(error).__name__, message=message,
                              native_status=native_status, error_kind=error_kind)
            else:
                pin.need(returned is None and subject().grad is not None,
                         "actual successful native-independent leaf gradient")
                held_gradients.append(subject().grad)
                if sample["retained"]:
                    pin.need(target.grad is not None, "actual requested retained nonleaf gradient")
                    held_gradients.append(target.grad)
                result.update(native_status=0, retain_graph=index < 2)
            seed = None
        result["after"] = state()
        if result["status"] == "error":
            pin.need(not sample["retained"] and result["before"] == result["after"],
                     "these fixed single-path error observations have no partial gradient side effect")
        results.append(result)
    pin.need([event["action"] for event in results] == sample["actions"]
             and sum(event["status"] == "error" for event in results) == sample["error_events"],
             "all actual fixed events and genuine errors, no expected value synthesis")
    final = state()
    leaf = constant = None
    gc.collect()
    surviving = state()
    pin.need(surviving == final, "entire graph and gradients survive both actual source Python releases")
    seeds_after = [value(seed) for seed in seeds]
    pin.need(seeds_after == seeds_before, "all externally held seeds remain unchanged")
    observation = dict(id=sample["id"], input_sha256=cases.digest(sample), initial=initial,
        results=results, calls=len(results), held_seeds_before=seeds_before, held_seeds_after=seeds_after,
        held_gradients_after=[value(gradient) for gradient in held_gradients],
        final_surviving_graph=surviving, constant_observations=constant_observations,
        constant_python_reference_released=constant_released,
        parents_released_before_final_backwards=parents_released,
        actual_forward_calls=1, actual_backward_calls=sum(action.startswith("backward") for action in sample["actions"]),
        actual_Torch_executed=True, native_executed=False,
        expected_gradient_values_versions_layouts_calculated_by_host=False)
    target = leaf = constant = base = backing = constant_base = constant_backing = None
    seeds.clear()
    held_gradients.clear()
    gc.collect()
    return observation


raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
    raise ValueError("entire fixed original oracle lifecycle")
source = raw.decode()
edits = [
    ("def collect(torch, pin, helper, cases, sample):", "def historical_unused_collect(torch, pin, helper, cases, sample):", 1),
    ("heptatorch.rankn-minmax.", "heptatorch.f64-inplace-ad-saved.", 2),
    ('and len(rows) == fixed["cases"] == 1029', 'and len(rows) == fixed["cases"] == 105', 1),
    ('and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2058,',
     'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 438,', 1),
]
for before, after, count in edits:
    if source.count(before) != count or after in source:
        raise ValueError("one complete new F64 reference specialization")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(edits):
    if inverse.count(after) != count:
        raise ValueError("whole original reference inverse cardinality")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw or ORIGINAL.read_bytes() != raw:
    raise ValueError("all original oracle lifecycle bytes restored")
DERIVATION = dict(original_sha256=ORIGINAL_SHA, effective_sha256=hashlib.sha256(source.encode()).hexdigest(),
    entire_original_source_inverse=True, original_process_library_lock_and_EOF_predicates_unchanged=True,
    cases=105, events=438, forward_calls=105, backward_calls=321, error_events=24,
    numerical_qualification_granted=False,
    edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits])
scope = dict(__name__="f64_inplace_ad_saved_complete_actual_reference",
             __file__=str(Path(__file__).resolve()), collect=collect)
exec(compile(source, str(HERE/"derived-reference.py"), "exec", dont_inherit=True, optimize=0), scope)
main = scope["main"]
if __name__ == "__main__":
    main()
