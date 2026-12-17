"""Actual fixed Torch observations for the eight frozen rank-N detach cases."""
def need(value, message):
    if not value:
        raise ValueError(message)

def strides(shape):
    value = 1
    result = []
    for dimension in reversed(shape):
        result.append(value)
        value *= max(dimension, 1)
    return result[::-1]

def tensor(torch, spec):
    dtype = {0: torch.float32, 4: torch.float64}[spec["dtype"]]
    storage = torch.tensor(spec["values"], dtype=dtype, device="cpu")
    result = storage.as_strided(spec["shape"], spec.get("strides", strides(spec["shape"])), spec.get("offset", 0)).detach()
    result.requires_grad_(bool(spec["requires"]))
    return result

def snapshot(torch, value):
    raw = bytes(value.detach().reshape(-1).clone(memory_format=torch.contiguous_format).view(torch.uint8).tolist())
    return dict(dtype={torch.float32: 0, torch.float64: 4}[value.dtype], element_size=value.element_size(),
        shape=list(value.shape), strides=list(value.stride()), numel=value.numel(), storage_offset=value.storage_offset(),
        storage_bytes=value.untyped_storage().nbytes(), version=value._version, requires_grad=bool(value.requires_grad),
        is_leaf=bool(value.is_leaf), is_view=bool(value._is_view()), retains_grad=bool(value.retains_grad),
        logical_hex=raw.hex(), storage_hex=bytes(value.untyped_storage()).hex())

def reference_case(torch, spec):
    snap = {}
    row = dict(name=spec["name"], spec=spec, snapshots=snap, detach_operations=0, requires_grad_enables=0,
        backward_attempts=0, successful_backward_operations=0, original_graph_backward_operations=0,
        source_release_groups=0)
    def shot(name, value):
        result = snapshot(torch, value)
        need(len(result) == 14, "complete original public field population")
        snap[name] = result
        return result
    a = tensor(torch, spec["a"])
    shot("a_initial", a)
    b = tensor(torch, spec["b"])
    target = torch.matmul(a, b) if spec["kind"] == "graph" else a
    before = shot("source_before_detach", target)
    d = target.detach()
    row["detach_operations"] += 1
    after = shot("detached", d)
    need(d is not target and d.untyped_storage()._cdata == target.untyped_storage()._cdata,
         "distinct actual Tensor with the same complete Storage")
    need(after == dict(before, requires_grad=False, is_leaf=True, is_view=False, retains_grad=False),
         "all actual detached fields and storage bytes")
    need(shot("source_after_detach", target) == before, "actual source unchanged by detach")
    need(d.requires_grad_() is d, "same actual detached Tensor becomes a leaf")
    row["requires_grad_enables"] += 1
    enabled = shot("detached_enabled", d)
    need(enabled == dict(after, requires_grad=True), "only the detached requires flag changes")
    z = torch.matmul(d, b)
    shot("new_graph_output", z)
    seed = tensor(torch, spec["seed"])
    shot("seed", seed)
    row["backward_attempts"] += 1
    z.backward(seed, retain_graph=False)
    row["successful_backward_operations"] += 1
    gd = d.grad
    need(gd is not None, "actual new detached leaf has a gradient")
    gradient = shot("detached_gradient", gd)
    need(a.grad is None, "detached graph has no path to the original leaf")
    row["original_leaf_gradient_unset_after_detached_backward"] = True
    need(shot("source_after_detached_backward", target) == before,
         "actual independent backward preserves every original source field")
    if spec["kind"] == "graph":
        row["backward_attempts"] += 1
        target.backward(seed, retain_graph=False)
        row["successful_backward_operations"] += 1
        row["original_graph_backward_operations"] += 1
        ga = a.grad
        need(ga is not None, "actual original graph still has an independent leaf gradient")
        shot("original_gradient", ga)
        need(ga.untyped_storage()._cdata != gd.untyped_storage()._cdata, "two independently owned actual gradient storages")
        ga = None
    z = None
    target = None
    a = None
    b = None
    row["source_release_groups"] += 1
    need(shot("alias_after_sources_released", d) == enabled, "actual alias survives dropping the old source and graph")
    need(shot("held_gradient_after_sources_released", gd) == gradient, "held actual gradient survives old source release")
    d2 = d.detach()
    row["detach_operations"] += 1
    second = shot("second_detached_alias", d2)
    need(d2 is not d and d2.untyped_storage()._cdata == d.untyped_storage()._cdata
         and d2.grad is None and second == after, "second actual detach shares data without a gradient binding")
    d = None
    need(shot("second_alias_after_leaf_release", d2) == second, "actual second alias survives dropping the detached leaf")
    need(shot("held_gradient_after_leaf_release", gd) == gradient, "held actual gradient survives its leaf")
    need(len(snap) == (15 if spec["kind"] == "graph" else 14), "all literal actual public observations")
    row["status"] = "OBSERVED_COMPLETE_RANKN_DETACH8_CASE"
    return row
