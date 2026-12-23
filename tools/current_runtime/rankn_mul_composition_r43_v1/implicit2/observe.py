"""Shared actual-Torch/native observation for a scalar rank-N Mul chain."""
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
    a = backend.tensor([0.75],shape,True)
    b = backend.tensor([1.25],shape,True)
    c = backend.tensor([-0.5],shape,True)
    p = backend.multiply(a,b)
    y = backend.multiply(p,c)
    backend.retain_grad(p);backend.retain_grad(y)
    tensors = {"a":a,"b":b,"c":c,"p":p,"y":y}
    observation = {"forward":{name:backend.describe(t)for name,t in tensors.items()},
                   "backwards":[],"errors":[]}
    held = None
    for i, value in enumerate(case["seeds"]):
        seed = None if value is None else backend.tensor([value],shape,False)
        backend.backward(y,seed,i==0)
        current = {name:backend.grad(t)for name,t in tensors.items()}
        observation["backwards"].append({
            "implicit":seed is None,"retain_graph":i==0,
            "gradients":{name:backend.describe(t)for name,t in current.items()},
            "held":None if held is None else {name:backend.describe(t)for name,t in held.items()},
            "same_as_previous":None if held is None else {
                name:{"object":t is held[name],
                      "storage":backend.storage_key(t)==backend.storage_key(held[name])}
                for name,t in current.items()},
            "forward":{name:backend.describe(t)for name,t in tensors.items()}})
        held = current
    return observation, {"native_public_handle_lifetime_is_separately_verified":True}
