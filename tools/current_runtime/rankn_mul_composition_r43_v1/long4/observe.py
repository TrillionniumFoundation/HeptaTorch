"""Shared actual-Torch/native observation for large rank-N Mul graphs."""
def full_error(error):
    chain, seen, item = [], set(), error
    while item is not None and id(item) not in seen:
        seen.add(id(item))
        chain.append({"type":type(item).__module__+"."+type(item).__qualname__,
                      "message":str(item),"native_status":getattr(item,"status",None)})
        item = item.__cause__ if item.__cause__ is not None else item.__context__
    return {"type":type(error).__name__,"message":str(error),"chain":chain}

def observe_case(backend, case):
    shape = case["shape"]
    a = backend.tensor(case["left_values"],shape,True)
    b = backend.tensor(case["right_values"],shape,True)
    tensors = {"a":a,"b":b}
    nodes = []
    if case["kind"] == "chain20":
        y = a
        for i in range(20):
            y = backend.multiply(y,b)
            nodes.append(y)
            tensors["mul_"+str(i+1).zfill(2)] = y
    elif case["kind"] == "wide17":
        branches = []
        for i in range(17):
            t = backend.multiply(a,b)
            branches.append(t);nodes.append(t)
            tensors["branch_"+str(i+1).zfill(2)] = t
        y = branches[0]
        for i, t in enumerate(branches[1:],1):
            y = backend.multiply(y,t)
            nodes.append(y)
            tensors["combine_"+str(i).zfill(2)] = y
    else:
        raise AssertionError("unknown frozen topology")
    assert len(nodes) == case["mul_nodes"]
    for t in nodes:
        backend.retain_grad(t)
    observation = {"mul_nodes":len(nodes),
                   "forward":{name:backend.describe(t)for name,t in tensors.items()},
                   "backwards":[],"errors":[]}
    held = None
    for i, values in enumerate(case["seeds"]):
        seed = backend.tensor(values,shape,False)
        backend.backward(y,seed,i==0)
        current = {name:backend.grad(t)for name,t in tensors.items()}
        observation["backwards"].append({
            "seed":backend.describe(seed),"retain_graph":i==0,
            "gradients":{name:backend.describe(t)for name,t in current.items()},
            "held":None if held is None else {name:backend.describe(t)for name,t in held.items()},
            "same_as_previous":None if held is None else {
                name:{"object":t is held[name],
                      "storage":backend.storage_key(t)==backend.storage_key(held[name])}
                for name,t in current.items()},
            "forward":{name:backend.describe(t)for name,t in tensors.items()}})
        held = current
    return observation, {"native_public_handle_lifetime_is_separately_verified":True,
                         "topology":case["kind"],"all_computed_nodes_retained":True}
