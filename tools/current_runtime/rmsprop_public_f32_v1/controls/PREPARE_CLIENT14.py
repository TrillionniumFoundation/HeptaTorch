#!/usr/bin/env python3
"""Copy the fixed client14 with one appended F32 RMSprop class."""
import argparse, ast, hashlib, json, os, stat
from pathlib import Path
MANIFEST_PIN = {"bytes":2683,"sha256":"301bc3429637d2f37d610bc9de4faa8da1feaac4b27affcd6d9c6dae49330ca4"}
CANDIDATE_PIN={"bytes":60406,"sha256":"8bf6bd28d732e3450ea52c77af7f4336516e315af6115b98836e59394f4b3e86"}
def need(x,m):
    if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def version(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,x):
    p=Path(os.path.abspath(p));need(all(not q.is_symlink() for q in (p,*p.parents)),"symlink input")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and a.st_size==x["bytes"],"fixed regular input")
        parts=[];n=0
        while n<=x["bytes"]:
            q=os.read(fd,min(65536,x["bytes"]-n+1))
            if not q:break
            parts.append(q);n+=len(q)
        b=b"".join(parts)
        need(version(a)==version(os.fstat(fd))==version(p.lstat()) and pin(b)=={k:x[k] for k in ("bytes","sha256")},"whole input identity")
        return b,version(a)
    finally:os.close(fd)
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p,pin(b))[0]==b,"complete output readback")
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("source","manifest","candidate","output"):ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args();need(not a.output.exists(),"fresh output")
    mr,mv=read(a.manifest,MANIFEST_PIN);m=json.loads(mr)
    children=list(a.source.iterdir())
    need(len(m)==14 and {p.name for p in children}==set(m),"complete original14 membership")
    need(all(p.is_file() and not p.is_symlink() for p in children),"regular client only")
    raw={};versions={}
    for n,p in sorted(m.items()):raw[n],versions[n]=read(a.source/n,p)
    candidate,cv=read(a.candidate,CANDIDATE_PIN);original=raw["optim.py"]
    need(candidate.startswith(original),"entire old optimizer source prefix")
    extension=candidate[len(original):]
    tree=ast.parse(candidate.decode());oldtree=ast.parse(original.decode());tail=ast.parse(extension.decode())
    need(len(tail.body)==2 and isinstance(tail.body[0],ast.ClassDef) and tail.body[0].name=="RMSprop","one added public class")
    need(isinstance(tail.body[1],ast.AugAssign) and isinstance(tail.body[1].target,ast.Name) and tail.body[1].target.id=="__all__","one export addition")
    need(ast.dump(ast.Module(body=tree.body[:len(oldtree.body)],type_ignores=[]))==ast.dump(oldtree),"all original optimizer AST exact")
    methods={n.name for n in tail.body[0].body if isinstance(n,ast.FunctionDef)}
    need(methods=={"__init__","__repr__","_live","_parameter","add_param_group","_command","_new_handle","_drop_handle","_initialize","_has_gradient","step","zero_grad","state_dict","load_state_dict","close"},"intended full lifecycle")
    need(b'body = b"HTORCH03" + body[8:24] + struct.pack("<Q", 0) + body[32:]' in extension,"ordinary RMSprop route")
    compile(candidate,"candidate/optim.py","exec")
    a.output.mkdir(parents=True);nm={}
    for n,b in sorted(raw.items()):
        z=candidate if n=="optim.py" else b;put(a.output/"client"/"heptatorch"/n,z);nm[n]=pin(z)
    put(a.output/"CLIENT14_MANIFEST.json",enc(nm))
    relation={"schema":"heptatorch.rmsprop-public-f32.client14-inverse.v1","before":{"pin":pin(original),"source":original.decode()},"after":{"pin":pin(candidate),"source":candidate.decode()},"appended_source":extension.decode(),"all13_other_files_exact":True,"original_optimizer_AST_exact":True,"original14":m,"new14":nm,"native_executed":False}
    put(a.output/"COMPLETE_CLIENT_RELATION.json",enc(relation))
    for n,p in m.items():
        b,v=read(a.source/n,p);need(b==raw[n] and v==versions[n],"original final whole read")
    need(read(a.manifest,MANIFEST_PIN)==(mr,mv) and read(a.candidate,CANDIDATE_PIN)==(candidate,cv),"controls final physical read")
    report={"schema":"heptatorch.rmsprop-public-f32.client14-preparation.v1","status":"PASS_CLIENT14_COPY_AST_AND_COMPLETE_INVERSE_ONLY","original_manifest":pin(mr),"candidate":pin(candidate),"new_manifest":pin(enc(nm)),"input_physical_versions":versions,"all13_unchanged":True,"native_executed":False,"Torch_executed":False,"public_runtime_qualified":False}
    put(a.output/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
