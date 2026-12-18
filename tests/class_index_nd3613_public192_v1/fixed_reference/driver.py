"""Observe frozen normal spatial loss/VJP cases in the unchanged proven Torch process."""
import importlib.util,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def execute(torch,spec,fixture):
    need(spec["lifecycle"]=="normal" and not spec["expect_forward_error"] and not spec["expect_backward_error"],"normal weighted API domain only")
    path=HERE/"observer.py";s=importlib.util.spec_from_file_location("class_index_original_fourteen_fields",path)
    O=importlib.util.module_from_spec(s);s.loader.exec_module(O)
    row=dict(name=spec["name"],spec=spec,status="FAIL",forward={},cycles=[],held={},snapshot_count=0,
             forward_exception=None,after_free_exception=None,error=None)
    tensors={};previous={};held={}
    def snap(t):
        if t is None:return None
        value=O.observe(t);need(len(value)==14,"all fourteen original Tensor fields")
        row["snapshot_count"]+=1;return value
    def make(source,name):
        raw=bytearray.fromhex(source["raw_hex"]);dtype={0:torch.float32,2:torch.int64}[source["dtype"]]
        base=(torch.frombuffer(raw,dtype=dtype).clone() if raw else torch.empty([0],dtype=dtype))
        shape=([source["storage_count"]] if "strides" in source else source["shape"])
        base=base.reshape(shape).clone();base.requires_grad_(bool(source["requires"]))
        if "strides" in source:
            tensors[name+"_base"]=base
            t=torch.as_strided(base,source["shape"],source["strides"],source["offset"])
            if t.requires_grad:t.retain_grad()
        else:t=base
        tensors[name]=t;return t
    def gradients():
        result={}
        for name,t in tensors.items():
            g=t.grad if t.requires_grad and (t.is_leaf or t.retains_grad) else None
            if g is None:result[name]=None;continue
            result[name]=dict(snapshot=snap(g),same_as_previous=None if name not in previous else previous[name] is g)
            previous[name]=g
        return result
    try:
        x=make(fixture["input"],"input");target=make(fixture["target"],"target");weight=make(fixture["weight"],"weight") if spec["weighted"] else None
        if spec["grad_mode"]=="prezero":
            x.grad=torch.zeros_like(x,memory_format=torch.contiguous_format)
        row["inputs_before_forward"]={name:snap(t) for name,t in tensors.items()}
        try:
            operation=torch.nn.functional.nll_loss if spec["kernel"]=="nll" else torch.nn.functional.cross_entropy
            y=operation(x,target,weight=weight,reduction={0:"none",1:"mean",2:"sum"}[spec["reduction"]],
                        ignore_index=int(fixture["ignore_index"]))
        except Exception as exc:row["forward_exception"]=dict(type=type(exc).__name__,message=str(exc))
        need(bool(row["forward_exception"])==spec["expect_forward_error"],"declared original forward accept/refuse domain")
        if row["forward_exception"]:
            row["gradients_before_backward"]=gradients()
            row["inputs_after"]={name:snap(t) for name,t in tensors.items()}
            row["status"]="PASS_COMPLETE_REFERENCE_OBSERVATION";return row
        tensors["output"]=y;seed=make(spec["seed"],"seed")
        row["forward"]={name:snap(t) for name,t in tensors.items()}
        if spec["lifecycle"]=="release_target":
            del tensors["target"];target=None
        elif spec["lifecycle"]=="mutate_target":
            target.detach().fill_(0)
        elif spec["lifecycle"]=="mutate_input":
            x.detach().fill_(0.25)
        row["gradients_before_backward"]=gradients()
        for cycle in range(spec["cycles"]):
            failure=None
            try:y.backward(seed,retain_graph=cycle+1<spec["cycles"])
            except Exception as exc:failure=dict(type=type(exc).__name__,message=str(exc))
            group=dict(index=cycle,exception=failure,gradients=gradients())
            row["cycles"].append(group)
            need(bool(failure)==spec["expect_backward_error"],"declared Saved-version backward semantics")
            if failure:break
            if cycle==0:
                for name,t in tensors.items():
                    if t.requires_grad and (t.is_leaf or t.retains_grad) and t.grad is not None:
                        held[name]=t.grad
                if spec["grad_mode"]=="clear_after_first":
                    for t in tensors.values():
                        if t.requires_grad and (t.is_leaf or t.retains_grad):t.grad=None
        row["held"]={name:snap(t) for name,t in held.items()}
        # This separate weighted matrix contains no error-lifecycle experiment.
        row["after_error_gradients"]=gradients()
        row["inputs_after"]={name:snap(t) for name,t in tensors.items() if name not in ("output","seed")}
        row["seed_after"]=snap(seed)
        need(len(row["cycles"])==(1 if spec["expect_backward_error"] else spec["cycles"]),"all declared original backward cycles")
        need(row["snapshot_count"]==spec["expected_snapshot_count"],"all predeclared spatial snapshots")
        row["status"]="PASS_COMPLETE_REFERENCE_OBSERVATION"
    except BaseException:row["error"]=traceback.format_exc()
    return row
