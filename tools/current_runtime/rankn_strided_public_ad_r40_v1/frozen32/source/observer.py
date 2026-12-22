"""Frozen rank5/rank64 as_strided construction, ownership and two-backward observations."""
import warnings
def observe(api,session,case):
    torch_mode=api is session
    row={"case_id":case["id"],"dtype":case["dtype"],"scenario":case["scenario"],"events":[],"status":"CAPTURED"}
    def capture(action,fn,encode=lambda x:x):
        event={"action":action}
        with warnings.catch_warnings(record=True)as caught:
            warnings.simplefilter("always")
            try:
                result=fn();event["value"]=encode(result);event["status"]="RETURNED";ok=True
            except BaseException as error:
                event["status"]="RAISED";event["error"]={"type":type(error).__name__,"message":str(error)};result=None;ok=False
        event["warnings"]=[{"category":item.category.__name__,"message":str(item.message)}for item in caught]
        row["events"].append(event);return ok,result
    dtype=getattr(api,case["dtype"])
    def literal(raw,shape,requires=False):
        b=bytes.fromhex(raw)
        if not torch_mode:return session.from_bytes(b,shape,dtype=dtype,requires_grad=requires)
        if b:t=api.frombuffer(bytearray(b),dtype=dtype).clone().reshape(tuple(shape)).detach()
        else:t=api.empty(tuple(shape),dtype=dtype)
        return t.requires_grad_(requires)
    def raw(x):
        if not torch_mode:return x.to_bytes().hex()
        y=x.detach().contiguous();width=y.element_size();lo=y.storage_offset()*width
        return bytes(y.untyped_storage())[lo:lo+y.numel()*width].hex()
    def snapshot(x):
        if x is None:return None
        return{"shape":list(x.shape),"strides":list(x.stride()),"dtype":str(x.dtype),
               "requires_grad":bool(x.requires_grad),"is_leaf":bool(x.is_leaf),
               "retains_grad":bool(x.retains_grad),"version":int(x._version),
               "storage_offset":int(x.storage_offset()),"raw_hex":raw(x)}
    def shared(x,y):
        if torch_mode:return x.untyped_storage()._cdata==y.untyped_storage()._cdata
        return x.metadata().storage_id==y.metadata().storage_id
    try:
        base=literal(case["base_raw_hex"],case["base_shape"],case["requires_grad"])
        seed=literal(case["seed_raw_hex"],case["view_shape"])
        capture("initial.base",lambda:base,snapshot)
        def construct():
            if case["no_grad_create"]:
                with api.no_grad():return base.as_strided(case["view_shape"],case["view_stride"],case["offset"])
            return base.as_strided(case["view_shape"],case["view_stride"],case["offset"])
        ok,view=capture("construct_view",construct,snapshot)
        if not ok:row["status"]="SETUP_FAILED";return row
        capture("shared_storage",lambda:shared(base,view))
        if case["requires_grad"]:capture("retain_view",lambda:view.retain_grad())
        else:capture("retain_view",lambda:None)
        held={}
        def readgrad(label,x,step):
            success,g=capture(step+"."+label+".grad",lambda:x.grad,snapshot)
            good,g2=capture(step+"."+label+".grad_repeat",lambda:x.grad,snapshot)
            capture(step+"."+label+".grad_repeat_same",lambda:g is g2)
            if label not in held:held[label]=g
            else:capture(step+"."+label+".same_as_first_backward",lambda:None if held[label]is None or g is None else held[label]is g)
        for number in(1,2):
            capture("backward_"+str(number),lambda n=number:view.backward(seed,retain_graph=n==1))
            readgrad("base",base,"after_"+str(number));readgrad("view",view,"after_"+str(number))
        capture("final.base.grad",lambda:base.grad,snapshot)
        capture("final.view.grad",lambda:view.grad,snapshot)
        capture("final.base",lambda:base,snapshot)
        capture("final.view",lambda:view,snapshot)
    except BaseException as error:
        row["status"]="SETUP_FAILED";row["error"]={"type":type(error).__name__,"message":str(error)}
    return row
