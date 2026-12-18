#!/usr/bin/env python3
"""Preserve original gradient-value bodies while carrying the incoming Torch layout separately."""
import hashlib,re
from pathlib import Path
PARENT_BYTES=9679306
PARENT_SHA256="b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5"
FUNCTION=re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(value,message):
    if not value:raise ValueError(message)
def one(text,before,after):
    need(before!=after and text.count(before)==1,("unique complete source edit",before))
    changed=text.replace(before,after,1)
    need(changed.replace(after,before,1)==text,"exact edit inverse")
    return changed
def carry(body,newname):
    oldname=re.match(r"fn ([^(]+)\(",body)[1]
    body=one(body,"fn "+oldname+"(","fn "+newname+"(")
    lines=body.splitlines(True)
    lines[0]=one(lines[0],") -> (u64)",",layout:u64) -> (u64)")
    current=None
    for i in range(1,len(lines)):
        line=lines[i]
        header=re.fullmatch(r"block ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)\n",line)
        if header:
            name,args=header.groups();current="layout" if name=="start" else "layout_"+name
            need(re.search(r"\b"+re.escape(current)+r"\b",body) is None,"fresh SSA layout token")
            lines[i]="block "+name+"("+args+("," if args else "")+current+":u64)\n"
        elif line.startswith("  jump ") or line.startswith("  branch "):
            need(current is not None,"branch within original complete block")
            lines[i]=re.sub(r"([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)",lambda m:m[1]+"("+m[2]+("," if m[2] else "")+current+")",line)
    result="".join(lines)
    for line in result.splitlines():
        if line.startswith("block "):
            args=line.split("(",1)[1].split(")",1)[0]
            need((len(args.split(",")) if args else 0)<=16,"complete authored block ABI <=16")
    return result
def emit(parent):
    raw=Path(parent).read_bytes() if not isinstance(parent,bytes) else parent
    need(len(raw)==PARENT_BYTES and hashlib.sha256(raw).hexdigest()==PARENT_SHA256,"entire exact2929 parent")
    text=raw.decode("ascii");matches=list(FUNCTION.finditer(text));original={m[1]:m[0] for m in matches}
    need(len(matches)==len(original)==2929,"whole original function population")
    fill=carry(original["rankn_half_arithmetic_fill"],"accumlayout2929_fill")
    fill=one(fill,"entry(start)\n","entry(dispatch)\n")
    dispatch="""block dispatch(s:mutbuf,left:u64,right:u64,output:u64,action:u64,layout:u64)
  dispatch_p:u64 = call(s,output) {"function":"dptr"}
  dispatch_field:u64 = const() {"value":8}
  dispatch_at:u64 = int.add.wrap(dispatch_p,dispatch_field)
  dispatch_count:u64 = call(s,dispatch_at) {"function":"getw"}
  dispatch_zero:u64 = const() {"value":0}
  dispatch_empty:bool = compare.eq(dispatch_count,dispatch_zero)
  branch dispatch_empty empty(s,left,right,output,action,layout) start(s,left,right,output,action,layout)
block empty(empty_s:mutbuf,empty_left:u64,empty_right:u64,empty_output:u64,empty_action:u64,empty_layout:u64)
  empty_result:u64 = call(empty_s,empty_left,empty_right,empty_output,empty_action) {"function":"leaflayout2849_accumulate_fill"}
  ret(empty_result)
"""
    fill=one(fill,"block start(",dispatch+"block start(")
    original_start=re.search(r"^block start\([^\n]*\)\n[\s\S]*?(?=^block |\Z)",fill,re.M)[0]
    unique_start=re.sub(r"\b(s|left|right|output|action|layout)\b",lambda m:"initial_"+m[0],original_start)
    fill=one(fill,original_start,unique_start)
    fill=one(fill,'call(ge_s,ge_right) {"function":"rankn_half_arithmetic_is_scalar"}',
                  'call(ge_s,layout_geometry) {"function":"rankn_half_arithmetic_is_scalar"}')
    fill=one(fill,'call(ge_s,ge_output,ge_left,ge_right,scalar_right) {"function":"rankn_half_arithmetic_inner_extent"}',
                  'call(ge_s,ge_output,ge_left,layout_geometry,scalar_right) {"function":"rankn_half_arithmetic_inner_extent"}')
    fill=one(fill,'call(ge_s,ge_output,ge_right) {"function":"rankn_half_arithmetic_inner_stride"}',
                  'call(ge_s,ge_output,layout_geometry) {"function":"rankn_half_arithmetic_inner_stride"}')
    fill=one(fill,"block geometry(ge_s:mutbuf,ge_left:u64,ge_right:u64,ge_output:u64,ge_action:u64,ge_lavailable:u64,ge_ravailable:u64,layout_geometry:u64)\n","block geometry(ctx_s:mutbuf,ctx_left:u64,ctx_right:u64,ctx_output:u64,ctx_action:u64,ctx_lavailable:u64,ctx_ravailable:u64,ctx_layout:u64)\n  ctx_zero:u64 = const() {\"value\":0}\n  ctx_canonical:bool = compare.eq(ctx_layout,ctx_zero)\n  branch ctx_canonical canonical_geometry(ctx_s,ctx_left,ctx_right,ctx_output,ctx_action,ctx_lavailable,ctx_ravailable,ctx_layout) original_geometry(ctx_s,ctx_left,ctx_right,ctx_output,ctx_action,ctx_lavailable,ctx_ravailable,ctx_layout)\nblock canonical_geometry(ca_s:mutbuf,ca_left:u64,ca_right:u64,ca_output:u64,ca_action:u64,ca_lavailable:u64,ca_ravailable:u64,ca_layout:u64)\n  ca_inner:u64 = call(ca_s,ca_output) {\"function\":\"accumlayout2929_canonical_extent\"}\n  ca_zero:u64 = const() {\"value\":0}\n  ca_one:u64 = const() {\"value\":1}\n  ca_nonempty:bool = compare.gt(ca_inner,ca_zero)\n  ca_inplace:bool = compare.eq(ca_left,ca_output)\n  ca_add:bool = compare.eq(ca_action,ca_one)\n  ca_operation:bool = bool.and(ca_inplace,ca_add)\n  ca_valid:bool = bool.and(ca_nonempty,ca_operation)\n  branch ca_valid canonical_ready(ca_s,ca_left,ca_right,ca_output,ca_action,ca_lavailable,ca_ravailable,ca_layout,ca_inner) corrupt(ca_s,ca_layout)\nblock canonical_ready(cr_s:mutbuf,cr_left:u64,cr_right:u64,cr_output:u64,cr_action:u64,cr_lavailable:u64,cr_ravailable:u64,cr_layout:u64,cr_inner:u64)\n  cr_dtype:u64 = call(cr_s,cr_output) {\"function\":\"tensor_dtype\"}\n  cr_pointer:u64 = call(cr_s,cr_output) {\"function\":\"dptr\"}\n  cr_field:u64 = const() {\"value\":8}\n  cr_count_at:u64 = int.add.wrap(cr_pointer,cr_field)\n  cr_count:u64 = call(cr_s,cr_count_at) {\"function\":\"getw\"}\n  cr_zero:u64 = const() {\"value\":0}\n  cr_one:u64 = const() {\"value\":1}\n  jump loop(cr_s,cr_left,cr_right,cr_output,cr_action,cr_lavailable,cr_ravailable,cr_dtype,cr_zero,cr_inner,cr_one,cr_one,cr_count,cr_zero,cr_layout)\nblock original_geometry(ge_s:mutbuf,ge_left:u64,ge_right:u64,ge_output:u64,ge_action:u64,ge_lavailable:u64,ge_ravailable:u64,layout_geometry:u64)\n")
    accum=carry(original["typed_autograd217_accumulate"],"accumlayout2929_accumulate")
    extra="""  layout_zero:u64 = const() {"value":0}
  layout_canonical:bool = compare.eq(layout,layout_zero)
  layout_for_shape:u64 = select(layout_canonical,leaf,layout)
  layout_shape:u64 = call(s,leaf,layout_for_shape) {"function":"typed_autograd217_shape_equal"}
  layout_one:u64 = const() {"value":1}
  layout_ok:bool = compare.eq(layout_shape,layout_one)
  layout_all_valid:bool = bool.and(a11,layout_ok)
"""
    accum=one(accum,"  branch a11 ok0(s,leaf,contribution,layout) bad(s,layout)\n",
                    extra+"  branch layout_all_valid ok0(s,leaf,contribution,layout) bad(s,layout)\n")
    accum=one(accum,'call(s_ok5,g_ok5,contribution_ok5,g_ok5,a61) {"function":"leaflayout2849_accumulate_fill"}',
                    'call(s_ok5,g_ok5,contribution_ok5,g_ok5,a61,layout_ok5) {"function":"accumlayout2929_fill"}')
    clone=original["typedclone2711_backward"]
    clone=one(clone,"branch v38 accumulate(contribution_s,contribution_leaf,v36,contribution_floor) zero()",
                    "branch v38 accumulate(contribution_s,contribution_leaf,v36,contribution_floor,contribution_seed) zero()")
    clone=one(clone,"block accumulate(accumulate_s:mutbuf,accumulate_leaf:u64,accumulate_gradient:u64,accumulate_floor:u64)\n",
                    "block accumulate(accumulate_s:mutbuf,accumulate_leaf:u64,accumulate_gradient:u64,accumulate_floor:u64,accumulate_layout:u64)\n")
    clone=one(clone,'call(accumulate_s,accumulate_leaf,accumulate_gradient) {"function":"typed_autograd217_accumulate"}',
                    'call(accumulate_s,accumulate_leaf,accumulate_gradient,accumulate_layout) {"function":"accumlayout2929_accumulate"}')
    view_extra="""  accum_layout_p:u64 = call(s_ok3,root_ok3) {"function":"dptr"}
  accum_layout_field:u64 = const() {"value":8}
  accum_layout_at:u64 = int.add.wrap(accum_layout_p,accum_layout_field)
  accum_layout_count:u64 = call(s_ok3,accum_layout_at) {"function":"getw"}
  accum_layout_zero:u64 = const() {"value":0}
  accum_layout_empty:bool = compare.eq(accum_layout_count,accum_layout_zero)
  accum_layout_node:u64 = select(accum_layout_empty,accum_layout_zero,base_ok3)
"""
    view=one(original["typed_autograd217_backward"],
             '  a26:u64 = call(s_ok3,base_ok3,contribution_ok3) {"function":"typed_autograd217_accumulate"}\n',
             view_extra+'  a26:u64 = call(s_ok3,base_ok3,contribution_ok3,accum_layout_node) {"function":"accumlayout2929_accumulate"}\n')
    canonical="fn accumlayout2929_canonical_extent(s:mutbuf,output:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,output:u64)\n  pointer:u64 = call(s,output) {\"function\":\"dptr\"}\n  rank:u64 = call(s,pointer) {\"function\":\"getw\"}\n  field:u64 = const() {\"value\":8}\n  count_at:u64 = int.add.wrap(pointer,field)\n  count:u64 = call(s,count_at) {\"function\":\"getw\"}\n  zero:u64 = const() {\"value\":0}\n  one:u64 = const() {\"value\":1}\n  rank_limit:u64 = const() {\"value\":64}\n  rank_ok:bool = compare.le(rank,rank_limit)\n  nonempty:bool = compare.gt(count,zero)\n  admitted:bool = bool.and(rank_ok,nonempty)\n  branch admitted bases(s,output,rank,count,one) invalid()\nblock bases(bs_s:mutbuf,bs_output:u64,bs_rank:u64,bs_count:u64,bs_one:u64)\n  shape:u64 = call(bs_s,bs_output) {\"function\":\"rankn_shape_base\"}\n  strides:u64 = call(bs_s,bs_output) {\"function\":\"rankn_stride_base\"}\n  jump loop(bs_s,shape,strides,bs_rank,bs_count,bs_one)\nblock loop(lo_s:mutbuf,lo_shape:u64,lo_strides:u64,lo_axis:u64,lo_count:u64,lo_extent:u64)\n  lo_zero:u64 = const() {\"value\":0}\n  more:bool = compare.gt(lo_axis,lo_zero)\n  branch more inspect(lo_s,lo_shape,lo_strides,lo_axis,lo_count,lo_extent) done(lo_extent)\nblock inspect(in_s:mutbuf,in_shape:u64,in_strides:u64,in_axis:u64,in_count:u64,in_extent:u64)\n  in_one:u64 = const() {\"value\":1}\n  previous_axis:u64 = int.sub.wrap(in_axis,in_one)\n  width:u64 = const() {\"value\":8}\n  axis_offset:u64 = int.mul.wrap(previous_axis,width)\n  shape_at:u64 = int.add.wrap(in_shape,axis_offset)\n  size:u64 = call(in_s,shape_at) {\"function\":\"getw\"}\n  in_zero:u64 = const() {\"value\":0}\n  size_positive:bool = compare.gt(size,in_zero)\n  branch size_positive axis(in_s,in_shape,in_strides,previous_axis,in_count,in_extent,size,axis_offset) invalid()\nblock axis(ax_s:mutbuf,ax_shape:u64,ax_strides:u64,ax_axis:u64,ax_count:u64,ax_extent:u64,ax_size:u64,ax_offset:u64)\n  ax_one:u64 = const() {\"value\":1}\n  singleton:bool = compare.eq(ax_size,ax_one)\n  branch singleton loop(ax_s,ax_shape,ax_strides,ax_axis,ax_count,ax_extent) active(ax_s,ax_shape,ax_strides,ax_axis,ax_count,ax_extent,ax_size,ax_offset)\nblock active(ac_s:mutbuf,ac_shape:u64,ac_strides:u64,ac_axis:u64,ac_count:u64,ac_extent:u64,ac_size:u64,ac_offset:u64)\n  stride_at:u64 = int.add.wrap(ac_strides,ac_offset)\n  stride:u64 = call(ac_s,stride_at) {\"function\":\"getw\"}\n  contiguous:bool = compare.eq(stride,ac_extent)\n  branch contiguous multiply(ac_s,ac_shape,ac_strides,ac_axis,ac_count,ac_extent,ac_size) done(ac_extent)\nblock multiply(mu_s:mutbuf,mu_shape:u64,mu_strides:u64,mu_axis:u64,mu_count:u64,mu_extent:u64,mu_size:u64)\n  room:u64 = int.div.checked(mu_count,mu_size)\n  fits:bool = compare.le(mu_extent,room)\n  branch fits advance(mu_s,mu_shape,mu_strides,mu_axis,mu_count,mu_extent,mu_size) invalid()\nblock advance(ad_s:mutbuf,ad_shape:u64,ad_strides:u64,ad_axis:u64,ad_count:u64,ad_extent:u64,ad_size:u64)\n  product:u64 = int.mul.wrap(ad_extent,ad_size)\n  jump loop(ad_s,ad_shape,ad_strides,ad_axis,ad_count,product)\nblock done(do_extent:u64)\n  ret(do_extent)\nblock invalid()\n  refused:u64 = const() {\"value\":0}\n  ret(refused)\nend\n"
    result=(canonical+fill+accum+clone+view).encode("ascii")
    need(len(list(FUNCTION.finditer(result.decode("ascii"))))==5,"only five complete authored functions")
    return result
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    with a.output.open("xb") as f:f.write(emit(a.parent))
