#!/usr/bin/env python3
"""Read both complete prior capsules, recover all original files, and admit literal low-rank24."""
import argparse,ast,copy,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={"basis-inputs.json":{"bytes":10884,"sha256":"ae7406a7e19ff7721edaf7222d29c38673d5abace05d9768ae7cd21e46bddb11"},"consumer-derivation.json":{"bytes":6885,"sha256":"c5a1a6cc58c33bb969d6855875dc836012045b404a5484aa701de86b536641be"},"cases.json":{"bytes":34870,"sha256":"7fbe2c2bb4e94ccf14a9c9781f77190113240c96a0e408955a9fc1b40fdafc31"}}
PURPOSE="Independent rank2/3/4 double-matmul baseline: literal inputs only; no expectation values or qualification transfer"
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input "+str(p))
    raw=p.read_bytes();b=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(p))
    return raw
def physical(path):
    p=Path(path);raw=read(p);s=p.lstat()
    return dict(path=str(p.resolve()),**pin(raw),mode=stat.S_IMODE(s.st_mode),identity=[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns])
def save(path,value):
    with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def census(root):
    root=Path(root)
    need(root.is_dir() and not root.is_symlink(),"ordinary capsule")
    need(not any(p.is_symlink() for p in root.rglob("*")),"no capsule symlinks")
    return {p.relative_to(root).as_posix():pin(read(p)) for p in sorted(root.rglob("*")) if p.is_file()}
def core():
    values={}
    for name,w in PINS.items():
        raw=read(HERE/name);need(pin(raw)==w,"frozen complete derivation input "+name);values[name]=json.loads(raw)
    return values
def derive(raw,proof):
    need(pin(raw)==proof["original"],"entire original derivation endpoint")
    text=raw.decode()
    for e in proof["edits"]:
        need(text.count(e["before"])==e["count"],"every forward occurrence")
        text=text.replace(e["before"],e["after"])
    got=text.encode();need(pin(got)==proof["derived"],"entire derived endpoint")
    for e in reversed(proof["edits"]):
        need(text.count(e["after"])==e["count"],"every inverse occurrence")
        text=text.replace(e["after"],e["before"])
    need(text.encode()==raw,"entire original source recovered")
    return got
def function(raw,name):
    text=raw.decode();nodes=[x for x in ast.parse(text).body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)) and x.name==name]
    need(len(nodes)==1,"one complete function "+name);n=nodes[0]
    return "".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno]).encode()
def expected_plan(old):
    need(old["schema"]=="heptatorch.rankn-double-f32.literal-probes.v1" and len(old["cases"])==16,"whole original literal16")
    rows=[x for x in old["cases"] if x["rank"]==5];need(len(rows)==8,"all original rank5 topologies")
    cases=[]
    for rank in (2,3,4):
        for oldrow in rows:
            c=copy.deepcopy(oldrow);c["rank"]=rank;c["name"]=c["name"].replace("rank5_","rank%d_"%rank,1)
            for v in c["inputs"].values():v["shape"]=[1]*(rank-2)+[2,2]
            c["seed"]["shape"]=[1]*(rank-2)+[2,2];cases.append(c)
    return dict(cases=cases,expected_numeric_outputs_computed=False,purpose=PURPOSE,reference_values_embedded=False,schema="heptatorch.lowrank-double-f32.literal-probes.v1")
def population(plan,old):
    need(plan==expected_plan(old),"complete literal24 derived only by ranks and shapes")
    need({(c["rank"],c["topology"],c["backward_opcode"]) for c in plan["cases"]}=={(r,t,b) for r in (2,3,4) for t in ("left","right","shared","two") for b in (57,58)},"full rank/topology/backward cross product")
    return dict(cases=24,matmul_operations=sum(len(c["operations"]) for c in plan["cases"]),leaf_inputs=sum(len(c["inputs"]) for c in plan["cases"]),no_expected_numeric_outputs=True)
def controls(plan,old):
    changes=[
      ("missing_case",lambda p:p["cases"].pop()),
      ("unexpected_rank",lambda p:p["cases"][0].__setitem__("rank",5)),
      ("wrong_input_shape",lambda p:p["cases"][0]["inputs"]["a"].__setitem__("shape",[4])),
      ("changed_literal_value",lambda p:p["cases"][0]["inputs"]["a"]["values"].__setitem__(0,1.0)),
      ("changed_backward_ABI",lambda p:p["cases"][0].__setitem__("backward_opcode",7)),
      ("removed_required_gradient",lambda p:p["cases"][0]["inputs"]["a"].__setitem__("requires",0)),
      ("changed_shared_parent",lambda p:p["cases"][4]["operations"][-1].__setitem__("b","a")),
      ("fabricated_expected_values",lambda p:p.__setitem__("expected_numeric_outputs_computed",True)),
    ];rows=[]
    for name,change in changes:
        damaged=copy.deepcopy(plan);change(damaged)
        try:population(damaged,old)
        except ValueError as e:rows.append(dict(name=name,rejected=True,error=str(e)))
        else:raise ValueError("control admitted "+name)
    return rows
def wrapper():
    return ('#!/usr/bin/env python3\n'
      '"""Delegate the complete preserved source proofs and explicit low-rank derivation."""\n'
      'import hashlib,importlib.util,sys\nfrom pathlib import Path\n'
      'def verify(root):\n'
      '    p=Path(__file__).resolve().parent.parent/"check.py"\n'
      '    raw=p.read_bytes()\n'
      '    if len(raw)!=%d or hashlib.sha256(raw).hexdigest()!=%r:raise ValueError("whole new source checker")\n'
      '    s=importlib.util.spec_from_file_location("complete_lowrank24_source_checker",p)\n'
      '    m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)\n'
      '    return m.verify(root)\n')%(len(read(HERE/"check.py")),pin(read(HERE/"check.py"))["sha256"])
def verify(root=None):
    chosen=Path(root).resolve() if root is not None else None
    need(chosen is None or chosen in (HERE/"native",HERE/"reference"),"explicit new capsule path")
    own_before={str(HERE/n):physical(HERE/n) for n in ("check.py",*PINS)}
    values=core();lock=values["basis-inputs.json"];proof=values["consumer-derivation.json"];plan=values["cases.json"]
    need(proof["entire_native_observe_unchanged"] and proof["entire_reference_driver_unchanged"] and proof["all_original_resource_and_provenance_conditions_unchanged"],"explicit preservation contract")
    reports={};captured={}
    for kind in ("native","reference"):
        basis=HERE/"basis"/kind;wanted=lock["files"][kind]
        need(census(basis)==wanted,"every entire original capsule byte "+kind)
        reports[kind]=module(basis/"source-proof.py","unaltered_source_proof_"+kind).verify(basis)
        need(reports[kind]["cases"]==16 and reports[kind]["files"]==(38 if kind=="native" else 30),"actual whole prior source checker")
        captured.update({str(basis/n):physical(basis/n) for n in wanted})
    old=json.loads(read(HERE/"basis/native/cases.json"))
    need(read(HERE/"basis/native/cases.json")==read(HERE/"basis/reference/cases.json"),"one original population")
    counts=population(plan,old)
    wrap=wrapper().encode()
    for kind in ("native","reference"):
        basis=HERE/"basis"/kind;current=HERE/kind;wanted=lock["files"][kind]
        need(set(census(current))==set(wanted),"complete new capsule inventory "+kind)
        changes=proof["files"][kind]
        for name in wanted:
            if name=="source-index.json":continue
            if name=="cases.json":expected=read(HERE/"cases.json")
            elif name=="source-proof.py":expected=wrap
            elif name in changes:expected=derive(read(basis/name),changes[name])
            else:expected=read(basis/name)
            actual=read(current/name);need(actual==expected,"whole new/source/basis equality "+kind+"/"+name)
            if name.endswith(".py"):ast.parse(actual,filename=str(current/name))
        idx=json.loads(read(current/"source-index.json"))
        need(idx==dict(schema=("heptatorch.lowrank-double-f32.native-source.v1" if kind=="native" else "heptatorch.lowrank-double-f32-fixed24.reference-source.v1"),kind=kind,files={n:pin(read(current/n)) for n in wanted if n!="source-index.json"}),"full current source index "+kind)
        captured.update({str(current/n):physical(current/n) for n in wanted})
    need(function(read(HERE/"basis/native/probe.py"),"observe")==function(read(HERE/"native/probe.py"),"observe"),"entire original native observe unchanged")
    for n in ("driver.py","original-reference.py","runtime-profile.py"):
        need(read(HERE/"reference"/n)==read(HERE/"basis/reference"/n),"entire original Torch observer driver profile")
    rejected=controls(plan,old)
    for name,w in {**own_before,**captured}.items():need(physical(Path(name))==w,"all complete physical source inputs unchanged")
    return dict(schema="heptatorch.lowrank-double3395.complete-source-admission.v1",status="PASS_COMPLETE_LOW_RANK24_SOURCE_ONLY",cases=24,counts=counts,
      original_native=reports["native"],original_reference=reports["reference"],complete_original_files=68,whole_inverse_files=proof["files"],
      all_complete_inputs_unchanged=True,inputs={**own_before,**captured},negative_controls=rejected,
      entire_original_native_observe_unchanged=True,entire_original_Torch_driver_unchanged=True,
      complete_original_resource_and_provenance_conditions_preserved=True,native_executed=False,Torch_executed=False,numerically_qualified=False)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    r=verify();save(a.report,r);print(json.dumps({k:r[k] for k in ("status","cases","complete_original_files","counts")}),flush=True)
if __name__=="__main__":main()
