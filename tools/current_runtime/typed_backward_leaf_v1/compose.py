#!/usr/bin/env python3
"""Compose a bounded native Half/BF16 op44-to-leaf automatic backward engine."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE=Path(__file__).resolve().parent
PARENT_SHA="c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9"
PARENT_FUNCTIONS=1988
PREFIX="tb220_"
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")')

def need(ok,message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def identity(raw): return dict(bytes=len(raw),sha256=sha(raw))
def read(path,pin=None):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode),"ordinary complete input")
    raw=path.read_bytes();after=path.lstat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(key(before)==key(after) and len(raw)==before.st_size,"stable complete input")
    need(pin is None or sha(raw)==pin,"fixed complete input: "+str(path))
    return raw
def functions(raw):
    found=list(FUNCTION.finditer(raw));result={m[1].decode():m[0] for m in found}
    need(len(found)==len(result)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique functions")
    return result
def once(raw,before,after):
    need(raw.count(before)==1 and before!=after,"one explicit complete replacement")
    return raw.replace(before,after,1)
def rename(raw,old,new):
    need(raw.startswith(("fn "+old+"(").encode()),"whole declaration")
    return once(raw,("fn "+old+"(").encode(),("fn "+new+"(").encode())
def calls(raw,mapping):
    return CALL.sub(lambda m:m[1]+mapping.get(m[2].decode(),m[2].decode()).encode()+m[3],raw)
def external(fs): return sorted({m[2].decode() for b in fs.values() for m in CALL.finditer(b)}-set(fs))
def check_ssa(name,raw):
    assignments=re.findall(rb"^  (\w+):\w+ =",raw,re.M)
    params=[p.split(b":",1)[0] for row in re.findall(rb"^block \w+\(([^\n]*)\)$",raw,re.M) for p in row.split(b",") if p]
    need(len(assignments+params)==len(set(assignments+params)),"unique SSA definitions: "+name)
    blocks={m[1]:len(m[2].split(b",")) if m[2] else 0 for m in re.finditer(rb"^block (\w+)\(([^\n]*)\)$",raw,re.M)}
    for line in raw.splitlines():
        if line.startswith((b"  branch ",b"  jump ")):
            for m in re.finditer(rb"(\w+)\(([^)]*)\)",line):
                need(m[1] in blocks and (len(m[2].split(b",")) if m[2] else 0)==blocks[m[1]],
                     "every branch target has the declared arity: "+name)
def neutral_fields(raw,offsets):
    edits=[]
    for off in offsets:
        pattern=(rb'(?P<const>  (?P<c>\w+):u64 = const\(\) \{"value":'+str(off).encode()+rb'\}\n)'
            rb'(?P<addr>  (?P<a>\w+):u64 = int.add.wrap\(\w+,(?P=c)\)\n)'
            rb'(?P<load>  (?P<w>\w+):u64 = call\(\w+,(?P=a)\) \{"function":"getw"\}\n)'
            rb'(?P<fold>  (?P<res>\w+):u64 = bit.or\((?P<old>\w+),(?P=w)\)\n)')
        matches=list(re.finditer(pattern,raw));need(len(matches)==1,"one zero-fold field: "+str(off))
        m=matches[0]
        before=m["fold"]
        after=b"  "+m["res"]+b":u64 = bit.or("+m["old"]+b","+m["old"]+b")\n"
        raw=once(raw,before,after)
        edits.append(dict(offset=off,before=before.decode(),after=after.decode()))
    return raw,edits
def fallback(name,old,new):
    return (f'''fn {name}(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  prior:u64 = call(s,node) {{"function":"{old}"}}
  one:u64 = const() {{"value":1}}
  accepted:bool = compare.eq(prior,one)
  branch accepted yes() extension(s,node)
block yes()
  result:u64 = const() {{"value":1}}
  ret(result)
block extension(es:mutbuf,en:u64)
  result_new:u64 = call(es,en) {{"function":"{new}"}}
  ret(result_new)
end
''').encode()
DISPATCH=b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  target:u64 = const() {"value":220}
  selected:bool = compare.eq(opcode,target)
  branch selected backward(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block backward(br:readbuf,bo:mutbuf,bs:mutbuf,brec:u64,bat:u64,bfloor:u64)
  result:u64 = call(br,bo,bs,brec,bat,bfloor) {"function":"tb220_command"}
  ret(result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  previous_result:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"tb220_previous_command"}
  ret(previous_result)
end
'''
def compose(parent):
    parent=Path(parent).resolve(strict=True);raw=read(parent,PARENT_SHA);before=functions(raw)
    need(len(before)==PARENT_FUNCTIONS and not any(n.startswith(PREFIX) for n in before),"exact disjoint1988 parent")
    need(not any(re.search(rb'\{"value"\s*:\s*220\}',b) for n,b in before.items() if "command" in n),"unassigned220")
    need({p.name for p in HERE.glob("*.hepta")}=={"kernels.hepta"},"entire native module census")
    kernels=read(HERE/"kernels.hepta");added=functions(kernels)
    need(len(added)==15 and all(n.startswith(PREFIX) for n in added),"all15 authored native functions")
    transformations={}
    for old,new,fields in (("u1555_rankn_descriptor_valid","tb220_grad_layout",(208,400)),
                           ("u1542_rankn_adview_base_valid","tb220_bound_base_layout",(360,384,392))):
        modified,edits=neutral_fields(before[old],fields)
        body=rename(modified,old,new);inverse=rename(body,new,old)
        for edit in reversed(edits):inverse=once(inverse,edit["after"].encode(),edit["before"].encode())
        need(inverse==before[old],"complete validator derivation inverse")
        added[new]=body;transformations[new]=dict(original=old,edits=edits,before=identity(before[old]),after=identity(body),full_inverse=True)
    for old,new,mapping in (
        ("retained_publish_original","tb220_retained_publish",{"valid":"tb220_gradient_valid"}),
        ("publish_tensor","tb220_publish_gradient",{"valid":"tb220_gradient_valid","retained_publish_original":"tb220_retained_publish"}),
        ("u1542_rankn_adview_drop_tensor","tb220_drop_gradient",{"u1542_rankn_adview_lookup":"tb220_gradient_lookup"})):
        body=calls(rename(before[old],old,new),mapping)
        inverse=rename(calls(body,{v:k for k,v in mapping.items()}),new,old)
        need(inverse==before[old],"complete publish/drop function inverse")
        added[new]=body;transformations[new]=dict(original=old,callee_mapping=mapping,before=identity(before[old]),after=identity(body),full_inverse=True)
    emitter="u1555_rankn_typed_view_vjp_emit_response"
    added["tb220_emit_response"]=once(rename(before[emitter],emitter,"tb220_emit_response"),b'{"value":212}',b'{"value":220}')
    need(rename(once(added["tb220_emit_response"],b'{"value":220}',b'{"value":212}'),"tb220_emit_response",emitter)==before[emitter],"whole response inverse")
    changed={}
    for name in ("gradient_binding","gradient_reference_retain","gradient_reference_release","dtype_original_gradient_audit"):
        mapping={"private_tensor":"tb220_private_gradient"}
        if name=="dtype_original_gradient_audit":mapping["gradient_shape_matches"]="tb220_shape_matches"
        body=calls(before[name],mapping)
        need(body!=before[name] and calls(body,{v:k for k,v in mapping.items()})==before[name],"whole shared-callee inverse")
        changed[name]=body
        transformations[name]=dict(callee_mapping=mapping,before=identity(before[name]),after=identity(body),full_inverse=True)
    for name,alias,new in (
        ("u1542_rankn_adview_base_valid","tb220_previous_base_valid","tb220_bound_base_valid"),
        ("u1542_rankn_adview_or_original_descriptor_valid","tb220_previous_descriptor_valid","tb220_grad_valid")):
        added[alias]=rename(before[name],name,alias)
        need(rename(added[alias],alias,name)==before[name],"entire prior validator preserved")
        changed[name]=fallback(name,alias,new)
    added["tb220_previous_command"]=rename(before["command"],"command","tb220_previous_command")
    changed["command"]=DISPATCH
    need(len(added)==24 and len(changed)==7 and not set(added).intersection(before),"exact24 additions and7 shared changes")
    candidate=raw
    for name,body in changed.items():candidate=once(candidate,before[name],body)
    tail=b"\n"+b"\n".join(added.values());candidate+=tail
    after=functions(candidate)
    need(len(after)==2012 and set(after)==set(before)|set(added),"entire2012 function population")
    need({n for n in before if before[n]!=after[n]}==set(changed),"all1981 other parent bodies unchanged")
    need(external(before)==external(after),"no new external runtime dependencies")
    for name,body in {**changed,**added}.items():
        need(list(functions(body))==[name],"one complete HIA function");check_ssa(name,body)
    inverse=candidate[:-len(tail)]
    for name in reversed(changed):inverse=once(inverse,changed[name],before[name])
    need(inverse==raw,"entire byte-for-byte1988 inverse")
    for name in ("dtype_backward_admit","backward_execute","dtype_original_backward_execute","gradient_new",
                 "gradient_prepare","gradient_accumulate","gradient_shape_matches","partial_apply_node","to_as_strided_backward",
                 "graph_collect","graph_collect_since","graph_node_release","tensor_row_release","gradient_unbind",
                 "node_retain","node_release","bump_version","u1555_rankn_typed_view_vjp_command","u1555_rankn_typed_view_vjp_fill"):
        need(before[name]==after[name],"unchanged whole inherited engine and lifecycle function: "+name)
    sources={str(parent):identity(raw),str(HERE/"kernels.hepta"):identity(kernels),
             str(HERE/"compose.py"):identity(read(HERE/"compose.py")),str(HERE/"emit.py"):identity(read(HERE/"emit.py"))}
    for path,row in sources.items():need(identity(read(path,row["sha256"]))==row,"whole source custody")
    report=dict(schema="heptatorch.typed-backward-leaf.source.v1",status="PASS_COMPLETE_1988_SOURCE_INVERSE",
        functions=2012,parent_functions=1988,source_sha256=sha(candidate),source_bytes=len(candidate),
        parent_source_sha256=PARENT_SHA,complete_parent_inverse=True,changed_parent_functions=list(changed),
        added_functions=list(added),unchanged_parent_functions=1981,complete_derivations=transformations,
        opcode=220,protocol_version=1,dtypes=[5,6],rank_domain=[5,64],max_base_elements=262144,
        graph_domain="one live op44 graph edge discovered from root to strict C-contiguous leaf",
        view_domain="nonempty injective positive-stride geometry within visible base",
        seed_domain="explicit independent noAD, same shape/dtype as root, all logical raw16 values finite",
        accumulation_domain="first raw16 copy; repeated F32 addition and Half/BF16 rounding, including overflow to infinities",
        retain_graph=True,retain_graph_false=False,stale_view_version=False,multiedge=False,
        actual_leaf_gradient_fields=[360,384,392],actual_gradient_reference_fields=[208,400],
        whole_original_gradient_audit_preserved_with_scoped_private_and_shape_gateways=True,
        public_gradient_lifetime="real Tensor handle; survives clear or leaf release until public release",
        native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False,inputs=sources)
    return candidate,report
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args();need(__debug__,"assertions enabled")
    source,report=compose(args.parent);args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(source)
    (args.output/"source-admission.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:report[k] for k in ("status","functions","source_sha256","source_bytes","changed_parent_functions","native_executed")},sort_keys=True))
if __name__=="__main__":main()
