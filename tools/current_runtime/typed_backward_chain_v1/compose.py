#!/usr/bin/env python3
"""Compose a bounded native Half/BF16 multilevel op44 automatic backward engine."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE=Path(__file__).resolve().parent
PARENT_SHA="d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"
PARENT_FUNCTIONS=2043
PREVIOUS_SOURCE_SHA="3b58cab4fad1793e15bbd62815c35ec44884972f6656598db9e404fa7b910604"
PREFIX="tb221_"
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
  target:u64 = const() {"value":221}
  selected:bool = compare.eq(opcode,target)
  branch selected backward(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block backward(br:readbuf,bo:mutbuf,bs:mutbuf,brec:u64,bat:u64,bfloor:u64)
  result:u64 = call(br,bo,bs,brec,bat,bfloor) {"function":"tb221_command"}
  ret(result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  previous_result:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"tb221_previous_command"}
  ret(previous_result)
end
'''

def compose(parent):
    parent=Path(parent).resolve(strict=True);raw=read(parent,PARENT_SHA);before=functions(raw)
    need(len(before)==PARENT_FUNCTIONS and not any(n.startswith(PREFIX) for n in before),
         "exact disjoint complete2043 parent")
    need(not any(re.search(rb'\{"value"\s*:\s*221\}',b) for n,b in before.items() if "command" in n),
         "previously unassigned221 command")
    need({p.name for p in HERE.glob("*.hepta")}=={"kernels.hepta"},"entire new native module census")
    kernels=read(HERE/"kernels.hepta");added=functions(kernels)
    need(len(added)==15 and all(n.startswith(PREFIX) for n in added),"all15 authored native functions")
    edits={}
    old="u1542_rankn_adview_view_valid";new="tb221_view_layout"
    body,zero_edits=neutral_fields(before[old],(208,272))
    offset_before=b'  av225:u64 = const() {"value":48}\n'
    offset_after=b'  av225:u64 = const() {"value":640}\n'
    body=rename(once(body,offset_before,offset_after),old,new)
    inverse=rename(once(body,offset_after,offset_before),new,old)
    for change in reversed(zero_edits):inverse=once(inverse,change["after"].encode(),change["before"].encode())
    need(inverse==before[old],"whole original view-layout inverse")
    added[new]=body
    edits[new]=dict(original=old,neutral_fields=zero_edits,
        explicit_replacements=[dict(before=offset_before.decode(),after=offset_after.decode())],
        before=identity(before[old]),after=identity(body),complete_inverse=True,
        obligation="all newly admitted272 Hold and208 references are independently checked through every actual parent")
    for old,new,mapping in (
        ("u1542_rankn_adview_alias_from_wire","tb221_alias_from_wire",
         {"u1542_rankn_adview_public_state_valid":"tb221_source_valid"}),
        ("u1555_rankn_typed_view_vjp_tensor","tb221_vjp_tensor",
         {"u1555_rankn_typed_view_vjp_admit":"tb221_vjp_admit"}),
        ("u1542_rankn_adview_drop_tensor","tb221_drop_tensor",
         {"u1542_rankn_adview_lookup":"tb221_lookup"}),
    ):
        body=calls(rename(before[old],old,new),mapping)
        inverse=rename(calls(body,{v:k for k,v in mapping.items()}),new,old)
        need(inverse==before[old],"complete derived callee-substitution inverse")
        added[new]=body
        edits[new]=dict(original=old,callee_mapping=mapping,before=identity(before[old]),
                        after=identity(body),complete_inverse=True)
    old="tb220_backward";new="tb221_backward"
    mapping={"u1555_rankn_typed_view_vjp_admit":"tb221_vjp_admit",
             "u1555_rankn_typed_view_vjp_tensor":"tb221_vjp_tensor"}
    body=calls(rename(before[old],old,new),mapping)
    offset_before=b'  b4:u64 = const() {"value":48}\n'
    offset_after=b'  b4:u64 = const() {"value":640}\n'
    body=once(body,offset_before,offset_after)
    layout_before=b"block first(b55:mutbuf,b56:u64,b57:u64)\n"
    layout_after=("block first(lg0:mutbuf,lg1:u64,lg2:u64)\n  lg3:u64 = call(lg0,lg1) {\"function\":\"dptr\"}\n  lg4:u64 = call(lg0,lg3) {\"function\":\"getw\"}\n  lg5:u64 = call(lg0,lg1) {\"function\":\"rankn_stride_base\"}\n  lg6:u64 = call(lg0,lg2) {\"function\":\"rankn_stride_base\"}\n  lg7:u64 = const() {\"value\":0}\n  jump grad_layout_loop(lg0,lg1,lg2,lg4,lg5,lg6,lg7)\nblock grad_layout_loop(lg8:mutbuf,lg9:u64,lg10:u64,lg11:u64,lg12:u64,lg13:u64,lg14:u64)\n  lg15:bool = compare.lt(lg14,lg11)\n  branch lg15 grad_layout_axis(lg8,lg9,lg10,lg11,lg12,lg13,lg14) first_layout_ready(lg8,lg9,lg10)\nblock grad_layout_axis(lg16:mutbuf,lg17:u64,lg18:u64,lg19:u64,lg20:u64,lg21:u64,lg22:u64)\n  lg23:u64 = const() {\"value\":8}\n  lg24:u64 = int.mul.wrap(lg22,lg23)\n  lg25:u64 = int.add.wrap(lg20,lg24)\n  lg26:u64 = int.add.wrap(lg21,lg24)\n  lg27:u64 = call(lg16,lg25) {\"function\":\"getw\"}\n  lg28:u64 = call(lg16,lg26,lg27) {\"function\":\"putw\"}\n  lg29:u64 = call(lg16,lg26) {\"function\":\"getw\"}\n  lg30:bool = compare.eq(lg27,lg29)\n  branch lg30 grad_layout_next(lg16,lg17,lg18,lg19,lg20,lg21,lg22) error9(lg16)\nblock grad_layout_next(lg31:mutbuf,lg32:u64,lg33:u64,lg34:u64,lg35:u64,lg36:u64,lg37:u64)\n  lg38:u64 = const() {\"value\":1}\n  lg39:u64 = int.add.wrap(lg37,lg38)\n  jump grad_layout_loop(lg31,lg32,lg33,lg34,lg35,lg36,lg39)\nblock first_layout_ready(b55:mutbuf,b56:u64,b57:u64)\n").encode()
    body=once(body,layout_before,layout_after)
    inverse_body=once(body,layout_after,layout_before)
    inverse=rename(calls(once(inverse_body,offset_after,offset_before),{v:k for k,v in mapping.items()}),new,old)
    need(inverse==before[old],"whole corrected220 binding/accumulation/version/backward inverse")
    added[new]=body
    edits[new]=dict(original=old,callee_mapping=mapping,
        explicit_replacements=[dict(before=offset_before.decode(),after=offset_after.decode()),
            dict(before=layout_before.decode(),after=layout_after.decode())],
        fresh_gradient_stride_vector_matches_exact_leaf=True,
        all_geometry_writes_before_gradient_publication=True,
        before=identity(before[old]),after=identity(body),complete_inverse=True)
    old="tb220_emit_response";new="tb221_emit_response"
    body=once(rename(before[old],old,new),b'{"value":220}',b'{"value":221}')
    inverse=rename(once(body,b'{"value":221}',b'{"value":220}'),new,old)
    need(inverse==before[old],"entire response inverse")
    added[new]=body
    edits[new]=dict(original=old,before=identity(before[old]),after=identity(body),complete_inverse=True)
    old="dtype_original_graph_node_release";new="tb221_graph_node_release_ordered"
    release_before=b"block b6(v37:mutbuf,v38:u64,v39:u64)\n"
    release_after=b'''block b6(er0:mutbuf,er1:u64,er2:u64)
  er3:u64 = const() {"value":200}
  er4:u64 = int.add.wrap(er2,er3)
  er5:u64 = call(er0,er4) {"function":"getw"}
  er6:u64 = const() {"value":208}
  er7:u64 = int.add.wrap(er2,er6)
  er8:u64 = call(er0,er7) {"function":"getw"}
  er9:u64 = bit.or(er5,er8)
  er10:u64 = const() {"value":0}
  er11:bool = compare.eq(er9,er10)
  branch er11 release_tensor_before_parent(er0,er1,er2) release_order_error(er0)
block release_tensor_before_parent(er12:mutbuf,er13:u64,er14:u64)
  er15:u64 = call(er12,er13) {"function":"tensor_row_release"}
  er16:u64 = const() {"value":1}
  er17:bool = compare.eq(er15,er16)
  branch er17 released_tensor_parent_edges_live(er12,er13,er14) release_order_error(er12)
block release_order_error(er18:mutbuf)
  er19:u64 = const() {"value":9}
  er20:u64 = call(er18,er19) {"function":"terror"}
  ret(er20)
block released_tensor_parent_edges_live(v37:mutbuf,v38:u64,v39:u64)
'''
    later_before=b'  v99:u64 = call(v84,v85) {"function":"tensor_row_release"}\n'
    later_after=b'  v99:u64 = const() {"value":1}\n'
    body=rename(once(once(before[old],release_before,release_after),later_before,later_after),old,new)
    inverse=rename(once(once(body,later_after,later_before),release_after,release_before),new,old)
    need(inverse==before[old],"whole graph-node-release inverse with one checked pre-edge tensor release")
    added[new]=body
    edits[new]=dict(original=old,before=identity(before[old]),after=identity(body),complete_inverse=True,
        explicit_replacements=[dict(before=release_before.decode(),after=release_after.decode()),
            dict(before=later_before.decode(),after=later_after.decode())],
        complete_live_tensor_validation_before_any_parent_edge_release=True,
        public_and_incoming_references_must_both_be_zero=True,
        parent_edge_saved_state_and_all_four_graph_owned_hold_release_bodies_unchanged=True,
        post_tensor_release_parent_readers={name:dict(**identity(before[name]),body=before[name].decode())
            for name in ("gradient_parent_count","graph_parent_at","graph_edge_enabled")})
    changed={}
    for name,alias in (
        ("u1542_rankn_adview_or_original_descriptor_valid","tb221_previous_descriptor_valid"),
        ("tensor_row_release","tb221_previous_tensor_row_release"),
        ("command","tb221_previous_command"),
        ("dtype_original_graph_node_release","tb221_previous_graph_node_release"),
    ):
        added[alias]=rename(before[name],name,alias)
        need(rename(added[alias],alias,name)==before[name],"complete unchanged old shared body")
    changed["u1542_rankn_adview_or_original_descriptor_valid"]=fallback(
        "u1542_rankn_adview_or_original_descriptor_valid","tb221_previous_descriptor_valid","tb221_descriptor_valid")
    changed["tensor_row_release"]=b'''fn tensor_row_release(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  released:u64 = call(s,node) {"function":"tb221_tensor_release"}
  ret(released)
end
'''
    changed["command"]=DISPATCH
    changed["dtype_original_graph_node_release"]=b'''fn dtype_original_graph_node_release(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  metadata:u64 = call(s,node) {"function":"tb221_metadata"}
  zero:u64 = const() {"value":0}
  tagged:bool = compare.ne(metadata,zero)
  branch tagged ordered(s,node) previous(s,node)
block ordered(os:mutbuf,on:u64)
  result:u64 = call(os,on) {"function":"tb221_graph_node_release_ordered"}
  ret(result)
block previous(ps:mutbuf,pn:u64)
  original_result:u64 = call(ps,pn) {"function":"tb221_previous_graph_node_release"}
  ret(original_result)
end
'''
    need(len(added)==26 and len(changed)==4 and not set(added).intersection(before),"exact26 additions and4 shared gateways")
    candidate=raw
    for name,body in changed.items():candidate=once(candidate,before[name],body)
    tail=b"".join(added.values());candidate+=tail
    after=functions(candidate)
    need(len(after)==2069 and set(after)==set(before)|set(added),"entire2069 function population")
    need({n for n in before if before[n]!=after[n]}==set(changed),"all2039 other parent bodies unchanged")
    need(external(before)==external(after),"no new external runtime dependency")
    for name,body in {**changed,**added}.items():
        need(list(functions(body))==[name],"one complete HIA function");check_ssa(name,body)
    inverse=candidate[:-len(tail)]
    for name in changed:inverse=once(inverse,changed[name],before[name])
    need(inverse==raw,"complete byte-for-byte inverse of the entire2043 source")
    previous=candidate
    for name in ("tb221_graph_node_release_ordered","tb221_previous_graph_node_release"):
        previous=once(previous,added[name],b"")
    previous=once(previous,changed["dtype_original_graph_node_release"],before["dtype_original_graph_node_release"])
    need(sha(previous)==PREVIOUS_SOURCE_SHA and len(functions(previous))==2067,
         "entire exact previous2067 inverse; all old221 bodies, live validation and numerical paths unchanged")
    report=dict(schema="heptatorch.typed-backward-chain.source.v1",status="PASS_SOURCE_COMPOSITION_ONLY",
        parent_source_path=str(parent),parent_source=identity(raw),parent_functions=PARENT_FUNCTIONS,
        source_sha256=sha(candidate),source_bytes=len(candidate),functions=len(after),
        complete_parent_inverse=True,parent_inverse=identity(inverse),
        complete_previous_source_inverse=True,previous_source_inverse=identity(previous),
        previous_function_count=2067,previous_function_population={name:identity(body) for name,body in functions(previous).items()},
        unchanged_parent_functions=len(before)-len(changed),changed_functions=sorted(changed),
        added_functions=sorted(added),new_external_dependencies=[],
        parent_function_population={name:identity(body) for name,body in before.items()},
        unchanged_parent_population={name:identity(body) for name,body in before.items() if name not in changed},
        shared_full_closures={name:dict(before=before[name].decode(),after=changed[name].decode(),
            before_identity=identity(before[name]),after_identity=identity(changed[name]),
            previous_alias={"command":"tb221_previous_command","tensor_row_release":"tb221_previous_tensor_row_release",
                "u1542_rankn_adview_or_original_descriptor_valid":"tb221_previous_descriptor_valid",
                "dtype_original_graph_node_release":"tb221_previous_graph_node_release"}[name])
            for name in changed},
        derived_whole_body_inverses=edits,
        added_population={name:dict(**identity(body),
            calls=sorted(set(m[2].decode() for m in CALL.finditer(body)))) for name,body in added.items()},
        authoring_files={name:identity(read(HERE/name)) for name in ("compose.py","emit.py","kernels.hepta")},
        scope=dict(opcode=221,dtypes=["Half","BFloat16"],rank_minimum=5,rank_maximum=64,
            chain_depth_minimum=1,chain_depth_maximum=64,retain_graph=True,
            nonempty_positive_stride_contiguous_nested_intervals=True,
            leaf_zero_offset_exact_storage=True,leaf_maximum_elements=262144,
            seed_independent_storage_and_version=True,seed_finite=True,
            incoming_gradient_finite_but_existing_accumulation_may_be_infinite=True,
            real_parent_edges=True,all_parent_incarnations_checked=True,
            all_creation_versions_checked_before_backward=True,
            real_leaf_gradient_binding=True,public_gradient_can_outlive_graph=True,
            fresh_gradient_preserves_complete_leaf_stride_vector=True,
            intermediate_tensors_privately_held_until_last_graph_edge_releases=True,
            graph_owned_metadata_hold_bytes=64,graph_owned_metadata_descriptor_offset=272,
            last_tagged_view_tensor_released_before_its_parent_edges=True,
            normal_live_descriptor_and_chain_validation_unchanged=True),
        ssa_unique_definitions_and_all_branch_arities_checked=True,
        runtime_qualified=False,automatic_backward_qualified=False,full_pytorch_rewrite_complete=False)
    return candidate,report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    source,report=compose(args.parent)
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    (output/"aggregate.hepta").write_bytes(source)
    (output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    need(read(output/"aggregate.hepta")==source,"complete written source readback")
    print(json.dumps({key:report[key] for key in (
        "status","source_sha256","source_bytes","functions","complete_parent_inverse",
        "unchanged_parent_functions","runtime_qualified")},sort_keys=True))

if __name__=="__main__":main()
