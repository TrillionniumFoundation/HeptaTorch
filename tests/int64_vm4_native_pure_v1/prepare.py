#!/usr/bin/env python3
"""Derive four vector-matrix boundary observations with every original Owner predicate intact."""
import argparse,ast,hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE="9fe0ded2eb9af34ada4729614f423abca4822fd4e6e6153e2d73af32c0507b31"
IMAGE="9b5c9b8dcdbd8699c16c61e5e4c0490f93eac50991b536135b0a56b524d73b5c"
ORIGINAL_INDEX=dict(bytes=2366,sha256="15053c01a8c0c3c6908e734881c6f47ae7d6ea95449b719978cfd491376975aa")
PURE=dict(bytes=10447,sha256="8a9e5058dea114bddf5037aaea9592c64cd1dc6533ef6bdac2ba56db457fcf75")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary full source")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole source stable");return b
def save(p,v):
    with Path(p).open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def edit(old,changes):
    current=old;proof=[]
    for before,after in changes:
        count=current.count(before);need(count>0 and before!=after and after not in current,("whole counted source edit",before,count))
        current=current.replace(before,after);proof.append(dict(before=before,after=after,count=count))
    inverse=current
    for e in reversed(proof):
        need(inverse.count(e["after"])==e["count"],"complete counted inverse");inverse=inverse.replace(e["after"],e["before"])
    need(inverse==old,"every original source byte restored");ast.parse(current);compile(current,"<VM4 whole-derived source>","exec")
    return current,dict(original=pin(old),derived=pin(current),edits=proof,whole_original_inverse=True)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source derivation")
    q=argparse.ArgumentParser(allow_abbrev=False);q.add_argument("--observer-parent",required=True,type=Path);q.add_argument("--build",required=True,type=Path);q.add_argument("--output",required=True,type=Path);a=q.parse_args()
    own_index=read(HERE/"source-index.json");own=json.loads(own_index)
    need({p.name for p in HERE.iterdir()}==set(own["files"])|{"source-index.json"},"complete own source census")
    inputs={str(HERE/"source-index.json"):pin(own_index)}
    for name,want in own["files"].items():
        b=read(HERE/name);need(pin(b)==want,"complete own source "+name);inputs[str(HERE/name)]=pin(b)
    index_raw=read(a.observer_parent/"source-index.json");need(pin(index_raw)==ORIGINAL_INDEX,"whole original completed94 observer index")
    index=json.loads(index_raw);need(len(index["files"])==16 and {p.relative_to(a.observer_parent).as_posix() for p in a.observer_parent.rglob("*") if p.is_file()}==set(index["files"])|{"source-index.json"},"all17 complete original observer files")
    original={"source-index.json":index_raw}
    for name,want in index["files"].items():
        b=read(a.observer_parent/name);need(pin(b)==want,"complete original observer "+name);original[name]=b
    for name,b in original.items():inputs[str(a.observer_parent/name)]=pin(b)
    build_raw=read(a.build/"build.json");build=json.loads(build_raw)
    source=read(a.build/"runtime.hepta");image=read(a.build/"heptatorch");pair_raw=read(a.build.parent/"report.json");pair=json.loads(pair_raw)
    need(pin(source)["sha256"]==SOURCE and pin(image)["sha256"]==IMAGE and build["status"]=="PASS_NATIVE_BUILD_ONLY"
         and build["functions"]==3033 and build["units_planned"]==57 and build["source_sha256"]==SOURCE and build["native_sha256"]==IMAGE
         and not build["objects_reused"] and build["all_inputs_unchanged"],"exact new Version-fixed cold image")
    need(pair["functions"]==3033 and pair["source"]==pin(source) and pair["native_sha256"]==IMAGE and pair["complete_products_identical"]
         and pair["complete_parent_inverse"] and pair["all_inputs_unchanged"] and pair["paired_artifacts"]==178,"both complete actual cold builds")
    for path,b in ((a.build/"build.json",build_raw),(a.build/"runtime.hepta",source),(a.build/"heptatorch",image),(a.build.parent/"report.json",pair_raw)):inputs[str(path)]=pin(b)
    old=original["probe.py"].decode()
    changed,observer_proof=edit(old,[
        ('len(plan["cases"])==94 and plan["success_cases"]==80 and plan["refusal_cases"]==14','len(plan["cases"])==4 and plan["success_cases"]==4 and plan["refusal_cases"]==0'),
        ('"whole fixed literal94 Int64 plan"','"whole fixed four vector-matrix boundary cases"'),
        ('schema="heptatorch.int64-matmul94.actual-native-owner.v1"','schema="heptatorch.int64-vm4-output-version.actual-native-owner.v1"'),
        ('PASS_ALL94_INT64_MATMUL_CASES_AND_COMPLETE_OWNER','PASS_ALL4_INT64_MATMUL_CASES_AND_COMPLETE_OWNER'),
        ('cases=94,baseline=BASELINE,rows=rows','cases=4,baseline=BASELINE,rows=rows'),
        ('expected_supported_forward_cases=(0 if BASELINE else 80),shape_dtype_refusals=11,native_factory_refusals=1,unsupported_gradient_refusals=0,native_resource_refusals=2',
         'expected_supported_forward_cases=(0 if BASELINE else 4),shape_dtype_refusals=0,native_factory_refusals=0,unsupported_gradient_refusals=0,native_resource_refusals=0')])
    old_nodes={n.name:ast.get_source_segment(old,n) for n in ast.parse(old).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    new_nodes={n.name:ast.get_source_segment(changed,n) for n in ast.parse(changed).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    need(set(old_nodes)==set(new_nodes) and all(new_nodes[n]==b for n,b in old_nodes.items() if n!="main"),"every original Owner, geometry, case, literal, transport and release body unchanged")
    pure_original=read(HERE/"basis-int64-pure94.py");need(pin(pure_original)==PURE,"whole original zero-process replay")
    pure_lines=[line for line in pure_original.decode().splitlines() if "94" in line]
    pure,pure_proof=edit(pure_original.decode(),[(line,line.replace("94","4")) for line in pure_lines])
    for n in ast.parse(pure_original).body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name!="main":
            m=next(m for m in ast.parse(pure).body if isinstance(m,(ast.FunctionDef,ast.ClassDef)) and m.name==n.name)
            need(ast.dump(n,include_attributes=False)==ast.dump(m,include_attributes=False),"every original pure audit/read/Replay predicate unchanged")
    plan_raw=read(HERE/"cases.json");plan=json.loads(plan_raw)
    need(len(plan["cases"])==4 and plan["success_cases"]==4 and plan["refusal_cases"]==0 and all(x["error"]==0 and x["a"]["dtype"]==x["b"]["dtype"]==2 and len(x["a"]["shape"])==1 and len(x["b"]["shape"])==2 for x in plan["cases"]),"exact four Int64 vector-matrix domains")
    a.output.mkdir(parents=True,exist_ok=False);out=a.output/"observer";out.mkdir();pout=a.output/"pure";pout.mkdir()
    for name,b in original.items():
        if name=="source-index.json":continue
        path=out/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
    for name in ("probe.py","cases.json","source-index.json"):(out/("basis-original94-"+name)).write_bytes(original[name])
    (out/"probe.py").write_text(changed);(out/"cases.json").write_bytes(plan_raw)
    save(out/"VM4-observer-inverse.json",observer_proof)
    entries={p.relative_to(out).as_posix():pin(read(p)) for p in sorted(out.rglob("*")) if p.is_file()}
    save(out/"source-index.json",dict(schema="heptatorch.int64-vm4-output-version.native-source.v1",files=entries))
    (pout/"basis-int64-pure94.py").write_bytes(pure_original);(pout/"pure.py").write_text(pure);save(pout/"source-inverse.json",pure_proof)
    for path,want in inputs.items():need(pin(read(path))==want,"all whole original source/build inputs unchanged")
    save(a.output/"source-admission.json",dict(status="PASS_COMPLETE_VM4_NATIVE_AND_PURE_SOURCE_INVERSES_ONLY",inputs=inputs,observer=observer_proof,pure=pure_proof,
         unchanged_original_observer_functions=[n for n in old_nodes if n!="main"],source=pin(source),native=pin(image),cases=4,native_executed=False,Torch_executed=False))
    print(json.dumps(dict(status="PASS_COMPLETE_VM4_NATIVE_AND_PURE_SOURCE_INVERSES_ONLY",cases=4,observer_index=pin(read(out/"source-index.json")),native_executed=False)),flush=True)
if __name__=="__main__":main()
