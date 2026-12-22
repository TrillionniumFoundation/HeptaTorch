"""Frozen Torch/HIA metadata observations, with independent field envelopes and literal bytes."""
import itertools,warnings

def need(value,message):
    if not value:raise AssertionError(message)

FIELDS=("shape","strides","dtype","numel","element_size","requires_grad","is_leaf",
        "retains_grad","storage_offset_bytes","storage_bytes","physical_version",
        "logical_hex","metadata_is_leaf")

def observe(api,session,case):
    native=session is not None
    held=[];checks=[];warning_details=[];released=[]
    semantic={key:case[key]for key in("group","rank","dtype","requires_grad","creation","mutation","retain_grad")}
    semantic["case_id"]=case["id"];semantic["observations"]=[]
    def own(label,tensor):
        if not any(value is tensor for _,value in held):held.append((label,tensor))
        return tensor
    def fail(error):
        return {"status":"RAISED","type":type(error).__name__,"message":str(error)}
    def captured(label,fn,value=False):
        with warnings.catch_warnings(record=True)as caught:
            warnings.simplefilter("always")
            try:
                result=fn();out={"status":"RETURNED"}
                if value:out["value"]=result
            except Exception as error:
                result=None;out=fail(error)
        out["warnings"]=[{"category":w.category.__name__,"message":str(w.message)}for w in caught]
        warning_details.extend({"stage":label,"category":w.category.__name__,"message":str(w.message),
                                "filename":w.filename,"lineno":w.lineno}for w in caught)
        return result,out
    def logical_hex(tensor):
        if native:
            raw=tensor.to_bytes()
            need(len(raw)==tensor.numel()*tensor.element_size(),"complete native logical extent")
            return raw.hex()
        shape=tuple(tensor.shape);strides=tuple(tensor.stride());width=tensor.element_size()
        storage=bytes(tensor.untyped_storage());offset=tensor.storage_offset()
        raw=bytearray()
        # Copy already-observed bytes by physical address. No output values are computed.
        for index in itertools.product(*(range(n)for n in shape)):
            at=(offset+sum(i*s for i,s in zip(index,strides)))*width
            raw.extend(storage[at:at+width])
        need(len(raw)==tensor.numel()*width,"complete actual Torch logical extent")
        return bytes(raw).hex()
    def field(tensor,name):
        if name=="shape":return list(tensor.shape)
        if name=="strides":return list(tensor.stride())
        if name=="dtype":return tensor.dtype.name if native else str(tensor.dtype).split(".")[-1]
        if name=="numel":return tensor.numel()
        if name=="element_size":return tensor.element_size()
        if name=="requires_grad":return tensor.requires_grad
        if name=="is_leaf":return tensor.is_leaf
        if name=="retains_grad":return tensor.retains_grad
        if name=="storage_offset_bytes":
            return tensor.metadata().storage_offset_bytes if native else tensor.storage_offset()*tensor.element_size()
        if name=="storage_bytes":
            return tensor.metadata().storage_bytes if native else tensor.untyped_storage().nbytes()
        if name=="physical_version":
            return tensor.metadata().version if native else tensor._version
        if name=="logical_hex":return logical_hex(tensor)
        if name=="metadata_is_leaf":return tensor.metadata().is_leaf if native else tensor.is_leaf
        raise AssertionError("unfrozen metadata field")
    def inspect(stage,label,tensor,mode):
        with api.no_grad()if mode=="no_grad"else api.enable_grad():
            values={}
            for name in FIELDS:
                _,values[name]=captured(stage+"."+label+"."+mode+"."+name,lambda name=name:field(tensor,name),True)
        semantic["observations"].append({"stage":stage,"target":label,"mode":mode,"fields":values})
    def inspect_pair(stage,base,view):
        for mode in("grad_enabled","no_grad"):
            inspect(stage,"base",base,mode);inspect(stage,"view",view,mode)
    def make_base():
        dtype=getattr(api,case["dtype"]);raw=bytes.fromhex(case["literal_hex"])
        if native:return session.from_bytes(raw,tuple(case["shape"]),dtype=dtype,requires_grad=case["requires_grad"])
        result=api.frombuffer(bytearray(raw),dtype=dtype).reshape(tuple(case["shape"])).detach()
        return result.requires_grad_(case["requires_grad"])
    def make_view(base):
        def create():
            spec=case["view"]
            if spec["kind"]=="as_strided":return base.as_strided(tuple(spec["shape"]),tuple(spec["strides"]))
            if spec["kind"]=="narrow":return base.narrow(spec["dim"],spec["start"],spec["length"])
            if spec["kind"]=="transpose":return base.transpose(*tuple(spec["dims"]))
            raise AssertionError("unfrozen view transform")
        with api.no_grad()if case["creation"]=="no_grad"else api.enable_grad():return create()
    def shares_storage(base,view):
        with api.no_grad():
            return (base.metadata().storage_id==view.metadata().storage_id)if native else(
                    base.untyped_storage()._cdata==view.untyped_storage()._cdata)
    try:
        if native:checks.append({"stage":"before_create","audit":session.audit()})
        base,semantic["base_create"]=captured("base_create",make_base)
        if base is not None:
            own("base",base)
            view,semantic["view_create"]=captured("view_create",lambda:make_view(base))
            if view is not None:
                own("view",view);semantic["view_is_base"]=view is base
                _,semantic["shares_storage_before"]=captured("shares_storage_before",lambda:shares_storage(base,view),True)
                if case["retain_grad"]:
                    _,semantic["retain_result"]=captured("retain_grad",view.retain_grad)
                inspect_pair("before",base,view)
                if case["mutation"]!="none":
                    target=base if case["mutation"]=="base"else view
                    def fill():
                        with api.no_grad():return target.fill_(case["fill_scalar"])
                    result,semantic["mutation_result"]=captured("fill_"+case["mutation"],fill)
                    if result is not None:semantic["mutation_result"]["same_tensor"]=result is target
                else:semantic["mutation_result"]={"status":"NOT_REQUESTED","warnings":[]}
                inspect_pair("after",base,view)
                _,semantic["shares_storage_after"]=captured("shares_storage_after",lambda:shares_storage(base,view),True)
        if native:
            try:checks.append({"stage":"before_cleanup","audit":session.audit()})
            except Exception as error:checks.append({"stage":"before_cleanup","audit":False,"error":fail(error)})
    except Exception as error:
        semantic["body_error"]=fail(error)
    finally:
        cleanup=[]
        for label,tensor in reversed(held):
            try:
                if native:
                    handle=tensor._handle;tensor.release();released.append((label,handle))
                cleanup.append({"label":label,"status":"RELEASED"})
            except Exception as error:cleanup.append({"label":label,**fail(error)})
        semantic["cleanup"]=cleanup
        if native:
            try:checks.append({"stage":"after_cleanup","audit":session.audit()})
            except Exception as error:checks.append({"stage":"after_cleanup","audit":False,"error":fail(error)})
            for label,handle in released:
                try:
                    session.native.command(96,handle,0)
                    checks.append({"stage":"released_handle","label":label,"status":"UNEXPECTED_LIVE"})
                except api.NativeError as error:
                    checks.append({"stage":"released_handle","label":label,"status":"REJECTED","native_status":error.status})
                except Exception as error:checks.append({"stage":"released_handle","label":label,"status":"OTHER_ERROR","error":fail(error)})
    return {"semantic":semantic,"native_checks":checks,"warning_details":warning_details}

def population_issues(cases,rows):
    problems=[]
    def envelope(value):
        if not isinstance(value,dict)or value.get("status")not in("RETURNED","RAISED"):return False
        if not isinstance(value.get("warnings"),list):return False
        return value["status"]!="RAISED"or all(isinstance(value.get(key),str)for key in("type","message"))
    for case,row in zip(cases,rows):
        sem=row["semantic"];issues=[]
        if "body_error"in sem:issues.append({"body_error":sem["body_error"]})
        if not envelope(sem.get("base_create")):issues.append("base_creation_envelope")
        if sem.get("base_create",{}).get("status")=="RETURNED":
            if not envelope(sem.get("view_create")):issues.append("view_creation_envelope")
            if sem.get("view_create",{}).get("status")=="RETURNED":
                if case["retain_grad"]and not envelope(sem.get("retain_result")):issues.append("retain_envelope")
                if len(sem.get("observations",[]))!=8:issues.append("complete_before_after_two_context_observations")
                for item in sem.get("observations",[]):
                    if set(item["fields"])!=set(FIELDS)or not all(envelope(value)for value in item["fields"].values()):
                        issues.append({"field_envelope":item})
                for name in("shares_storage_before","shares_storage_after"):
                    if not envelope(sem.get(name)):issues.append(name+"_envelope")
                mutation=sem.get("mutation_result",{})
                if case["mutation"]=="none":
                    if mutation!={"status":"NOT_REQUESTED","warnings":[]}:issues.append("no_mutation_envelope")
                elif not envelope(mutation):issues.append("mutation_envelope")
        if any(item["status"]!="RELEASED"for item in sem["cleanup"]):issues.append({"cleanup":sem["cleanup"]})
        if issues:problems.append({"case_id":case["id"],"issues":issues})
    return problems
