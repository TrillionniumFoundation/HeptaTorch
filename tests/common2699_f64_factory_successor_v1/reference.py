#!/usr/bin/env python3
"""Actual pinned Torch leaf-gradient states, with the complete original collector lifecycle."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_minmax_v1/reference.py"

def collect(torch, pin, helper, cases, sample):
    import gc
    import weakref
    watched, collected = {}, []
    def watch(name, tensor):
        pin.need(name not in watched, "one actual wrapper observation name")
        watched[name] = weakref.ref(tensor, lambda unused, name=name: collected.append(name))
    def create(recipe):
        base = torch.frombuffer(bytearray.fromhex(recipe["physical_hex"]), dtype=torch.float64)
        tensor = base.clone().detach()
        pin.need(helper.snapshot(tensor, pin) == cases.snapshot(recipe), "entire original literal factory recipe")
        pin.need(tensor._base is None, "owned dense literal input")
        return tensor
    def value(tensor):
        if tensor is None:
            return None
        return dict(snapshot=helper.snapshot(tensor, pin),
                    identity=dict(helper.identity(tensor), retains_grad=tensor.retains_grad))
    leaf = create(sample["input"])
    factory_before_requires_grad = value(leaf)
    leaf.requires_grad_()
    watch("leaf", leaf)
    initial = value(leaf)
    pin.need(initial["identity"]["requires_grad"] and initial["identity"]["is_leaf"]
             and initial["identity"]["grad_fn"] is None and not initial["identity"]["retains_grad"],
             "actual F64 differentiable direct leaf")
    seeds = [create(recipe) for recipe in sample["seeds"]]
    for index in range(3):
        watch("seed" + str(index), seeds[index])
    seeds_before = [value(item) for item in seeds]
    held = []
    def state():
        return dict(leaf=value(leaf), gradient=None if leaf is None else value(leaf.grad),
                    held=[value(item) for item in held])
    retention = []
    for repetition in range(2):
        before = state()
        returned = leaf.retain_grad()
        after = state()
        pin.need(returned is None and before == after and not leaf.retains_grad,
                 "actual direct-leaf retain_grad is an unchanged no-op")
        retention.append(dict(repetition=repetition, before=before, after=after, status="success"))
    results, backwards = [], []
    previous = None
    for index in range(2):
        before = state()
        returned = leaf.backward(seeds[index])
        gradient = leaf.grad
        pin.need(returned is None and gradient is not None, "actual direct leaf backward")
        current = value(gradient)
        same = None if previous is None else current["identity"]["tensor_impl"] == previous["identity"]["tensor_impl"]
        if index == 0:
            pin.need(not current["identity"]["requires_grad"] and current["identity"]["grad_fn"] is None,
                     "actual independent noAD gradient")
            held.append(gradient); watch("gradient0", gradient)
        else:
            pin.need(same and gradient is held[0], "actual leaf accumulates in the existing gradient")
        row = dict(action="backward" + str(index), status="success", before=before, after=state(),
                   gradient=current, same_previous_gradient_tensor=same, native_status=0)
        results.append(row); backwards.append(row)
        previous = current
        gradient = None
        pin.need(value(leaf) == initial, "all source bytes and metadata survive backward")
    before = state()
    leaf.grad = None
    after = state()
    pin.need(after["gradient"] is None and after["held"] == before["held"], "held first gradient survives clear")
    results.append(dict(action="clear-first", status="success", before=before, after=after, native_status=0))
    before = state()
    leaf.backward(seeds[2])
    gradient = leaf.grad
    current = value(gradient)
    pin.need(current["identity"]["tensor_impl"] != previous["identity"]["tensor_impl"]
             and current["identity"]["storage_impl"] != previous["identity"]["storage_impl"],
             "actual new gradient has a distinct live TensorImpl and Storage")
    held.append(gradient); watch("gradient1", gradient); gradient = None
    row = dict(action="backward2", status="success", before=before, after=state(), gradient=current,
               same_previous_gradient_tensor=False, native_status=0)
    results.append(row); backwards.append(row)
    pin.need(value(leaf) == initial, "complete leaf unchanged across clear and third backward")
    seeds_after = [value(item) for item in seeds]
    pin.need(seeds_before == seeds_after, "all actual seeds unchanged")
    before = state()
    private = None
    if sample["lifetime"] == "private-gradient-republish":
        last = value(held[-1])
        held.pop()
        gc.collect()
        wrapper_alive = watched["gradient1"]() is not None
        # TensorImpl/private ownership is compared independently of Python-wrapper
        # weakref lifetime. The native public capability is a separate identity.
        republished = leaf.grad
        observed = value(republished)
        pin.need(observed == last, "actual private gradient TensorImpl, Storage, version and bytes survive")
        watch("republished_wrapper", republished)
        held.append(republished); republished = None
        private = dict(original_gradient=last, wrapper_alive_before_republication=wrapper_alive,
                       republished_gradient=observed, tensor_impl_and_storage_identity_preserved=True,
                       Python_wrapper_to_native_capability_lifetime_equivalence_claimed=False)
    else:
        leaf.grad = None
    before_leaf_release = [value(item) for item in held]
    leaf = None
    gc.collect()
    pin.need(watched["leaf"]() is None, "actual source wrapper is released")
    after_leaf_release = [value(item) for item in held]
    pin.need(after_leaf_release == before_leaf_release, "both held gradients survive leaf release")
    results.append(dict(action="release-lifetime", status="success", before=before,
                        private=private, held_after_leaf_release=after_leaf_release,
                        leaf_wrapper_collected=True, native_status=0))
    held.clear(); seeds.clear()
    gc.collect()
    pin.need(all(ref() is None for ref in watched.values()), "all explicitly watched actual wrappers released")
    expected = {"leaf", "seed0", "seed1", "seed2", "gradient0", "gradient1"}
    if private is not None:
        expected.add("republished_wrapper")
    pin.need(set(watched) == set(collected) == expected and len(collected) == len(expected),
             "complete explicit actual weak-wrapper observation census")
    return dict(id=sample["id"], input_sha256=cases.digest(sample),
        factory_before_requires_grad=factory_before_requires_grad, initial=initial,
        seeds_before=seeds_before, seeds_after=seeds_after, retention=retention, backwards=backwards,
        results=results, calls=len(results), watched_wrapper_names=sorted(watched),
        collected_wrapper_names=sorted(collected), actual_torch_executed=True,
        host_operator_results_or_gradients_calculated=False,
        native_public_capability_and_Python_wrapper_identity_equated=False)

LOCK = json.loads((HERE / "source-lock.json").read_bytes())
raw = ORIGINAL.read_bytes()
fixed = LOCK["fixed_sources"][str(ORIGINAL.relative_to(ROOT))]
if len(raw) != fixed["bytes"] or hashlib.sha256(raw).hexdigest() != fixed["sha256"]:
    raise ValueError("whole fixed actual Torch collector source")
source = raw.decode()
edits = [
    ("def collect(torch, pin, helper, cases, sample):", "def historical_unused_collect(torch, pin, helper, cases, sample):", 1),
    ("heptatorch.rankn-minmax.", "heptatorch.common2699.f64-factory-successor.", 2),
    ('and len(rows) == fixed["cases"] == 1029', 'and len(rows) == fixed["cases"] == 4', 1),
    ('and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2058,',
     'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 20,', 1),
]
for before, after, count in edits:
    if source.count(before) != count or after in source:
        raise ValueError("one complete F64 factory reference substitution")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(edits):
    if inverse.count(after) != count:
        raise ValueError("whole actual-reference inverse cardinality")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw:
    raise ValueError("complete original Torch environment, loaded-member, EOF and source lifecycle restores")
DERIVATION = dict(original_sha256=fixed["sha256"], derived_sha256=hashlib.sha256(source.encode()).hexdigest(),
    complete_original_reference_inverse=True, unchanged_original_loaded_member_and_process_custody=True,
    focused_cases=4, observed_events=20, actual_backward_calls=12, leaf_retain_noop_calls=8,
    any_historical_f64_group_qualification_transferred=False,
    edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits])
scope = dict(__name__="common2699_f64_factory_actual_reference", __file__=str(Path(__file__).resolve()), collect=collect)
exec(compile(source, str(HERE / "derived-reference-lifecycle.py"), "exec"), scope)
main = scope["main"]
if __name__ == "__main__":
    main()
