"""Execute the separate same-parent MSE forward/backward supplement in the proven Torch worker."""
import importlib.util,traceback,warnings
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex")
def need(v,m):
    if not v:raise ValueError(m)
def execute(torch,spec):
    sp=importlib.util.spec_from_file_location("mse_public_tensor_fields",HERE/"observer.py")
    O=importlib.util.module_from_spec(sp);sp.loader.exec_module(O)
    row=dict(name=spec["name"],spec=spec,status="FAIL",inputs={},cycles=[],held_gradients={},snapshot_count=0,error=None)
    previous={};held={}
    def snap(t):
        if t is None:return None
        value=O.observe(t);need(set(value)==set(FIELDS),"all twelve public Tensor fields")
        row["snapshot_count"]+=1;return value
    def make(source):
        if "storage_hex" in source:
            raw=bytearray.fromhex(source["storage_hex"])
            backing=torch.frombuffer(raw,dtype=torch.float32).clone() if raw else torch.empty((0,),dtype=torch.float32)
            t=backing.as_strided(source["shape"],source["strides"],source["storage_offset"]).detach()
            t.requires_grad_(source["requires"]);return t
        raw=bytearray.fromhex(source["raw_hex"])
        if raw:t=torch.frombuffer(raw,dtype=torch.float32).clone().reshape(source["shape"]).clone()
        else:t=torch.empty(source["shape"],dtype=torch.float32)
        t.requires_grad_(source["requires"]);return t
    try:
        need(spec["same_parent"] is True and spec["input"]==spec["target"],"declared one shared Tensor")
        x=make(spec["input"]);target=x;tensors={"input":x,"target":target}
        row["same_parent"]=x is target;need(row["same_parent"],"actual Tensor object is shared")
        row["inputs"]={name:snap(t) for name,t in tensors.items()}
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            loss=torch.nn.functional.mse_loss(x,target,reduction={0:"none",1:"mean",2:"sum"}[spec["reduction"]])
        row["warnings"]=[dict(category=w.category.__name__,message=str(w.message)) for w in caught]
        row["loss"]=snap(loss);row["gradients_before"]={name:snap(t.grad) for name,t in tensors.items()}
        need(all(v is None for v in row["gradients_before"].values()),"new input gradients start absent")
        seed=make(spec["seed"]) if spec["seed"] else None;row["seed"]=snap(seed)
        for cycle in spec["cycles"]:
            loss.backward(seed,retain_graph=cycle["retain_graph"])
            gradients={}
            for name,t in tensors.items():
                g=t.grad
                same=None if name not in previous or g is None else g is previous[name]
                gradients[name]=dict(snapshot=snap(g),same_as_previous=same)
                if g is not None:
                    if name not in held:held[name]=g
                    previous[name]=g
                need((g is not None)==spec[name]["requires"],"exact required leaf gradient roles")
            shared_gradient=tensors["input"].grad is tensors["target"].grad
            need(shared_gradient and tensors["input"].grad is not None,"actual shared leaf gradient object")
            row["cycles"].append(dict(index=cycle["index"],gradients=gradients,same_gradient=shared_gradient))
        del loss;del seed
        row["inputs_after"]={name:snap(t) for name,t in tensors.items()}
        row["held_gradients"]={name:snap(t) for name,t in held.items()}
        row["held_same_gradient"]=held["input"] is held["target"];need(row["held_same_gradient"],"held roles retain the same actual gradient")
        need(row["snapshot_count"]==spec["expected_snapshot_count"] and len(row["cycles"])==spec["expected_cycles"],"complete frozen MSE observations")
        row["status"]="PASS_COMPLETE_REFERENCE_OBSERVATION"
    except BaseException:row["error"]=traceback.format_exc()
    return row
