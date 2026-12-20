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
