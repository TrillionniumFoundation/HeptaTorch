#!/usr/bin/env python3
"""Reproduce the five-function HIA partition change from the pinned F64 source."""
import argparse, hashlib, json, os, stat, types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE_MANIFEST="19f9fc4888ad300c572d15a60f874ff5250cacfa8087dbe1fe31563d47420f6f"
NEXT_MANIFEST="a2bb4bd269e3169a0a85f394683a6fc44ca4309eebffdef42664affd3158155f"
RUNTIME="0f6a459a27cf7e6be2ce518bc6d49444d792a2b54ed6b414e506628df5e6c581"
BUILDER="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
INSPECTOR="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
MOVES=(
 ("retained_enable","scan3920v1_28","scan3920v1_14","c8b159bd88529db3704fdb07dddaa793eb1868e1bc3361324793840c97981892"),
 ("softmin_output_previous_retained_enable","scan3920v1_28","scan3920v1_14","1d2d42c26d525dc3cd119a8ef0c89d095ad92330f46def6e71329b76ecbdb651"),
 ("history_prepare_leaf","scan3920v1_05","scan3920v1_17","a111c50c3d97db2fd47b87a1f43fa3c7e210b5820b7f709305d29b83c602a548"),
 ("native_gelu_onednn_exp_negative","scan3920v1_16","scan3920v1_05","33c2f805a450d2c6b24670befc1f9f2ed6f21b23f848ce507ce3b38321ecd093"),
 ("native_f32_gelu","scan3920v1_20","scan3920v1_16","e212ac8246218a2b9d5d2c2f31a849927637b51579a4bb72bd1b247f2116f50e"),
)
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
def digest(b): return hashlib.sha256(b).hexdigest()
def physical(p):
    for q in (p,*p.parents):
        assert not q.is_symlink(),str(q)
    s=p.stat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
    return {k:str(getattr(s,k)) for k in FIELDS}
def write_new(p,b):
    p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"wb") as f:
        assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==b
def apply(base,output):
    base=Path(base).absolute();output=Path(output).absolute()
    assert not output.exists() and not output.is_symlink(),"output must be absent"
    for q in (output.parent,*output.parent.parents):
        assert not q.is_symlink(),str(q)
    assert output.parent.is_dir()
    records={}
    def bind(p,h=None):
        p=Path(p);s=physical(p);b=p.read_bytes()
        assert physical(p)==s,str(p)
        if h is not None:assert digest(b)==h,str(p)
        if p in records:assert records[p]==(s,b),str(p)
        else:records[p]=(s,b)
        return b
    builder_path=base/"tools/current_runtime/build.py"
    builder=bind(builder_path,BUILDER)
    B=types.ModuleType("pinned_hia_builder");B.__file__=str(builder_path)
    exec(compile(builder,str(builder_path),"exec"),B.__dict__)
    inspector=bind(base/"tools/stack_budget/inspect_stack.py",INSPECTOR)
    source=base/"tools/current_runtime/source"
    old_manifest=bind(source/"manifest.json",BASE_MANIFEST)
    old=json.loads(old_manifest)
    runtime,units,summary=B.check_sources(old,source,bind)
    assert digest(runtime)==RUNTIME and len(units)==34
    assert summary["complete_core_bodies_matched"]==3878
    original={e["name"]:(e,b,p) for e,b,p in units}
    core=B.parse_source(runtime)["definitions"]
    original_location={f:e["name"] for e,b,p in units if e["name"] not in B.SUPPORT for f in p["definitions"]}
    location=dict(original_location)
    for f,src,dst,h in MOVES:
        assert location[f]==src and digest(core[f])==h
        assert dst in original and dst not in B.SUPPORT
        location[f]=dst
    nxt_raw=bind(ROOT/"candidate-manifest.json",NEXT_MANIFEST)
    nxt=json.loads(nxt_raw)
    assert [(e["name"],e["path"]) for e in old["units"]]==[(e["name"],e["path"]) for e in nxt["units"]]
    all_bodies={f:b for e,raw,p in units for f,b in p["definitions"].items()}
    imports={}
    for f,b in all_bodies.items():
        m=B.HEADER.match(b);assert m
        imports[f]=b"fn "+m[1]+b"("+m[2]+b") -> ("+m[3]+b") effects("+m[4]+b") external()\n"
    produced={
        "tools/current_runtime/build.py":builder,
        "tools/stack_budget/inspect_stack.py":inspector,
        "tools/current_runtime/source/runtime.hepta":runtime,
        "tools/current_runtime/source/manifest.json":nxt_raw,
    }
    changed=[]
    for e in nxt["units"]:
        u=e["name"];oe,raw,parsed=original[u]
        if u in B.SUPPORT:new=raw
        else:
            order=[f for f in parsed["definitions"] if location[f]==u]
            order+=sorted(f for f in core if location[f]==u and original_location[f]!=u)
            ext={x.decode() for f in order for x in B.CALL.findall(core[f])}-set(order)
            new=raw[:raw.index(b"\n")+1]+b"exports("+b",".join(f.encode() for f in order)+b")\n"
            new+=b"".join(imports[f] for f in sorted(ext))+b"".join(core[f] for f in order)
        assert digest(new)==e["sha256"],u
        produced["tools/current_runtime/source/"+e["path"]]=new
        if new!=raw:changed.append(u)
    assert len(produced)==38 and len(changed)==6
    def in_memory(p,h=None):
        rel=Path(p).relative_to(source).as_posix()
        b=produced["tools/current_runtime/source/"+rel]
        if h is not None:assert digest(b)==h
        return b
    new_runtime,new_units,new_summary=B.check_sources(nxt,source,in_memory)
    joined={f:b for e,raw,p in new_units if e["name"] not in B.SUPPORT for f,b in p["definitions"].items()}
    assert joined==core and new_runtime==runtime
    for e,raw,p in units:
        if e["name"] in B.SUPPORT:continue
        first=next(iter(p["definitions"].values()))
        reconstructed=raw[:raw.index(first)]+b"".join(joined[f] for f in p["definitions"])
        assert reconstructed==raw,e["name"]
    def calls(us):
        return sum(1 for e,b,p in us for body in p["definitions"].values() for c in B.CALL.findall(body) if c.decode() in p["imports"])
    assert calls(units)==32643 and calls(new_units)==32626
    for p,(s,b) in records.items():assert physical(p)==s and p.read_bytes()==b,str(p)
    output.mkdir(mode=0o700,exist_ok=False)
    for name,b in produced.items():write_new(output/name,b)
    for p,(s,b) in records.items():assert physical(p)==s and p.read_bytes()==b,str(p)
    return {
        "schema":"heptatorch.f64-dag-partition-replay.r39.v1",
        "status":"PASS_SOURCE_REPLAY_NATIVE_NOT_RUN",
        "files":len(produced),"functions":len(core),"units":len(new_units),
        "before_source_calls":32643,"after_source_calls":32626,"source_call_headroom":142,
        "changed_units":changed,"moved_functions":len(MOVES),
        "all_complete_bodies_byte_equal":True,"parent_units_inverse_byte_equal":True,
        "all_input_bytes_and_current_nine_fields_unchanged":True,
        "runtime_sha256":digest(runtime),"manifest_sha256":digest(nxt_raw),
        "limits":B.LIMITS,"native_execution":False,"default_promoted":False,
        "all17_global_gates":"HOLD","full_rewrite_complete":False,
        "output_files":[{"path":name,"bytes":len(b),"sha256":digest(b)} for name,b in sorted(produced.items())],
    }
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    print(json.dumps(apply(a.base,a.output),sort_keys=True,indent=2,allow_nan=False))
