#!/usr/bin/env python3
"""Admit fully validated strided external seeds and follow physical-stride sum dispatch."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
PARENT_SHA256="fb55694be2e90d7b7bd214fd97d24c80b2909fe9fb7591d6b8bac62aba4a2871"
PARENT_FUNCTIONS=2815
FUNCTIONS=2822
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






ROUTE='fn typedseed2815_route(s:mutbuf,seed:u64,first:u64,tail:u64,extent:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,seed:u64,first:u64,tail:u64,extent:u64)\n  descriptor:u64 = call(s,seed) {"function":"dptr"}\n  rank:u64 = call(s,descriptor) {"function":"getw"}\n  shape:u64 = call(s,seed) {"function":"rankn_shape_base"}\n  strides:u64 = call(s,seed) {"function":"rankn_stride_base"}\n  initial_product:u64 = const() {"value":1}\n  jump search(s,shape,strides,rank,first,tail,extent,rank,initial_product)\nblock search(ss:mutbuf,sh:u64,st:u64,sr:u64,sf:u64,tl:u64,ex:u64,remaining:u64,product:u64)\n  search_zero:u64 = const() {"value":0}\n  search_more:bool = compare.gt(remaining,search_zero)\n  branch search_more axis(ss,sh,st,sr,sf,tl,ex,remaining,product) corrupt(ss)\nblock axis(as:mutbuf,ah:u64,at:u64,ar:u64,af:u64,al:u64,ae:u64,an:u64,ap:u64)\n  axis_one:u64 = const() {"value":1}\n  axis_index:u64 = int.sub.wrap(an,axis_one)\n  axis_word:u64 = const() {"value":8}\n  axis_delta:u64 = int.mul.wrap(axis_index,axis_word)\n  axis_shape_at:u64 = int.add.wrap(ah,axis_delta)\n  axis_size:u64 = call(as,axis_shape_at) {"function":"getw"}\n  axis_stride_at:u64 = int.add.wrap(at,axis_delta)\n  axis_stride:u64 = call(as,axis_stride_at) {"function":"getw"}\n  tail_matches:bool = compare.eq(ap,al)\n  extent_matches:bool = compare.eq(axis_size,ae)\n  axis_matches:bool = bool.and(tail_matches,extent_matches)\n  branch axis_matches begin(as,ah,at,ar,af,al,ae,axis_index,axis_stride) next(as,ah,at,ar,af,al,ae,axis_index,ap,axis_size)\nblock next(ns:mutbuf,nh:u64,nt:u64,nr:u64,nf:u64,nl:u64,ne:u64,ni:u64,np:u64,nz:u64)\n  next_product:u64 = int.mul.wrap(np,nz)\n  jump search(ns,nh,nt,nr,nf,nl,ne,ni,next_product)\nblock begin(bs:mutbuf,bh:u64,bt:u64,br:u64,bf:u64,bl:u64,be:u64,ba:u64,bstride:u64)\n  begin_one:u64 = const() {"value":1}\n  begin_zero:u64 = const() {"value":0}\n  jump scan(bs,bh,bt,br,bf,bl,be,ba,bstride,begin_one,begin_zero)\nblock scan(cs:mutbuf,ch:u64,ct:u64,ci:u64,cf:u64,cl:u64,ce:u64,ca:u64,crs:u64,ccount:u64,cstride:u64)\n  scan_zero:u64 = const() {"value":0}\n  scan_more:bool = compare.gt(ci,scan_zero)\n  branch scan_more outer_axis(cs,ch,ct,ci,cf,cl,ce,ca,crs,ccount,cstride) policy(cf,cl,ce,crs,ccount,cstride)\nblock outer_axis(os:mutbuf,oh:u64,ot:u64,oi:u64,of:u64,ol:u64,oe:u64,oa:u64,ors:u64,oc:u64,ost:u64)\n  outer_one:u64 = const() {"value":1}\n  outer_index:u64 = int.sub.wrap(oi,outer_one)\n  outer_word:u64 = const() {"value":8}\n  outer_delta:u64 = int.mul.wrap(outer_index,outer_word)\n  outer_shape_at:u64 = int.add.wrap(oh,outer_delta)\n  outer_size:u64 = call(os,outer_shape_at) {"function":"getw"}\n  outer_stride_at:u64 = int.add.wrap(ot,outer_delta)\n  outer_stride:u64 = call(os,outer_stride_at) {"function":"getw"}\n  is_reduced:bool = compare.eq(outer_index,oa)\n  is_singleton:bool = compare.eq(outer_size,outer_one)\n  skip_axis:bool = bool.or(is_reduced,is_singleton)\n  branch skip_axis scan(os,oh,ot,outer_index,of,ol,oe,oa,ors,oc,ost) coalesce(os,oh,ot,outer_index,of,ol,oe,oa,ors,oc,ost,outer_size,outer_stride)\nblock coalesce(xs:mutbuf,xh:u64,xt:u64,xi:u64,xf:u64,xl:u64,xe:u64,xa:u64,xrs:u64,xc:u64,xst:u64,xsize:u64,xstride:u64)\n  coalesce_one:u64 = const() {"value":1}\n  no_outer_yet:bool = compare.eq(xc,coalesce_one)\n  branch no_outer_yet scan(xs,xh,xt,xi,xf,xl,xe,xa,xrs,xsize,xstride) adjacent(xs,xh,xt,xi,xf,xl,xe,xa,xrs,xc,xst,xsize,xstride)\nblock adjacent(js:mutbuf,jh:u64,jt:u64,ji:u64,jf:u64,jl:u64,je:u64,ja:u64,jrs:u64,jc:u64,jst:u64,jsize:u64,jstride:u64)\n  expected_stride:u64 = int.mul.wrap(jc,jst)\n  physically_adjacent:bool = compare.eq(expected_stride,jstride)\n  joined_count:u64 = int.mul.wrap(jc,jsize)\n  branch physically_adjacent scan(js,jh,jt,ji,jf,jl,je,ja,jrs,joined_count,jst) policy(jf,jl,je,jrs,jc,jst)\nblock policy(pfirst:u64,ptail:u64,pextent:u64,prstride:u64,pcount:u64,pstride:u64)\n  policy_one:u64 = const() {"value":1}\n  policy_sixteen:u64 = const() {"value":16}\n  reduction_contiguous:bool = compare.eq(prstride,policy_one)\n  enough_reduced_values:bool = compare.ge(pextent,policy_sixteen)\n  vector_inner:bool = bool.and(reduction_contiguous,enough_reduced_values)\n  branch vector_inner vector() outer_policy(pfirst,ptail,pextent,prstride,pcount,pstride)\nblock outer_policy(qfirst:u64,qtail:u64,qextent:u64,qrstride:u64,qcount:u64,qstride:u64)\n  outer_policy_one:u64 = const() {"value":1}\n  outer_policy_sixteen:u64 = const() {"value":16}\n  outer_contiguous:bool = compare.eq(qstride,outer_policy_one)\n  enough_outer_values:bool = compare.ge(qcount,outer_policy_sixteen)\n  vector_outer:bool = bool.and(outer_contiguous,enough_outer_values)\n  branch vector_outer vector_group(qfirst,qtail,qextent,qcount) scalar_policy(qfirst,qtail,qextent,qrstride,qcount,qstride)\nblock vector_group(vfirst:u64,vtail:u64,vextent:u64,vcount:u64)\n  vector_group_size:u64 = const() {"value":32}\n  jump grouped(vfirst,vtail,vextent,vcount,vector_group_size)\nblock scalar_policy(kfirst:u64,ktail:u64,kextent:u64,krstride:u64,kcount:u64,kstride:u64)\n  scalar_inner:bool = compare.lt(krstride,kstride)\n  branch scalar_inner row() scalar_group(kfirst,ktail,kextent,kcount)\nblock scalar_group(gfirst:u64,gtail:u64,gextent:u64,gcount:u64)\n  scalar_group_size:u64 = const() {"value":4}\n  jump grouped(gfirst,gtail,gextent,gcount,scalar_group_size)\nblock grouped(hfirst:u64,htail:u64,hextent:u64,hcount:u64,hgroup:u64)\n  logical_block:u64 = int.mul.wrap(htail,hextent)\n  logical_outer:u64 = int.div.checked(hfirst,logical_block)\n  logical_prefix:u64 = int.mul.wrap(logical_outer,htail)\n  logical_inner:u64 = int.rem.checked(hfirst,htail)\n  output_index:u64 = int.add.wrap(logical_prefix,logical_inner)\n  tile_index:u64 = int.rem.checked(output_index,hcount)\n  complete_groups:u64 = int.div.checked(hcount,hgroup)\n  prefix_count:u64 = int.mul.wrap(complete_groups,hgroup)\n  cascade_selected:bool = compare.lt(tile_index,prefix_count)\n  group_one:u64 = const() {"value":1}\n  group_zero:u64 = const() {"value":0}\n  group_result:u64 = select(cascade_selected,group_one,group_zero)\n  ret(group_result)\nblock vector()\n  vector_policy:u64 = const() {"value":2}\n  ret(vector_policy)\nblock row()\n  row_policy:u64 = const() {"value":0}\n  ret(row_policy)\nblock corrupt(es:mutbuf)\n  error_code:u64 = const() {"value":9}\n  error_result:u64 = call(es,error_code) {"function":"terror"}\n  ret(error_result)\nend\n'
VECTOR='fn typedseed2815_vector(s:mutbuf,seed:u64,dtype:u64,first:u64,step:u64,extent:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,seed:u64,dtype:u64,first:u64,step:u64,extent:u64)\n  sixteen:u64 = const() {"value":16}\n  vectors:u64 = int.div.checked(extent,sixteen)\n  initial_index:u64 = int.mul.wrap(vectors,sixteen)\n  initial_acc:u64 = const() {"value":0}\n  jump scalar(s,seed,dtype,first,step,extent,vectors,initial_index,initial_acc)\nblock scalar(ss:mutbuf,sg:u64,sd:u64,sf:u64,st:u64,se:u64,sv:u64,si:u64,sa:u64)\n  more_scalar:bool = compare.lt(si,se)\n  branch more_scalar read_scalar(ss,sg,sd,sf,st,se,sv,si,sa) begin_lanes(ss,sg,sd,sf,st,sv,sa)\nblock read_scalar(rs:mutbuf,rg:u64,rd:u64,rf:u64,rt:u64,re:u64,rv:u64,ri:u64,ra:u64)\n  scalar_delta:u64 = int.mul.wrap(ri,rt)\n  scalar_address:u64 = int.add.wrap(rf,scalar_delta)\n  scalar_value:u64 = call(rs,rg,rd,scalar_address) {"function":"inlineorder2803_load"}\n  scalar_sum:u64 = call(ra,scalar_value) {"function":"inlineorder2803_add"}\n  scalar_one:u64 = const() {"value":1}\n  scalar_next:u64 = int.add.wrap(ri,scalar_one)\n  jump scalar(rs,rg,rd,rf,rt,re,rv,scalar_next,scalar_sum)\nblock begin_lanes(bs:mutbuf,bg:u64,bd:u64,bf:u64,bt:u64,bv:u64,ba:u64)\n  lane_zero:u64 = const() {"value":0}\n  jump lanes(bs,bg,bd,bf,bt,bv,lane_zero,ba)\nblock lanes(ls:mutbuf,lg:u64,ld:u64,lf:u64,lt:u64,lv:u64,li:u64,la:u64)\n  lane_count:u64 = const() {"value":8}\n  more_lanes:bool = compare.lt(li,lane_count)\n  branch more_lanes read_lane(ls,lg,ld,lf,lt,lv,li,la) done(la)\nblock read_lane(vs:mutbuf,vg:u64,vd:u64,vf:u64,vt:u64,vv:u64,vi:u64,va:u64)\n  lane_delta:u64 = int.mul.wrap(vi,vt)\n  lane_first:u64 = int.add.wrap(vf,lane_delta)\n  lane_sixteen:u64 = const() {"value":16}\n  lane_eight:u64 = const() {"value":8}\n  lane_step:u64 = int.mul.wrap(vt,lane_sixteen)\n  lane_pair:u64 = int.mul.wrap(vt,lane_eight)\n  lane_value:u64 = call(vs,vg,vd,lane_first,lane_step,vv,lane_pair) {"function":"inlineorder2803_row"}\n  lane_sum:u64 = call(va,lane_value) {"function":"inlineorder2803_add"}\n  lane_one:u64 = const() {"value":1}\n  lane_next:u64 = int.add.wrap(vi,lane_one)\n  jump lanes(vs,vg,vd,vf,vt,vv,lane_next,lane_sum)\nblock done(total:u64)\n  ret(total)\nend\n'
VALIDATOR='fn typedseed2815_gradient_valid(s:mutbuf,node:u64,scratch:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,node:u64,scratch:u64)\n  original_result:u64 = call(s,node,scratch) {"function":"typed_autograd217_gradient_valid"}\n  original_one:u64 = const() {"value":1}\n  originally_accepted:bool = compare.eq(original_result,original_one)\n  branch originally_accepted done(original_result) strided(s,node,scratch)\nblock done(result:u64)\n  ret(result)\nblock strided(xs:mutbuf,xn:u64,xc:u64)\n  strided_result:u64 = call(xs,xn,xc) {"function":"typedseed2815_input_geometry"}\n  ret(strided_result)\nend\n'
DISPATCH='fn inlinezero2794_sum_axis(s:mutbuf,seed:u64,dtype:u64,first:u64,tail:u64,extent:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,seed:u64,dtype:u64,first:u64,tail:u64,extent:u64)\n  contiguous:u64 = call(s,seed) {"function":"u1555_rankn_typed_view_vjp_base_contiguous"}\n  dispatch_one:u64 = const() {"value":1}\n  original_domain:bool = compare.eq(contiguous,dispatch_one)\n  branch original_domain original(s,seed,dtype,first,tail,extent) route(s,seed,dtype,first,tail,extent)\nblock original(os:mutbuf,og:u64,od:u64,of:u64,ot:u64,oe:u64)\n  original_value:u64 = call(os,og,od,of,ot,oe) {"function":"typedseed2815_previous_sum_axis"}\n  ret(original_value)\nblock route(rs:mutbuf,rg:u64,rd:u64,rf:u64,rt:u64,re:u64)\n  policy:u64 = call(rs,rg,rf,rt,re) {"function":"typedseed2815_route"}\n  route_two:u64 = const() {"value":2}\n  use_vector:bool = compare.eq(policy,route_two)\n  branch use_vector vector(rs,rg,rd,rf,rt,re) choose(rs,rg,rd,rf,rt,re,policy)\nblock choose(cs:mutbuf,cg:u64,cd:u64,cf:u64,ct:u64,ce:u64,cp:u64)\n  choose_one:u64 = const() {"value":1}\n  use_cascade:bool = compare.eq(cp,choose_one)\n  branch use_cascade cascade(cs,cg,cd,cf,ct,ce) row(cs,cg,cd,cf,ct,ce)\nblock vector(vs:mutbuf,vg:u64,vd:u64,vf:u64,vt:u64,ve:u64)\n  vector_sum:u64 = call(vs,vg,vd,vf,vt,ve) {"function":"typedseed2815_vector"}\n  jump cast(vd,vector_sum)\nblock cascade(ks:mutbuf,kg:u64,kd:u64,kf:u64,kt:u64,ke:u64)\n  cascade_pair:u64 = const() {"value":0}\n  cascade_sum:u64 = call(ks,kg,kd,kf,kt,ke,cascade_pair) {"function":"inlineorder2803_cascade"}\n  jump cast(kd,cascade_sum)\nblock row(ws:mutbuf,wg:u64,wd:u64,wf:u64,wt:u64,we:u64)\n  row_pair:u64 = const() {"value":0}\n  row_sum:u64 = call(ws,wg,wd,wf,wt,we,row_pair) {"function":"inlineorder2803_row"}\n  jump cast(wd,row_sum)\nblock cast(cast_dtype:u64,cast_word:u64)\n  cast_zero:u64 = const() {"value":0}\n  cast_value:u64 = call(cast_zero,cast_word) {"function":"inlineorder2803_add"}\n  half_dtype:u64 = const() {"value":5}\n  is_half:bool = compare.eq(cast_dtype,half_dtype)\n  branch is_half half(cast_value) bf16(cast_value,cast_dtype)\nblock half(half_value:u64)\n  rounded_half:u64 = call(half_value) {"function":"round_f16"}\n  ret(rounded_half)\nblock bf16(bf16_value:u64,bf16_dtype:u64)\n  rounded_bf16:u64 = call(bf16_value,bf16_dtype) {"function":"rankn_as_strided_vjp_overlap_cast"}\n  ret(rounded_bf16)\nend\n'
def compose(parent):
    raw=Path(parent).read_bytes();need(pin(raw)['sha256']==PARENT_SHA256,'entire exact2815 parent')
    source=raw.decode();original=functions(source,PARENT_FUNCTIONS)
    changed={};added={};derivations={}
    old='typed_autograd217_gradient_valid';new='typedseed2815_gradient_valid'
    name='typedclone2711_backward';before='"function":"'+old+'"';after='"function":"'+new+'"'
    need(original[name].count(before)==1,'one complete backward seed validator call')
    changed[name]=original[name].replace(before,after)
    derivations[name]=dict(before=before,after=after,whole_original_inverse=changed[name].replace(after,before)==original[name])
    name='typedclone2711_retained_capture'
    before='  v7:u64 = call(incoming_s,incoming_incoming) {"function":"typedclone2711_retained_gradient_structure"}\n'
    after='  input_scratch:u64 = const() {"value":0}\n  v7:u64 = call(incoming_s,incoming_incoming,input_scratch) {"function":"typedseed2815_gradient_valid"}\n'
    need(original[name].count(before)==1,'one complete retained incoming validator call')
    changed[name]=original[name].replace(before,after)
    derivations[name]=dict(before=before,after=after,whole_original_inverse=changed[name].replace(after,before)==original[name])
    input_name='typedseed2815_input_geometry';basis_name='typedinline2757_gradient_valid'
    input_before='  a121:u64 = call(s_ok1,node_ok1) {"function":"u1555_rankn_typed_view_vjp_base_contiguous"}\n'
    input_after='  a121:u64 = const() {"value":1}\n'
    need(original[basis_name].count(input_before)==1,'one final contiguity predicate in complete input validator basis')
    input_body=rename(original[basis_name],basis_name,input_name).replace(input_before,input_after)
    need(rename(input_body,input_name,basis_name).replace(input_after,input_before)==original[basis_name],'entire original input validation inverse')
    added[input_name]=input_body
    added['typedseed2815_gradient_valid']=VALIDATOR
    added['typedseed2815_route']=ROUTE
    added['typedseed2815_vector']=VECTOR
    changed['inlinezero2794_sum_axis']=DISPATCH
    aliases={'typedclone2711_backward':'typedseed2815_previous_backward','typedclone2711_retained_capture':'typedseed2815_previous_retained_capture','inlinezero2794_sum_axis':'typedseed2815_previous_sum_axis'}
    for name,alias in aliases.items():added[alias]=rename(original[name],name,alias)
    need(not(set(added)&set(original)),'all seven names are new')
    combined=FUNCTION.sub(lambda m:changed.get(m[1],m[0]),source)+''.join(added.values())
    successor=functions(combined,FUNCTIONS)
    for name,body in original.items():need(successor[name]==changed.get(name,body),'each original whole function retained or explicitly derived')
    recovered=FUNCTION.sub(lambda m:'' if m[1]in added else original[m[1]],combined)
    need(recovered==source,'entire parent inverse including all nonfunction bytes')
    need(all(row['whole_original_inverse'] for row in derivations.values()),'whole two call-site inverses')
    need(graph(successor)==graph(original),'acyclic native call graph and same external dependencies')
    checker_path=Path(__file__).with_name('basis-source-checker.py');checker_raw=checker_path.read_bytes()
    need(pin(checker_raw)['sha256']=='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7','entire original SSA/block checker')
    spec=importlib.util.spec_from_file_location('strided_seed2815_checker',checker_path);checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    for name,body in successor.items():checker.check_function(name,body.encode())
    need(checker_path.read_bytes()==checker_raw and Path(parent).read_bytes()==raw,'whole parent/checker unchanged')
    report=dict(status='PASS_COMPLETE_STRIDED_SEED2815_SOURCE_INVERSE',schema='heptatorch.strided-seed2822.source.v1',parent=pin(raw),source=pin(combined),parent_functions=PARENT_FUNCTIONS,functions=FUNCTIONS,
      complete_parent_source_inverse=True,changed_functions=sorted(changed),added_functions=sorted(added),unchanged_parent_functions=PARENT_FUNCTIONS-len(changed),whole_callsite_derivations=derivations,
      input_geometry_derivation=dict(basis_function=basis_name,basis=pin(original[basis_name]),derived=pin(input_body),before=input_before,after=input_after,whole_original_inverse=True),
      all_function_SSA_and_block_arities_checked=True,source_checker=pin(checker_raw),native_call_graph_acyclic=True,
      original_internal_gradient_binding_and_output_validators_byte_identical=True,original_contiguous_sum_body_selected_unchanged=True,seed_input_domain='existing complete typed gradient predicate or full inline Half/BFloat16 geometry and lifecycle checks without a contiguity requirement',
      noncontiguous_sum_dispatch='actual reduced/input strides, contiguous-output nonreduced coalescing, original four-level row/cascade policies; logical-step vector inner mapping',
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

