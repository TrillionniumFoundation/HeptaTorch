"""Exact public grad_fn observations. No graph-name or derivative computation in Python.

The event order is intentional. Pre-getter snapshots omit is_leaf because that
property may refresh view history. Separate is_leaf-first and no-touch cases
measure that effect. The old output is made before mutation, and it receives
two actual backward calls. A held Node is never mapped from a numeric op kind.
"""
import warnings

_MISSING=object()
def observe(api,factory,case):
    row={"case_id":case["id"],"dtype":case["dtype"],"scenario":case["scenario"],"events":[]}
    held_nodes=[]
    def error(exc):return {"type":type(exc).__name__,"message":str(exc)}
    def emit(action,fn):
        try:
            value=fn();row["events"].append({"action":action,"status":"RETURNED","value":value});return value
        except Exception as exc:
            row["events"].append({"action":action,"status":"RAISED","error":error(exc)});return _MISSING
    def node_value(node):
        if node is None:return None
        result={"type":type(node).__name__}
        try:result["name"]=node.name()
        except Exception as exc:result["name_error"]=error(exc)
        return result
    def reading_context():
        return api.enable_grad()if case["scenario"]["query_grad_mode"]=="enable_grad"else api.no_grad()
    def read_is_leaf(target):
        with reading_context():return target.is_leaf
    def get_node(action,target):
        try:
            with reading_context():node=target.grad_fn
            if node is not None:held_nodes.append(node)
            row["events"].append({"action":action,"status":"RETURNED","value":node_value(node)})
            return node
        except Exception as exc:
            row["events"].append({"action":action,"status":"RAISED","error":error(exc)});return _MISSING
    def query_pair(label,target,preheld):
        first=get_node(label+".grad_fn_1",target)
        second=get_node(label+".grad_fn_2",target)
        if first is _MISSING or second is _MISSING:
            row["events"].append({"action":label+".same_object","status":"UNAVAILABLE","reason":"one or both actual getters raised"})
        else:row["events"].append({"action":label+".same_object","status":"RETURNED","value":first is second})
        if case["scenario"]["prehold"]:
            if first is _MISSING or preheld is _MISSING:
                row["events"].append({"action":label+".same_as_preheld","status":"UNAVAILABLE","reason":"one or both actual getters raised"})
            else:row["events"].append({"action":label+".same_as_preheld","status":"RETURNED","value":first is preheld})
    def gradient(tensor):
        grad=tensor.grad
        if grad is None:return None
        return {"values":grad.tolist(),"shape":list(grad.shape),"strides":list(grad.stride()),
                "version":grad._version,"requires_grad":grad.requires_grad,"dtype":str(grad.dtype)}
    def snapshot(label,target,base,left):
        for name,tensor in(("target",target),("base",base),("left",left)):
            emit(label+"."+name+".version",lambda tensor=tensor:tensor._version)
            emit(label+"."+name+".requires_grad",lambda tensor=tensor:tensor.requires_grad)
            emit(label+"."+name+".retains_grad",lambda tensor=tensor:tensor.retains_grad)
            emit(label+"."+name+".grad",lambda tensor=tensor:gradient(tensor))
    with warnings.catch_warnings(record=True)as captured:
        warnings.simplefilter("always")
        try:
            spec=case["scenario"];dtype=getattr(api,case["dtype"])
            base=factory.tensor(case["base_values"],dtype=dtype,requires_grad=spec["base_requires_grad"])
            kind=spec["create"]
            if kind=="leaf":target=base
            elif kind=="transpose":target=base.transpose(0,1)
            elif kind=="no_grad_transpose":
                with api.no_grad():target=base.transpose(0,1)
            elif kind=="view_spec":
                args=spec["args"]
                if spec["view_op"]=="transpose":target=base.transpose(args["dim0"],args["dim1"])
                elif spec["view_op"]=="permute":target=base.permute(args["dims"])
                elif spec["view_op"]=="as_strided":target=base.as_strided(args["shape"],args["strides"])
                else:raise AssertionError("unplanned exact public view operation")
            elif kind=="detach":target=base.transpose(0,1).detach()
            elif kind=="detach_requires":target=base.transpose(0,1).detach().requires_grad_(True)
            elif kind in("clone_leaf","clone_untracked"):target=base.clone()
            elif kind=="clone_transpose":target=base.transpose(0,1).clone()
            else:raise AssertionError("unplanned construction")
            left=factory.zeros(case["target_shape"],dtype=dtype,requires_grad=True)
            if spec["retain_target"]:emit("retain_target",lambda:target.retain_grad())
            old=api.add(left,target,alpha=case["alpha"])
            seed=factory.ones(case["target_shape"],dtype=dtype)
            snapshot("constructed",target,base,left)
            preheld=get_node("pre_mutation.grad_fn",target)if spec["prehold"]else _MISSING
            if spec["mutation"]is not None:
                def mutate():
                    selected=base if spec["mutation"]=="base"else target
                    with api.no_grad():result=selected.fill_(case["fill_value"])
                    return {"same_object":result is selected}
                emit("mutation."+spec["mutation"]+".no_grad_fill",mutate)
            snapshot("before_touch",target,base,left)
            if spec["order"]=="is_leaf_first":emit("before_grad_fn.is_leaf",lambda:read_is_leaf(target))
            if spec["order"]!="no_touch":
                query_pair("touch",target,preheld)
                emit("after_grad_fn.is_leaf",lambda:read_is_leaf(target))
            snapshot("after_touch",target,base,left)
            for index in range(2):
                emit("old_backward_"+str(index+1),lambda:old.backward(seed,retain_graph=True))
                snapshot("after_old_backward_"+str(index+1),target,base,left)
            query_pair("after_both_backwards",target,preheld)
            emit("after_both_backwards.is_leaf",lambda:read_is_leaf(target))
            if spec["prehold"]and preheld is not _MISSING:
                emit("preheld_node_after_backwards",lambda:node_value(preheld))
            snapshot("final",target,base,left)
            row["status"]="CAPTURED"
        except Exception as exc:
            row["status"]="SETUP_OR_OBSERVER_RAISED";row["error"]=error(exc)
        row["warnings"]=[{"type":type(item.message).__name__,"message":str(item.message)}for item in captured]
    return row
