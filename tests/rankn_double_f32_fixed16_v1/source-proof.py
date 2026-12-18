#!/usr/bin/env python3
"""Validate the complete source capsule without executing native code or Torch."""
import argparse,ast,hashlib,json,stat
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary source")
    b=p.read_bytes();z=p.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable entire source")
    return b
def inverse(derived,basis,proof):
    need(pin(derived)==proof["derived"] and pin(basis)==proof.get("original",proof.get("basis")),"complete inverse endpoints")
    text=derived.decode()
    for e in reversed(proof["edits"]):
        need(text.count(e["after"])==e["count"],"exact inverse occurrence")
        text=text.replace(e["after"],e["before"])
    need(text.encode()==basis,"entire prior source recovered")
def function(raw,name):
    text=raw.decode();tree=ast.parse(text);found=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name]
    need(len(found)==1,"one complete function "+name);n=found[0]
    return "".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def population(plan):
    need(plan["schema"]=="heptatorch.rankn-double-f32.literal-probes.v1" and plan["expected_numeric_outputs_computed"] is False and plan["reference_values_embedded"] is False,"literal-only source")
    cases=plan["cases"];need(len(cases)==16 and len({c["name"] for c in cases})==16,"sixteen distinct cases")
    need({(c["rank"],c["topology"],c["backward_opcode"]) for c in cases}=={(r,t,b) for r in (5,64) for t in ("left","right","shared","two") for b in (57,58)},"exact rank/topology/ABI cross product")
    values={"a":[.125,-.25,.5,.75],"b":[.25,-.5,.125,.75],"c":[-.375,.625,.5,-.25],"d":[.75,-.125,.25,-.5]}
    topologies={"left":[("m","a","b"),("y","m","c")],"right":[("m","b","c"),("y","a","m")],"shared":[("m","a","b"),("y","m","m")],"two":[("m","a","b"),("n","c","d"),("y","m","n")]}
    leaf_names={"left":["a","b","c"],"right":["a","b","c"],"shared":["a","b"],"two":["a","b","c","d"]}
    counts={}
    for c in cases:
        r,t,b=c["rank"],c["topology"],c["backward_opcode"];shape=[1]*(r-2)+[2,2]
        need(c["name"]=="rank%d_f32_double_%s_backward%d"%(r,t,b),"unambiguous case name")
        need(c["inputs"]=={n:dict(dtype=0,requires=1,shape=shape,values=values[n]) for n in leaf_names[t]},"all requested literal inputs and geometry")
        need(c["seed"]==dict(dtype=0,requires=0,shape=shape,values=[.5,-.25,.75,-1]),"unchanged explicit literal seed")
        need(c["operations"]==[dict(kind="matmul",name=n,a=a,b=z) for n,a,z in topologies[t]],"exact literal graph")
        counts[c["name"]]=dict(nodes=len(leaf_names[t])+len(topologies[t]),leaves=len(leaf_names[t]))
    return counts
def verify(root):
    root=Path(root);index_raw=read(root/"source-index.json");index=json.loads(index_raw);kind=index["kind"]
    need(kind in ("native","reference") and index["schema"]==("heptatorch.rankn-double-f32.native-source.v1" if kind=="native" else "heptatorch.rankn-double-f32-fixed16.reference-source.v1"),"new independent source scope")
    actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    need(actual==set(index["files"])|{"source-index.json"} and not any(p.is_symlink() for p in root.rglob("*")),"complete ordinary file inventory")
    for n,w in index["files"].items():
        b=read(root/n);need(pin(b)==w,"every source byte "+n)
        if n.endswith(".py"):ast.parse(b,filename=str(root/n))
    proof=json.loads(read(root/"double-source-inverse.json"));old=json.loads(read(root/"basis-unary16-package-index.json"))
    need(proof["schema"]=="heptatorch.rankn-double-f32.complete-source-inverse.v1" and proof["kind"]==kind,"whole source inverse schema")
    need(set(old)==set(proof["basis_files"]) and len(old)==(31 if kind=="native" else 22),"complete original package census")
    for original,w in old.items():
        kept=proof["basis_files"][original];need(pin(read(root/kept))==w,"all original package bytes retained "+original)
    for n,p in proof["files"].items():inverse(read(root/n),read(root/proof["basis_files"][n]),p)
    for n in set(old)-set(proof["basis_files_changed"]):need(read(root/n)==read(root/proof["basis_files"][n]),"unchanged original source "+n)
    plan=json.loads(read(root/"cases.json"));counts=population(plan)
    need(proof["expected_numeric_outputs_computed"] is False and proof["numeric_fields_or_lifecycle_assertions_weakened"] is False,"no fabricated expected values or weakened checks")
    if kind=="native":
        before=read(root/"basis-unary16-probe.py");after=read(root/"probe.py")
        need(function(before,"observe")==function(after,"observe"),"entire original native observe function unchanged")
        older=json.loads(read(root/"f32-observer-inverse.json"));inverse(before,read(root/"basis-retained16.py"),older)
    else:
        for n in ("driver.py","original-reference.py","runtime-profile.py"):
            need(pin(read(root/n))==old[n],"entire original driver/observer/runtime profile unchanged")
        dtype=json.loads(read(root/"dtype-observer-inverse.json"))
        need(dtype["schema"]=="heptatorch.f32-reference.actual-dtype-source-inverse.v1" and set(dtype["files"])=={"original-reference.py","worker.py"},"original dtype inverse")
        for n,p in dtype["files"].items():
            d="basis-unary16-worker.py" if n=="worker.py" else n
            inverse(read(root/d),read(root/("basis-f32-v1-"+n)),p)
        coordinator=json.loads(read(root/"coordinator-dtype-inverse.json"))
        inverse(read(root/"basis-unary16-run.py"),read(root/"basis-f32-v2-run.py"),coordinator)
        f32=json.loads(read(root/"f32-source-inverse.json"))
        for n,p in f32["files"].items():
            d={"driver.py":"driver.py","worker.py":"basis-f32-v1-worker.py","run.py":"basis-f32-v2-run.py"}[n]
            inverse(read(root/d),read(root/("basis-f64-"+n)),p)
        old16=json.loads(read(root/"source-inverse.json"))
        for label,n in (("worker","worker"),("coordinator","run")):
            derived=read(root/("basis-f64-"+n+".py"));basis=read(root/("basis-"+n+"257.py"))
            p=dict(derived=pin(derived),original=pin(basis),edits=old16["edits"][label]);inverse(derived,basis,p)
        run=read(root/"run.py").decode();worker=read(root/"worker.py").decode()
        need('normalized["original_observe_unchanged"] is False' in run and "original_observe_unchanged=False" in worker,"truthful dtype observer identity")
    for n,w in index["files"].items():need(pin(read(root/n))==w,"all files unchanged during gate")
    need(read(root/"source-index.json")==index_raw,"entire source manifest unchanged")
    return dict(schema="heptatorch.rankn-double-f32.source-admission.v1",status="PASS_SOURCE_ONLY",kind=kind,files=len(actual),source_index=pin(index_raw),basis_files=len(old),literal_case_source=pin(read(root/"cases.json")),cases=16,literal_graph_counts=counts,complete_original_source_inverse=True,all_original_observer_and_tensor_fields_unchanged=True,all_original_lifecycle_and_Owner_assertions_unchanged=True,all_original_reference_custody_and_provenance_checks_preserved=True,expected_numeric_outputs_computed=False,native_executed=False,Torch_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--source",type=Path,required=True);p.add_argument("--report",type=Path,required=True);a=p.parse_args();r=verify(a.source)
    with a.report.open("x") as f:f.write(json.dumps(r,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:r[k] for k in ("status","kind","files","cases","source_index")}),flush=True)
if __name__=="__main__":main()
