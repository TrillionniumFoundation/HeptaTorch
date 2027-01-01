#!/usr/bin/env python3
"""Isolated F64 rank0..64 client from the completed F64-inline duplicate-SGD client14."""
import ast,hashlib,json,os,resource,signal,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PARENT=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-f64-state-v1/client-source-v1")
EXPECTED=(2683,"a071a944787fe8dfa0651f93a035ab642f229f1009a072a044e7dfd801a6e256")
OPTIM=(43217,"ab85b5e45d53422d00c9c7209598ef317d9c0be280f4dde5075ade9d5a036e30")
EDITS=json.loads(r'''[["This interface exposes CPU F32 rank-0..64 and F64 rank-0..4 parameters\n    with scalar hyperparameters and ordinary, nondifferentiable execution.","This interface exposes CPU F32/F64 rank-0..64 parameters\n    with scalar hyperparameters and ordinary, nondifferentiable execution."],["        if metadata.dtype is float64 and len(metadata.shape) > 4:\n            raise NotImplementedError(\"native Adam currently exposes rank-0..4 F64 parameters\")\n        if len(metadata.shape) > 64:\n            raise NotImplementedError(\"native Adam currently exposes rank-0..64 parameters\")\n","        if len(metadata.shape) > 64:\n            raise NotImplementedError(\"native Adam currently exposes rank-0..64 parameters\")\n"]]''')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only")
 need(p.read_bytes()==b,"whole close/readback")
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();out=ROOT/"client-source-v1";out.mkdir(exist_ok=False)
 mb=(PARENT/"CLIENT14_MANIFEST.json").read_bytes();need((len(mb),pin(mb)["sha256"])==EXPECTED,"fixed complete already-passing F64-inline client manifest");manifest=json.loads(mb)
 paths={p.name:p for p in(PARENT/"client/heptatorch").glob("*.py")};need(set(paths)==set(manifest)and len(paths)==14,"exact original14 modules")
 old={n:p.read_bytes()for n,p in paths.items()}
 for n,b in old.items():need(pin(b)==manifest[n],"whole existing module "+n)
 before=old["optim.py"].decode();need((len(old["optim.py"]),pin(old["optim.py"])["sha256"])==OPTIM,"fixed completed F64-inline optimizer preserving duplicate-SGD")
 after=before
 for a,b in EDITS:need(after.count(a)==1,"unique original client hunk");after=after.replace(a,b,1)
 reverse=after
 for a,b in reversed(EDITS):need(reverse.count(b)==1,"unique reverse client hunk");reverse=reverse.replace(b,a,1)
 need(reverse==before,"whole exact client inverse")
 before_ast,after_ast=ast.parse(before),ast.parse(after)
 def items(t):return{(type(x).__name__,getattr(x,"name","")):ast.dump(x,include_attributes=False)for x in t.body if not(isinstance(x,ast.ClassDef)and x.name in("Adam","AdamW"))}
 need(items(before_ast)==items(after_ast),"all non-Adam module code, including full duplicate SGD, unchanged")
 def methods(t,name):return{x.name:ast.dump(x,include_attributes=False)for x in next(x for x in t.body if isinstance(x,ast.ClassDef)and x.name==name).body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
 a,b=methods(before_ast,"Adam"),methods(after_ast,"Adam");need(set(a)==set(b)and{k for k in a if a[k]!=b[k]}=={"_parameter"},"only F64 rank admission changes; checkpoint and all algorithms stay exact")
 need(methods(before_ast,"AdamW")==methods(after_ast,"AdamW"),"AdamW methods unchanged")
 updated=dict(old);updated["optim.py"]=after.encode();rows=[]
 for n,b in sorted(updated.items()):
  ast.parse(b);put(out/"client/heptatorch"/n,b);rows.append(dict(path=n,before=pin(old[n]),after=pin(b),changed=b!=old[n]))
 need(sum(x["changed"]for x in rows)==1,"only optim.py changed")
 inverse=dict(schema="heptatorch.adam-f64-rank64.client14.complete-inverse.v1",before_body=before,after_body=after,before=pin(old["optim.py"]),after=pin(updated["optim.py"]),edits=[dict(before=a,after=b,count=1)for a,b in EDITS],all14_rows=rows,whole_forward_and_inverse=True,SGD_duplicate_patch_preserved=True,numerical_update_methods_unchanged=True,step_scalar_dtype_still_F32=True,new_scope=dict(F32_rank=[0,64],F64_rank=[0,64]),actual_native_execution=False)
 put(out/"COMPLETE_CLIENT_SOURCE_RELATION.json",enc(inverse));nm={n:pin(b)for n,b in sorted(updated.items())};put(out/"CLIENT14_MANIFEST.json",enc(nm))
 for n,p in paths.items():need(p.read_bytes()==old[n],"whole old client after");need((out/"client/heptatorch"/n).read_bytes()==updated[n],"whole new module after")
 need((PARENT/"CLIENT14_MANIFEST.json").read_bytes()==mb,"original manifest unchanged")
 report=dict(status="PASS_ISOLATED_F64_RANK64_CLIENT14_SOURCE_ONLY",native_executed=False,Torch_executed=False,source_VM_executed=False,files=rows,candidate_optim=nm["optim.py"],candidate_manifest=pin(enc(nm)),complete_relation=pin(enc(inverse)),parent_manifest=pin(mb),original_inputs_unchanged=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<15,"original source limits");put(out/"REPORT.json",enc(report));print(json.dumps(report),flush=True)
if __name__=="__main__":main()
