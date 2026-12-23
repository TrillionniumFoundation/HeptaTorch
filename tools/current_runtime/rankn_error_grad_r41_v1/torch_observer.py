#!/usr/bin/env python3
"""Capture actual Torch backward-error side effects without a retained-grad hypothesis."""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import stat
import struct
import sys
import types

FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(value, message):
    if not value: raise AssertionError(message)
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True);raw=encoded(value)
    with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need(path.read_bytes()==raw,"complete output readback")
    return pin(raw)

class TorchBackend:
    def __init__(self,torch,observer):self.torch,self.observer=torch,observer
    def tensor(self,values,shape,tracked):
        return self.torch.tensor(values,dtype=self.torch.float64,device="cpu").reshape(shape).requires_grad_(tracked)
    def as_strided(self,tensor,shape,strides,offset):return tensor.as_strided(shape,strides,offset)
    def square(self,tensor):return tensor*tensor
    def retain_grad(self,tensor):tensor.retain_grad()
    def grad(self,tensor):return tensor.grad
    def clear_grad(self,tensor):tensor.grad=None
    def backward(self,tensor,seed,retain):tensor.backward(seed,retain_graph=retain)
    def no_grad_fill(self,tensor,value):
        with self.torch.no_grad():tensor.fill_(value)
    def version(self,tensor):return int(tensor._version)
    def storage_key(self,tensor):
        return None if tensor is None else int(tensor.untyped_storage().data_ptr())
    def describe(self,tensor):
        if tensor is None:return None
        values=tensor.detach().contiguous().reshape(-1).tolist()
        return {"hex":struct.pack("<"+str(len(values))+"d",*values).hex(),
                "shape":list(tensor.shape),"strides":list(tensor.stride()),
                "version":int(tensor._version),"dtype":str(tensor.dtype).removeprefix("torch."),
                "requires_grad":bool(tensor.requires_grad),"is_leaf":bool(tensor.is_leaf),
                "storage_offset_bytes":int(tensor.storage_offset()*tensor.element_size()),
                "storage_bytes":int(tensor.untyped_storage().nbytes())}
    def snapshot(self,tensor):
        if tensor is None:return None
        return {**self.describe(tensor),"python_object_id":id(tensor),
                "storage_key":self.storage_key(tensor),"tensor_data_ptr":int(tensor.data_ptr())}
    def error(self,error):return self.observer.full_error(error)
    def error_category(self,error):
        message=str(error)
        if isinstance(error,RuntimeError) and "modified by an inplace operation" in message:return "saved_version"
        if isinstance(error,RuntimeError) and "backward through the graph a second time" in message:return "freed_graph"
        return "other"
    def audit(self):return {"supported":False}

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--request",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args()
    need(sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.no_site
         and not sys.flags.optimize,"actual isolated site-enabled Torch interpreter, -I -B")
    watch={}
    def read(path,expected=None):
        path=Path(path)
        need(path.is_absolute() and not any(p.is_symlink() for p in (path,*path.parents)),"direct absolute input")
        with path.open("rb") as f:
            first=os.fstat(f.fileno());raw=f.read();last=os.fstat(f.fileno())
        state={k:str(getattr(last,k)) for k in FIELDS}
        need(stat.S_ISREG(first.st_mode) and first.st_nlink==1
             and {k:str(getattr(first,k)) for k in FIELDS}==state
             and state=={k:str(getattr(path.lstat(),k)) for k in FIELDS},"stable complete input")
        result={**pin(raw),"physical":state}
        if expected is not None:need(pin(raw)=={k:expected[k] for k in ("bytes","sha256")},"fixed input bytes")
        if str(path) in watch:need(watch[str(path)]==result,"all original input bytes and nine fields unchanged")
        watch[str(path)]=result
        return raw
    q=json.loads(read(a.request))
    here=Path(__file__).resolve().parent
    for name,expected in q["sources"].items():read(here/name,expected)
    plan=json.loads(read(here/"plan.json",q["sources"]["plan.json"]))
    need(len(plan)==16 and {(c["rank"],c["input_kind"],c["kind"]) for c in plan}==
         {(rank,input_kind,kind) for rank in (5,64) for input_kind in ("leaf","transpose_view")
          for kind in ("saved_version_cold","saved_version_warm","freed_graph","freed_graph_reset_grad_none")},
         "exact frozen sixteen-case population")
    observer=types.ModuleType("error_gradient_observer")
    observer.__file__=str(here/"observe.py")
    exec(compile(read(here/"observe.py",q["sources"]["observe.py"]),observer.__file__,"exec"),observer.__dict__)
    for expected in q["modules"].values():read(expected["path"],expected)
    torch=importlib.import_module("torch")
    need(str(Path(torch.__file__).resolve())==q["modules"]["torch"]["path"]
         and str(Path(torch._C.__file__).resolve())==q["modules"]["torch_C"]["path"],"pinned actual imports")
    need(torch.__version__==q["torch_version"] and torch.version.git_version==q["torch_git_version"],"actual pinned Torch build")
    out=a.output
    need(out.is_absolute() and not out.exists() and out.parent.is_dir(),"fresh absolute output")
    out.mkdir(mode=0o700)
    save(out/"request.json",q);save(out/"plan.json",plan);save(out/"inputs-before.json",watch)
    backend=TorchBackend(torch,observer);rows=[]
    for case in plan:
        row={"id":case["id"],"case":case,"status":"FAIL"}
        try:
            observation,details=observer.observe_case(backend,case)
            row.update(observation=observation,details=details)
            category="saved_version" if case["kind"].startswith("saved_version") else "freed_graph"
            need(len(observation["attempts"])==2 and
                 all(event["error_category"]==category and "inspection_error" not in event
                     for event in observation["attempts"]),"both actual intended errors and complete public observations")
            row["status"]="PASS"
        except BaseException as error:row["error"]=observer.full_error(error)
        save(out/"cases"/(case["id"]+".json"),row);rows.append(row)
        events=row.get("observation",{}).get("attempts",[])
        print(json.dumps({"id":case["id"],"status":row["status"],
              "current_grad_hex":[None if event.get("current_output_grad") is None else event["current_output_grad"]["hex"] for event in events],
              "object_changed":[event.get("output_object_changed") for event in events],
              "storage_changed":[event.get("output_storage_changed") for event in events]},sort_keys=True),flush=True)
    for path,expected in list(watch.items()):read(path,expected)
    inputs=save(out/"inputs-after.json",watch);reference=save(out/"case-results.json",rows)
    passed=sum(row["status"]=="PASS" for row in rows)
    report={"schema":"heptatorch.error-retained-gradient.actual-torch16.r41.v1",
            "status":"PASS_ACTUAL_TORCH16_OBSERVATIONS" if passed==16 else "FAILURES_PRESERVED",
            "cases":16,"passed":passed,"failed":16-passed,"reference":reference,"inputs":inputs,
            "torch_version":torch.__version__,"torch_git_version":torch.version.git_version,
            "python":sys.executable,"module_bytes_and_nine_fields_unchanged":True,
            "complete_installation_revalidated_this_run":False,
            "retained_gradient_side_effects_were_observed_not_predefined":True,
            "semantic_scope":q["semantic_scope"],"full_pytorch_rewrite_complete":False}
    report_pin=save(out/"report.json",report)
    print(json.dumps({"status":report["status"],"reference":reference,"report":report_pin},sort_keys=True),flush=True)
    raise SystemExit(0 if passed==16 else 2)
if __name__=="__main__":main()
