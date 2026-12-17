#!/usr/bin/env python3
"""Observe exact public Tensor semantics for the original finite elementary matmul18."""


def snapshot(torch, tensor):
    raw = bytes(tensor.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
    storage = bytes(tensor.untyped_storage())
    return dict(dtype=4, element_size=tensor.element_size(), shape=list(tensor.shape),
                numel=tensor.numel(), strides=list(tensor.stride()), storage_offset=tensor.storage_offset(),
                storage_bytes=tensor.untyped_storage().nbytes(), storage_hex=storage.hex(), logical_hex=raw.hex(),
                requires_grad=bool(tensor.requires_grad), is_leaf=bool(tensor.is_leaf),
                retains_grad=bool(tensor.retains_grad), is_view=bool(tensor._is_view()), version=tensor._version)


def reference_case(torch, spec):
    def root(shape, values, requires):
        return torch.tensor(values, dtype=torch.float64).reshape(shape).clone().requires_grad_(requires)

    a = root(spec["a"], spec["av"], True)
    b = root(spec["b"], spec["bv"], True)
    result = dict(spec=spec, initial=[snapshot(torch, a), snapshot(torch, b)], snapshots={}, cycles=[], held=[])
    source = a if spec["side"] == "left" else b
    if spec["family"] == "neg":
        elementary = torch.neg(source)
    elif spec["family"] == "square":
        elementary = torch.square(source)
    elif spec["family"] == "multiply_right":
        constant = root([], [spec["right_scalar"]], False)
        elementary = torch.mul(source, constant)
    else:
        raise ValueError("exact original elementary family")
    result["snapshots"]["elementary"] = snapshot(torch, elementary)
    elementary.retain_grad()
    left = elementary if spec["side"] == "left" else a
    right = elementary if spec["side"] == "right" else b
    y = torch.matmul(left, right)
    result["snapshots"]["matmul"] = snapshot(torch, y)
    y.retain_grad()
    seed = root(list(y.shape), [1 + i % 3 for i in range(y.numel())], False)
    targets = [("a", a), ("b", b), ("elementary", elementary), ("matmul", y)]
    held = []
    if spec["cycles"] != 3:
        raise ValueError("exact original three backward cycles")
    for cycle in range(3):
        y.backward(seed, retain_graph=cycle < 2)
        observed = {}
        for name, target in targets:
            if target.grad is None:
                raise ValueError("all leaf and retained gradients must exist")
            observed[name] = snapshot(torch, target.grad)
            if cycle == 0 and name in ("a", "b"):
                held.append((name, target.grad))
        result["cycles"].append(observed)
        if cycle == 0:
            a.grad = None
            b.grad = None
            if a.grad is not None or b.grad is not None:
                raise ValueError("original clear-binding step")
    result["held"] = [dict(name=name, snapshot=snapshot(torch, gradient)) for name, gradient in held]
    try:
        y.backward(seed, retain_graph=False)
    except RuntimeError as error:
        result["freed_graph"] = dict(exception=type(error).__name__, message=str(error))
    else:
        raise ValueError("the original released matmul graph must reject another backward")
    result["final_leaves"] = [snapshot(torch, a), snapshot(torch, b)]
    result["status"] = "OBSERVED_COMPLETE_ORIGINAL18_CASE"
    return result
