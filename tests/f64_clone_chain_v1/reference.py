#!/usr/bin/env python3
"""Fresh clone-chain observations inside the complete fixed oracle lifecycle."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_minmax_v1/reference.py"
ORIGINAL_SHA = "39c9c306ed9ff2261e51bd9083599bfba9f33ff41bde9d58f69164ed44f65439"


def collect(torch, pin, helper, cases, sample):
    import gc
    recipe = sample["recipe"]
    pin.need(sample["target"] == "clone-chain" and sample["depth"] in (2, 3)
             and len(sample["opcodes"]) == sample["depth"] and sample["memory_format"] == 1,
             "one explicit complete clone-chain recipe")
    backing = bytearray.fromhex(recipe["physical_hex"])
    base = torch.frombuffer(backing, dtype=torch.float64)
    leaf = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach().requires_grad_()
    nodes = []
    parent = leaf
    for index, opcode in enumerate(sample["opcodes"]):
        pin.need(opcode in (18, 143), "literal public clone entry")
        node = parent.clone() if opcode == 18 else parent.clone(memory_format=torch.preserve_format)
        if index in sample["retained"]:
            node.retain_grad()
        nodes.append(node)
        parent = node

    def value(tensor):
        if tensor is None:
            return None
        before = int(tensor._version)
        snapshot = helper.snapshot(tensor, pin)
        identity = helper.identity(tensor)
        identity["retains_grad"] = bool(tensor.retains_grad)
        after = int(tensor._version)
        pin.need(before == after == snapshot["version"] == identity["version"],
                 "actual raw Version unchanged by every complete observation")
        return dict(snapshot=snapshot, identity=identity,
                    raw_version_before_snapshot=before, raw_version_after_snapshot=after)

    initial = dict(leaf=value(leaf), clones=[value(node) for node in nodes])
    held_seeds = [torch.full_like(nodes[-1], scalar) for scalar in (1., -2., 3.)] if sample["seed"] == "held-explicit" else []
    pin.need(bool(held_seeds) == (sample["seed"] == "held-explicit")
             and sample["seed"] in ("held-explicit", "implicit"), "literal fixed seed mode")
    seeds_before = [value(seed) for seed in held_seeds]

    def state():
        return dict(leaf=value(leaf), clones=[value(node) for node in nodes],
                    leaf_gradient=value(leaf.grad),
                    clone_gradients=[value(node.grad) if index in sample["retained"] else None
                                     for index, node in enumerate(nodes)])

    results = []
    held_gradients = []
    for index in range(3):
        if index == 2:
            before = state()
            leaf.grad = None
            for at in sample["retained"]:
                nodes[at].grad = None
            results.append(dict(action="clear", status="success", before=before, after=state()))
        before = state()
        returned = nodes[-1].backward(held_seeds[index] if held_seeds else None, retain_graph=False)
        pin.need(returned is None and leaf.grad is not None
                 and all(nodes[at].grad is not None for at in sample["retained"]),
                 "actual identity backward and all requested retained gradients")
        after = state()
        held_gradients.append(leaf.grad)
        held_gradients.extend(nodes[at].grad for at in sample["retained"])
        pin.need(after["leaf"] == initial["leaf"] and after["clones"] == initial["clones"],
                 "every entire source, intermediate and root remains unchanged")
        results.append(dict(action="backward"+str(index), status="success", before=before, after=after))
    pin.need([row["action"] for row in results] == sample["actions"], "all four events in exact fixed order")
    seeds_after = [value(seed) for seed in held_seeds]
    pin.need(seeds_after == seeds_before, "all held explicit seed values, geometry and identities unchanged")
    observation = dict(id=sample["id"], input_sha256=cases.digest(sample), initial=initial,
        held_seeds_before=seeds_before, held_seeds_after=seeds_after,
        held_gradients_after=[value(gradient) for gradient in held_gradients],
        results=results, calls=len(results), actual_Torch_executed=True, native_executed=False,
        expected_gradient_values_or_versions_calculated_by_host=False,
        native_support_or_new_numerical_qualification_claimed=False)
    held_gradients.clear()
    held_seeds.clear()
    nodes.clear()
    leaf = parent = node = base = backing = None
    gc.collect()
    return observation


raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
    raise ValueError("complete fixed original oracle lifecycle")
source = raw.decode()
edits = [
    ("def collect(torch, pin, helper, cases, sample):", "def historical_unused_collect(torch, pin, helper, cases, sample):", 1),
    ("heptatorch.rankn-minmax.", "heptatorch.f64-clone-chain.", 2),
    ('and len(rows) == fixed["cases"] == 1029', 'and len(rows) == fixed["cases"] == 12', 1),
    ('and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2058,',
     'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 48,', 1),
]
for before, after, count in edits:
    if source.count(before) != count or after in source:
        raise ValueError("one complete actual chain oracle specialization")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(edits):
    if inverse.count(after) != count:
        raise ValueError("complete chain oracle inverse cardinality")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw or ORIGINAL.read_bytes() != raw:
    raise ValueError("every original oracle byte restores")
DERIVATION = dict(original_sha256=ORIGINAL_SHA, effective_sha256=hashlib.sha256(source.encode()).hexdigest(),
    entire_original_source_inverse=True, original_process_library_lock_and_EOF_predicates_unchanged=True,
    cases=12, events=48, backward_calls=36, numerical_qualification_granted=False,
    edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits])
scope = dict(__name__="f64_clone_chain_complete_actual_reference", __file__=str(Path(__file__).resolve()), collect=collect)
exec(compile(source, str(HERE/"derived-reference.py"), "exec", dont_inherit=True, optimize=0), scope)
main = scope["main"]
if __name__ == "__main__":
    main()
