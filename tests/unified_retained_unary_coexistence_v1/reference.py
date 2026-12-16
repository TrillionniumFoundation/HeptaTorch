#!/usr/bin/env python3
"""Capture actual retention, backward and logical_not coexistence on pinned Torch."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_minmax_v1/reference.py"
LOCK = json.loads((HERE / "source-lock.json").read_bytes())


def collect(torch, pin, helper, cases, sample):
    import gc
    keepalive = []

    def create(recipe):
        backing = bytearray.fromhex(recipe["physical_hex"])
        base = torch.frombuffer(backing, dtype=torch.float32)
        tensor = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
        pin.need(helper.snapshot(tensor, pin) == cases.snapshot(recipe), "whole actual literal factory bytes and geometry")
        keepalive.append((backing, base))
        return tensor

    def value(tensor):
        if tensor is None:
            return None
        return dict(snapshot=helper.snapshot(tensor, pin), identity=dict(helper.identity(tensor), retains_grad=tensor.retains_grad))

    leaf = create(sample["leaf"])
    factory = value(leaf)
    leaf.requires_grad_()
    target = None
    seeds = [create(row) for row in sample["seeds"]]
    seeds_before = [value(seed) for seed in seeds]

    def state():
        return dict(leaf=value(leaf), target=value(target), leaf_gradient=value(leaf.grad),
                    target_gradient=None if target is None or not target.retains_grad else value(target.grad))

    initial = state()
    if sample["kind"] == "view":
        geometry = sample["view"]
        target = torch.as_strided(leaf, geometry["shape"], geometry["strides"], geometry["offset"])
    else:
        target = leaf.clone(memory_format=torch.preserve_format)
    constructed = state()
    outputs, results = [], []

    def logical(label):
        before = state()
        result = torch.logical_not(target)
        observed = value(result)
        pin.need(observed["snapshot"]["dtype"] == "torch.bool" and not observed["identity"]["requires_grad"]
                 and observed["identity"]["grad_fn"] is None and not observed["identity"]["is_view"],
                 "actual fresh independent Bool output with no AD state")
        pin.need(all(observed["identity"]["storage_impl"] != value(other)["identity"]["storage_impl"]
                     for other in [leaf, target, *seeds, *outputs]), "every Bool result has independent actual storage")
        pin.need(state() == before, "all actual retained source and gradient bytes unchanged by logical_not")
        outputs.append(result)
        results.append(dict(action=label, operation="logical_not", status="success", native_status=0,
                            before=before, after=state(), output=observed))

    logical("before-retain")
    retention = []
    for name, tensor in (("leaf", leaf), ("target", target)):
        for repetition in range(2):
            before = state()
            result = tensor.retain_grad()
            pin.need(result is None, "actual retain_grad return convention")
            retention.append(dict(target=name, repetition=repetition, before=before, after=state(),
                                  retains_grad=tensor.retains_grad, status="success"))
    logical("retained")
    backwards = []
    for index, seed in enumerate(seeds):
        before = state()
        result = target.backward(seed, retain_graph=sample["retain_graph"][index])
        pin.need(result is None, "actual Tensor.backward return convention")
        backwards.append(dict(index=index, before=before, after=state(), status="success",
                              retain_graph=sample["retain_graph"][index]))
        logical("after-backward" + str(index))
    before_clear = state()
    leaf.grad = None
    target.grad = None
    clear = dict(before=before_clear, after=state(), status="success")
    logical("after-clear")
    final = state()
    seeds_after = [value(seed) for seed in seeds]
    pin.need(seeds_after == seeds_before, "all actual seed bytes and identities unchanged")
    # Remove all actual source references and then re-read every Bool result.
    leaf = target = tensor = seed = None
    seeds.clear()
    keepalive.clear()
    gc.collect()
    after_release = [value(output) for output in outputs]
    pin.need(after_release == [row["output"] for row in results], "all actual Bool outputs survive their retained graph inputs")
    return dict(id=sample["id"], input_sha256=cases.digest(sample), factory=factory, initial=initial,
                constructed=constructed, retention=retention, backwards=backwards, clear=clear, final=final,
                results=results, calls=len(results), seeds_before=seeds_before, seeds_after=seeds_after,
                outputs_after_inputs_release=after_release, actual_torch_executed=True,
                host_operator_results_or_gradients_calculated=False)


raw = ORIGINAL.read_bytes()
pin = LOCK["fixed_sources"][str(ORIGINAL.relative_to(ROOT))]
if len(raw) != pin["bytes"] or hashlib.sha256(raw).hexdigest() != pin["sha256"]:
    raise ValueError("complete original actual Torch collector")
source = raw.decode()
edits = [
    ("def collect(torch, pin, helper, cases, sample):", "def historical_unused_collect(torch, pin, helper, cases, sample):", 1),
    ("heptatorch.rankn-minmax.", "heptatorch.common2671.retained-coexistence.", 2),
    ("and len(rows) == fixed[\"cases\"] == 1029", "and len(rows) == fixed[\"cases\"] == 8", 1),
    ("and sum(len(row[\"actions\"]) for row in rows) == fixed[\"calls\"] == 2058",
     "and sum(len(row[\"actions\"]) for row in rows) == fixed[\"calls\"] == 40", 1),
]
for before, after, count in edits:
    if source.count(before) != count or after in source:
        raise ValueError("one complete retained-coexistence reference substitution")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(edits):
    if inverse.count(after) != count:
        raise ValueError("complete reference inverse cardinality")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw:
    raise ValueError("every byte of the original reference lifecycle and input custody restores")
DERIVATION = dict(original_sha256=hashlib.sha256(raw).hexdigest(), derived_sha256=hashlib.sha256(source.encode()).hexdigest(),
                  complete_original_reference_inverse=True, unchanged_original_loaded_member_and_process_custody=True,
                  new_focused_population=8, new_logical_not_calls=40, new_backward_calls=16,
                  previous_retained1908_or_clone720_qualification_transferred=False,
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])
scope = dict(__name__="common2671_retained_actual_reference", __file__=str(Path(__file__).resolve()), collect=collect)
exec(compile(source, str(HERE / "derived-reference-lifecycle.py"), "exec"), scope)
main = scope["main"]

if __name__ == "__main__":
    main()
