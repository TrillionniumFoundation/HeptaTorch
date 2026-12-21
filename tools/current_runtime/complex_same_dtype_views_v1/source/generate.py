"""Narrow same-dtype complex views, preserving every old fallback body.

The selected domain is live, no-AD C64/C128, inline rank 0..4.  Neither the
old cross-dtype base guard nor the real autograd paths are changed.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

RUNTIME = '8d3e40cb5e6920a83bfa67515ee9ffe6fb39d52cc03eb2305a4d69b4d00f02b7'
HELPER = 'complex_same_dtype_view_state_v1'


def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def replace_once(s, before, after):
    assert s.count(before) == 1, before
    r = s.replace(before, after, 1)
    assert r.count(after) == 1 and r.replace(after, before, 1) == s
    return r


def generate(raw):
    assert hashlib.sha256(raw).hexdigest() == RUNTIME
    fs = {m[1].decode(): m[0].decode() for m in re.finditer(rb'^fn ([^(\n]+)[^\n]*\n.*?^end\n', raw, re.M | re.S)}
    assert len(fs) == 3780
    old_geo = fs['rankn_views_geometry_valid']
    geo = old_geo.replace('fn rankn_views_geometry_valid(', 'fn ' + HELPER + '(', 1)
    geo = replace_once(geo, '  v21:u64 = const() {"value":64}\n', '  v21:u64 = const() {"value":4}\n')
    geo = replace_once(geo,
        '  branch v25 inline(s_g23,node_g23,p_g23,rank_g23) extended(s_g23,node_g23,p_g23,rank_g23)\n',
        '  jump inline(s_g23,node_g23,p_g23,rank_g23)\n')
    # The rank guard dominates inline-only geometry; remove its unreachable
    # extended-rank blocks rather than leave an uncompiled dead branch.
    first = geo.index('block extended(')
    last = geo.index('block data(')
    removed_extended = geo[first:last]
    geo = geo[:first] + geo[last:]
    old_dtype = '''  v360:u64 = const() {"value":6}
  v361:bool = compare.le(v359,v360)
  v362:u64 = const() {"value":3}
  v363:bool = compare.ne(v359,v362)
  v364:bool = bool.and(v361,v363)
  branch v364 g365(s_data,node_data,p_data,rank_data,v359) bad()
'''
    new_dtype = '''  v360:u64 = const() {"value":7}
  v361:bool = compare.eq(v359,v360)
  v362:u64 = const() {"value":8}
  v363:bool = compare.eq(v359,v362)
  v364:bool = bool.or(v361,v363)
  branch v364 noad(s_data,node_data,p_data,rank_data,v359) bad()
block noad(ns:mutbuf,nn:u64,np:u64,nr:u64,nd:u64)
  nf24:u64 = const() {"value":24}
  na24:u64 = int.add.wrap(np,nf24)
  ng:u64 = call(ns,na24) {"function":"getw"}
  nf32:u64 = const() {"value":32}
  na32:u64 = int.add.wrap(np,nf32)
  nq:u64 = call(ns,na32) {"function":"getw"}
  nf40:u64 = const() {"value":40}
  na40:u64 = int.add.wrap(np,nf40)
  nk:u64 = call(ns,na40) {"function":"getw"}
  nab:u64 = bit.or(ng,nq)
  nall:u64 = bit.or(nab,nk)
  nz:u64 = const() {"value":0}
  nclear:bool = compare.eq(nall,nz)
  branch nclear g365(ns,nn,np,nr,nd) bad()
'''
    geo = replace_once(geo, old_dtype, new_dtype)
    old_return = '''  v445:u64 = const() {"value":1}
  ret(v445)
'''
    new_return = '''  metadata:u64 = call(s_g444,node_g444) {"function":"rankn_views_metadata_valid"}
  metadata_one:u64 = const() {"value":1}
  metadata_valid:bool = compare.eq(metadata,metadata_one)
  branch metadata_valid root_select(s_g444,node_g444,p_g444) bad()
block root_select(rs:mutbuf,rn:u64,rp:u64)
  rf:u64 = const() {"value":664}
  ra:u64 = int.add.wrap(rp,rf)
  rflags:u64 = call(rs,ra) {"function":"getw"}
  rz:u64 = const() {"value":0}
  rview:bool = compare.ne(rflags,rz)
  branch rview root_noad(rs,rn) good()
block root_noad(bs:mutbuf,bn:u64)
  base:u64 = call(bs,bn) {"function":"to_view_base_node"}
  bz:u64 = const() {"value":0}
  base_live:bool = compare.ne(base,bz)
  branch base_live root_fields(bs,base) bad()
block root_fields(fs:mutbuf,fn:u64)
  fp:u64 = call(fs,fn) {"function":"dptr"}
  f24:u64 = const() {"value":24}
  a24:u64 = int.add.wrap(fp,f24)
  fg:u64 = call(fs,a24) {"function":"getw"}
  f32:u64 = const() {"value":32}
  a32:u64 = int.add.wrap(fp,f32)
  fq:u64 = call(fs,a32) {"function":"getw"}
  f40:u64 = const() {"value":40}
  a40:u64 = int.add.wrap(fp,f40)
  fk:u64 = call(fs,a40) {"function":"getw"}
  fab:u64 = bit.or(fg,fq)
  fall:u64 = bit.or(fab,fk)
  fz:u64 = const() {"value":0}
  fclear:bool = compare.eq(fall,fz)
  branch fclear good() bad()
block good()
  v445:u64 = const() {"value":1}
  ret(v445)
'''
    geo = replace_once(geo, old_return, new_return)
    modified = {}
    # All existing descriptor validators and their exact branches remain the
    # fallback for non-selected nodes; the new result includes full geometry.
    old = fs['rankn_descriptor_valid']
    prefix = '''block complex_view_start(cs:mutbuf,cn:u64)
  cv:u64 = call(cs,cn) {"function":"complex_same_dtype_view_state_v1"}
  co:u64 = const() {"value":1}
  cok:bool = compare.eq(cv,co)
  branch cok complex_view_done(cv) start(cs,cn)
block complex_view_done(cr:u64)
  ret(cr)
'''
    new = old.replace(' entry(start)\n', ' entry(complex_view_start)\n', 1)
    pos = new.index('block start(')
    modified['rankn_descriptor_valid'] = new[:pos] + prefix + new[pos:]
    old = fs['rankn_views_admit']
    prefix = '''block complex_view_start(cs:mutbuf,cn:u64)
  cv:u64 = call(cs,cn) {"function":"complex_same_dtype_view_state_v1"}
  co:u64 = const() {"value":1}
  cok:bool = compare.eq(cv,co)
  branch cok yes() start(cs,cn)
'''
    new = old.replace(' entry(start)\n', ' entry(complex_view_start)\n', 1)
    pos = new.index('block start(')
    modified['rankn_views_admit'] = new[:pos] + prefix + new[pos:]
    # Only the two view opcodes may bypass this existing complex refusal,
    # and only for an already resolved live no-AD same-dtype view/root.
    old = fs['complex_command_refusal_v1']
    old_branch = '  branch v131 reject(dtype_o,dtype_s,dtype_at,dtype_op) next(dtype_r,dtype_o,dtype_s,dtype_rec,dtype_at,dtype_op,dtype_mask,dtype_position)\n'
    new_branch = '''  branch v131 view_opcode(dtype_r,dtype_o,dtype_s,dtype_rec,dtype_at,dtype_op,dtype_mask,dtype_position,dtype_node) next(dtype_r,dtype_o,dtype_s,dtype_rec,dtype_at,dtype_op,dtype_mask,dtype_position)
block view_opcode(vr:readbuf,vo:mutbuf,vs:mutbuf,vc:u64,va:u64,vop:u64,vm:u64,vp:u64,vn:u64)
  cv111:u64 = const() {"value":111}
  cv159:u64 = const() {"value":159}
  cvs:bool = compare.eq(vop,cv111)
  cvp:bool = compare.eq(vop,cv159)
  cvsel:bool = bool.or(cvs,cvp)
  branch cvsel view_source(vr,vo,vs,vc,va,vop,vm,vp,vn) reject(vo,vs,va,vop)
block view_source(wr:readbuf,wo:mutbuf,ws:mutbuf,wc:u64,wa:u64,wop:u64,wm:u64,wp:u64,wn:u64)
  wv:u64 = call(ws,wn) {"function":"complex_same_dtype_view_state_v1"}
  wone:u64 = const() {"value":1}
  wok:bool = compare.eq(wv,wone)
  branch wok next(wr,wo,ws,wc,wa,wop,wm,wp) reject(wo,ws,wa,wop)
'''
    modified['complex_command_refusal_v1'] = replace_once(old, old_branch, new_branch)
    # The existing constructor already uses element-width address arithmetic.
    # Its empty-aware wrapper is also needed for complex zero-numel aliases.
    old = fs['to_strided_view']
    before = '  branch empty_capable_float f64_constructor(v120,v121,v122,v123,v124,v125,v126) guarded_constructor(v120,v121,v122,v123,v124,v125,v126)\n'
    after = '''  public_c64:u64 = const() {"value":7}
  public_c128:u64 = const() {"value":8}
  direct_c64:bool = compare.eq(constructor_dtype,public_c64)
  direct_c128:bool = compare.eq(constructor_dtype,public_c128)
  direct_complex:bool = bool.or(direct_c64,direct_c128)
  empty_capable_dtype:bool = bool.or(empty_capable_float,direct_complex)
  branch empty_capable_dtype f64_constructor(v120,v121,v122,v123,v124,v125,v126) guarded_constructor(v120,v121,v122,v123,v124,v125,v126)
'''
    modified['to_strided_view'] = replace_once(old, before, after)
    # The HIA entry parameters bind the function header by name, not only
    # by type. Preserve every fallback block while naming the new entry's
    # two formal arguments consistently in the complete function header.
    for name in ('rankn_descriptor_valid', 'rankn_views_admit'):
        header, rest = modified[name].split('\n', 1)
        l = header.index('('); r = header.index(')', l)
        modified[name] = header[:l + 1] + 'cs:mutbuf,cn:u64' + header[r:] + '\n' + rest
    return fs, modified, {HELPER: geo}, {'geometry_source': pin(old_geo.encode()),
        'removed_extended_blocks': removed_extended, 'dtype_before': old_dtype,
        'dtype_after': new_dtype, 'return_before': old_return, 'return_after': new_return}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--runtime', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    fs, changed, added, derivation = generate(a.runtime.read_bytes())
    for kind, values in [('before', {n: fs[n] for n in changed}), ('after', changed), ('added', added)]:
        d = a.output / kind; d.mkdir()
        for n, s in values.items(): (d / (n + '.hepta')).write_text(s)
    (a.output / 'helper-derivation.json').write_text(json.dumps(derivation, indent=2, sort_keys=True) + '\n')
    report = {'schema': 'heptatorch.complex-same-dtype-view.delta.v1',
              'baseline': RUNTIME, 'modified': {n: {'before': pin(fs[n].encode()), 'after': pin(s.encode())} for n,s in changed.items()},
              'added': {n: pin(s.encode()) for n,s in added.items()},
              'compiler_executed': False, 'native_executed': False}
    (a.output / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
