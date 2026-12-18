"""Observe weighted CE, real backward graphs and ordinary RMSprop in fixed Torch."""
import importlib.util,math,struct,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
OPTIONS=("lr","alpha","eps","weight_decay","momentum","centered","maximize")
STATES=("step","square_avg","grad_avg","momentum_buffer")
def need(v,m):
    if not v:raise ValueError(m)
def option_words(options):
    return [f'{struct.unpack("<Q",struct.pack("<d",options[k]))[0]:016x}' for k in OPTIONS[:5]]+[f'{int(options[k]):016x}' for k in OPTIONS[5:]]+["0000000000000000"]
def execute(torch,spec):
    path=HERE/"observer.py";ms=importlib.util.spec_from_file_location("weighted_rmsprop_original_fourteen_fields",path)
    O=importlib.util.module_from_spec(ms);ms.loader.exec_module(O)
    row=dict(name=spec["name"],spec=spec,status="FAIL",inputs={},cycles=[],held_gradients=[],held_states_after_optimizer_release={},snapshot_count=0,error=None,default_dtype_trace=[])
    held=[];held_state={};previous=None
    def default_dtype():
        code={torch.float32:0,torch.float64:4}[torch.get_default_dtype()];row["default_dtype_trace"].append(code);return code
    def snap(t):
        if t is None:return None
        if t.dtype!=torch.int64:need(bool(torch.isfinite(t).all()),"finite actual reference tensor")
        value=O.observe(t);need(set(value)==set(FIELDS),"all fourteen original reference fields")
        row["snapshot_count"]+=1;return value
    def make(source):
        raw=bytearray.fromhex(source["raw_hex"]);dtype={0:torch.float32,2:torch.int64}[source["dtype"]]
        t=torch.frombuffer(raw,dtype=dtype).clone().reshape(source["shape"]).clone()
        t.requires_grad_(bool(source["requires"]));return t
    try:
        torch.set_default_dtype(torch.float32);need(default_dtype()==0,"fresh reference scalar dtype")
        torch.set_default_dtype({0:torch.float32,4:torch.float64}[spec["default_scalar_dtype"]])
        need(default_dtype()==spec["default_scalar_dtype"],"declared initial reference scalar dtype")
        p=torch.nn.Parameter(make(spec["parameter"]));target=make(spec["target"]);weight=make(spec["weight"])
        options=dict(spec["options"]);need(spec["scalar_mode"]=="wire_f64","actual binary64 Python optimizer options")
        opt=torch.optim.RMSprop([p],foreach=False,capturable=False,differentiable=False,**options)
        expected_mask=6|(8 if options["centered"] else 0)|(16 if options["momentum"]>0 else 0)
        names=[name for field,name in enumerate(STATES,1) if expected_mask&(1<<field)]
        row["actual_options"]={name:opt.param_groups[0][name] for name in OPTIONS}
        row["wire_config_words"]=option_words(row["actual_options"])
        row["inputs"]=dict(parameter=snap(p),target=snap(target),weight=snap(weight))
        def phase():
            state=opt.state.get(p,{})
            need(set(state) in (set(),set(names)),"complete lazy RMSprop state population")
            for name in names:
                if name in state:
                    if name in held_state:need(held_state[name] is state[name],"reference state identity persists")
                    held_state[name]=state[name]
                    need(state[name].dtype==({0:torch.float32,4:torch.float64}[spec["default_scalar_dtype"]] if name=="step" else torch.float32),"actual scalar/parameter dtype roles")
            if p.grad is not None and all(g is not p.grad for g in held):held.append(p.grad)
            return dict(parameter=snap(p),gradient=snap(p.grad),state_mask=expected_mask if state else 0,state={name:snap(state[name]) for name in names if name in state})
        updates=0
        for cycle in spec["cycles"]:
            need(default_dtype()==spec["default_scalar_dtype"],"stable reference scalar dtype")
            action=cycle["action"];forward=None
            if action=="none":opt.zero_grad(set_to_none=True)
            elif action=="zero_grad":
                need(p.grad is not None,"defined gradient before zero_grad");opt.zero_grad(set_to_none=False)
            elif action=="ce":
                opt.zero_grad(set_to_none=True)
                loss=torch.nn.functional.cross_entropy(p,target,weight=weight,reduction={0:"none",1:"mean",2:"sum"}[spec["reduction"]],ignore_index=spec["ignore_index"])
                seed=make(cycle["seed"]);forward=dict(loss=snap(loss),seed=snap(seed))
                loss.backward(seed,retain_graph=False);loss=None;seed=None
            else:raise ValueError("undeclared training action")
            before=phase();actual_words=option_words(opt.param_groups[0])
            if action=="zero_grad":need(before["gradient"]["logical_hex"]=="00"*24,"complete positive-zero gradient")
            opt.step();after=phase();need(default_dtype()==spec["default_scalar_dtype"],"reference step preserves scalar dtype")
            if action=="none":need(before==after and after["gradient"] is None,"None skips every parameter and state field")
            else:
                updates+=1;step=after["state"]["step"];fmt="<f" if step["dtype"]==0 else "<d"
                need(step["shape"]==[] and struct.unpack(fmt,bytes.fromhex(step["logical_hex"]))[0]==updates,"one actual scalar increment per update")
            same=None if p.grad is None or previous is None else p.grad is previous
            if p.grad is not None:previous=p.grad
            row["cycles"].append(dict(index=cycle["index"],action=action,forward=forward,before_step=before,after_step=after,gradient_same_as_previous=same,option_words=actual_words))
        row["target_after"]=snap(target);row["weight_after"]=snap(weight);row["held_gradients"]=[snap(g) for g in held]
        opt.zero_grad(set_to_none=True);del opt
        need(default_dtype()==spec["default_scalar_dtype"],"reference release preserves scalar dtype")
        row["held_states_after_optimizer_release"]={name:snap(held_state[name]) for name in names}
        need(len(held)==3 and updates==spec["expected_updates"]==5,"three backward gradient objects and five updates")
        need(row["snapshot_count"]==spec["expected_snapshot_count"],"all declared snapshots")
        row.update(status="PASS_COMPLETE_REFERENCE_OBSERVATION",updates=updates)
    except BaseException:row["error"]=traceback.format_exc()
    finally:torch.set_default_dtype(torch.float32)
    return row
