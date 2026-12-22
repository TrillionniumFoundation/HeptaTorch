#!/usr/bin/env python3
"""Derive F64 logical selection VJPs from the complete peer R39 source."""
import hashlib
import json
from pathlib import Path
import re
import sys


HOME = Path(__file__).resolve().parent
PARENT_SHA = "73e0bcbfb5dc6e284f9091f319f6932e5e02d884ea6b8426a42fb3f8cb271586"
SHA = lambda raw: hashlib.sha256(raw).hexdigest()


def unique_blocks(text, prefix="sel"):
    """Give generated block-local names unique function-wide SSA identifiers."""
    chunks = re.split(r"(?=^block )", text, flags=re.M)
    rewritten = [chunks[0]]
    first_parameters = None
    for chunk in chunks[1:]:
        lines = chunk.splitlines(keepends=True)
        match = re.fullmatch(r"block (\w+)\(([^)]*)\)\n", lines[0])
        assert match, lines[0]
        label, parameters = match.groups()
        declared = [item.split(":")[0] for item in parameters.split(",") if item]
        declared += re.findall(r"^  (\w+):\w+ =", chunk, re.M)
        names = {name: prefix + "_" + label + "_" + name for name in declared}
        def args(text):
            return ",".join(names.get(item, item) for item in text.split(","))
        new_parameters = ",".join(names[name] + ":" + typ for name, typ in
                                  (item.split(":") for item in parameters.split(",") if item))
        if first_parameters is None:
            first_parameters = new_parameters
        out = ["block " + label + "(" + new_parameters + ")\n"]
        for line in lines[1:]:
            m = re.fullmatch(r"  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(.*)\n", line)
            if m:
                out.append(f"  {names[m[1]]}:{m[2]} = {m[3]}({args(m[4])}){m[5]}\n")
                continue
            m = re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)\n", line)
            if m:
                out.append(f"  branch {names[m[1]]} {m[2]}({args(m[3])}) {m[4]}({args(m[5])})\n")
                continue
            m = re.fullmatch(r"  jump (\w+)\(([^)]*)\)\n", line)
            if m:
                out.append(f"  jump {m[1]}({args(m[2])})\n")
                continue
            m = re.fullmatch(r"  ret\(([^)]*)\)\n", line)
            if m:
                out.append(f"  ret({args(m[1])})\n")
                continue
            assert line.strip() in ("", "end"), line
            out.append(line)
        rewritten.append("".join(out))
    result = "".join(rewritten)
    if result.startswith("fn "):
        result = re.sub(r"^(fn \w+)\([^)]*\)", lambda m: m[1] + "(" + first_parameters + ")", result, count=1)
    return result


def broaden(body, result, kind, tag, prefix):
    old = f"  {result}:bool = compare.eq({kind},{tag})\n"
    assert body.count(old) == 1, (result, kind)
    return body.replace(old, f'''  {prefix}_original:bool = compare.eq({kind},{tag})
  {prefix}_low:u64 = const() {{"value":60131}}
  {prefix}_high:u64 = const() {{"value":60132}}
  {prefix}_ge:bool = compare.ge({kind},{prefix}_low)
  {prefix}_le:bool = compare.le({kind},{prefix}_high)
  {prefix}_selection:bool = bool.and({prefix}_ge,{prefix}_le)
  {prefix}_group_tag:u64 = const() {{"value":60135}}
  {prefix}_group:bool = compare.eq({kind},{prefix}_group_tag)
  {prefix}_view:bool = bool.or({prefix}_selection,{prefix}_group)
  {result}:bool = bool.or({prefix}_original,{prefix}_view)
''')


def field(s, pointer, name, offset):
    return f'''  {name}_offset:u64 = const() {{"value":{offset}}}
  {name}_at:u64 = int.add.wrap({pointer},{name}_offset)
  {name}:u64 = call({s},{name}_at) {{"function":"getw"}}
'''


GEOMETRY = '''fn f64selection_geometry_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  np:u64 = call(s,node) {"function":"dptr"}
''' + field("s", "np", "kind", 40) + '''  old_tag:u64 = const() {"value":44}
  old:bool = compare.eq(kind,old_tag)
  branch old yes() parent(s,np,kind)
block parent(ps:mutbuf,pn:u64,pk:u64)
''' + field("ps", "pn", "parent", 48) + '''  pp:u64 = call(ps,parent) {"function":"dptr"}
  rank:u64 = call(ps,pp) {"function":"getw"}
  output_rank:u64 = call(ps,pn) {"function":"getw"}
''' + field("ps", "pn", "axis", 176) + field("ps", "pn", "start", 184) + '''  bounded:bool = compare.lt(axis,rank)
  select_tag:u64 = const() {"value":60131}
  narrow_tag:u64 = const() {"value":60132}
  selected:bool = compare.eq(pk,select_tag)
  narrowed:bool = compare.eq(pk,narrow_tag)
  group_tag:u64 = const() {"value":60135}
  group:bool = compare.eq(pk,group_tag)
  selected_or_narrowed:bool = bool.or(selected,narrowed)
  supported:bool = bool.or(selected_or_narrowed,group)
  ready:bool = bool.and(bounded,supported)
  branch ready dimension(ps,pn,pp,rank,output_rank,axis,start,selected,group) no()
block dimension(ds:mutbuf,dn:u64,dp:u64,dr:u64,dor:u64,da:u64,di:u64,drop:bool,group:bool)
  one:u64 = const() {"value":1}
  zero:u64 = const() {"value":0}
  eight:u64 = const() {"value":8}
  drop_count:u64 = select(drop,one,zero)
  expected_rank:u64 = int.sub.wrap(dr,drop_count)
  rank_ok:bool = compare.eq(dor,expected_rank)
  delta:u64 = int.mul.wrap(da,eight)
  shape:u64 = const() {"value":96}
  shape_delta:u64 = int.add.wrap(shape,delta)
  extent_at:u64 = int.add.wrap(dp,shape_delta)
  extent:u64 = call(ds,extent_at) {"function":"getw"}
  length_at:u64 = int.add.wrap(dn,shape_delta)
  narrow_length:u64 = call(ds,length_at) {"function":"getw"}
  length:u64 = select(drop,one,narrow_length)
  effective_start:u64 = select(group,zero,di)
  start_ok:bool = compare.le(effective_start,extent)
  remaining:u64 = int.sub.wrap(extent,effective_start)
  length_ok:bool = compare.le(length,remaining)
  range_ok:bool = bool.and(start_ok,length_ok)
  basic_dimension_ok:bool = bool.and(rank_ok,range_ok)
  group_cursor_offset:u64 = const() {"value":184}
  group_cursor_at:u64 = int.add.wrap(dn,group_cursor_offset)
  group_cursor:u64 = call(ds,group_cursor_at) {"function":"getw"}
  group_cursor_ok:bool = compare.le(group_cursor,extent)
  group_start_ok:bool = compare.eq(effective_start,zero)
  group_extent_ok:bool = compare.eq(narrow_length,extent)
  group_origin_ok:bool = bool.and(group_start_ok,group_extent_ok)
  group_fields_ok:bool = bool.and(group_origin_ok,group_cursor_ok)
  not_group:bool = bool.not(group)
  group_ok:bool = bool.or(not_group,group_fields_ok)
  dimension_ok:bool = bool.and(basic_dimension_ok,group_ok)
  stride:u64 = const() {"value":128}
  stride_delta:u64 = int.add.wrap(stride,delta)
  stride_at:u64 = int.add.wrap(dp,stride_delta)
  axis_stride:u64 = call(ds,stride_at) {"function":"getw"}
  branch dimension_ok offset(ds,dn,dp,dr,da,effective_start,length,drop,axis_stride) no()
block offset(os:mutbuf,on:u64,op:u64,orr:u64,oa:u64,oi:u64,ol:u64,od:bool,ost:u64)
''' + field("os", "on", "output_offset", 232) + field("os", "op", "parent_offset", 232) + '''  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  eight:u64 = const() {"value":8}
  maximum:u64 = const() {"value":18446744073709551615}
  at_origin:bool = compare.eq(oi,zero)
  denominator:u64 = select(at_origin,one,oi)
  shift:u64 = int.mul.wrap(oi,ost)
  recovered:u64 = int.div.checked(shift,denominator)
  multiplication_ok:bool = compare.eq(recovered,ost)
  shift_ok:bool = bool.or(at_origin,multiplication_ok)
  available:u64 = int.sub.wrap(maximum,parent_offset)
  elements:u64 = int.div.checked(available,eight)
  byte_range:bool = compare.le(shift,elements)
  bytes:u64 = int.mul.wrap(shift,eight)
  expected_offset:u64 = int.add.wrap(parent_offset,bytes)
  offset_equal:bool = compare.eq(output_offset,expected_offset)
  no_overflow:bool = bool.and(shift_ok,byte_range)
  offset_ok:bool = bool.and(no_overflow,offset_equal)
  branch offset_ok axes(os,on,op,orr,oa,ol,od,zero,zero) no()
block axes(as:mutbuf,an:u64,ap:u64,ar:u64,aa:u64,al:u64,ad:bool,ai:u64,aj:u64)
  more:bool = compare.lt(ai,ar)
  branch more choose(as,an,ap,ar,aa,al,ad,ai,aj) yes()
block choose(cs:mutbuf,cn:u64,cp:u64,cr:u64,ca:u64,cl:u64,cd:bool,ci:u64,cj:u64)
  selected_axis:bool = compare.eq(ci,ca)
  skip:bool = bool.and(cd,selected_axis)
  one:u64 = const() {"value":1}
  next_axis:u64 = int.add.wrap(ci,one)
  branch skip axes(cs,cn,cp,cr,ca,cl,cd,next_axis,cj) compare(cs,cn,cp,cr,ca,cl,cd,ci,cj,selected_axis,next_axis)
block compare(ms:mutbuf,mn:u64,mp:u64,mr:u64,ma:u64,ml:u64,md:bool,mi:u64,mj:u64,selected_axis:bool,next_axis:u64)
  eight:u64 = const() {"value":8}
  shape:u64 = const() {"value":96}
  stride:u64 = const() {"value":128}
  pdelta:u64 = int.mul.wrap(mi,eight)
  ndelta:u64 = int.mul.wrap(mj,eight)
  pshape:u64 = int.add.wrap(shape,pdelta)
  nshape:u64 = int.add.wrap(shape,ndelta)
  pshape_at:u64 = int.add.wrap(mp,pshape)
  nshape_at:u64 = int.add.wrap(mn,nshape)
  parent_shape:u64 = call(ms,pshape_at) {"function":"getw"}
  node_shape:u64 = call(ms,nshape_at) {"function":"getw"}
  expected_shape:u64 = select(selected_axis,ml,parent_shape)
  shape_ok:bool = compare.eq(node_shape,expected_shape)
  pstride:u64 = int.add.wrap(stride,pdelta)
  nstride:u64 = int.add.wrap(stride,ndelta)
  pstride_at:u64 = int.add.wrap(mp,pstride)
  nstride_at:u64 = int.add.wrap(mn,nstride)
  parent_stride:u64 = call(ms,pstride_at) {"function":"getw"}
  node_stride:u64 = call(ms,nstride_at) {"function":"getw"}
  stride_ok:bool = compare.eq(node_stride,parent_stride)
  geometry_ok:bool = bool.and(shape_ok,stride_ok)
  one:u64 = const() {"value":1}
  next_output:u64 = int.add.wrap(mj,one)
  branch geometry_ok axes(ms,mn,mp,mr,ma,ml,md,next_axis,next_output) no()
block yes()
  accepted:u64 = const() {"value":1}
  ret(accepted)
block no()
  rejected:u64 = const() {"value":0}
  ret(rejected)
end
'''


SOURCE = '''fn f64selection_source_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  source:u64 = call(s,node) {"function":"f64permview_source_v1"}
  one:u64 = const() {"value":1}
  accepted:bool = compare.eq(source,one)
  branch accepted tracking(s,node) no(s)
block tracking(ts:mutbuf,tn:u64)
  pointer:u64 = call(ts,tn) {"function":"dptr"}
''' + field("ts", "pointer", "requires", 32) + '''  one:u64 = const() {"value":1}
  tracked:bool = compare.eq(requires,one)
  branch tracked graph(ts,tn) no(ts)
block graph(gs:mutbuf,gn:u64)
  zero:u64 = const() {"value":0}
  limit:u64 = const() {"value":15}
  count:u64 = call(gs,gn,zero,limit,zero,zero) {"function":"f64dag_collect_v1"}
  one:u64 = const() {"value":1}
  maximum:u64 = const() {"value":16}
  positive:bool = compare.ge(count,one)
  bounded:bool = compare.le(count,maximum)
  valid:bool = bool.and(positive,bounded)
  branch valid yes() no(gs)
block yes()
  accepted:u64 = const() {"value":1}
  ret(accepted)
block no(ns:mutbuf)
  unsupported:u64 = const() {"value":5}
  failed:u64 = call(ns,unsupported) {"function":"terror"}
  ret(failed)
end
'''


GRADIENT = '''fn f64selection_gradient_v1(s:mutbuf,node:u64,gradient:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64,gradient:u64)
  valid:u64 = call(s,node) {"function":"f64permview_valid_v1"}
  gradient_valid:u64 = call(s,gradient) {"function":"f64ad_geometry"}
  matching:u64 = call(s,node,gradient) {"function":"gradient_shape_matches"}
  one:u64 = const() {"value":1}
  node_ok:bool = compare.eq(valid,one)
  gradient_ok:bool = compare.eq(gradient_valid,one)
  shape_ok:bool = compare.eq(matching,one)
  valid_pair:bool = bool.and(node_ok,gradient_ok)
  ready:bool = bool.and(valid_pair,shape_ok)
  branch ready allocate(s,node,gradient) invalid(s)
block allocate(as:mutbuf,an:u64,ag:u64)
  pointer:u64 = call(as,an) {"function":"dptr"}
''' + field("as", "pointer", "parent", 48) + '''  parent_pointer:u64 = call(as,parent) {"function":"dptr"}
  rank:u64 = call(as,parent_pointer) {"function":"getw"}
  shape_offset:u64 = const() {"value":96}
  shape:u64 = int.add.wrap(parent_pointer,shape_offset)
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  dtype:u64 = const() {"value":4}
  output:u64 = call(as,rank,shape,zero,one,dtype) {"function":"typed_descriptor"}
  allocated:bool = compare.ne(output,zero)
  branch allocated arguments(as,an,ag,pointer,parent_pointer,rank,output) failed()
block arguments(gs:mutbuf,gn:u64,gg:u64,gp:u64,gpp:u64,gr:u64,go:u64)
''' + field("gs", "gp", "axis", 176) + field("gs", "gp", "raw_start", 184) + field("gs", "gp", "kind", 40) + field("gs", "gp", "count", 8) + field("gs", "gpp", "parent_count", 8) + '''  group_tag:u64 = const() {"value":60135}
  grouped:bool = compare.eq(kind,group_tag)
  zero:u64 = const() {"value":0}
  start:u64 = select(grouped,zero,raw_start)
  eight:u64 = const() {"value":8}
  shape:u64 = const() {"value":96}
  delta:u64 = int.mul.wrap(axis,eight)
  shape_delta:u64 = int.add.wrap(shape,delta)
  extent_at:u64 = int.add.wrap(gpp,shape_delta)
  extent:u64 = call(gs,extent_at) {"function":"getw"}
  length_at:u64 = int.add.wrap(gp,shape_delta)
  narrow_length:u64 = call(gs,length_at) {"function":"getw"}
  select_tag:u64 = const() {"value":60131}
  selected:bool = compare.eq(kind,select_tag)
  one:u64 = const() {"value":1}
  length:u64 = select(selected,one,narrow_length)
  after_axis:u64 = int.add.wrap(axis,one)
  jump inner(gs,gg,gpp,gr,go,start,extent,length,count,parent_count,after_axis,one)
block inner(is:mutbuf,ig:u64,ipp:u64,ir:u64,io:u64,ist:u64,ie:u64,il:u64,ic:u64,ipc:u64,ia:u64,ii:u64)
  more:bool = compare.lt(ia,ir)
  zero:u64 = const() {"value":0}
  branch more inner_product(is,ig,ipp,ir,io,ist,ie,il,ic,ipc,ia,ii) zero_loop(is,ig,io,ist,ie,il,ic,ipc,ii,zero)
block inner_product(ps:mutbuf,pg:u64,ppp:u64,pr:u64,po:u64,pst:u64,pe:u64,pl:u64,pc:u64,ppc:u64,pa:u64,pi:u64)
  eight:u64 = const() {"value":8}
  shape:u64 = const() {"value":96}
  delta:u64 = int.mul.wrap(pa,eight)
  field:u64 = int.add.wrap(shape,delta)
  address:u64 = int.add.wrap(ppp,field)
  extent:u64 = call(ps,address) {"function":"getw"}
  product:u64 = int.mul.wrap(pi,extent)
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(pa,one)
  jump inner(ps,pg,ppp,pr,po,pst,pe,pl,pc,ppc,next,product)
block zero_loop(zs:mutbuf,zg:u64,zo:u64,zst:u64,ze:u64,zl:u64,zc:u64,zpc:u64,zi:u64,zx:u64)
  more:bool = compare.lt(zx,zpc)
  zero:u64 = const() {"value":0}
  branch more zero_store(zs,zg,zo,zst,ze,zl,zc,zpc,zi,zx) scatter(zs,zg,zo,zst,ze,zl,zc,zi,zero)
block zero_store(zs:mutbuf,zg:u64,zo:u64,zst:u64,ze:u64,zl:u64,zc:u64,zpc:u64,zi:u64,zx:u64)
  address:u64 = call(zs,zo,zx) {"function":"taddr"}
  width:u64 = const() {"value":8}
  zero:u64 = const() {"value":0}
  stored:u64 = call(zs,address,width,zero) {"function":"typed_store"}
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(zx,one)
  jump zero_loop(zs,zg,zo,zst,ze,zl,zc,zpc,zi,next)
block scatter(ss:mutbuf,sg:u64,so:u64,sst:u64,se:u64,sl:u64,sc:u64,si:u64,sx:u64)
  more:bool = compare.lt(sx,sc)
  branch more scatter_store(ss,sg,so,sst,se,sl,sc,si,sx) status(ss,so)
block scatter_store(ss:mutbuf,sg:u64,so:u64,sst:u64,se:u64,sl:u64,sc:u64,si:u64,sx:u64)
  row:u64 = int.div.checked(sx,si)
  inner_start:u64 = int.mul.wrap(row,si)
  tail:u64 = int.sub.wrap(sx,inner_start)
  outer:u64 = int.div.checked(row,sl)
  selected_start:u64 = int.mul.wrap(outer,sl)
  selected_index:u64 = int.sub.wrap(row,selected_start)
  parent_outer:u64 = int.mul.wrap(outer,se)
  parent_start:u64 = int.add.wrap(parent_outer,sst)
  parent_row:u64 = int.add.wrap(parent_start,selected_index)
  parent_inner:u64 = int.mul.wrap(parent_row,si)
  parent_index:u64 = int.add.wrap(parent_inner,tail)
  word:u64 = call(ss,sg,sx) {"function":"tget"}
  address:u64 = call(ss,so,parent_index) {"function":"taddr"}
  width:u64 = const() {"value":8}
  stored:u64 = call(ss,address,width,word) {"function":"typed_store"}
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(sx,one)
  jump scatter(ss,sg,so,sst,se,sl,sc,si,next)
block status(ss:mutbuf,so:u64)
  zero:u64 = const() {"value":0}
  error:u64 = call(ss,zero) {"function":"getw"}
  clean:bool = compare.eq(error,zero)
  branch clean done(so) failed()
block done(output:u64)
  ret(output)
block invalid(s:mutbuf)
  code:u64 = const() {"value":7}
  error:u64 = call(s,code) {"function":"terror"}
  ret(error)
block failed()
  zero:u64 = const() {"value":0}
  ret(zero)
end
'''


GROUP_CONSTRUCT = '''fn f64selection_group_v1(s:mutbuf,parent:u64,axis:u64,extent:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,parent:u64,axis:u64,extent:u64)
  zero:u64 = const() {"value":0}
  view:u64 = call(s,parent,axis,zero,extent,extent) {"function":"rankn_index_views_narrow"}
  recorded:u64 = call(s,parent,view,axis,zero,extent) {"function":"f64selection_record_v1"}
  present:bool = compare.ne(recorded,zero)
  branch present mark(s,recorded) failed()
block mark(ms:mutbuf,mn:u64)
  pointer:u64 = call(ms,mn) {"function":"dptr"}
  kind_offset:u64 = const() {"value":40}
  kind_at:u64 = int.add.wrap(pointer,kind_offset)
  kind:u64 = const() {"value":60135}
  stored:u64 = call(ms,kind_at,kind) {"function":"putw"}
  valid:u64 = call(ms,mn) {"function":"f64binaryad_node_valid"}
  one:u64 = const() {"value":1}
  accepted:bool = compare.eq(valid,one)
  branch accepted done(mn) unsupported(ms)
block done(node:u64)
  ret(node)
block unsupported(us:mutbuf)
  code:u64 = const() {"value":5}
  error:u64 = call(us,code) {"function":"terror"}
  ret(error)
block failed()
  zero:u64 = const() {"value":0}
  ret(zero)
end
'''


GROUP_COMMIT = '''fn f64selection_group_commit_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  np:u64 = call(s,node) {"function":"dptr"}
''' + field("s", "np", "parent", 48) + '''  pp:u64 = call(s,parent) {"function":"dptr"}
''' + field("s", "pp", "kind", 40) + '''  group_tag:u64 = const() {"value":60135}
  grouped:bool = compare.eq(kind,group_tag)
  branch grouped fields(s,np,pp) yes()
block fields(fs:mutbuf,fn:u64,fp:u64)
''' + field("fs", "fn", "node_kind", 40) + field("fs", "fn", "node_axis", 176) + field("fs", "fn", "node_start", 184) + field("fs", "fp", "parent_axis", 176) + field("fs", "fp", "cursor", 184) + '''  narrow_tag:u64 = const() {"value":60132}
  narrowed:bool = compare.eq(node_kind,narrow_tag)
  same_axis:bool = compare.eq(node_axis,parent_axis)
  next_interval:bool = compare.eq(node_start,cursor)
  valid_shape:bool = bool.and(narrowed,same_axis)
  consecutive:bool = bool.and(valid_shape,next_interval)
  branch consecutive commit(fs,fn,fp,node_axis,cursor) no(fs)
block commit(cs:mutbuf,cn:u64,cp:u64,ca:u64,cc:u64)
  eight:u64 = const() {"value":8}
  shape:u64 = const() {"value":96}
  delta:u64 = int.mul.wrap(ca,eight)
  shape_delta:u64 = int.add.wrap(shape,delta)
  length_at:u64 = int.add.wrap(cn,shape_delta)
  length:u64 = call(cs,length_at) {"function":"getw"}
  extent_at:u64 = int.add.wrap(cp,shape_delta)
  extent:u64 = call(cs,extent_at) {"function":"getw"}
  remaining:u64 = int.sub.wrap(extent,cc)
  fits:bool = compare.le(length,remaining)
  next:u64 = int.add.wrap(cc,length)
  branch fits store(cs,cp,next) no(cs)
block store(ss:mutbuf,sp:u64,sn:u64)
  cursor_offset:u64 = const() {"value":184}
  cursor_at:u64 = int.add.wrap(sp,cursor_offset)
  committed:u64 = call(ss,cursor_at,sn) {"function":"putw"}
  jump yes()
block yes()
  one:u64 = const() {"value":1}
  ret(one)
block no(ns:mutbuf)
  code:u64 = const() {"value":7}
  rejected:u64 = call(ns,code) {"function":"terror"}
  ret(rejected)
end
'''


GROUP_COMPLETE = '''fn f64selection_group_complete_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  pointer:u64 = call(s,node) {"function":"dptr"}
''' + field("s", "pointer", "axis", 176) + field("s", "pointer", "cursor", 184) + '''  eight:u64 = const() {"value":8}
  shape:u64 = const() {"value":96}
  delta:u64 = int.mul.wrap(axis,eight)
  extent_field:u64 = int.add.wrap(shape,delta)
  extent_at:u64 = int.add.wrap(pointer,extent_field)
  extent:u64 = call(s,extent_at) {"function":"getw"}
  filled:bool = compare.eq(cursor,extent)
  end:u64 = call(s,eight) {"function":"getw"}
  limit:u64 = const() {"value":65536}
  bounded:bool = compare.le(end,limit)
  complete:bool = bool.and(filled,bounded)
  one:u64 = const() {"value":1}
  branch complete loop(s,node,axis,end,one) no(s)
block loop(ls:mutbuf,ln:u64,la:u64,le:u64,li:u64)
  more:bool = compare.lt(li,le)
  branch more live(ls,ln,la,le,li) yes()
block live(ls:mutbuf,ln:u64,la:u64,le:u64,li:u64)
  pointer:u64 = call(ls,li) {"function":"dptr"}
''' + field("ls", "pointer", "active", 304) + '''  one:u64 = const() {"value":1}
  live:bool = compare.eq(active,one)
  branch live child(ls,ln,la,le,li,pointer) next(ls,ln,la,le,li)
block child(cs:mutbuf,cn:u64,ca:u64,ce:u64,ci:u64,cp:u64)
''' + field("cs", "cp", "right", 56) + '''  right_child:bool = compare.eq(right,cn)
  branch right_child no(cs) left(cs,cn,ca,ce,ci,cp)
block left(ls:mutbuf,ln:u64,la:u64,le:u64,li:u64,lp:u64)
''' + field("ls", "lp", "left", 48) + '''  left_child:bool = compare.eq(left,ln)
  branch left_child selection(ls,ln,la,le,li,lp) next(ls,ln,la,le,li)
block selection(ss:mutbuf,sn:u64,sa:u64,se:u64,si:u64,sp:u64)
''' + field("ss", "sp", "kind", 40) + field("ss", "sp", "axis", 176) + '''  tag:u64 = const() {"value":60132}
  selected:bool = compare.eq(kind,tag)
  aligned:bool = compare.eq(axis,sa)
  supported:bool = bool.and(selected,aligned)
  branch supported geometry(ss,sn,sa,se,si) no(ss)
block geometry(gs:mutbuf,gn:u64,ga:u64,ge:u64,gi:u64)
  checked:u64 = call(gs,gi) {"function":"f64permview_plain_v1"}
  one:u64 = const() {"value":1}
  valid:bool = compare.eq(checked,one)
  branch valid next(gs,gn,ga,ge,gi) no(gs)
block next(ns:mutbuf,nn:u64,na:u64,ne:u64,ni:u64)
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(ni,one)
  jump loop(ns,nn,na,ne,next)
block yes()
  one:u64 = const() {"value":1}
  ret(one)
block no(ns:mutbuf)
  code:u64 = const() {"value":5}
  rejected:u64 = call(ns,code) {"function":"terror"}
  ret(rejected)
end
'''


GROUP_ROUTE = '''fn f64selection_group_route_v1(s:mutbuf,node:u64,gradient:u64,table:u64,count:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64,gradient:u64,table:u64,count:u64)
  pointer:u64 = call(s,node) {"function":"dptr"}
''' + field("s", "pointer", "parent", 48) + field("s", "table", "q0", 0) + field("s", "table", "q1", 8) + field("s", "table", "q2", 16) + field("s", "table", "q3", 24) + '''  index:u64 = call(q0,q1,q2,q3,count,parent) {"function":"f64dag_queue_find_v1"}
  limit:u64 = const() {"value":16}
  present:bool = compare.lt(index,limit)
  branch present slot(s,node,gradient,table,index) invalid(s)
block slot(ss:mutbuf,sn:u64,sg:u64,st:u64,si:u64)
  eight:u64 = const() {"value":8}
  base:u64 = const() {"value":32}
  delta:u64 = int.mul.wrap(si,eight)
  offset:u64 = int.add.wrap(base,delta)
  address:u64 = int.add.wrap(st,offset)
  previous:u64 = call(ss,address) {"function":"getw"}
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(previous,zero)
  branch empty first(ss,sn,sg,address) overlay(ss,sn,sg,address,previous)
block first(fs:mutbuf,fn:u64,fg:u64,fa:u64)
  output:u64 = call(fs,fn,fg) {"function":"f64selection_gradient_v1"}
  jump ready(fs,fa,output)
block overlay(os:mutbuf,on:u64,og:u64,oa:u64,op:u64)
  output:u64 = call(os,on,og,op) {"function":"f64selection_overlay_v1"}
  jump ready(os,oa,output)
block ready(rs:mutbuf,ra:u64,ro:u64)
  zero:u64 = const() {"value":0}
  valid:bool = compare.ne(ro,zero)
  branch valid store(rs,ra,ro) failed()
block store(ss:mutbuf,sa:u64,so:u64)
  stored:u64 = call(ss,sa,so) {"function":"putw"}
  one:u64 = const() {"value":1}
  ret(one)
block invalid(s:mutbuf)
  code:u64 = const() {"value":7}
  error:u64 = call(s,code) {"function":"terror"}
  ret(error)
block failed()
  zero:u64 = const() {"value":0}
  ret(zero)
end
'''


def main():
    parent = Path(sys.argv[1]).resolve(strict=True)
    raw = (parent / "tools/current_runtime/source/runtime.hepta").read_bytes()
    assert SHA(raw) == PARENT_SHA
    definitions = {m[1].decode(): m[0].decode() for m in re.finditer(rb"^fn (\w+)\b.*?^end\n", raw, re.M | re.S)}
    changed = {}
    release = json.loads((HOME.parent / "release-delta.json").read_bytes())
    for row in release["functions"]:
        assert definitions[row["name"]] == row["before"]
        changed[row["name"]] = row["after"]

    for name, result, kind, tag, prefix in [
        ("f64permview_relation_v1", "pv9", "pv7", "pv8", "selection_node"),
        ("f64dag_local_valid_v1", "vselected", "vk", "vtag", "selection_local"),
        ("f64linear_graph_leaf_v1", "vselected", "vk", "vtag", "selection_leaf"),
        ("f64dag_operand_header_v1", "view_selected", "dagv15", "view_tag", "selection_header"),
        ("f64binaryad_node_valid", "view_selected", "rkk", "view_tag", "selection_valid"),
        ("f64dag_local_saved_check_v1", "view_selected", "v7", "view_tag", "selection_saved"),
        ("f64scalarview_holds_v1", "ra_permute", "ra_kind_word", "ra_permute_tag", "selection_hold"),
        ("f64mmad2806_previous_f64ad_node_valid", "ra_permute", "ra_kind_word", "ra_permute_tag", "selection_root"),
    ]:
        changed[name] = broaden(definitions[name], result, kind, tag, prefix)
    name = "f64permview_relation_v1"
    changed[name] = broaden(changed[name], "ckind", "ck", "ctag", "selection_parent")

    name = "f64permview_plain_v1"
    body = definitions[name]
    old = '  provenance_remaining:u64 = select(provenance_known,provenance_zero,v20)\n'
    replacement = field("fields_s", "v4", "selection_kind", 40) + '''  selection_low:u64 = const() {"value":60131}
  selection_high:u64 = const() {"value":60132}
  selection_ge:bool = compare.ge(selection_kind,selection_low)
  selection_le:bool = compare.le(selection_kind,selection_high)
  direct_selection:bool = bool.and(selection_ge,selection_le)
  group_tag:u64 = const() {"value":60135}
  group:bool = compare.eq(selection_kind,group_tag)
  selection:bool = bool.or(direct_selection,group)
  known:bool = bool.or(provenance_known,selection)
  provenance_remaining:u64 = select(known,provenance_zero,v20)
'''
    assert body.count(old) == 1
    body = body.replace(old, replacement)
    old = '  v25:u64 = bit.or(v21,v24)\n'
    assert body.count(old) == 1
    body = body.replace(old, '''  selection_start_remaining:u64 = select(selection,provenance_zero,v24)
  v25:u64 = bit.or(v21,selection_start_remaining)
''')
    old = '  ret(relation)\n'
    assert body.count(old) == 1
    body = body.replace(old, '''  relation_one:u64 = const() {"value":1}
  relation_valid:bool = compare.eq(relation,relation_one)
  branch relation_valid selection_geometry(kind_s,kind_node) no()
block selection_geometry(gs:mutbuf,gn:u64)
  result:u64 = call(gs,gn) {"function":"f64selection_geometry_v1"}
  ret(result)
''')
    changed[name] = body

    name = "f64dag_local_saved_check_v1"
    body = changed[name]
    old = '  mktag:u64 = const() {"value":25}\n'
    assert body.count(old) == 1
    body = body.replace(old, '''  group_tag:u64 = const() {"value":60135}
  grouped:bool = compare.eq(mkk,group_tag)
  branch grouped group_complete(mks,mkn) matmul_previous(mks,mkn,mkk)
block group_complete(gs:mutbuf,gn:u64)
  complete:u64 = call(gs,gn) {"function":"f64selection_group_complete_v1"}
  ret(complete)
block matmul_previous(mks:mutbuf,mkn:u64,mkk:u64)
  mktag:u64 = const() {"value":25}
''')
    changed[name] = unique_blocks(body)

    name = "f64dag_step_v1"
    body = definitions[name]
    old = '  branch vselected view_retain(vs,vn,vg,vt,vc) matmul_kind(vs,vn,vg,vr,vt,vc,vk)\n'
    assert body.count(old) == 1
    body = body.replace(old, '''  branch vselected view_retain(vs,vn,vg,vt,vc) selection_kind(vs,vn,vg,vr,vt,vc,vk)
block selection_kind(ss:mutbuf,sn:u64,sg:u64,sr:u64,st:u64,sc:u64,sk:u64)
  low:u64 = const() {"value":60131}
  high:u64 = const() {"value":60132}
  ge:bool = compare.ge(sk,low)
  le:bool = compare.le(sk,high)
  direct:bool = bool.and(ge,le)
  group_tag:u64 = const() {"value":60135}
  group:bool = compare.eq(sk,group_tag)
  selected:bool = bool.or(direct,group)
  branch selected selection_retain(ss,sn,sg,st,sc) matmul_kind(ss,sn,sg,sr,st,sc,sk)
block selection_retain(ss:mutbuf,sn:u64,sg:u64,st:u64,sc:u64)
  retained:u64 = call(ss,sn,sg) {"function":"f64binaryad_retain"}
  one:u64 = const() {"value":1}
  ready:bool = compare.eq(retained,one)
  branch ready selection_target(ss,sn,sg,st,sc) zero()
block selection_target(ss:mutbuf,sn:u64,sg:u64,st:u64,sc:u64)
  parent_offset:u64 = const() {"value":48}
  parent:u64 = call(ss,sn,parent_offset) {"function":"cumprodad3845_field"}
  kind_offset:u64 = const() {"value":40}
  kind:u64 = call(ss,parent,kind_offset) {"function":"cumprodad3845_field"}
  group_tag:u64 = const() {"value":60135}
  grouped:bool = compare.eq(kind,group_tag)
  branch grouped selection_group(ss,sn,sg,st,sc) selection_compute(ss,sn,sg,st,sc)
block selection_group(ss:mutbuf,sn:u64,sg:u64,st:u64,sc:u64)
  routed:u64 = call(ss,sn,sg,st,sc) {"function":"f64selection_group_route_v1"}
  ret(routed)
block selection_compute(ss:mutbuf,sn:u64,sg:u64,st:u64,sc:u64)
  computed:u64 = call(ss,sn,sg) {"function":"f64selection_gradient_v1"}
  absent:u64 = const() {"value":0}
  ready:bool = compare.ne(computed,absent)
  branch ready view_route(ss,sn,computed,st,sc) zero()
''')
    first = body.index("block selection_kind(")
    last = body.index("block view_retain(", first)
    body = body[:first] + unique_blocks(body[first:last]) + body[last:]
    changed[name] = body

    f32 = HOME.parents[1] / "view_grad_version_v1/functions"
    record = (f32 / "selection_view_record_v1.hepta").read_text().replace("selection_view_record_v1", "f64selection_record_v1")
    record = record.replace('  view_tracking_offset:u64', '''  owner_offset:u64 = const() {"value":64}
  owner_address:u64 = int.add.wrap(view_pointer,owner_offset)
  owner_written:u64 = call(rs,owner_address,rv) {"function":"putw"}
  view_tracking_offset:u64''')
    record = record.replace('  axis_offset:u64 = const() {"value":64}', '  axis_offset:u64 = const() {"value":176}')
    record = record.replace('  jump done(av)\n', '''  valid:u64 = call(as,av) {"function":"f64binaryad_node_valid"}
  one:u64 = const() {"value":1}
  accepted:bool = compare.eq(valid,one)
  branch accepted group_commit(as,av) unsupported(as)
block group_commit(gs:mutbuf,gn:u64)
  committed:u64 = call(gs,gn) {"function":"f64selection_group_commit_v1"}
  one:u64 = const() {"value":1}
  valid:bool = compare.eq(committed,one)
  branch valid done(gn) failed()
block unsupported(us:mutbuf)
  code:u64 = const() {"value":5}
  error:u64 = call(us,code) {"function":"terror"}
  ret(error)
''')
    tensor = (f32 / "selection_view_tensor_v1.hepta").read_text()
    tensor = tensor.replace("selection_view_tensor_v1", "f64selection_tensor_v1").replace("selection_view_record_v1", "f64selection_record_v1").replace('"function":"valid_f32"', '"function":"f64selection_source_v1"')
    tensor = tensor.replace('slice(s_remaining,source_remaining,axis_remaining,arg0_remaining,arg1_remaining,arg2_remaining,size_remaining)',
                            'group(s_remaining,source_remaining,axis_remaining,size_remaining)')
    begin = tensor.index('block slice(')
    end = tensor.index('block invalid_dimension(', begin)
    tensor = tensor[:begin] + '''block group(gs:mutbuf,gn:u64,ga:u64,ge:u64)
  output:u64 = call(gs,gn,ga,ge) {"function":"f64selection_group_v1"}
  ret(output)
''' + tensor[end:]
    command = (f32 / "selection_view_command_v1.hepta").read_text()
    command = command.replace("selection_view_command_v1", "f64selection_command_v1").replace("selection_view_tensor_v1", "f64selection_tensor_v1").replace('"value":60131', '"value":60134')
    command = command.replace('action_max:u64 = const() {"value":2}', 'action_max:u64 = const() {"value":3}')
    command = command.replace('  reserved_words:u64 = bit.or(reserved,select_reserved)\n', '''  group_action:u64 = const() {"value":3}
  is_group:bool = compare.eq(ak,group_action)
  group_arguments:u64 = bit.or(index,length)
  group_reserved:u64 = select(is_group,group_arguments,zero)
  selected_reserved:u64 = bit.or(reserved,select_reserved)
  reserved_words:u64 = bit.or(selected_reserved,group_reserved)
''')
    overlay = GRADIENT.replace("f64selection_gradient_v1", "f64selection_overlay_v1")
    overlay = overlay.replace("(s:mutbuf,node:u64,gradient:u64)", "(s:mutbuf,node:u64,gradient:u64,output:u64)")
    overlay = overlay.replace("allocate(s,node,gradient)", "allocate(s,node,gradient,output)")
    begin, end = overlay.index("block allocate("), overlay.index("block arguments(")
    overlay = overlay[:begin] + '''block allocate(as:mutbuf,an:u64,ag:u64,ao:u64)
  pointer:u64 = call(as,an) {"function":"dptr"}
''' + field("as", "pointer", "parent", 48) + '''  parent_pointer:u64 = call(as,parent) {"function":"dptr"}
  rank:u64 = call(as,parent_pointer) {"function":"getw"}
  valid:u64 = call(as,ao) {"function":"f64ad_geometry"}
  matching:u64 = call(as,parent,ao) {"function":"gradient_shape_matches"}
  one:u64 = const() {"value":1}
  geometry_ok:bool = compare.eq(valid,one)
  shape_ok:bool = compare.eq(matching,one)
  output_ok:bool = bool.and(geometry_ok,shape_ok)
  branch output_ok arguments(as,an,ag,pointer,parent_pointer,rank,ao) invalid(as)
''' + overlay[end:]
    overlay = overlay.replace("zero_loop(is,ig,io,ist,ie,il,ic,ipc,ii,zero)", "scatter(is,ig,io,ist,ie,il,ic,ii,zero)")
    begin, end = overlay.index("block zero_loop("), overlay.index("block scatter(")
    overlay = overlay[:begin] + overlay[end:]
    for name, body in [("f64selection_geometry_v1", GEOMETRY), ("f64selection_source_v1", SOURCE),
                       ("f64selection_gradient_v1", GRADIENT), ("f64selection_record_v1", record),
                       ("f64selection_tensor_v1", tensor), ("f64selection_command_v1", command),
                       ("f64selection_group_v1", GROUP_CONSTRUCT), ("f64selection_group_commit_v1", GROUP_COMMIT),
                       ("f64selection_group_complete_v1", GROUP_COMPLETE), ("f64selection_group_route_v1", GROUP_ROUTE),
                       ("f64selection_overlay_v1", overlay)]:
        assert name not in definitions
        changed[name] = unique_blocks(body.rstrip() + "\n")

    body = definitions["command"]
    header = body.splitlines()[0]
    match = re.fullmatch(r'fn command\(([^)]+)\) -> \(u64\) effects\(read,write,trap\) entry\((\w+)\)', header)
    assert match
    arguments = match[1]
    names = [arg.split(":")[0] for arg in arguments.split(",")]
    r, o, s, rec, at, floor = names
    wrapper = f'''block f64selection_dispatch({arguments})
  f64selection_opcode:u64 = call({r},{rec}) {{"function":"getr"}}
  f64selection_code:u64 = const() {{"value":60134}}
  f64selection_selected:bool = compare.eq(f64selection_opcode,f64selection_code)
  branch f64selection_selected f64selection_command({','.join(names)}) {match[2]}({','.join(names)})
block f64selection_command({arguments})
  f64selection_result:u64 = call({r},{o},{s},{rec},{at}) {{"function":"f64selection_command_v1"}}
  ret(f64selection_result)
'''
    wrapped = unique_blocks(header.replace("entry(" + match[2] + ")", "entry(f64selection_dispatch)") + "\n" + wrapper)
    changed["command"] = wrapped + body[len(header) + 1:]

    # The native linker permits 32,768 external relocations.  Keep the exact
    # existing checked state-word reader local to this validator unit instead
    # of generating a separate external relocation for every field read.
    local_reader = "f64selection_state_word_v1"
    changed[local_reader] = definitions["getw"].replace("fn getw(", "fn " + local_reader + "(", 1)
    localized = ["f64selection_geometry_v1", "f64selection_source_v1",
                 "f64permview_plain_v1", "f64mmad2806_previous_f64ad_node_valid",
                 "f64scalarview_holds_v1", "f64dag_local_valid_v1",
                 "f64dag_operand_header_v1", "f64dag_local_saved_check_v1",
                 "f64selection_group_complete_v1"]
    for name in localized:
        changed[name] = changed[name].replace('"function":"getw"', '"function":"' + local_reader + '"')

    placements = {"halfclone2806_clone_structure": "f64_selection_partition_v1",
                  "halfgraph2914_unary_structure": "f64_selection_partition_v1",
                  "f64selection_geometry_v1": "scan3920v1_03",
                  "f64selection_source_v1": "scan3920v1_03",
                  "f64selection_state_word_v1": "scan3920v1_03",
                  "f64selection_group_complete_v1": "scan3920v1_03",
                  "f64selection_gradient_v1": "scan3920v1_18",
                  "f64selection_overlay_v1": "scan3920v1_18",
                  "f64selection_group_route_v1": "scan3920v1_18",
                  "f64selection_record_v1": "scan3920v1_12",
                  "f64selection_tensor_v1": "scan3920v1_12",
                  "f64selection_group_v1": "scan3920v1_12",
                  "f64selection_group_commit_v1": "scan3920v1_12",
                  "f64selection_command_v1": "scan3920v1_28"}
    moved = {name: SHA(definitions[name].encode()) for name in placements if name in definitions}
    records = {}
    (HOME / "functions").mkdir(parents=True, exist_ok=True)
    for name, body in changed.items():
        raw = body.encode()
        (HOME / "functions" / (name + ".hepta")).write_bytes(raw)
        records[name] = {"sha256": SHA(raw), "parent_sha256": SHA(definitions[name].encode()) if name in definitions else None}
    delta = {"schema": "heptatorch.f64-logical-selection-delta.v1", "parent_source_sha256": PARENT_SHA,
             "parent_manifest_sha256": SHA((parent / "tools/current_runtime/source/manifest.json").read_bytes()),
             "parent_builder_sha256": SHA((parent / "tools/current_runtime/build.py").read_bytes()),
             "functions": records, "placements": placements, "moved_unchanged": moved,
             "new_units": ["f64_selection_partition_v1"],
             "exact_getw_body_localization": {"name": local_reader, "parent_body_sha256": SHA(definitions["getw"].encode()), "callers": localized}}
    (HOME / "delta.json").write_text(json.dumps(delta, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"changed": len(changed), "added": 12, "moved": moved}, sort_keys=True))


if __name__ == "__main__":
    main()
