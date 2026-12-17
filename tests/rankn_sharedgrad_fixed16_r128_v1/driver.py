#!/usr/bin/env python3
"""Actual fixed-Torch gradient assignment observations; no computed oracle values."""
import importlib.util
import json
from pathlib import Path
import warnings
import weakref
HERE=Path(__file__).resolve().parent
def load(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
original=(HERE/"original-reference.py").read_text()
adapted=(HERE/"tensor-observer.py").read_text()
inverse=json.loads((HERE/"source-inverse.json").read_text())["tensor_observer"]
restored=adapted
for edit in reversed(inverse["edits"]):
    at=edit["offset"]
    if restored[at:at+len(edit["after"])]!=edit["after"]:raise ValueError("whole observer inverse span")
    restored=restored[:at]+edit["before"]+restored[at+len(edit["after"]):]
if restored!=original:raise ValueError("entire original Tensor observer inverse")
basis=load(HERE/"tensor-observer.py","rankn_gradassign_actual_tensor_observer")
observe=basis.observe
def need(v,m):
    if not v:raise ValueError(m)
def strides(shape):
    step=1;out=[]
    for dim in reversed(shape):out.append(step);step*=max(dim,1)
    return list(reversed(out))
def tensor(torch,value):
    need(value["dtype"] in (0,4),"literal floating dtype")
    storage=torch.tensor(value["values"],dtype={0:torch.float32,4:torch.float64}[value["dtype"]])
    t=torch.as_strided(storage,value["shape"],value.get("strides",strides(value["shape"])),
                       value.get("offset",0)).detach()
    t.requires_grad_(bool(value["requires"]))
    return t
def execute(torch,case):
    tensors={name:tensor(torch,value) for name,value in case["inputs"].items()}
    history={name:weakref.ref(value) for name,value in tensors.items()}
    row=dict(name=case["name"],spec=case,inputs={name:observe(t) for name,t in tensors.items()},operations=[])
    for op in case["operations"]:
        kind=op["kind"];event=dict(operation=op,exception=None)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                if kind=="assign":tensors[op["target"]].grad=tensors[op["gradient"]]
                elif kind=="clear":tensors[op["target"]].grad=None
                elif kind=="get":
                    g=tensors[op["target"]].grad
                    if op.get("expect_none"):
                        need(g is None,"actual cleared gradient is absent");event["is_none"]=True
                    else:
                        need(g is not None,"actual gradient exists");tensors[op["name"]]=g
                        history[op["name"]]=weakref.ref(g)
                        if "same_as" in op:event["same_object"]=g is tensors[op["same_as"]]
                        if "same_as_history" in op:event["same_object"]=g is history[op["same_as_history"]]()
                        if "same_object" in event:need(event["same_object"],"actual Tensor gradient identity")
                    del g
                elif kind=="release":del tensors[op["name"]]
                elif kind=="matmul":
                    tensors[op["name"]]=torch.matmul(tensors[op["a"]],tensors[op["b"]])
                    history[op["name"]]=weakref.ref(tensors[op["name"]])
                elif kind=="backward":
                    tensors[op["target"]].backward(tensors[op["seed"]],retain_graph=op["retain"])
                elif kind=="check":pass
                else:raise ValueError("unknown literal operation")
            except RuntimeError as exc:
                event["exception"]=dict(type=type(exc).__name__,message=str(exc))
        event["warnings"]=[dict(category=x.category.__name__,message=str(x.message)) for x in caught]
        need(bool(event["exception"])==bool(op.get("expect_exception",False)),
             "actual exception matches the declared assignment or graph-lifetime contract")
        event["snapshots"]={name:observe(tensors[name]) for name in op.get("observe",[])}
        row["operations"].append(event)
    row["expected_exception_count"]=sum(x["exception"] is not None for x in row["operations"])
    row["status"]="OBSERVED_ACTUAL_FIXED_TORCH_GRAD_ASSIGNMENT"
    return row
