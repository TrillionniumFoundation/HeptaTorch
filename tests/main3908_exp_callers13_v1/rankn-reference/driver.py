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
    need(value["dtype"] == 0 and not value.get("offset", 0) and "strides" not in value,
         "the unchanged literal contiguous F32 probe input")
    t = torch.tensor(value["values"], dtype=torch.float32).reshape(value["shape"]).clone()
    t.requires_grad_(bool(value["requires"]))
    return t

def execute(torch, case):
    tensors = {name: tensor(torch, value) for name, value in case["inputs"].items()}
    seed = tensor(torch, case["seed"])
    row = dict(name=case["name"], spec=case, inputs={name: observe(t) for name, t in tensors.items()},
               seed=observe(seed), operations=[], cycles=[], held=[], after_free_exception=None)
    for operation in case["operations"]:
        if operation["kind"] == "matmul":
            value = torch.matmul(tensors[operation["a"]], tensors[operation["b"]])
        else:
            need(operation["operation"] in (14, 15), "the unchanged sigmoid/tanh population")
            value = {14: torch.sigmoid, 15: torch.tanh}[operation["operation"]](tensors[operation["a"]])
        tensors[operation["name"]] = value
        row["operations"].append(dict(operation=operation, tensor=observe(value)))
    y = tensors[case["operations"][-1]["name"]]
    held = {}
    for cycle in range(2):
        error = None
        try:
            y.backward(seed, retain_graph=(cycle == 0))
        except RuntimeError as exc:
            error = dict(type=type(exc).__name__, message=str(exc))
        gradients = {}
        for name, value in case["inputs"].items():
            if value["requires"]:
                gradient = tensors[name].grad
                gradients[name] = None if gradient is None else observe(gradient)
        row["cycles"].append(dict(exception=error, gradients=gradients))
        if error:
            break
        if cycle == 0:
            for name, value in case["inputs"].items():
                if value["requires"] and tensors[name].grad is not None:
                    held[name] = tensors[name].grad
                    tensors[name].grad = None
    row["held"] = {name: observe(value) for name, value in held.items()}
    try:
        y.backward(seed)
    except RuntimeError as exc:
        row["after_free_exception"] = dict(type=type(exc).__name__, message=str(exc))
    need(len(row["cycles"]) == 2 and not any(x["exception"] for x in row["cycles"])
         and row["after_free_exception"] is not None, "actual retained, freed, and error behavior")
    row["seed_after"] = observe(seed)
    row["status"] = "OBSERVED_ACTUAL_FIXED_TORCH_RANKN_F32_CHAIN"
    return row
