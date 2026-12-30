"""Narrow full-validator routing and original retained-gradient lifecycle reuse.

The existing high-rank view contribution is called intact.  Its allocation,
scatter, epoch, capture, and reference-release implementations are not edited.
The high-rank copy capture uses the complete existing capture tail after a
copy-specific whole-header gate. No model or native execution is claimed.
"""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUT=HERE/'high-view-capture-candidate-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def save(name,edits,scope,derived=None):
 before=(HERE/'source'/f'{name}.hepta').read_text();current=before;steps=[]
 for a,b in edits:
  assert current.count(a)==1,(name,a[:100]);p=current.index(a);after=current[:p]+b+current[p+len(a):]
  assert after[p:p+len(b)]==b and after[:p]+a+after[p+len(b):]==current
  steps.append({'input':pin(current.encode()),'before':a,'after':b,'offset':p,'output':pin(after.encode())});current=after
 reverse=current
 for e in steps[::-1]:
  p=e['offset'];assert pin(reverse.encode())==e['output'] and reverse[p:p+len(e['after'])]==e['after']
  reverse=reverse[:p]+e['before']+reverse[p+len(e['after']):];assert pin(reverse.encode())==e['input']
 assert reverse==before
 record={'schema':'r54.copy112.complete-function-candidate.v1','function':name,
 'before':{**pin(before.encode()),'whole_utf8':before},'after':{**pin(current.encode()),'whole_utf8':current},'steps':steps,
 'scope':scope,'derived_complete_tail':derived,
 'delta':{'assignments':len(re.findall(r'^  .* = ',current,re.M))-len(re.findall(r'^  .* = ',before,re.M)),
          'blocks':len(re.findall(r'^block ',current,re.M))-len(re.findall(r'^block ',before,re.M))},
 'native_executed':False,'full_copy112_executed':False}
 for path,raw in [(OUT/f'{name}.hepta',current.encode()),(OUT/f'{name}.inverse.json',enc(record))]:
  with path.open('xb')as f:f.write(raw)
 print(json.dumps({'function':name,'after':record['after']['sha256'],'delta':record['delta']}))
OUT.mkdir(exist_ok=False)
view_before=(HERE/'source/rankn_cast_ad_view_backward_r46_v1.hepta').read_text()
a='  branch cadvb_high high(cadvb_s,cadvb_n,cadvb_g) low(cadvb_s,cadvb_n,cadvb_g,cadvb_parent)\n'
b='  branch cadvb_high high(cadvb_s,cadvb_n,cadvb_g) copy54_view_rank(cadvb_s,cadvb_n,cadvb_g,cadvb_parent)\n'
view_add='''block copy54_view_rank(c54vs:mutbuf,c54vn:u64,c54vg:u64,c54vp:u64)
  c54vptr:u64 = call(c54vs,c54vn) {"function":"dptr"}
  c54vrank:u64 = call(c54vs,c54vptr) {"function":"getw"}
  c54vfour:u64 = const() {"value":4}
  c54vlimit:u64 = const() {"value":64}
  c54vhigh:bool = compare.gt(c54vrank,c54vfour)
  c54vbounded:bool = compare.le(c54vrank,c54vlimit)
  c54vrange:bool = bool.and(c54vhigh,c54vbounded)
  branch c54vrange copy54_view_fields(c54vs,c54vn,c54vg,c54vp,c54vptr) low(c54vs,c54vn,c54vg,c54vp)
block copy54_view_fields(c54fs:mutbuf,c54fn:u64,c54fg:u64,c54fp:u64,c54fptr:u64)
  c54fo40:u64 = const() {"value":40}
  c54fa40:u64 = int.add.wrap(c54fptr,c54fo40)
  c54fkind:u64 = call(c54fs,c54fa40) {"function":"getw"}
  c54fo48:u64 = const() {"value":48}
  c54fa48:u64 = int.add.wrap(c54fptr,c54fo48)
  c54fedge:u64 = call(c54fs,c54fa48) {"function":"getw"}
  c54fo640:u64 = const() {"value":640}
  c54fa640:u64 = int.add.wrap(c54fptr,c54fo640)
  c54froot:u64 = call(c54fs,c54fa640) {"function":"getw"}
  c54fdtype:u64 = call(c54fs,c54fn) {"function":"tensor_dtype"}
  c54fzero:u64 = const() {"value":0}
  c54ffour:u64 = const() {"value":4}
  c54ftag:u64 = const() {"value":44}
  c54fsingle:bool = compare.eq(c54fdtype,c54fzero)
  c54fdouble:bool = compare.eq(c54fdtype,c54ffour)
  c54freal:bool = bool.or(c54fsingle,c54fdouble)
  c54fview:bool = compare.eq(c54fkind,c54ftag)
  c54fparent:bool = compare.eq(c54fedge,c54fp)
  c54frooted:bool = compare.eq(c54froot,c54fp)
  c54fpair:bool = bool.and(c54freal,c54fview)
  c54fedgeok:bool = bool.and(c54fparent,c54frooted)
  c54fscope:bool = bool.and(c54fpair,c54fedgeok)
  branch c54fscope copy54_view_parent(c54fs,c54fn,c54fg,c54fp) low(c54fs,c54fn,c54fg,c54fp)
block copy54_view_parent(c54ps:mutbuf,c54pn:u64,c54pg:u64,c54pp:u64)
  c54pptr:u64 = call(c54ps,c54pp) {"function":"dptr"}
  c54po40:u64 = const() {"value":40}
  c54pa40:u64 = int.add.wrap(c54pptr,c54po40)
  c54pkind:u64 = call(c54ps,c54pa40) {"function":"getw"}
  c54pzero:u64 = const() {"value":0}
  c54pleaf:bool = compare.eq(c54pkind,c54pzero)
  branch c54pleaf copy54_view_validate(c54ps,c54pn,c54pg,c54pp) low(c54ps,c54pn,c54pg,c54pp)
block copy54_view_validate(c54cs:mutbuf,c54cn:u64,c54cg:u64,c54cp:u64)
  c54cview:u64 = call(c54cs,c54cn) {"function":"stridedretain60025_readonly_view_valid"}
  c54cleaf:u64 = call(c54cs,c54cp) {"function":"r45_ad_leaf_valid"}
  c54cdense:u64 = call(c54cs,c54cp) {"function":"normalization_cast_dense_header_r46_v1"}
  c54ccontiguous:u64 = call(c54cs,c54cp) {"function":"is_contiguous"}
  c54cone:u64 = const() {"value":1}
  c54cv:bool = compare.eq(c54cview,c54cone)
  c54cl:bool = compare.eq(c54cleaf,c54cone)
  c54cd:bool = compare.eq(c54cdense,c54cone)
  c54cc:bool = compare.eq(c54ccontiguous,c54cone)
  c54cvl:bool = bool.and(c54cv,c54cl)
  c54cdc:bool = bool.and(c54cd,c54cc)
  c54cvalid:bool = bool.and(c54cvl,c54cdc)
  branch c54cvalid high(c54cs,c54cn,c54cg) low(c54cs,c54cn,c54cg,c54cp)
'''
save('rankn_cast_ad_view_backward_r46_v1',[(a,b),('end\n',view_add+'end\n')],{'view_rank':[5,64],'view_kind':44,'dtype':[0,4],'parent_rank_max':4,'parent_kind':0,'direct_parent_and_root_equal':True,'whole_parent_and_view_validators':True,'complete_original_contribution_unchanged':True,'original_low_view_and_high_parent_paths_preserved':True})
original_capture=(HERE/'source/stridedretain60025_capture.hepta').read_text()
tail=original_capture[original_capture.index('block enabled('):original_capture.rindex('end\n')]
# Alpha rename only declared SSA names and block names, never function callees.
ssa=set(re.findall(r'\b([A-Za-z_][A-Za-z0-9_]*):(mutbuf|u64|usize|bool|u8)\b',tail));names={x[0]for x in ssa};blocks=set(re.findall(r'^block ([A-Za-z0-9_]+)\(',tail,re.M));mapping={n:'c54cap_'+n for n in names|blocks}
renamed=re.sub(r'\b[A-Za-z_][A-Za-z0-9_]*\b',lambda m:mapping.get(m[0],m[0]),tail)
# The exact same generic getw body replaces only its source-unit alias.
assert (HERE/'source/r43_local_getw_scan3920v1_08.hepta').read_text()=='fn r43_local_getw_scan3920v1_08(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {"function":"getw"}\n  ret(v2)\nend\n'
renamed=renamed.replace('"function":"r43_local_getw_scan3920v1_08"','"function":"getw"')
copy_add='''block copy54_capture_scope(c54ss:mutbuf,c54sn:u64,c54sg:u64,c54sp:u64,c54sk:u64)
  c54stag:u64 = const() {"value":43}
  c54scopy:bool = compare.eq(c54sk,c54stag)
  c54sdtype:u64 = call(c54ss,c54sn) {"function":"tensor_dtype"}
  c54szero:u64 = const() {"value":0}
  c54sfour:u64 = const() {"value":4}
  c54ssingle:bool = compare.eq(c54sdtype,c54szero)
  c54sdouble:bool = compare.eq(c54sdtype,c54sfour)
  c54sreal:bool = bool.or(c54ssingle,c54sdouble)
  c54sscope:bool = bool.and(c54scopy,c54sreal)
  branch c54sscope copy54_capture_header(c54ss,c54sn,c54sg) done()
block copy54_capture_header(c54hs:mutbuf,c54hn:u64,c54hg:u64)
  c54hvalid:u64 = call(c54hs,c54hn) {"function":"rankn_cast_ad_header_r46_v1"}
  c54hone:u64 = const() {"value":1}
  c54hok:bool = compare.eq(c54hvalid,c54hone)
  branch c54hok c54cap_enabled(c54hs,c54hn,c54hg) zero()
'''
a='  branch cadck_leaf cast_ad_capture_req(cadck_s,cadck_n,cadck_g,cadck_p,cadck_layout) done()\n'
b='  branch cadck_leaf cast_ad_capture_req(cadck_s,cadck_n,cadck_g,cadck_p,cadck_layout) copy54_capture_scope(cadck_s,cadck_n,cadck_g,cadck_p,cadck_kind)\n'
save('normalization_cast_capture_r46_v1',[(a,b),('end\n',copy_add+renamed+'end\n')],{'new_nonleaf_kind':43,'rank':[5,64],'dtype':[0,4],'original_low_and_high_leaf_and_other_kind_paths_preserved':True,'whole_header_before_capture':True,'original_strided_capture_tail_alpha_mapped':True,'retain_new_before_release_old':True,'complete_final_binding_check':True}, {'original_function':pin(original_capture.encode()),'whole_original_utf8':original_capture,'original_tail':pin(tail.encode()),'whole_original_tail_utf8':tail,'ssa_and_blocks':mapping,'reader_alias_original':(HERE/'source/r43_local_getw_scan3920v1_08.hepta').read_text(),'whole_derived_tail_utf8':renamed})
