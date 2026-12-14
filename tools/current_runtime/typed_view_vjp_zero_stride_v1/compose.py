#!/usr/bin/env python3
"""Compose a bounded length-two expanded-axis live Half/BF16 VJP, opcode215."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE=Path(__file__).resolve().parent
PARENT_SHA="c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9"
SOURCE_SHA="59eba191ed693a64bb306f6d5376d237dc72fe231419f2ce8462110eb662ffff"
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")')
PREFIX="typed_vjp215_"
FALLBACK="typed_vjp_zero_stride_previous_command"
NAMES=("admit","tensor","command","emit_response")
CUSTOM=("axis.hepta","domain.hepta","fill.hepta","sum_pair.hepta")
CUSTOM_SHA={"axis.hepta": "c9fd95857fc27abb48682efde33f3901082da9efaa716d562dc5f7fcbbc9310f", "domain.hepta": "c413585e8b3ee9e8d6e71543df76498c672eb13e50e6f16f376f7d6623259f37", "fill.hepta": "a6aa3a4e7dc4d0a715781c333af14580ad9a74be2285ef7b82c35684f311fb74", "sum_pair.hepta": "721804be2ae9799623825adc44a18034b7ce03d1740ceeb897a90f24c9430f55"}
def need(ok,message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def identity(raw): return dict(bytes=len(raw),sha256=sha(raw))
def read(path):
    path=Path(path); before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary complete source")
    raw=path.read_bytes()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(fields(before)==fields(path.lstat()) and len(raw)==before.st_size,"stable complete source")
    return raw
def functions(raw):
    rows=list(FUNCTION.finditer(raw))
    result={m[1].decode():m[0] for m in rows}
    need(len(rows)==len(result)==len(re.findall(rb"^fn ",raw,re.M)),"all and only complete unique functions")
    return result
def once(raw,old,new):
    need(old!=new and raw.count(old)==1,"one exact transformation")
    return raw.replace(old,new,1)
def rename(raw,old,new):
    return once(raw,("fn "+old+"(").encode(),("fn "+new+"(").encode())
def derive(parent_path):
    parent=read(parent_path)
    need(sha(parent)==PARENT_SHA,"entire exact1988 parent")
    original=functions(parent)
    need(len(original)==1988,"all1988 parent functions")
    keys={name:"u1555_rankn_typed_view_vjp_"+name for name in NAMES}
    mapping={keys[name]:PREFIX+name for name in NAMES}
    def remap(raw):
        return CALL.sub(lambda m:m[1]+mapping.get(m[2].decode(),m[2].decode()).encode()+m[3],raw)
    added={PREFIX+name:remap(rename(original[keys[name]],keys[name],PREFIX+name)) for name in NAMES}
    added[PREFIX+"admit"]=once(added[PREFIX+"admit"],
        b'{"function":"u1555_rankn_typed_view_vjp_nonoverlap"}',
        b'{"function":"typed_vjp215_domain"}')
    added[PREFIX+"tensor"]=once(added[PREFIX+"tensor"],
        b'{"function":"u1555_rankn_typed_view_vjp_fill"}',
        b'{"function":"typed_vjp215_fill"}')
    added[PREFIX+"emit_response"]=once(added[PREFIX+"emit_response"],b'{"value":212}',b'{"value":215}')
    proof_name="u1555_rankn_typed_view_vjp_nonoverlap"
    proof=rename(original[proof_name],proof_name,PREFIX+"reduced_nonoverlap")
    proof=once(proof,b"  branch av25 inner_init",
        b'  zs_outer_zero:u64 = const() {"value":0}\n'
        b'  zs_outer_nonzero:bool = compare.ne(av23,zs_outer_zero)\n'
        b'  zs_outer_active:bool = bool.and(av25,zs_outer_nonzero)\n'
        b'  branch zs_outer_active inner_init')
    proof=once(proof,b"  branch av67 other",
        b'  zs_inner_zero:u64 = const() {"value":0}\n'
        b'  zs_inner_nonzero:bool = compare.ne(av63,zs_inner_zero)\n'
        b'  zs_inner_active:bool = bool.and(av67,zs_inner_nonzero)\n'
        b'  branch zs_inner_active other')
    added[PREFIX+"reduced_nonoverlap"]=proof
    custom={}
    for filename in CUSTOM:
        raw=read(HERE/"custom"/filename)
        custom[filename]=identity(raw)
        rows=functions(raw)
        need(not set(rows)&(set(original)|set(added)),"disjoint complete custom symbols")
        need(b"".join(rows.values())==raw,"custom files contain complete declared functions only")
        added.update(rows)
    need(set(CUSTOM_SHA)==set(CUSTOM),"all fixed custom source pins")
    need({name:row["sha256"] for name,row in custom.items()}==CUSTOM_SHA,"entire fixed authored custom source")
    added[FALLBACK]=rename(original["command"],"command",FALLBACK)
    dispatch=b"""fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  target:u64 = const() {"value":215}
  selected:bool = compare.eq(opcode,target)
  branch selected operation(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block operation(vr:readbuf,vo:mutbuf,vs:mutbuf,vrec:u64,vat:u64,vfloor:u64)
  result:u64 = call(vr,vo,vs,vrec,vat,vfloor) {"function":"typed_vjp215_command"}
  ret(result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  prior:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"typed_vjp_zero_stride_previous_command"}
  ret(prior)
end
"""
    need(not set(added)&set(original),"no inherited name overwritten")
    tail=b"".join(added.values())
    candidate=once(parent,original["command"],dispatch)+tail
    current=functions(candidate)
    need(len(current)==1999 and set(current)==set(original)|set(added),"exact1999 function census")
    need([name for name in original if current[name]!=original[name]]==["command"],"all1987 inherited non-dispatch bodies unchanged")
    need(once(candidate[:-len(tail)],dispatch,original["command"])==parent,"whole byte-exact parent inverse")
    external=lambda rows:{m[2].decode() for body in rows.values() for m in CALL.finditer(body)}-set(rows)
    need(external(current)==external(original),"no new external numerical runtime")
    after=dict(added,command=dispatch)
    result=dict(schema="heptatorch.typed-vjp215.source.v1",status="PASS_SOURCE_ONLY",
        parent_sha256=PARENT_SHA,parent_functions=1988,source_sha256=sha(candidate),
        source_bytes=len(candidate),functions=1999,unchanged_parent_functions=1987,
        changed_parent_functions=["command"],complete_parent_inverse=True,opcode=215,
        old_opcode212_unchanged=True,inputs_temporarily_mutated=False,
        original_nonoverlap_copy_body_unchanged=True,expanded_axis_count=1,expanded_axis_extent=2,
        additional_overlap=False,empty_views=False,seed_alias=False,automatic_backward=False,
        custom_files=custom,added_functions={k:identity(v) for k,v in added.items()},
        numerical_algorithms_in_host=False,native_built=False,native_qualified=False,
        full_pytorch_rewrite_complete=False)
    return candidate,result,after
def source(parent_path):
    candidate,result,after=derive(parent_path)
    need(sha(candidate)==SOURCE_SHA,"complete exact1999 source")
    need({p.name for p in (HERE/"after").iterdir()}=={name+".hepta" for name in after},"all and only explicit new HIA bodies")
    for name,raw in after.items():
        need(read(HERE/"after"/(name+".hepta"))==raw,"explicit complete HIA body matches declared derivation")
    return candidate,result,after
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    candidate,result,after=source(args.parent)
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    (output/"aggregate.hepta").write_bytes(candidate)
    (output/"source-admission.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    (output/"after").mkdir()
    for name,raw in after.items():(output/"after"/(name+".hepta")).write_bytes(raw)
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__": main()
