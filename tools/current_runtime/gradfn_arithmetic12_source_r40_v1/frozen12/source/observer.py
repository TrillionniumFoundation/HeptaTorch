"""Frozen twelve Node-family observations from actual public APIs."""
import warnings
_MISSING=object()
def observe(api,factory,case):
    row={"case_id":case["id"],"dtype":case["dtype"],"scenario":case["scenario"],"events":[]}
    held=[]
    def error(e):return {"type":type(e).__name__,"message":str(e)}
    def emit(action,fn):
        try:
            value=fn();row["events"].append({"action":action,"status":"RETURNED","value":value});return value
        except Exception as e:
            row["events"].append({"action":action,"status":"RAISED","error":error(e)});return _MISSING
    def describe(node):
        return None if node is None else {"type":type(node).__name__,"name":node.name()}
    def getter(target):
        node=target.grad_fn;held.append(node);return describe(node)
    def pair(label,target):
        start=len(held);first=emit(label+".grad_fn_1",lambda:getter(target));second=emit(label+".grad_fn_2",lambda:getter(target))
        if first is _MISSING or second is _MISSING:
            row["events"].append({"action":label+".same_object","status":"UNAVAILABLE","reason":"one or both actual getters raised"})
        else:
            emit(label+".same_object",lambda:held[start] is held[start+1])
            emit(label+".same_as_first_held",lambda:held[start] is held[0])
    def gradient(tensor):
        value=tensor.grad
        return None if value is None else {"values":value.tolist(),"shape":list(value.shape),"dtype":str(value.dtype)}
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        try:
            dtype=getattr(api,case["dtype"])
            base=factory.tensor(case["values"],dtype=dtype,requires_grad=True)
            op=case["scenario"]["name"]
            if op=="add":target=base+base
            elif op=="mul":target=base*base
            elif op=="sum":target=base.sum()
            elif op=="neg":target=base.neg()
            elif op=="relu":target=base.relu()
            elif op=="sigmoid":target=base.sigmoid()
            else:raise AssertionError("unplanned operation")
            emit("forward.values",target.tolist)
            emit("forward.shape",lambda:list(target.shape))
            emit("forward.requires_grad",lambda:target.requires_grad)
            emit("forward.is_leaf",lambda:target.is_leaf)
            pair("before_backward",target)
            emit("retain_target",target.retain_grad)
            seed=factory.ones(tuple(target.shape),dtype=dtype)
            for number in (1,2):
                emit("backward_"+str(number),lambda:target.backward(seed,retain_graph=True))
                pair("after_backward_"+str(number),target)
                emit("after_backward_"+str(number)+".base.grad",lambda:gradient(base))
                emit("after_backward_"+str(number)+".target.grad",lambda:gradient(target))
            emit("held_nodes_after_backwards",lambda:[describe(node) for node in held])
            row["status"]="CAPTURED"
        except Exception as e:
            row["status"]="SETUP_OR_OBSERVER_RAISED";row["error"]=error(e)
        row["warnings"]=[{"type":type(item.message).__name__,"message":str(item.message)} for item in captured]
    return row
