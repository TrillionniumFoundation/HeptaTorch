"""Identical named-SGD scenarios for the pinned source oracle and HIA client."""
import copy

KINDS = (
    "named_list", "named_generator", "named_module", "named_groups",
    "explicit_names", "tuple_overrides_names", "tuple_extra_field", "nonstring_duplicate_names",
    "mixed_within_error", "mixed_groups_error", "mixed_groups_reverse_error",
    "named_add", "named_to_unnamed_error", "unnamed_to_named_error",
    "named_roundtrip", "unnamed_into_named", "named_into_unnamed", "named_into_named",
    "names_deepcopy", "names_do_not_reorder", "names_group_inherit", "names_mixed_loaded",
    "checkpoint_error_atomic", "momentum_roundtrip", "state_dict_name_alias",
    "plain_regression", "invalid_named_tensor", "short_tuple_error",
)


def plan():
    return [{"name": dtype + "_" + kind, "dtype": dtype, "kind": kind}
            for dtype in ("float32", "float64") for kind in KINDS]


def exercise(lib, SGD, tensor, case):
    dtype = getattr(lib, case["dtype"])
    parameters = [tensor([2.0, 3.0], dtype=dtype, requires_grad=True),
                  tensor([4.0, 5.0], dtype=dtype, requires_grad=True)]
    gradients = [tensor([4.0, 6.0], dtype=dtype), tensor([8.0, 10.0], dtype=dtype)]
    for parameter, gradient in zip(parameters, gradients):
        parameter.grad = gradient
    kind = case["kind"]

    def names(prefix="layer"):
        return [(prefix + ".weight", parameters[0]), (prefix + ".bias", parameters[1])]

    def build(named=True, *, groups=False, momentum=0.0, prefix="layer"):
        if groups:
            rows = [{"params": [entry], "lr": lr}
                    for entry, lr in zip(names(prefix) if named else parameters, (0.125, 0.25))]
        else:
            rows = names(prefix) if named else parameters
        return SGD(rows, lr=0.125, momentum=momentum)

    def snapshot(optimizer):
        state = optimizer.state_dict()
        groups = []
        for group in state["param_groups"]:
            row = {"params": list(group["params"]), "lr": group["lr"], "momentum": group["momentum"],
                   "param_names_present": "param_names" in group}
            if "param_names" in group:
                row["param_names"] = copy.deepcopy(group["param_names"])
            groups.append(row)
        states = []
        for key, values in sorted(state["state"].items()):
            row = {"parameter_id": key, "fields": sorted(values)}
            if "momentum_buffer" in values:
                buffer = values["momentum_buffer"]
                row["momentum_buffer"] = buffer.tolist()
                row["dtype"] = "float64" if buffer.dtype is lib.float64 else "float32"
            states.append(row)
        return {"groups": groups, "state": states, "parameters": [p.tolist() for p in parameters]}

    def rejected(action, optimizer=None):
        before = snapshot(optimizer) if optimizer is not None else None
        try:
            action()
        except Exception as error:
            outcome = type(error).__name__
        else:
            outcome = None
        result = {"error_type": outcome, "parameters": [p.tolist() for p in parameters]}
        if optimizer is not None:
            after = snapshot(optimizer)
            result.update(before=before, after=after, unchanged=before == after)
        return result

    if kind == "mixed_within_error":
        return rejected(lambda: SGD([names()[0], parameters[1]], lr=0.125))
    if kind in ("mixed_groups_error", "mixed_groups_reverse_error"):
        rows = [{"params": [names()[0]]}, {"params": [parameters[1]]}]
        if kind == "mixed_groups_reverse_error":
            rows.reverse()
        return rejected(lambda: SGD(rows, lr=0.125))
    if kind == "invalid_named_tensor":
        return rejected(lambda: SGD([("bad", 7)], lr=0.125))
    if kind == "short_tuple_error":
        return rejected(lambda: SGD([("weight",)], lr=0.125))
    if kind == "named_to_unnamed_error":
        optimizer = SGD([parameters[0]], lr=0.125)
        return rejected(lambda: optimizer.add_param_group({"params": [names()[1]]}), optimizer)
    if kind == "unnamed_to_named_error":
        optimizer = SGD([names()[0]], lr=0.125)
        return rejected(lambda: optimizer.add_param_group({"params": [parameters[1]]}), optimizer)

    if kind == "named_generator":
        optimizer = SGD((item for item in names()), lr=0.125)
    elif kind == "named_module":
        module = lib.nn.Module()
        sources = list(parameters)
        module.weight = lib.nn.Parameter(sources[0])
        module.bias = lib.nn.Parameter(sources[1])
        parameters[:] = [module.weight, module.bias]
        for parameter, gradient in zip(parameters, gradients):
            parameter.grad = gradient
        optimizer = SGD(module.named_parameters(), lr=0.125)
    elif kind == "named_groups":
        optimizer = build(groups=True)
    elif kind == "explicit_names":
        optimizer = SGD([{"params": parameters, "param_names": ["manual.a", "manual.b"]}], lr=0.125)
    elif kind == "tuple_overrides_names":
        optimizer = SGD([{"params": names(), "param_names": ["stale.a", "stale.b"]}], lr=0.125)
    elif kind == "tuple_extra_field":
        optimizer = SGD([(name, parameter, "ignored") for name, parameter in names()], lr=0.125)
    elif kind == "nonstring_duplicate_names":
        optimizer = SGD([(7, parameter) for parameter in parameters], lr=0.125)
    elif kind == "named_add":
        optimizer = SGD([names()[0]], lr=0.125)
        optimizer.add_param_group({"params": [names()[1]], "lr": 0.25})
    elif kind == "plain_regression":
        optimizer = build(False)
    elif kind == "state_dict_name_alias":
        optimizer = build()
        exported = optimizer.state_dict()
        exported["param_groups"][0]["param_names"][0] = "edited-through-export"
        optimizer.step()
        result = snapshot(optimizer)
        result["name_list_shared_with_export"] = (exported["param_groups"][0]["param_names"]
                                                 is optimizer.param_groups[0]["param_names"])
        return result
    elif kind in {"named_roundtrip", "unnamed_into_named", "named_into_unnamed", "named_into_named",
                  "names_deepcopy", "names_do_not_reorder", "names_group_inherit", "names_mixed_loaded",
                  "checkpoint_error_atomic", "momentum_roundtrip"}:
        grouped = kind in ("names_group_inherit", "names_mixed_loaded")
        source = build(kind != "unnamed_into_named", groups=grouped,
                       momentum=0.5 if kind == "momentum_roundtrip" else 0.0, prefix="saved")
        source.step()
        saved = source.state_dict()
        optimizer = build(kind not in ("named_into_unnamed", "names_mixed_loaded"), groups=grouped, prefix="current")
        if kind == "names_do_not_reorder":
            saved["param_groups"][0]["param_names"] = ["saved.bias", "saved.weight"]
        if kind in ("names_group_inherit", "names_mixed_loaded"):
            del saved["param_groups"][1]["param_names"]
        if kind == "checkpoint_error_atomic":
            saved["param_groups"][0]["params"].pop()
            return rejected(lambda: optimizer.load_state_dict(saved), optimizer)
        optimizer.load_state_dict(saved)
        result = {"after_load": snapshot(optimizer)}
        if kind == "names_deepcopy":
            saved["param_groups"][0]["param_names"][0] = "checkpoint-only-edit"
            result["loaded_name_list_independent"] = (optimizer.param_groups[0]["param_names"]
                                                    is not saved["param_groups"][0]["param_names"])
        optimizer.step()
        result["after_step"] = snapshot(optimizer)
        return result
    else:
        if kind != "named_list":
            raise ValueError("unknown frozen scenario: " + kind)
        optimizer = build()
    optimizer.step()
    return snapshot(optimizer)
