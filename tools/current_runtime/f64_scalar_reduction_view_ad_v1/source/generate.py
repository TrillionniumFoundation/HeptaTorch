"""Exact 6c5e successor for bounded tracked F64 scalar-reduction views.

All edits are complete function inverses. Existing scalar reduction validation
and root-view custody are factored into acyclic helpers, not bypassed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

BASIS = '6c5e734a3821ffae4b55b0b5e94e83e355785accb488b55415232ec007ca1ba1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def one(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def extract(source, name):
    match = re.search(r'^fn ' + re.escape(name) + r'\(.*?^end\n', source, re.M | re.S)
    assert match, name
    return match.group()


def make_holds(clone):
    body = clone[clone.index('block retained_start('):clone.index('block binding(')]
    body = one(body, 'binding(rt_s,rt_node,rt_p)', 'yes()')
    body = one(body, 'binding(rd_s,rd_node,rd_p)', 'yes()')
    body = one(body, '  rg_leaf:bool = compare.eq(rg_kind,rg_clone_tag)\n', '''  rg_is_clone:bool = compare.eq(rg_kind,rg_clone_tag)
  rg_sum_tag:u64 = const() {"value":7}
  rg_mean_tag:u64 = const() {"value":8}
  rg_is_sum:bool = compare.eq(rg_kind,rg_sum_tag)
  rg_is_mean:bool = compare.eq(rg_kind,rg_mean_tag)
  rg_reduce:bool = bool.or(rg_is_sum,rg_is_mean)
  rg_leaf:bool = bool.or(rg_is_clone,rg_reduce)
''')
    return '''fn f64scalarview_holds_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  p:u64 = call(s,node) {"function":"dptr"}
  off:u64 = const() {"value":600}
  at:u64 = int.add.wrap(p,off)
  held:u64 = call(s,at) {"function":"getw"}
  jump retained_start(s,node,p,held)
''' + body + '''block yes()
  accepted:u64 = const() {"value":1}
  ret(accepted)
block no()
  rejected:u64 = const() {"value":0}
  ret(rejected)
end
'''


def make_clone(clone):
    old = clone[clone.index('block retained_start('):clone.index('block binding(')]
    new = '''block retained_start(rt_s:mutbuf,rt_node:u64,rt_p:u64,rt_held:u64)
  rt_valid:u64 = call(rt_s,rt_node) {"function":"f64scalarview_holds_v1"}
  rt_one:u64 = const() {"value":1}
  rt_ok:bool = compare.eq(rt_valid,rt_one)
  branch rt_ok binding(rt_s,rt_node,rt_p) no()
'''
    return one(clone, old, new)


def make_local(valid):
    body = valid[valid.index('block sum_geometry_check('):valid.index('block sum_parent_prior(')]
    body = one(body, 'sum_unused_600:u64 = bit.or(sum_unused_592,sum_word_600)',
               'sum_unused_600:u64 = bit.or(sum_unused_592,sum_zero)')
    body = one(body,
        '  branch sum_all_fields sum_binding(sum_fs,sum_fn,sum_p,sum_parent,sum_fremaining,sum_operation) sum_no()\n',
        '''  branch sum_all_fields sum_holds(sum_fs,sum_fn,sum_p,sum_parent,sum_fremaining,sum_operation) sum_no()
block sum_holds(sh_s:mutbuf,sh_node:u64,sh_p:u64,sh_parent:u64,sh_remaining:u64,sh_kind:u64)
  sh_valid:u64 = call(sh_s,sh_node) {"function":"f64scalarview_holds_v1"}
  sh_one:u64 = const() {"value":1}
  sh_ok:bool = compare.eq(sh_valid,sh_one)
  branch sh_ok sum_binding(sh_s,sh_node,sh_p,sh_parent,sh_remaining,sh_kind) sum_no()
''')
    body = body.replace('sum_parent_prior(', 'accepted(')
    return '''fn f64scalarview_local_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  jump sum_geometry_check(s,node,node)
''' + body + '''block accepted(parent_s:mutbuf,parent_node:u64,parent_remaining:u64)
  ret(parent_node)
block sum_no()
  rejected:u64 = const() {"value":0}
  ret(rejected)
end
'''


def make_valid(valid):
    first = valid[:valid.index('block sum_geometry(')]
    tail = valid[valid.index('block sum_parent_prior('):]
    middle = '''block sum_geometry(sum_bound_s:mutbuf,sum_bound_node:u64,sum_bound_remaining:u64)
  sum_bound_zero:u64 = const() {"value":0}
  sum_bound_available:bool = compare.gt(sum_bound_remaining,sum_bound_zero)
  branch sum_bound_available sum_local(sum_bound_s,sum_bound_node,sum_bound_remaining) sum_no()
block sum_local(sl_s:mutbuf,sl_node:u64,sl_remaining:u64)
  sl_parent:u64 = call(sl_s,sl_node) {"function":"f64scalarview_local_v1"}
  sl_zero:u64 = const() {"value":0}
  sl_valid:bool = compare.gt(sl_parent,sl_zero)
  branch sl_valid sum_parent_prior(sl_s,sl_parent,sl_remaining) sum_no()
'''
    return first + middle + tail


def make_relation(relation):
    return one(relation, '  pv71:bool = bool.or(clone_parent_leaf,clone_parent_copy)\n', '''  clone_parent_old:bool = bool.or(clone_parent_leaf,clone_parent_copy)
  scalar_sum_tag:u64 = const() {"value":7}
  scalar_mean_tag:u64 = const() {"value":8}
  scalar_sum:bool = compare.eq(pv69,scalar_sum_tag)
  scalar_mean:bool = compare.eq(pv69,scalar_mean_tag)
  scalar_reduction:bool = bool.or(scalar_sum,scalar_mean)
  pv71:bool = bool.or(clone_parent_old,scalar_reduction)
''')


def make_parent(parent):
    parent = one(parent, '  branch pv8 fields(cs,cn,cb) no()\n',
                 '  branch pv8 fields(cs,cn,cb) scalar(cs,cn,cb)\n')
    additions = '''block scalar(ss:mutbuf,sn:u64,sb:u64)
  sp:u64 = call(ss,sn) {"function":"f64scalarview_local_v1"}
  sz:u64 = const() {"value":0}
  sok:bool = compare.gt(sp,sz)
  branch sok scalar_bound(ss,sn,sp,sb) view(ss,sn,sb)
block scalar_bound(sb_s:mutbuf,sb_n:u64,sb_p:u64,sb_budget:u64)
  boff:u64 = const() {"value":8}
  bcount:u64 = call(sb_s,sb_p,boff) {"function":"cumprodad3845_field"}
  blimit:u64 = const() {"value":256}
  bok:bool = compare.le(bcount,blimit)
  bone:u64 = const() {"value":1}
  bnext:u64 = int.sub.wrap(sb_budget,bone)
  branch bok bounded(sb_s,sb_p,bnext) no()
block view(vs:mutbuf,vn:u64,vb:u64)
  vv:u64 = call(vs,vn) {"function":"f64permview_plain_v1"}
  vone:u64 = const() {"value":1}
  vok:bool = compare.eq(vv,vone)
  branch vok view_parent(vs,vn,vb) no()
block view_parent(ps:mutbuf,pn:u64,pb:u64)
  poff:u64 = const() {"value":48}
  pp:u64 = call(ps,pn,poff) {"function":"cumprodad3845_field"}
  pzero:u64 = const() {"value":0}
  ppositive:bool = compare.gt(pp,pzero)
  pearlier:bool = compare.lt(pp,pn)
  pok:bool = bool.and(ppositive,pearlier)
  pone:u64 = const() {"value":1}
  pnext:u64 = int.sub.wrap(pb,pone)
  branch pok bounded(ps,pp,pnext) no()
'''
    return one(parent, 'block yes()\n', additions + 'block yes()\n')


def make_broadcast():
    return '''fn f64scalarview_broadcast_v1(s:mutbuf,node:u64,gradient:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64,gradient:u64)
  shape:u64 = call(s,node,gradient) {"function":"gradient_shape_matches"}
  geometry:u64 = call(s,gradient) {"function":"f64ad_geometry"}
  one:u64 = const() {"value":1}
  shaped:bool = compare.eq(shape,one)
  geometric:bool = compare.eq(geometry,one)
  ready:bool = bool.and(shaped,geometric)
  branch ready parent(s,node,gradient) no()
block parent(ps:mutbuf,pn:u64,pg:u64)
  parent_off:u64 = const() {"value":48}
  input:u64 = call(ps,pn,parent_off) {"function":"cumprodad3845_field"}
  result:u64 = call(ps,input) {"function":"f64ad_empty_like"}
  zero:u64 = const() {"value":0}
  made:bool = compare.ne(result,zero)
  branch made count(ps,pn,pg,input,result) no()
block count(cs:mutbuf,cn:u64,cg:u64,cp:u64,cy:u64)
  count_off:u64 = const() {"value":8}
  count_word:u64 = call(cs,cp,count_off) {"function":"cumprodad3845_field"}
  seed_index:u64 = const() {"value":0}
  seed_word:u64 = call(cs,cg,seed_index) {"function":"tget"}
  kind_off:u64 = const() {"value":40}
  kind_word:u64 = call(cs,cn,kind_off) {"function":"cumprodad3845_field"}
  mean_tag:u64 = const() {"value":8}
  mean:bool = compare.eq(kind_word,mean_tag)
  branch mean divide(cs,cy,count_word,seed_word) loop(cs,cy,count_word,seed_word,seed_index)
block divide(ds:mutbuf,dy:u64,dc:u64,dw:u64)
  denominator:u64 = call(dc) {"function":"integer_i64_to_f64"}
  divided:u64 = call(dw,denominator) {"function":"half_div_f64"}
  first:u64 = const() {"value":0}
  jump loop(ds,dy,dc,divided,first)
block loop(ls:mutbuf,ly:u64,lc:u64,lw:u64,li:u64)
  more:bool = compare.lt(li,lc)
  branch more store(ls,ly,lc,lw,li) done(ls,ly)
block store(ss:mutbuf,sy:u64,sc:u64,sw:u64,si:u64)
  address:u64 = call(ss,sy,si) {"function":"taddr"}
  width:u64 = const() {"value":8}
  stored:u64 = call(ss,address,width,sw) {"function":"typed_store"}
  increment:u64 = const() {"value":1}
  next:u64 = int.add.wrap(si,increment)
  jump loop(ss,sy,sc,sw,next)
block done(fs:mutbuf,fy:u64)
  status_off:u64 = const() {"value":0}
  status:u64 = call(fs,status_off) {"function":"getw"}
  healthy:bool = compare.eq(status,status_off)
  final:u64 = select(healthy,fy,status_off)
  ret(final)
block no()
  rejected:u64 = const() {"value":0}
  ret(rejected)
end
'''


def make_accumulate(accumulate):
    result = one(accumulate, '  branch pv16 retain_clone(vs,vn,vg,vb) no()\n',
                 '  branch pv16 retain_clone(vs,vn,vg,vb) reduction(vs,vn,vg,vb,vk)\n')
    extra = '''block reduction(rds:mutbuf,rdn:u64,rdg:u64,rdb:u64,rdk:u64)
  sum_tag:u64 = const() {"value":7}
  mean_tag:u64 = const() {"value":8}
  is_sum:bool = compare.eq(rdk,sum_tag)
  is_mean:bool = compare.eq(rdk,mean_tag)
  is_reduce:bool = bool.or(is_sum,is_mean)
  branch is_reduce retain_reduction(rds,rdn,rdg,rdb) chain_view(rds,rdn,rdg,rdb,rdk)
block retain_reduction(rrs:mutbuf,rrn:u64,rrg:u64,rrb:u64)
  rr_retained:u64 = call(rrs,rrn,rrg) {"function":"f64binaryad_retain"}
  rr_one:u64 = const() {"value":1}
  rr_ok:bool = compare.eq(rr_retained,rr_one)
  branch rr_ok broadcast(rrs,rrn,rrg,rrb) no()
block broadcast(bss:mutbuf,bsn:u64,bsg:u64,bsb:u64)
  bsmapped:u64 = call(bss,bsn,bsg) {"function":"f64scalarview_broadcast_v1"}
  bszero:u64 = const() {"value":0}
  bsok:bool = compare.ne(bsmapped,bszero)
  branch bsok previous(bss,bsn,bsmapped,bsb) no()
block chain_view(cvs:mutbuf,cvn:u64,cvg:u64,cvb:u64,cvk:u64)
  cvtag:u64 = const() {"value":44}
  cvselected:bool = compare.eq(cvk,cvtag)
  branch cvselected map_view(cvs,cvn,cvg,cvb) no()
block map_view(mvs:mutbuf,mvn:u64,mvg:u64,mvb:u64)
  mvmapped:u64 = call(mvs,mvn,mvg) {"function":"f64permview_gradient_v1"}
  mvzero:u64 = const() {"value":0}
  mvok:bool = compare.ne(mvmapped,mvzero)
  branch mvok retain_view(mvs,mvn,mvg,mvb,mvmapped) no()
block retain_view(rvs:mutbuf,rvn:u64,rvg:u64,rvb:u64,rvm:u64)
  rvretained:u64 = call(rvs,rvn,rvg) {"function":"f64binaryad_retain"}
  rvone:u64 = const() {"value":1}
  rvok:bool = compare.eq(rvretained,rvone)
  branch rvok previous(rvs,rvn,rvm,rvb) no()
'''
    return one(result, 'block retain_clone(', extra + 'block retain_clone(')


def extend_kind(text, variable, word, tag):
    old = f'  {variable}:bool = compare.eq({word},{tag})\n'
    new = f'''  {variable}_prior:bool = compare.eq({word},{tag})
  {variable}_sum_tag:u64 = const() {{"value":7}}
  {variable}_mean_tag:u64 = const() {{"value":8}}
  {variable}_sum:bool = compare.eq({word},{variable}_sum_tag)
  {variable}_mean:bool = compare.eq({word},{variable}_mean_tag)
  {variable}_reduction:bool = bool.or({variable}_sum,{variable}_mean)
  {variable}:bool = bool.or({variable}_prior,{variable}_reduction)
'''
    return one(text, old, new)


def make_release(release):
    return extend_kind(release, 'cv_is_clone', 'cv_kind', 'cv_clone')


def make_collect(collect):
    result = extend_kind(collect, 'ds_clone_match', 'ds_kind', 'ds_clone')
    return extend_kind(result, 'pf_kind_valid', 'pf_kind', 'pf_clone')



def make_chain_check(body):
    return one(body, '  cl_selected:bool = bool.or(cl_clone,cl_permute)\n', '''  cl_prior:bool = bool.or(cl_clone,cl_permute)
  cl_sum_tag:u64 = const() {"value":7}
  cl_mean_tag:u64 = const() {"value":8}
  cl_sum:bool = compare.eq(cl_op,cl_sum_tag)
  cl_mean:bool = compare.eq(cl_op,cl_mean_tag)
  cl_reduce:bool = bool.or(cl_sum,cl_mean)
  cl_selected:bool = bool.or(cl_prior,cl_reduce)
''')


def make_linear_step(body):
    body = one(body, '  clone_op:u64 = const() {"value":17}\n', '''  scalar_sum:u64 = const() {"value":7}
  scalar_mean:u64 = const() {"value":8}
  scalar_is_sum:bool = compare.eq(operation,scalar_sum)
  scalar_is_mean:bool = compare.eq(operation,scalar_mean)
  scalar_selected:bool = bool.or(scalar_is_sum,scalar_is_mean)
  branch scalar_selected reduction(s,node,gradient) original_kind(s,node,gradient,computed,pointer,operation)
block original_kind(s:mutbuf,node:u64,gradient:u64,computed:u64,pointer:u64,operation:u64)
  clone_op:u64 = const() {"value":17}
''')
    return one(body, 'block copy(', '''block reduction(rds:mutbuf,rdn:u64,rdg:u64)
  rd_parent:u64 = call(rds,rdn) {"function":"f64scalarview_local_v1"}
  rd_zero:u64 = const() {"value":0}
  rd_valid:bool = compare.gt(rd_parent,rd_zero)
  branch rd_valid broadcast(rds,rdn,rdg) reduction_zero()
block broadcast(rbs:mutbuf,rbn:u64,rbg:u64)
  rb_result:u64 = call(rbs,rbn,rbg) {"function":"f64scalarview_broadcast_v1"}
  ret(rb_result)
block reduction_zero()
  rz_result:u64 = const() {"value":0}
  ret(rz_result)
block copy(''')


"""Additional bounded scalar-view routing; appended to the frozen v3 generator.

The nested route retains each immediate graph parent. It only admits a
single-element parent view rooted at a scalar sum/mean, so the existing
physical-address VJP has a unique parent destination. Root-view custody still
names the ultimate reduction and is checked independently of graph edges.
"""


def make_linear_step_v4(body):
    body = make_linear_step(body)
    begin = body.index('block original_kind(')
    end = body.index('block reduction(', begin)
    old = body[begin:end]
    mapping = dict(s='oks', node='okn', gradient='okg', computed='okc',
                   pointer='okp', operation='oko')
    new = re.sub(r'\b(' + '|'.join(mapping) + r')\b',
                 lambda match: mapping[match.group()], old)
    return one(body, old, new)


def make_relation_v4(body):
    body = make_relation(body)
    body = one(body, '  branch pv60 parent(s,node,pv43) no()\n',
               '  branch pv59 parent(s,node,pv43,pv47) no()\n')
    body = one(body, 'block parent(ps:mutbuf,pn:u64,pp:u64)\n',
               'block parent(ps:mutbuf,pn:u64,pp:u64,pr:u64)\n')
    body = one(body, '  branch pv63 layout(ps,pn,pp) no()\n',
               '  branch pv63 layout(ps,pn,pp,pr) no()\n')
    body = one(body, 'block layout(ls:mutbuf,ln:u64,lp:u64)\n',
               'block layout(ls:mutbuf,ln:u64,lp:u64,lr:u64)\n')
    body = one(body, '  branch pv105 outer(ls,ln,lp,pv81,pv83,pv97) no()\n', '''  direct_root:bool = compare.eq(lr,lp)
  direct_valid:bool = bool.and(pv105,direct_root)
  branch direct_valid outer(ls,ln,lp,pv81,pv83,pv97) scalar_chain(ls,ln,lp,lr,pv69,pv73,pv77,pv81,pv83,pv91,pv67,pv90,pv96)
block scalar_chain(cs:mutbuf,cn:u64,cp:u64,cr:u64,ck:u64,cv:u64,cf:u64,cc:u64,cpc:u64,cb:u64,creq:bool,cdense:bool,cversion:bool)
  cone:u64 = const() {"value":1}
  czero:u64 = const() {"value":0}
  ctag:u64 = const() {"value":44}
  ckind:bool = compare.eq(ck,ctag)
  cview:bool = compare.eq(cv,cone)
  cflags:bool = compare.eq(cf,cone)
  ccount:bool = compare.eq(cpc,cone)
  climit:u64 = const() {"value":256}
  cbounded:bool = compare.le(cc,climit)
  cearlier:bool = compare.lt(cr,cp)
  cpositive:bool = compare.gt(cr,czero)
  croot:bool = compare.eq(cb,cr)
  cparentbase:u64 = call(cs,cp) {"function":"to_view_base_node"}
  cparentroot:bool = compare.eq(cparentbase,cr)
  crootoff:u64 = const() {"value":640}
  cparentcaptured:u64 = call(cs,cp,crootoff) {"function":"cumprodad3845_field"}
  ccaptured:bool = compare.eq(cparentcaptured,cr)
  ckindoff:u64 = const() {"value":40}
  crootkind:u64 = call(cs,cr,ckindoff) {"function":"cumprodad3845_field"}
  csumtag:u64 = const() {"value":7}
  cmeantag:u64 = const() {"value":8}
  csum:bool = compare.eq(crootkind,csumtag)
  cmean:bool = compare.eq(crootkind,cmeantag)
  creduce:bool = bool.or(csum,cmean)
  c0:bool = bool.and(ckind,cview)
  c1:bool = bool.and(c0,cflags)
  c2:bool = bool.and(c1,ccount)
  c3:bool = bool.and(c2,cbounded)
  c4:bool = bool.and(c3,cearlier)
  c5:bool = bool.and(c4,cpositive)
  c6:bool = bool.and(c5,croot)
  c7:bool = bool.and(c6,cparentroot)
  c8:bool = bool.and(c7,ccaptured)
  c9:bool = bool.and(c8,creduce)
  c10:bool = bool.and(c9,creq)
  c11:bool = bool.and(c10,cdense)
  c12:bool = bool.and(c11,cversion)
  branch c12 outer(cs,cn,cp,cc,cpc,czero) no()
''')
    return body


def make_shape_source_v4():
    return '''fn f64scalarview_shape_source_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  kindoff:u64 = const() {"value":40}
  kind:u64 = call(s,node,kindoff) {"function":"cumprodad3845_field"}
  sumtag:u64 = const() {"value":7}
  meantag:u64 = const() {"value":8}
  issum:bool = compare.eq(kind,sumtag)
  ismean:bool = compare.eq(kind,meantag)
  scalar:bool = bool.or(issum,ismean)
  branch scalar direct(s,node) view_kind(s,node,kind)
block direct(ds:mutbuf,dn:u64)
  dv:u64 = call(ds,dn) {"function":"f64permview_source_v1"}
  ret(dv)
block view_kind(ks:mutbuf,kn:u64,kk:u64)
  ktag:u64 = const() {"value":44}
  kselected:bool = compare.eq(kk,ktag)
  branch kselected view_check(ks,kn) no()
block view_check(vs:mutbuf,vn:u64)
  vv:u64 = call(vs,vn) {"function":"f64permview_valid_v1"}
  vone:u64 = const() {"value":1}
  vok:bool = compare.eq(vv,vone)
  branch vok root(vs,vn) no()
block root(rs:mutbuf,rn:u64)
  rcountoff:u64 = const() {"value":8}
  rcount:u64 = call(rs,rn,rcountoff) {"function":"cumprodad3845_field"}
  rone:u64 = const() {"value":1}
  runique:bool = compare.eq(rcount,rone)
  rbase:u64 = call(rs,rn) {"function":"to_view_base_node"}
  rkindoff:u64 = const() {"value":40}
  rkind:u64 = call(rs,rbase,rkindoff) {"function":"cumprodad3845_field"}
  rsumtag:u64 = const() {"value":7}
  rmeantag:u64 = const() {"value":8}
  rsum:bool = compare.eq(rkind,rsumtag)
  rmean:bool = compare.eq(rkind,rmeantag)
  rscalar:bool = bool.or(rsum,rmean)
  rok:bool = bool.and(runique,rscalar)
  rzero:u64 = const() {"value":0}
  rresult:u64 = select(rok,rone,rzero)
  ret(rresult)
block no()
  absent:u64 = const() {"value":0}
  ret(absent)
end
'''


def make_shape_admit_v4(body):
    body = one(body, '  branch fpok yes() original_start(fps,fpn)\n', '''  branch fpok yes() scalar_view(fps,fpn)
block scalar_view(svs:mutbuf,svn:u64)
  svselected:u64 = call(svs,svn) {"function":"f64scalarview_shape_source_v1"}
  svone:u64 = const() {"value":1}
  svvalid:bool = compare.eq(svselected,svone)
  branch svvalid yes() original_start(svs,svn)
''')
    return body


def make_shape_descriptor_v4(body):
    body = one(body, '  pointer:u64 = call(s,source) {"function":"dptr"}\n', '''  scalar_selected:u64 = call(s,source) {"function":"f64scalarview_shape_source_v1"}
  pointer:u64 = call(s,source) {"function":"dptr"}
''')
    body = one(body, '  ret(output)\n', '''  scalar_one:u64 = const() {"value":1}
  scalar_zero:u64 = const() {"value":0}
  scalar_track:bool = compare.eq(scalar_selected,scalar_one)
  scalar_created:bool = compare.ne(output,scalar_zero)
  scalar_record:bool = bool.and(scalar_track,scalar_created)
  branch scalar_record edge(s,source,output) old_done(output)
block edge(es:mutbuf,en:u64,eo:u64)
  ep:u64 = call(es,eo) {"function":"dptr"}
  ereqoff:u64 = const() {"value":32}
  ereqat:u64 = int.add.wrap(ep,ereqoff)
  eone:u64 = const() {"value":1}
  eset:u64 = call(es,ereqat,eone) {"function":"putw"}
  etag:u64 = const() {"value":44}
  ezero:u64 = const() {"value":0}
  ewritten:u64 = call(es,eo,etag,en,ezero) {"function":"record"}
  eok:bool = compare.ne(ewritten,ezero)
  branch eok check(es,eo) no()
block check(cs:mutbuf,co:u64)
  cvalid:u64 = call(cs,co) {"function":"f64permview_valid_v1"}
  cone:u64 = const() {"value":1}
  cok:bool = compare.eq(cvalid,cone)
  branch cok old_done(co) unsupported(cs)
block unsupported(us:mutbuf)
  ucode:u64 = const() {"value":7}
  refused:u64 = call(us,ucode) {"function":"terror"}
  ret(refused)
block no()
  absent:u64 = const() {"value":0}
  ret(absent)
block old_done(result:u64)
  ret(result)
''')
    return body


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert not a.output.exists()
    before = a.source.stat()
    raw = a.source.read_bytes()
    assert sha(raw) == BASIS
    source = raw.decode('utf-8')
    edits = [
        ('f64mmad2806_clone_valid', make_clone),
        ('f64ad_node_valid', make_valid),
        ('f64permview_relation_v1', make_relation_v4),
        ('f64cloneview_parent_v1', make_parent),
        ('f64permview_accumulate_v1', make_accumulate),
        ('typedclone2711_previous_tensor_row_release', make_release),
        ('graph_collect_since', make_collect),
        ('f64ad_chain_check', make_chain_check),
        ('f64mixed3128_linear_step', make_linear_step_v4),
        ('rankn_views_admit', make_shape_admit_v4),
        ('rankn_shape_views_descriptor', make_shape_descriptor_v4),
    ]
    clone = extract(source, 'f64mmad2806_clone_valid')
    valid = extract(source, 'f64ad_node_valid')
    helpers = [
        ('f64scalarview_holds_v1', make_holds(clone), 'scan3920v1_03'),
        ('f64scalarview_local_v1', make_local(valid), 'scan3920v1_03'),
        ('f64scalarview_broadcast_v1', make_broadcast(), 'scan3920v1_18'),
        ('f64scalarview_shape_source_v1', make_shape_source_v4(), 'scan3920v1_05'),
    ]
    a.output.mkdir(parents=True)
    changes, additions = [], []
    result = source
    for name, transform in edits:
        old = extract(source, name)
        new = transform(old)
        assert old != new and new.startswith('fn ' + name + '(')
        result = one(result, old, new)
        row = {'function': name}
        for key, content in [('before', old), ('after', new)]:
            relative = f'{key}/{name}.hepta'
            target = a.output/relative
            target.parent.mkdir(parents=True, exist_ok=True)
            data = content.encode()
            target.write_bytes(data)
            row[key] = dict(path=relative, bytes=len(data), sha256=sha(data))
        changes.append(row)
    for name, body, unit in helpers:
        assert not re.search(r'^fn ' + name + r'\(', source, re.M)
        assert body.startswith('fn ' + name + '(') and body.endswith('end\n')
        relative = f'added/{name}.hepta'
        path = a.output/relative
        path.parent.mkdir(parents=True, exist_ok=True)
        data = body.encode()
        path.write_bytes(data)
        additions.append(dict(function=name, unit=unit, path=relative,
                              bytes=len(data), sha256=sha(data)))
        result += body
    inverse = result
    for name, body, unit in reversed(helpers):
        inverse = one(inverse, body, '')
    for row in reversed(changes):
        old = (a.output/row['before']['path']).read_text()
        new = (a.output/row['after']['path']).read_text()
        inverse = one(inverse, new, old)
    assert inverse.encode() == raw
    physical = lambda st: [st.st_dev, st.st_ino, st.st_mode, st.st_nlink,
                           st.st_size, st.st_mtime_ns, st.st_ctime_ns]
    assert physical(a.source.stat()) == physical(before)
    report = dict(schema='heptatorch.f64.scalar-reduction-view.delta.v1',
        status='GENERATED_SOURCE_ONLY_NOT_COMPILED',
        basis_source_sha256=BASIS, result_source_sha256=sha(result.encode()),
        complete_source_inverse=True, added_functions=len(helpers),
        changes=changes, additions=additions,
        source_input=dict(path=str(a.source.resolve()), bytes=len(raw),
                          sha256=BASIS, physical=physical(before)),
        source33_qualified=False, original35_qualified=False,
        default_qualified=False, full_pytorch_rewrite_complete=False)
    (a.output/'source-change.json').write_text(json.dumps(report, sort_keys=True, indent=2)+'\n')
    print(json.dumps(dict(status=report['status'], source_sha256=report['result_source_sha256'],
                          changes=len(changes), additions=len(helpers))))


if __name__ == '__main__':
    main()
