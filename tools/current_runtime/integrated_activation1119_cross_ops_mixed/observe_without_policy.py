def _observe_unclassified(torch, state, spec):
    strict, need = state["strict"], state["project"].need
    nodes = _torch_build(torch, state, spec)
    all_labels = labels(spec)
    result = dict(index=spec["index"], family=spec["family"],
        initial=_snapshots(strict, nodes, all_labels + ["seed_root", "seed"]),
        rounds=[], backward_refused=False, initial_aliases=_torch_aliases(nodes, spec))
    output_name = spec["graph"]["output"]
    hidden = None
    if spec["family"] == "mutation":
        target = spec["mutation_target"]
        if target == "hidden-tanh":
            need(spec["graph"]["steps"][0]["operation"] == "tanhshrink",
                 "hidden mutation targets the declared actual tanh result")
            hidden = nodes["n0"].grad_fn.next_functions[1][0]._saved_result
            destination = hidden
            result["hidden_before"] = strict.snapshot(hidden.detach())
        else:
            name = _mutation_label(spec, target)
            destination = nodes[name]
        with torch.no_grad():
            destination.add_(1.0)
        if hidden is not None:
            result["hidden_after"] = strict.snapshot(hidden.detach())
    result["post_action"] = _snapshots(strict, nodes, all_labels + ["seed_root", "seed"])
    dropped = _release_labels(spec)
    result["released_labels"] = dropped
    for name in dropped:
        nodes.pop(name)
    watch = [name for name in all_labels if name not in dropped]
    first_aliases = {}
    number = spec.get("backward_rounds", 1)
    for ordinal in range(number):
        try:
            nodes[output_name].backward(nodes["seed"], retain_graph=True)
        except RuntimeError as exc:
            need(spec["family"] == "mutation",
                 "the reference-only classifier accepts SavedTensor errors only in mutation fixtures")
            need("modified by an inplace operation" in str(exc),
                 "the actual reference error is a saved-version mismatch")
            result.update(backward_refused=True, error=str(exc))
            break
        need("expected_backward_refusal" not in spec,
             "reference-only policy observation precedes the frozen native decision")
        gradients = {}
        aliases = {}
        for name in watch:
            gradient = nodes[name].grad
            need(gradient is not None, "every actual retained gradient is materialized: " + name)
            gradients[name] = strict.snapshot(gradient)
            if name not in first_aliases:
                first_aliases[name] = gradient
            first = first_aliases[name]
            aliases[name] = dict(snapshot=strict.snapshot(first),
                first_object_is_current=first is gradient,
                shares_storage=int(first.untyped_storage()._cdata) ==
                               int(gradient.untyped_storage()._cdata))
        result["rounds"].append(dict(round=ordinal + 1, gradients=gradients, first_aliases=aliases))
    need(spec["family"] == "mutation" and "expected_backward_refusal" not in spec,
         "this classifier observes only the fixed pre-native mutation corpus")
    result["final_forward"] = _snapshots(strict, nodes, watch + ["seed_root", "seed"])
    for name in watch + ["seed_root", "seed"]:
        need(result["final_forward"][name] == result["post_action"][name],
             "actual reference backward leaves each live forward tensor unchanged")
    return result


