#!/usr/bin/env python3
"""Graft the original F64 SGD source and a separate clone-seed fix onto exact3112."""
import argparse, hashlib, importlib.util, json, re, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":10173445,"sha256":"2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17"}
PARENT_FUNCTIONS=3112
PINS={
 "basis-audit.py":{"bytes":10038,"sha256":"91c47c2364e41fb42af77e4a4cafd87ea66f27a3326ad8df932ec457283ff4e1"},
 "basis2976-delta.hepta":{"bytes":10127,"sha256":"faefb2d7d62d16356b07ecdf0ba1ac4147d4dff2551d33c053327de61a91268a"},
 "basis2977-clone-step.hepta":{"bytes":894,"sha256":"a25ee1a9b347ada7975b38f649a3ef6a3043206d3abf614be263014365789c83"},
}
def need(c,m):
    if not c: raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read_basis(name):
    b=(HERE/name).read_bytes();need(pin(b)==PINS[name],("full fixed basis",name));return b
def helper():
    read_basis("basis-audit.py")
    s=importlib.util.spec_from_file_location("f64sgd_complete_source_graph",HERE/"basis-audit.py")
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def rename(body,old,new):
    lead="fn "+old+"(";need(body.startswith(lead),"exact declaration")
    return body.replace(lead,"fn "+new+"(",1)
def source_index():
    raw=(HERE/"source-index.json").read_bytes();index=json.loads(raw)
    need(index["schema"]=="heptatorch.complete-small-source-index.v1","index schema")
    expected={x["path"]:x for x in index["files"]}
    need(len(expected)==len(index["files"]),"unique indexed inputs")
    actual={str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}
    need(actual==set(expected)|{"source-index.json"},"all and only frozen source files")
    for path,row in expected.items():
        p=HERE/path;b=p.read_bytes();need(pin(b)=={"bytes":row["bytes"],"sha256":row["sha256"]},("source bytes",path))
        need(p.stat().st_nlink==1 and (p.stat().st_mode&0o777)==row["physical_mode"],("source file type and mode",path))
    return pin(raw)
def compose(raw):
    need(pin(raw)==PARENT,"exact complete3112 parent")
    G=helper();before=G.functions(raw);need(len(before)==PARENT_FUNCTIONS,"exact3112 functions")
    need(not any(n.startswith(("f64sgd2971_","f64clone_seed_previous_")) for n in before),"no preexisting graft namespace")
    original=raw.decode();d=G.functions(read_basis("basis2976-delta.hepta"))
    replacements=("command_argument","sgd");new_helpers=("f64sgd2971_selected","f64sgd2971_value","f64sgd2971_step")
    need(set(d)==set(replacements)|set(new_helpers),"whole2976 emission population")
    stage1=original;aliases=[]
    for n in replacements:
        need(stage1.count(before[n])==1,"unique entire original")
        stage1=stage1.replace(before[n],d[n],1)
        aliases.append(rename(before[n],n,"f64sgd2971_previous_"+n))
    tail="".join(aliases)+"".join(d[n] for n in new_helpers);stage1+=tail
    f1=G.functions(stage1)
    added1=["f64sgd2971_previous_command_argument","f64sgd2971_previous_sgd",*new_helpers]
    need(len(f1)==3117 and set(f1)-set(before)==set(added1),"five exact additions")
    need({n for n in before if f1[n]!=before[n]}==set(replacements),"onlySGDandargument changed")
    recovered=stage1[:-len(tail)]
    for n in replacements:recovered=recovered.replace(d[n],before[n],1)
    need(recovered.encode()==raw,"whole3112 inverse from3117")
    g1=G.graph(before,f1)
    # This second stage is explicit. All original19 F64 elementary routing is
    # retained as the complete fallback body; no old2977 qualification is copied.
    clone=read_basis("basis2977-clone-step.hepta").decode()
    cf=G.functions(clone);need(set(cf)=={"f64ad_step"},"exact one original clone wrapper")
    alias=rename(f1["f64ad_step"],"f64ad_step","f64clone_seed_previous_f64ad_step")
    need(stage1.count(f1["f64ad_step"])==1,"unique current step")
    stage2=stage1.replace(f1["f64ad_step"],clone,1)+alias
    f2=G.functions(stage2)
    need(len(f2)==3118 and set(f2)-set(f1)=={"f64clone_seed_previous_f64ad_step"},"one clone fallback alias")
    need({n for n in f1 if f1[n]!=f2[n]}=={"f64ad_step"},"only clone step changed")
    inverse2=stage2[:-len(alias)].replace(clone,f1["f64ad_step"],1)
    need(inverse2==stage1,"whole3117 inverse from3118")
    need(rename(f2["f64clone_seed_previous_f64ad_step"],"f64clone_seed_previous_f64ad_step","f64ad_step")==before["f64ad_step"],"complete current elementary19 step fallback")
    g2=G.graph(f1,f2)
    for n in ("f64ad_seed","f64ad_accumulate","f64ad_node_valid","f64ad_chain_check","unary","binary","matmul","command"):
        need(f2[n]==before[n],("current original family body preserved",n))
    # All original read-only declarations are preserved without changing any
    # closure or widening admission predicates.
    readonly=[n for n,b in before.items() if re.search(r'effects\([^)]*\)',b.splitlines()[0]) and "write" not in re.search(r'effects\(([^)]*)\)',b.splitlines()[0])[1]]
    need(all(f2[n]==before[n] for n in readonly),"every original readonly body")
    report={
      "schema":"heptatorch.f64-sgd3112-two-stage-whole-source-inverse.v1",
      "status":"PASS_SOURCE_INVERSE_ONLY",
      "parent":PARENT,"parent_functions":3112,
      "stage3117":{"source":pin(stage1),"functions":3117,"changed":list(replacements),"added":added1,"whole_parent_inverse":True,"graph":g1},
      "stage3118":{"source":pin(stage2),"functions":3118,"changed":["f64ad_step"],"added":["f64clone_seed_previous_f64ad_step"],"whole_stage3117_inverse":True,"whole_parent3112_inverse":True,"graph":g2},
      "donors":PINS,"original_readonly_names":readonly,"all_original_readonly_bodies_preserved":True,
      "sgd_scope":"rank0..4 contiguous F64 requires-grad leaves; unchanged opcode9 binary32 learning-rate wire; no momentum or weight decay",
      "clone_stage_scope":"only operation17 routes to current full f64ad_seed; complete current step handles all other operations",
      "native_executed":False,"Torch_executed":False,"old_qualification_transferred":False,
      "current_default_changed":False,"full_pytorch_rewrite_complete":False,
    }
    return stage1,stage2,report,{"schema":"heptatorch.complete-replaced-function-bodies.v1","parent":PARENT,"originals":{n:before[n] for n in (*replacements,"f64ad_step")},"stage3117_replacements":{n:d[n] for n in replacements},"stage3117_added":{n:f1[n] for n in added1},"stage3118_replacement":clone,"stage3118_alias":alias}
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__,"real isolated source generation")
    index=source_index();raw=a.parent.read_bytes();s1,s2,report,bodies=compose(raw)
    report["source_index"]=index
    a.output.mkdir(parents=True,exist_ok=False)
    for name,rawout in (("sgd3117.hepta",s1),("sgd-clone3118.hepta",s2)):
        with (a.output/name).open("x") as f:f.write(rawout)
    for name,obj in (("source-admission.json",report),("complete-function-inverse.json",bodies)):
        with (a.output/name).open("x") as f:json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
    need(pin(a.parent.read_bytes())==PARENT and source_index()==index,"all input bytes after")
    print(json.dumps({"status":report["status"],"parent":PARENT,"stage3117":report["stage3117"]["source"],"stage3118":report["stage3118"]["source"],"readonly":len(report["original_readonly_names"])}),flush=True)
if __name__=="__main__":main()
