"""Independent ordinary MSE Storage observations; no HIA state generates expected bytes."""
import hashlib,importlib.util,math,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
def need(v,m):
    if not v:raise ValueError(m)
def execute(torch,spec):
    path=HERE/"observer.py";raw=path.read_bytes()
    need(len(raw)==6809 and hashlib.sha256(raw).hexdigest()=="c180410d44809098c83f6cc2aabe368675092b0d355839e644a4a54f65c1bbf7","whole original fourteen-field Torch observer")
    ms=importlib.util.spec_from_file_location("tensor_leaf_original_observer",path);O=importlib.util.module_from_spec(ms);ms.loader.exec_module(O)
    row=dict(name=spec["name"],spec=spec,status="FAIL",node_order=[],nodes={},snapshot_count=0,error=None)
    def snap(name,t):
        value=O.observe(t)
        need(set(value)==set(FIELDS) and type(value["is_leaf"]) is bool and type(value["is_view"]) is bool,"all actual original Tensor fields")
        row["nodes"][name]=value;row["node_order"].append(name);row["snapshot_count"]+=1
    try:
        need(spec["dtype"]==0 and spec["requires_grad"] is False,"ordinary F32 no-grad MSE reference domain")
        def make(name):
            raw=bytearray.fromhex(spec[name])
            if not raw:return torch.empty(spec["shape"],dtype=torch.float32)
            return torch.frombuffer(raw,dtype=torch.float32).clone().reshape(spec["shape"]).clone()
        x=make("input_hex");target=make("target_hex")
        snap("input",x);snap("target",target)
        loss=torch.nn.functional.mse_loss(x,target,reduction=spec["reduction"])
        snap("loss",loss)
        need(row["node_order"]==spec["node_order"] and row["snapshot_count"]==spec["expected_snapshot_count"],"all independent declared Tensor objects")
        row.update(status="PASS_COMPLETE_REFERENCE_OBSERVATION")
    except BaseException:row["error"]=traceback.format_exc()
    return row
