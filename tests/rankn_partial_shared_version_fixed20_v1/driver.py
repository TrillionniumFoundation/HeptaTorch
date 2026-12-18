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
    row["status"] = "OBSERVED_ACTUAL_FIXED_TORCH_RANKN_CHAIN"
    return row

# The complete original retained-cycle driver above is preserved byte for byte.
execute_shared_original = execute

def execute(torch, case):
    if case["mode"] == "shared":
        row = execute_shared_original(torch, case)
        row["status"] = "OBSERVED_ACTUAL_FIXED_TORCH_PARTIAL20_CASE"
        return row
    need(case["mode"] == "version6", "explicit fixed shared or version6 scope")
    tensors = {name: tensor(torch, value) for name, value in case["inputs"].items()}
    seed = tensor(torch, case["seed"])
    root_seed = tensor(torch, case["root_seed"])
    row = dict(name=case["name"], spec=case, inputs={name: observe(t) for name,t in tensors.items()},
               seed=observe(seed), root_seed=observe(root_seed), operations=[])
    for operation in case["operations"]:
        if operation["kind"] == "matmul":
            value = torch.matmul(tensors[operation["a"]], tensors[operation["b"]])
        else:
            value = {14:torch.sigmoid, 15:torch.tanh}[operation["operation"]](tensors[operation["a"]])
        tensors[operation["name"]] = value
        row["operations"].append(dict(operation=operation, tensor=observe(value)))
    mutation = case["mutation"]
    need(mutation["kind"] == "fill" and mutation["no_grad"] == 1, "same actual no-grad literal fill")
    with torch.no_grad():
        tensors[mutation["input"]].fill_(mutation["value"])
    row["inputs_after_mutation"] = {name:observe(tensors[name]) for name in case["inputs"]}
    need(row["inputs_after_mutation"][mutation["input"]]["version"] ==
         row["inputs"][mutation["input"]]["version"] + 1, "one actual input version increment")
    root = tensors[case["held_root"]]
    child = tensors[case["operations"][-1]["name"]]
    def gradients():
        return {name:None if tensors[name].grad is None else observe(tensors[name].grad)
                for name,value in case["inputs"].items() if value["requires"]}
    def backward(target, incoming, retain):
        error = None
        try:
            target.backward(incoming, retain_graph=bool(retain))
        except RuntimeError as exc:
            error = dict(type=type(exc).__name__, message=str(exc))
        return dict(exception=error, gradients=gradients())
    row["first_error"] = backward(child, seed, case["partial_retain"])
    row["root_error"] = backward(root, root_seed, 0)
    row["second_error"] = backward(child, seed, case["partial_retain"])
    for phase in ("first_error", "root_error"):
        need(row[phase]["exception"] is not None and
             "modified by an inplace operation" in row[phase]["exception"]["message"],
             "actual late and root Saved version errors")
    need(row["second_error"]["exception"] is not None, "actual second child failure")
    message = row["second_error"]["exception"]["message"]
    need(("modified by an inplace operation" in message) if case["partial_retain"] else
         ("Trying to backward through the graph a second time" in message),
         "actual second child follows retained or consumed Saved policy")
    row["seed_after"] = observe(seed)
    row["root_seed_after"] = observe(root_seed)
    row["status"] = "OBSERVED_ACTUAL_FIXED_TORCH_PARTIAL20_CASE"
    return row
