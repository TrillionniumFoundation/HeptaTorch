"""The same finite action program for actual public Runtime and fixed Torch."""
import struct
import warnings
import traceback
import population

def need(ok,message):
    if not ok:raise ValueError(message)

def execute(backend,spec):
    objects=[];result=dict(index=spec["index"],name=spec["name"],spec=spec,status="FAIL",
        forward={},cycles=[],held_after_clear=[],released_intermediate=spec["release_intermediate"])
    backend.last_case=result;primary=None
    def keep(x):
        if x is not None:objects.append(x)
        return x
    try:
        x=keep(backend.tensor(spec["shape"],population.values(spec["input_words"]),spec["tracked"]))
        seed=keep(backend.tensor(spec["shape"],population.values(spec["seed_words"]),False))
        first=keep(backend.cumsum(x,spec["dim"]))
        retain={}
        if spec["tracked"]:
            backend.retain(first);retain["first"]=first
        if spec["mode"]=="nested":
            y=keep(backend.cumsum(first,spec["dim"]))
            if spec["tracked"]:backend.retain(y);retain["y"]=y
            if spec["release_intermediate"]:
                backend.release(first);objects[:]=[obj for obj in objects if obj is not first];del retain["first"];del first
        elif spec["mode"]=="branch":
            second=keep(backend.cumsum(x,spec["dim"]))
            if spec["tracked"]:backend.retain(second);retain["second"]=second
            y=keep(backend.add(first,second))
        else:y=first
        for label,value in (("input",x),("seed",seed),("output",y)):
            result["forward"][label]=backend.snapshot(value)
        held=[]
        if spec["tracked"]:
            previous=None
            for cycle in range(3):
                backend.backward(y,seed,cycle<2)
                gradient=keep(backend.gradient(x))
                need(gradient is not None,"tracked leaf gradient must be present including empty tensors")
                again=backend.gradient(x)
                need(again is gradient,"canonical repeated gradient wrapper")
                group=dict(index=cycle,input_gradient=backend.snapshot(gradient),
                    repeated_gradient_is_same=True,
                    same_as_previous=None if previous is None else gradient is previous,
                    retained={})
                for label,value in retain.items():
                    grad=keep(backend.gradient(value))
                    need(grad is not None,"explicitly retained cumsum gradient")
                    group["retained"][label]=backend.snapshot(grad)
                result["cycles"].append(group);previous=gradient
                if cycle==0:
                    held.append(gradient);backend.clear(x)
                    need(backend.gradient(x) is None,"clear detaches the live binding")
                    result["held_after_clear"].append(backend.snapshot(gradient))
            need(result["cycles"][1]["same_as_previous"] is False
                 and result["cycles"][2]["same_as_previous"] is True,
                 "clear creates a fresh binding; subsequent accumulation preserves canonical identity")
        else:
            need(backend.gradient(x) is None and backend.gradient(y) is None,
                 "untracked source and cumsum have no gradient bindings")
        result["input_after"]=backend.snapshot(x)
        need(result["input_after"]==result["forward"]["input"],"cumsum and backward do not mutate input values or versions")
        result["status"]="PASS_OBSERVED_COMPLETE_CUMSUM_AD_ACTIONS"
        return result
    except BaseException as error:
        primary=error
        result["failure"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        raise
    finally:
        seen=set();cleanup=[]
        for obj in reversed(objects):
            if id(obj) not in seen:
                seen.add(id(obj))
                try:backend.release(obj)
                except BaseException as error:
                    cleanup.append(dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        result["cleanup_errors"]=cleanup
        if cleanup and primary is None:raise RuntimeError("complete case cleanup failed; original failures retained")
        if cleanup and primary is not None:primary.add_note("additional cleanup failures retained in complete case")

class Native:
    def __init__(self,runtime):
        self.runtime=runtime;self.snapshots=[]
    def tensor(self,shape,values,tracked):
        return self.runtime.tensor(values,shape=shape,dtype=self.runtime.dtypes.float32,requires_grad=tracked)
    def cumsum(self,x,dim):return x.cumsum(dim)
    def add(self,x,y):return x.add(y)
    def retain(self,x):return x.retain_grad()
    def backward(self,y,g,retain):return y.backward(g,retain_graph=retain)
    def gradient(self,x):return x.grad
    def clear(self,x):x.grad=None
    def release(self,x):x.close()
    def snapshot(self,x):
        r=self.runtime;begin=r._eventlog.snapshot()["started"]
        fact=r._metadata(x)
        shape=list(x.shape);strides=list(x.stride());count=x.numel()
        need(x.dtype is r.dtypes.float32,"original native dtype object")
        requires=x.requires_grad
        with r._lock:record,=r._exchange_locked([(96,x._handle,0)])
        need(record["value"]==0 and len(record["payload"])==32,"complete actual F32 typed metadata")
        dtype,width,incarnation,leaf=struct.unpack("<4Q",record["payload"])
        need(dtype==0 and width==4 and incarnation>0 and leaf in (0,1),"original dtype/incarnation/is_leaf")
        values=x.tolist()
        def flat(v):
            if isinstance(v,list):
                out=[]
                for child in v:out.extend(flat(child))
                return out
            return [v]
        logical=b"".join(struct.pack("<f",v) for v in flat(values)).hex()
        need(len(logical)==8*count and shape==list(fact["shape"]) and strides==list(fact["strides"]),
             "whole original public values and geometry")
        value=dict(dtype=0,element_size=4,shape=shape,strides=strides,numel=count,
            storage_offset=fact["storage_offset"],storage_bytes=4*fact["storage_numel"],
            version=fact["version"],requires_grad=requires,is_leaf=bool(leaf),logical_hex=logical)
        self.snapshots.append(dict(first_frame=begin,last_frame=r._eventlog.snapshot()["started"],
            handle=x._handle,metadata=fact,value=value,typed_metadata=record["payload"].hex()))
        return value

class Torch:
    def __init__(self,torch):self.torch=torch
    def tensor(self,shape,values,tracked):
        x=self.torch.tensor(values,dtype=self.torch.float32).reshape(shape).clone()
        return x.requires_grad_(tracked)
    def cumsum(self,x,dim):return self.torch.cumsum(x,dim)
    def add(self,x,y):return x+y
    def retain(self,x):return x.retain_grad()
    def backward(self,y,g,retain):return y.backward(g,retain_graph=retain)
    def gradient(self,x):return x.grad
    def clear(self,x):x.grad=None
    def release(self,x):return None
    def snapshot(self,x):
        return dict(dtype=0,element_size=x.element_size(),shape=list(x.shape),strides=list(x.stride()),
            numel=x.numel(),storage_offset=x.storage_offset(),storage_bytes=x.untyped_storage().nbytes(),
            version=x._version,requires_grad=x.requires_grad,is_leaf=x.is_leaf,
            logical_hex=x.detach().contiguous().numpy().tobytes().hex())

def observe(backend,spec):
    with warnings.catch_warnings(record=True) as warnings_seen:
        warnings.simplefilter("always")
        try:value=execute(backend,spec)
        finally:
            complete=[dict(message=str(w.message),category=w.category.__module__+"."+w.category.__name__,
                filename=w.filename,lineno=w.lineno,line=w.line) for w in warnings_seen]
            backend.last_case["warnings"]=complete
    need(complete==[],"no unexpected warning in this explicitly retained first-order population")
    return value
