#!/usr/bin/env python3
"""Actual fixed-Torch observations for the complete literal rank-N graph probes."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("unchanged_original_tensor_observer", HERE / "original-reference.py")
basis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(basis)
observe = basis.observe

def need(value, message):
    if not value:
        raise ValueError(message)

def tensor(torch, value):
    need(value["dtype"] == 4 and not value.get("offset", 0) and "strides" not in value,
         "the unchanged literal contiguous F64 probe input")
    t = torch.tensor(value["values"], dtype=torch.float64).reshape(value["shape"]).clone()
    t.requires_grad_(bool(value["requires"]))
    return t

def execute(torch, case):
    tensors = {name: tensor(torch, value) for name, value in case["inputs"].items()}
    seed = tensor(torch, case["seed"])
    root_seed = tensor(torch, case["root_seed"])
    row = dict(name=case["name"], spec=case,
        inputs={name: observe(t) for name, t in tensors.items()},
        seed=observe(seed), root_seed=observe(root_seed), operations=[])
    for operation in case["operations"]:
        if operation["kind"] == "matmul":
            value = torch.matmul(tensors[operation["a"]], tensors[operation["b"]])
        else:
            need(operation["operation"] in (14, 15), "unchanged sigmoid/tanh operation")
            value = {14: torch.sigmoid, 15: torch.tanh}[operation["operation"]](tensors[operation["a"]])
        tensors[operation["name"]] = value
        row["operations"].append(dict(operation=operation, tensor=observe(value)))
    root = tensors[case["held_root"]]
    child = tensors[case["operations"][-1]["name"]]
    def gradients():
        return {name: None if tensors[name].grad is None else observe(tensors[name].grad)
                for name, value in case["inputs"].items() if value["requires"]}
    def backward(target, incoming, retain):
        error = None
        try:
            target.backward(incoming, retain_graph=bool(retain))
        except RuntimeError as exc:
            error = dict(type=type(exc).__name__, message=str(exc))
        return dict(exception=error, gradients=gradients())
    row["first_partial"] = backward(root, root_seed, case["partial_retain"])
    need(row["first_partial"]["exception"] is None, "actual held-root first backward succeeds")
    row["child_backward"] = backward(child, seed, 0)
    need((row["child_backward"]["exception"] is None) == bool(case["partial_retain"]),
         "actual child result follows the root retain choice")
    row["after_free_root"] = backward(root, root_seed, 0)
    row["after_free_child"] = backward(child, seed, 0)
    need(row["after_free_root"]["exception"] is not None and
         row["after_free_child"]["exception"] is not None,
         "actual freed root and child both raise RuntimeError")
    row["root_seed_after"] = observe(root_seed)
    row["seed_after"] = observe(seed)
    row["status"] = "OBSERVED_ACTUAL_FIXED_TORCH_HELD58_CASE"
    return row
