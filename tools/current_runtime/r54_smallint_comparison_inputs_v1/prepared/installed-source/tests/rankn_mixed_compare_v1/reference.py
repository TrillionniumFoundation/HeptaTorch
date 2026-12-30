#!/usr/bin/env python3
"""Actual fixed Torch comparisons, including existing differentiable inputs."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_minmax_v1/reference.py"
ORIGINAL_SHA256 = '39c9c306ed9ff2261e51bd9083599bfba9f33ff41bde9d58f69164ed44f65439'
EDITS = (('def collect(torch, pin, helper, cases, sample):', 'def collect_noad(torch, pin, helper, cases, sample):'), ('observed["dtype"] == common_dtype', 'observed["dtype"] == "torch.bool"'), ('heptatorch.rankn-minmax.', 'heptatorch.rankn-mixed-compare.'), ('1029', '1125'), ('2058', '6750'))
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete frozen actual binary reference collector")
source = raw.decode()
for before, after in EDITS:
    if before not in source or after in source:
        raise ValueError("exact complete reference specialization")
    source = source.replace(before, after)
inverse = source
for before, after in reversed(EDITS):
    inverse = inverse.replace(after, before)
if inverse.encode() != raw:
    raise ValueError("complete original reference collector inverse")
scope = dict(__name__="mixed_compare_actual_reference_core", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-reference.py"), "exec"), scope)
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, derived_sha256=hashlib.sha256(source.encode()).hexdigest(),
                  complete_original_inverse=True)


def collect_gradient(torch, pin, helper, cases, sample):
    import gc
    tensors, tracked, roots, backings, bases = [], [], [], [], []
    config = sample["gradient"]
    gradient_root = gradient_view = gradient_source = None
    for index, recipe in enumerate(sample["tensors"]):
        if index and sample.get("same_input"):
            pin.need(config["position"] == 0 and recipe == sample["tensors"][0], "exact same gradient source")
            tensors.append(tensors[0])
            continue
        backing = bytearray.fromhex(recipe["physical_hex"])
        base = torch.frombuffer(backing, dtype=getattr(torch, cases.DTYPES[recipe["dtype"]]))
        root = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
        pin.need(helper.snapshot(root, pin) == cases.snapshot(recipe), "complete actual gradient-input factory bytes")
        value = root
        if index == config["position"]:
            root.requires_grad_()
            gradient_root = root
            if "view" in config["mode"]:
                geometry = config["view"]
                value = torch.as_strided(value, geometry["shape"], geometry["strides"], geometry["offset"])
                gradient_view = value
                tracked.append(value)
            if "clone" in config["mode"]:
                value = value.clone(memory_format=torch.preserve_format)
            gradient_source = value
        tensors.append(value); tracked.extend([root, value]); roots.append(root)
        bases.append(base); backings.append(backing)
    del root, base, backing, value
    initial = [helper.snapshot(tensor, pin) for tensor in tensors]
    identities = [helper.identity(tensor) for tensor in tensors]
    tracked_before = [(helper.snapshot(tensor, pin), helper.identity(tensor)) for tensor in tracked]
    state = lambda tensor: None if tensor is None else dict(snapshot=helper.snapshot(tensor, pin), identity=helper.identity(tensor))
    gradient_states = dict(leaf=state(gradient_root), view=state(gradient_view), source=state(gradient_source))
    pin.need(gradient_root.grad is None and gradient_source.requires_grad, "actual existing gradient source without accumulated grad")
    common_dtype = str(torch.result_type(tensors[0], tensors[1]))
    results, outputs = [], []
    for action in sample["actions"]:
        operation = cases.ACTIONS[action]
        result = getattr(torch, operation)(tensors[0], tensors[1])
        observed, identity = helper.snapshot(result, pin), helper.identity(result)
        pin.need(observed["dtype"] == "torch.bool" and not observed["is_view"] and observed["version"] == 0
                 and not identity["requires_grad"] and identity["grad_fn"] is None, "actual independent nondifferentiable Bool result")
        pin.need(all(identity["storage_impl"] != before["storage_impl"] for before in identities)
                 and all(identity["storage_impl"] != row["identity"]["storage_impl"] for row in results),
                 "independent Bool Storage for each comparison")
        pin.need([(helper.snapshot(tensor, pin), helper.identity(tensor)) for tensor in tracked] == tracked_before
                 and gradient_root.grad is None, "all real input/leaf/view/clone bytes and AD identities remain unchanged")
        results.append(dict(action=action, operation=operation, status="success", snapshot=observed, identity=identity, native_status=0))
        outputs.append(result)
    tensors.clear(); tracked.clear(); roots.clear(); bases.clear(); backings.clear()
    gradient_root = gradient_view = gradient_source = None
    gc.collect()
    for result, row in zip(outputs, results):
        pin.need(helper.snapshot(result, pin) == row["snapshot"], "all Bool outputs survive gradient graph inputs")
    return dict(id=sample["id"], input_sha256=cases.digest(sample), sources=initial, source_identities=identities,
                common_dtype=common_dtype, results=results, calls=len(results), inputs_unchanged=True,
                outputs_survive_inputs=True, same_input=bool(sample.get("same_input")),
                gradient_input=True, gradient_states=gradient_states, input_gradients_unchanged=True)


def collect(torch, pin, helper, cases, sample):
    if "gradient" in sample:
        return collect_gradient(torch, pin, helper, cases, sample)
    return scope["collect_noad"](torch, pin, helper, cases, sample)


scope["collect"] = collect
main = scope["main"]

if __name__ == "__main__":
    main()
