"""Independent actual Torch leaf/view observations; no HIA state generates expected fields."""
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
        raw=bytearray.fromhex(spec["logical_hex"]);dtype={0:torch.float32,4:torch.float64}[spec["dtype"]]
        x=torch.frombuffer(raw,dtype=dtype).clone().reshape(spec["shape"]).clone()
        x.requires_grad_(spec["requires_grad"]);snap("input",x)
        first=x.clone();snap("clone1",first)
        second=first.clone();snap("clone2",second)
        if not spec["requires_grad"]:
            view=x.transpose(0,max(0,len(spec["shape"])-1));snap("view",view)
        need(row["node_order"]==spec["node_order"] and row["snapshot_count"]==spec["expected_snapshot_count"],"all independent declared Tensor objects")
        row.update(status="PASS_COMPLETE_REFERENCE_OBSERVATION")
    except BaseException:row["error"]=traceback.format_exc()
    return row
