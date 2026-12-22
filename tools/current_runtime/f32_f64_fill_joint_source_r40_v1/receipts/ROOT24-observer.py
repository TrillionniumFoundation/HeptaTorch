"""Independent retain-epoch observations. Tensor results come only from the selected native image."""
import warnings
def observe(api,session,case):
    held=[];checks=[];released=[]
    row={"dtype":case["dtype"],"scenario":case["scenario"],"steps":[]}
    def own(label,t):
        if t is not None and not any(x is t for _,x in held):held.append((label,t))
        return t
    def error(e):return {"type":type(e).__name__,"message":str(e)}
    def grad(t,label):
        g=own(label+"_grad",t.grad)
        if g is None:return None
        m=g.metadata()
        return {"values":g.tolist(),"stride":list(m.strides),"version":m.version,"requires_grad":m.requires_grad}
    def untouched_version(v):
        try:return v._version
        except AttributeError as e:return {"availability":"UNAVAILABLE","error":error(e),"substituted_metadata":False}
    def snapshot(v,base,left):
        return {"view_grad":grad(v,"view"),"base_grad":grad(base,"base"),"left_grad":grad(left,"left"),
                "retains_grad":v.retains_grad,"version":untouched_version(v)}
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            dtype=getattr(api,case["dtype"]);spec=case["scenario"]
            base=own("base",session.tensor([[1.,2.],[3.,4.],[5.,6.]],dtype=dtype,requires_grad=True))
            left=own("left",session.zeros((2,3),dtype=dtype,requires_grad=True))
            v=own("view",base.transpose(0,1))
            if not spec.get("late"):v.retain_grad()
            old=own("old",api.add(left,v,alpha=3.0))
            seed=own("seed",session.ones((2,3),dtype=dtype))
            if spec.get("first_backward"):
                old.backward(seed,retain_graph=True);row["steps"].append({"at":"before_mutation",**snapshot(v,base,left)})
            if spec["mutate"]:
                with api.no_grad():(v if spec.get("via_view") else base).fill_(-3.)
            if spec["touch"]=="is_leaf":row["touch"]=v.is_leaf
            if spec["touch"]=="grad_fn":row["touch"]=type(v.grad_fn).__name__
            if spec.get("clear"):v.grad=None
            if spec.get("late") or spec.get("rere"):v.retain_grad()
            new=own("new",api.add(left,v,alpha=3.0)) if spec.get("new_output") else None
            row["steps"].append({"at":"ready",**snapshot(v,base,left)})
            for step in range(2):
                old.backward(seed,retain_graph=True)
                row["steps"].append({"at":"old_backward_"+str(step+1),**snapshot(v,base,left)})
            if new is not None:
                new.backward(seed,retain_graph=False)
                row["steps"].append({"at":"new_backward",**snapshot(v,base,left)})
            row["status"]="CAPTURED"
        except Exception as e:
            row["status"]="RAISED";row["error"]=error(e)
        row["warnings"]=[{"type":type(w.message).__name__,"message":str(w.message)} for w in ws]
    try:checks.append({"stage":"before_cleanup","audit":session.audit()})
    except Exception as e:checks.append({"stage":"before_cleanup","audit":False,"error":error(e)})
    cleanup=[]
    for label,t in reversed(held):
        try:
            handle=t._handle;t.release();released.append((label,handle));cleanup.append({"label":label,"status":"RELEASED"})
        except Exception as e:cleanup.append({"label":label,"status":"RAISED","error":error(e)})
    try:checks.append({"stage":"after_cleanup","audit":session.audit()})
    except Exception as e:checks.append({"stage":"after_cleanup","audit":False,"error":error(e)})
    for label,handle in released:
        try:
            session.native.command(96,handle,0)
            checks.append({"stage":"released_handle","label":label,"status":"UNEXPECTED_LIVE"})
        except api.NativeError as e:checks.append({"stage":"released_handle","label":label,"status":"REJECTED","native_status":e.status})
        except Exception as e:checks.append({"stage":"released_handle","label":label,"status":"OTHER_ERROR","error":error(e)})
    return {"case_id":case["id"],"semantic":row,"native_checks":checks,"cleanup":cleanup}
