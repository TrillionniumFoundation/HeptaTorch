#!/usr/bin/env python3
"""Add bounded single-zero-axis reduction to the exact2794 HIA view runtime."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
PARENT_SHA256="62c7652c3ff86347f96cb66863eb98f3ffcca906134aac91d2cbfe0d01a62467"
PARENT_FUNCTIONS=2794
FUNCTIONS=2803
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(r'"function"\s*:\s*"([^"]+)"')
def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def functions(source, count):
    rows = list(FUNCTION.finditer(source))
    values = {row[1]: row[0] for row in rows}
    need(len(values) == len(rows) == len(re.findall(r"^fn ", source, re.M)) == count,
         "complete unique function population")
    return values


def rename(body, before, after):
    token = "fn " + before + "("
    need(body.startswith(token) and body.count(token) == 1, "exact function declaration")
    return body.replace(token, "fn " + after + "(", 1)


def graph(bodies):
    edges = {name: set(CALL.findall(body)) for name, body in bodies.items()}
    external = set().union(*edges.values()) - bodies.keys()
    visited, active = set(), set()
    def visit(name):
        need(name not in active, "native call cycle: " + name)
        if name in visited:
            return
        active.add(name)
        for target in sorted(edges[name] & bodies.keys()):
            visit(target)
        active.remove(name)
        visited.add(name)
    for name in sorted(bodies):
        visit(name)
    return external



SELECTED='fn inlinezero2794_selected(s:mutbuf,view:u64,base:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,view:u64,base:u64)\n  next_at:u64 = const() {"value":8}\n  next_node:u64 = call(s,next_at) {"function":"getw"}\n  zero:u64 = const() {"value":0}\n  vp:bool = compare.gt(view,zero)\n  bp:bool = compare.gt(base,zero)\n  va:bool = compare.lt(view,next_node)\n  ba:bool = compare.lt(base,next_node)\n  positive:bool = bool.and(vp,bp)\n  allocated:bool = bool.and(va,ba)\n  bounded:bool = bool.and(positive,allocated)\n  branch bounded ranks(s,view,base) no()\nblock ranks(rs:mutbuf,rv:u64,rb:u64)\n  view_pointer:u64 = call(rs,rv) {"function":"dptr"}\n  base_pointer:u64 = call(rs,rb) {"function":"dptr"}\n  view_rank:u64 = call(rs,view_pointer) {"function":"getw"}\n  base_rank:u64 = call(rs,base_pointer) {"function":"getw"}\n  four:u64 = const() {"value":4}\n  view_inline:bool = compare.le(view_rank,four)\n  base_inline:bool = compare.le(base_rank,four)\n  both_inline:bool = bool.and(view_inline,base_inline)\n  branch both_inline valid(rs,rv,rb) no()\nblock valid(vs:mutbuf,vv:u64,vb:u64)\n  view_valid:u64 = call(vs,vv) {"function":"u1542_rankn_adview_view_valid"}\n  base_valid:u64 = call(vs,vb) {"function":"u1542_rankn_adview_base_valid"}\n  one:u64 = const() {"value":1}\n  view_ok:bool = compare.eq(view_valid,one)\n  base_ok:bool = compare.eq(base_valid,one)\n  structures:bool = bool.and(view_ok,base_ok)\n  branch structures axis(vs,vv) no()\nblock axis(as:mutbuf,av:u64)\n  found:u64 = call(as,av) {"function":"inlinezero2794_expanded_axis"}\n  azero:u64 = const() {"value":0}\n  repeated:bool = compare.ne(found,azero)\n  proof:u64 = call(as,av) {"function":"typed_vjp215_reduced_nonoverlap"}\n  aone:u64 = const() {"value":1}\n  injective:bool = compare.eq(proof,aone)\n  selected:bool = bool.and(repeated,injective)\n  result:u64 = select(selected,aone,azero)\n  ret(result)\nblock no()\n  rejected:u64 = const() {"value":0}\n  ret(rejected)\nend\n'
WRAPPER='fn tvjp216_tensor(s:mutbuf,view:u64,base:u64,seed:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,view:u64,base:u64,seed:u64)\n  selected:u64 = call(s,view,base) {"function":"inlinezero2794_selected"}\n  one:u64 = const() {"value":1}\n  generic:bool = compare.eq(selected,one)\n  branch generic expanded(s,view,base,seed) previous(s,view,base,seed)\nblock expanded(es:mutbuf,ev:u64,eb:u64,eg:u64)\n  extended:u64 = call(es,ev,eb,eg) {"function":"inlinezero2794_tensor"}\n  ret(extended)\nblock previous(ps:mutbuf,pv:u64,pb:u64,pg:u64)\n  original:u64 = call(ps,pv,pb,pg) {"function":"inlinezero2794_previous_tvjp216_tensor"}\n  ret(original)\nend\n'
SUM_AXIS='fn inlinezero2794_sum_axis(s:mutbuf,seed:u64,dtype:u64,first:u64,tail:u64,extent:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,seed:u64,dtype:u64,first:u64,tail:u64,extent:u64)\n  zero:u64 = const() {"value":0}\n  jump loop(s,seed,dtype,first,tail,extent,zero,zero)\nblock loop(ls:mutbuf,lg:u64,ld:u64,lf:u64,lt:u64,le:u64,li:u64,acc:u64)\n  more:bool = compare.lt(li,le)\n  branch more read(ls,lg,ld,lf,lt,le,li,acc) finish(ld,acc)\nblock read(rs:mutbuf,rg:u64,rd:u64,rf:u64,rt:u64,re:u64,ri:u64,ra:u64)\n  delta:u64 = int.mul.wrap(ri,rt)\n  index:u64 = int.add.wrap(rf,delta)\n  address:u64 = call(rs,rg,index) {"function":"u1524_rankn_fill_address"}\n  rz:u64 = const() {"value":0}\n  error:u64 = call(rs,rz) {"function":"getw"}\n  clean:bool = compare.eq(error,rz)\n  branch clean load(rs,rg,rd,rf,rt,re,ri,ra,address) failed()\nblock load(vs:mutbuf,vg:u64,vd:u64,vf:u64,vt:u64,ve:u64,vi:u64,va:u64,vaddress:u64)\n  width:u64 = const() {"value":2}\n  value:u64 = call(vs,vaddress,width) {"function":"typed_load"}\n  vz:u64 = const() {"value":0}\n  load_error:u64 = call(vs,vz) {"function":"getw"}\n  load_ok:bool = compare.eq(load_error,vz)\n  branch load_ok add(vs,vg,vd,vf,vt,ve,vi,va,value) failed()\nblock add(as:mutbuf,ag:u64,ad:u64,af:u64,at:u64,ae:u64,ai:u64,aa:u64,aw:u64)\n  promoted:u64 = call(aw,ad) {"function":"half_mul_to_f32"}\n  addition:u64 = const() {"value":1}\n  prefer_first:u64 = const() {"value":0}\n  accumulated:u64 = call(aa,promoted,addition,prefer_first) {"function":"half_addsub_f32"}\n  next:u64 = int.add.wrap(ai,addition)\n  jump loop(as,ag,ad,af,at,ae,next,accumulated)\nblock finish(fd:u64,fa:u64)\n  fzero:u64 = const() {"value":0}\n  fadd:u64 = const() {"value":1}\n  final:u64 = call(fzero,fa,fadd,fzero) {"function":"half_addsub_f32"}\n  half:u64 = const() {"value":5}\n  is_half:bool = compare.eq(fd,half)\n  branch is_half cast_half(final) cast_bf16(final,fd)\nblock cast_half(hv:u64)\n  half_word:u64 = call(hv) {"function":"round_f16"}\n  ret(half_word)\nblock cast_bf16(bv:u64,bd:u64)\n  bf16_word:u64 = call(bv,bd) {"function":"rankn_as_strided_vjp_overlap_cast"}\n  ret(bf16_word)\nblock failed()\n  failure:u64 = const() {"value":0}\n  ret(failure)\nend\n'
REDUCE='fn inlinezero2794_reduce(s:mutbuf,view:u64,base:u64,seed:u64,result:u64,axis_after:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,view:u64,base:u64,seed:u64,result:u64,axis_after:u64)\n  view_pointer:u64 = call(s,view) {"function":"dptr"}\n  base_pointer:u64 = call(s,base) {"function":"dptr"}\n  result_pointer:u64 = call(s,result) {"function":"dptr"}\n  rank:u64 = call(s,view_pointer) {"function":"getw"}\n  count_field:u64 = const() {"value":8}\n  count_at:u64 = int.add.wrap(view_pointer,count_field)\n  count:u64 = call(s,count_at) {"function":"getw"}\n  shape:u64 = call(s,view) {"function":"rankn_shape_base"}\n  one:u64 = const() {"value":1}\n  axis:u64 = int.sub.wrap(axis_after,one)\n  axis_delta:u64 = int.mul.wrap(axis,count_field)\n  extent_at:u64 = int.add.wrap(shape,axis_delta)\n  extent:u64 = call(s,extent_at) {"function":"getw"}\n  reduced_count:u64 = int.div.checked(count,extent)\n  data_field:u64 = const() {"value":16}\n  base_at:u64 = int.add.wrap(base_pointer,data_field)\n  result_at:u64 = int.add.wrap(result_pointer,data_field)\n  base_data:u64 = call(s,base_at) {"function":"getw"}\n  result_data:u64 = call(s,result_at) {"function":"getw"}\n  dtype:u64 = call(s,result) {"function":"tensor_dtype"}\n  jump tail(s,view,seed,reduced_count,base_data,result_data,dtype,shape,rank,axis_after,one,extent)\nblock tail(ts:mutbuf,tv:u64,tg:u64,tc:u64,tb:u64,to:u64,td:u64,tshape:u64,tr:u64,ti:u64,product:u64,te:u64)\n  more_axes:bool = compare.lt(ti,tr)\n  branch more_axes multiply(ts,tv,tg,tc,tb,to,td,tshape,tr,ti,product,te) begin(ts,tv,tg,tc,tb,to,td,product,te)\nblock multiply(ms:mutbuf,mv:u64,mg:u64,mc:u64,mb:u64,mo:u64,md:u64,mshape:u64,mr:u64,mi:u64,mp:u64,me:u64)\n  word:u64 = const() {"value":8}\n  delta:u64 = int.mul.wrap(mi,word)\n  address:u64 = int.add.wrap(mshape,delta)\n  next_extent:u64 = call(ms,address) {"function":"getw"}\n  next_product:u64 = int.mul.wrap(mp,next_extent)\n  mone:u64 = const() {"value":1}\n  next_axis:u64 = int.add.wrap(mi,mone)\n  jump tail(ms,mv,mg,mc,mb,mo,md,mshape,mr,next_axis,next_product,me)\nblock begin(bs:mutbuf,bv:u64,bg:u64,bc:u64,bb:u64,bo:u64,bd:u64,bp:u64,be:u64)\n  first_index:u64 = const() {"value":0}\n  jump loop(bs,bv,bg,bc,bb,bo,bd,bp,first_index,be)\nblock loop(ls:mutbuf,lv:u64,lg:u64,lc:u64,lb:u64,lo:u64,ld:u64,lp:u64,li:u64,le:u64)\n  more_values:bool = compare.lt(li,lc)\n  branch more_values indices(ls,lv,lg,lc,lb,lo,ld,lp,li,le) done(ls)\nblock indices(is:mutbuf,iv:u64,ig:u64,ic:u64,ib:u64,io:u64,id:u64,ip:u64,ii:u64,ie:u64)\n  outer:u64 = int.div.checked(ii,ip)\n  inner:u64 = int.rem.checked(ii,ip)\n  group_block:u64 = int.mul.wrap(ip,ie)\n  outer_start:u64 = int.mul.wrap(outer,group_block)\n  first:u64 = int.add.wrap(outer_start,inner)\n  view_address:u64 = call(is,iv,first) {"function":"u1524_rankn_fill_address"}\n  sum:u64 = call(is,ig,id,first,ip,ie) {"function":"inlinezero2794_sum_axis"}\n  izero:u64 = const() {"value":0}\n  address_error:u64 = call(is,izero) {"function":"getw"}\n  valid:bool = compare.eq(address_error,izero)\n  branch valid store(is,iv,ig,ic,ib,io,id,ip,ii,ie,view_address,sum) failed()\nblock store(ws:mutbuf,wv:u64,wg:u64,wc:u64,wb:u64,wo:u64,wd:u64,wp:u64,wi:u64,we:u64,wva:u64,wsum:u64)\n  width:u64 = const() {"value":2}\n  relative:u64 = int.sub.wrap(wva,wb)\n  destination:u64 = int.add.wrap(wo,relative)\n  written:u64 = call(ws,destination,width,wsum) {"function":"typed_store"}\n  wone:u64 = const() {"value":1}\n  success:bool = compare.eq(written,wone)\n  branch success advance(ws,wv,wg,wc,wb,wo,wd,wp,wi,we) failed()\nblock advance(ns:mutbuf,nv:u64,ng:u64,nc:u64,nb:u64,no:u64,nd:u64,np:u64,ni:u64,ne:u64)\n  none:u64 = const() {"value":1}\n  next:u64 = int.add.wrap(ni,none)\n  jump loop(ns,nv,ng,nc,nb,no,nd,np,next,ne)\nblock done(ds:mutbuf)\n  dzero:u64 = const() {"value":0}\n  final_error:u64 = call(ds,dzero) {"function":"getw"}\n  clean:bool = compare.eq(final_error,dzero)\n  done_one:u64 = const() {"value":1}\n  result_flag:u64 = select(clean,done_one,dzero)\n  ret(result_flag)\nblock failed()\n  failure:u64 = const() {"value":0}\n  ret(failure)\nend\n'

def derive(original,name,suffix,edits):
    new_name="inlinezero2794_"+suffix
    value=rename(original[name],name,new_name)
    for before,after,count in edits:
        need(value.count(before)==count and after not in value,"exact whole-function derivation: "+name)
        value=value.replace(before,after)
    inverse=value
    for before,after,count in reversed(edits):
        need(inverse.count(after)==count,"whole helper inverse site: "+name)
        inverse=inverse.replace(after,before)
    need(rename(inverse,new_name,name)==original[name],"entire original helper inverse: "+name)
    return new_name,value,dict(original_function=name,original=pin(original[name]),derived=pin(value),
        edits=[dict(before=a,after=b,count=c) for a,b,c in edits],whole_original_function_inverse=True)

def compose(parent):
    raw=Path(parent).read_bytes()
    need(pin(raw)["sha256"]==PARENT_SHA256,"whole exact2794 parent")
    source=raw.decode();original=functions(source,PARENT_FUNCTIONS)
    specs=[
      ("typed_vjp215_expanded_axis","expanded_axis",[("pair:bool = compare.eq(ce,ctwo)","pair:bool = compare.gt(ce,ctwo)",1)]),
      ("typed_vjp215_domain","domain",[("\"function\":\"typed_vjp215_expanded_axis\"","\"function\":\"inlinezero2794_expanded_axis\"",1)]),
      ("typedviewinline2776_typed_vjp215_admit","admit",[
        ('av64:u64 = const() {"value":64}','av64:u64 = const() {"value":4}',1),
        ('av70:u64 = const() {"value":64}','av70:u64 = const() {"value":4}',1),
        ('av78:bool = compare.le(av31,av28)','av78:bool = compare.le(av31,av74)',1),
        ('"function":"typed_vjp215_domain"','"function":"inlinezero2794_domain"',1)]),
      ("typed_vjp215_tensor","tensor",[("\"function\":\"typed_vjp215_admit\"","\"function\":\"inlinezero2794_admit\"",1),("\"function\":\"typed_vjp215_fill\"","\"function\":\"inlinezero2794_fill\"",1)]),
      ("typed_vjp215_fill","fill",[("\"function\":\"typed_vjp215_expanded_axis\"","\"function\":\"inlinezero2794_expanded_axis\"",1),("\"function\":\"typed_vjp215_reduce\"","\"function\":\"inlinezero2794_reduce\"",1)])]
    added={};derivations={}
    for name,suffix,edits in specs:
        key,value,proof=derive(original,name,suffix,edits);added[key]=value;derivations[key]=proof
    added['inlinezero2794_selected']=SELECTED
    added['inlinezero2794_sum_axis']=SUM_AXIS
    added['inlinezero2794_reduce']=REDUCE
    alias='inlinezero2794_previous_tvjp216_tensor'
    added[alias]=rename(original['tvjp216_tensor'],'tvjp216_tensor',alias)
    need(not set(added)&set(original),"fresh helper namespace")
    replacement={'tvjp216_tensor':WRAPPER}
    combined=FUNCTION.sub(lambda m:replacement.get(m[1],m[0]),source)+''.join(added.values())
    successor=functions(combined,FUNCTIONS)
    for name,value in original.items():need(successor[name]==replacement.get(name,value),"every unchanged parent function")
    recovered=FUNCTION.sub(lambda m:'' if m[1] in added else original[m[1]],combined)
    need(recovered==source and rename(successor[alias],alias,'tvjp216_tensor')==original['tvjp216_tensor'],"whole parent inverse including all nonfunction bytes")
    need(graph(successor)==graph(original),"acyclic native calls with unchanged external dependencies")
    checker_path=Path(__file__).with_name('basis-source-checker.py');checker_raw=checker_path.read_bytes()
    need(pin(checker_raw)['sha256']=='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7','entire original SSA checker')
    spec=importlib.util.spec_from_file_location('inlinezero2794_original_checker',checker_path)
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for name,value in successor.items():checker.check_function(name,value.encode())
    need(checker_path.read_bytes()==checker_raw and Path(parent).read_bytes()==raw,'whole original sources unchanged')
    report=dict(status='PASS_COMPLETE_INLINE2794_ZERO_AXIS_SOURCE_INVERSE',schema='heptatorch.typed-inline-zero2803.source.v1',
      parent=pin(raw),source=pin(combined),parent_functions=PARENT_FUNCTIONS,functions=FUNCTIONS,
      complete_parent_source_inverse=True,changed_functions=['tvjp216_tensor'],added_functions=list(added),
      unchanged_parent_functions=PARENT_FUNCTIONS-1,whole_helper_derivations=derivations,
      original_pair_and_high_rank_dispatch_body_preserved=True,all_function_SSA_and_block_arities_checked=True,
      source_checker=pin(checker_raw),native_call_graph_acyclic=True,new_rank_range=[0,4],new_dtypes=[5,6],
      new_population='one zero-stride varying axis of extent>2, nonoverlapping remaining geometry, each count<=262144',
      accumulation='F32 with one final cast to the storage dtype; numerical parity requires actual execution',
      native_executed=False,Torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    return combined.encode(),report

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw, report = compose(args.parent.resolve())
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(raw)
    (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("status","functions","source")}))


if __name__ == "__main__":
    main()

