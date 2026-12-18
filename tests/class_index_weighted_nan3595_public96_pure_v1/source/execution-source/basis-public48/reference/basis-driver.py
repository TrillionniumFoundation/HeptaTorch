"""Observe CE, fresh backward graphs and real CPU optimizers in one proven Torch process."""
import importlib.util,struct,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
def need(v,m):
    if not v:raise ValueError(m)
def f32(v):return struct.unpack("<f",struct.pack("<f",v))[0]
def execute(torch,spec):
    path=HERE/"observer.py";ms=importlib.util.spec_from_file_location("e2e_original_fourteen_fields",path)
    O=importlib.util.module_from_spec(ms);ms.loader.exec_module(O)
    row=dict(name=spec["name"],spec=spec,status="FAIL",inputs={},cycles=[],held_gradients=[],held_states_after_optimizer_release={},snapshot_count=0,error=None)
    held=[];held_state={};previous=None
    def snap(t):
        if t is None:return None
        value=O.observe(t);need(set(value)==set(FIELDS),"all fourteen original Tensor fields")
        row["snapshot_count"]+=1;return value
    def make(source):
        raw=bytearray.fromhex(source["raw_hex"]);dtype={0:torch.float32,2:torch.int64}[source["dtype"]]
        t=torch.frombuffer(raw,dtype=dtype).clone().reshape(source["shape"]).clone()
        t.requires_grad_(bool(source["requires"]));return t
    try:
        p=torch.nn.Parameter(make(spec["parameter"]));target=make(spec["target"])
        options=dict(spec["options"]);options["betas"]=tuple(f32(x) for x in options["betas"])
        for name in ("lr","eps","weight_decay"):options[name]=f32(options[name])
        need(spec["scalar_mode"]=="wire_f32","declared exact wire scalars")
        opt=getattr(torch.optim,spec["algorithm"])([p],foreach=False,fused=False,capturable=False,differentiable=False,**options)
        names=("step","exp_avg","exp_avg_sq","max_exp_avg_sq")[:4 if options["amsgrad"] else 3]
        row["actual_options"]=options;row["inputs"]={"parameter":snap(p),"target":snap(target)}
        def phase():
            state=opt.state.get(p,{})
            need(set(state) in (set(),set(names)),"complete lazy state population")
            for name in names:
                if name in state:held_state[name]=state[name]
            if p.grad is not None and all(g is not p.grad for g in held):held.append(p.grad)
            return dict(parameter=snap(p),gradient=snap(p.grad),state={n:snap(state[n]) for n in names if n in state})
        updates=0
        for cycle in spec["cycles"]:
            action=cycle["action"];forward=None
            if action=="none":opt.zero_grad(set_to_none=True)
            elif action=="zero_grad":
                need(p.grad is not None,"zero-gradient step starts with a defined gradient")
                opt.zero_grad(set_to_none=False)
            elif action=="ce":
                opt.zero_grad(set_to_none=True)
                loss=torch.nn.functional.cross_entropy(p,target,reduction={0:"none",1:"mean",2:"sum"}[spec["reduction"]],ignore_index=spec["ignore_index"])
                seed=make(cycle["seed"]);forward=dict(loss=snap(loss),seed=snap(seed))
                loss.backward(seed,retain_graph=False)
                loss=None;seed=None
            else:raise ValueError("undeclared gradient action")
            before=phase()
            if action=="zero_grad":need(before["gradient"]["logical_hex"]=="00"*24,"defined complete positive-zero gradient")
            opt.step();after=phase()
            if action=="none":need(before==after and after["gradient"] is None,"None skips parameter and every state/version byte")
            else:
                updates+=1;need(struct.unpack("<f",bytes.fromhex(after["state"]["step"]["logical_hex"]))[0]==updates,"one scalar step increment per defined gradient")
            same=None if p.grad is None or previous is None else p.grad is previous
            if p.grad is not None:previous=p.grad
            row["cycles"].append(dict(index=cycle["index"],action=action,forward=forward,before_step=before,after_step=after,gradient_same_as_previous=same))
        row["target_after"]=snap(target);row["held_gradients"]=[snap(g) for g in held]
        opt.zero_grad(set_to_none=True);del opt
        row["held_states_after_optimizer_release"]={n:snap(held_state[n]) for n in names}
        need(len(held)==3 and updates==spec["expected_updates"]==5,"all three fresh gradient objects and five actual updates")
        need(row["snapshot_count"]==spec["expected_snapshot_count"],"complete frozen snapshot population")
        row.update(status="PASS_COMPLETE_REFERENCE_OBSERVATION",updates=updates)
    except BaseException:row["error"]=traceback.format_exc()
    return row
