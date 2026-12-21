"""Prepare whole-function reduction-worklist changes on frozen 0bbd.

The ordinary scalar reduction validator and VJP remain the existing HIA bodies.
This change connects them to the bounded graph collector and explicit worklist.
"""
import argparse
import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path
import types

BASIS = '0bbd358364a455984d73e8300c478c696668fd368a6cc52eabf7ec93ce9d10fe'
BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())


def append_blocks(body, blocks):
    i = body.rindex('\nend\n')
    return body[:i] + '\n' + blocks.strip() + body[i:]


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--basis', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    runtime_path = a.basis / 'tools/current_runtime/source/runtime.hepta'
    before_stat = runtime_path.stat()
    runtime = runtime_path.read_bytes()
    assert sha(runtime) == BASIS
    builder = a.basis / 'tools/current_runtime/build.py'
    raw = builder.read_bytes(); assert sha(raw) == BUILDER
    B = types.ModuleType('frozen_builder_for_delta'); B.__file__ = str(builder)
    exec(compile(raw, str(builder), 'exec'), B.__dict__)
    old = B.parse_source(runtime)['definitions']
    modified = {}

    name = 'f64dag_operand_header_v1'
    text = old[name].decode()
    needle = '  dagv27:bool = bool.and(dagv24,dagv26)\n'
    assert text.count(needle) == 1
    text = text.replace(needle, '''  reduction_sum:u64 = const() {"value":7}
  reduction_mean:u64 = const() {"value":8}
  reduction_is_sum:bool = compare.eq(dagv15,reduction_sum)
  reduction_is_mean:bool = compare.eq(dagv15,reduction_mean)
  reduction_selected:bool = bool.or(reduction_is_sum,reduction_is_mean)
  operation_selected:bool = bool.or(dagv24,reduction_selected)
  dagv27:bool = bool.and(operation_selected,dagv26)
''')
    modified[name] = text.encode()

    name = 'f64dag_local_valid_v1'
    text = old[name].decode()
    needle = '  branch v3 fields(start_s,start_node) no()\n'
    assert text.count(needle) == 1
    text = text.replace(needle, '  branch v3 reduction_kind(start_s,start_node) no()\n')
    text = append_blocks(text, '''
block reduction_kind(rks:mutbuf,rkn:u64)
  rkp:u64 = call(rks,rkn) {"function":"dptr"}
  rkoff:u64 = const() {"value":40}
  rka:u64 = int.add.wrap(rkp,rkoff)
  rkk:u64 = call(rks,rka) {"function":"getw"}
  rksum:u64 = const() {"value":7}
  rkmean:u64 = const() {"value":8}
  rk_is_sum:bool = compare.eq(rkk,rksum)
  rk_is_mean:bool = compare.eq(rkk,rkmean)
  rk_scalar:bool = bool.or(rk_is_sum,rk_is_mean)
  branch rk_scalar reduction_local(rks,rkn,rkk) fields(rks,rkn)
block reduction_local(rls:mutbuf,rln:u64,rlk:u64)
  rdv_local_parent:u64 = call(rls,rln) {"function":"f64scalarview_local_v1"}
  rlz:u64 = const() {"value":0}
  rlok:bool = compare.ne(rdv_local_parent,rlz)
  branch rlok reduction_parent(rls,rlk,rdv_local_parent) no()
block reduction_parent(rps:mutbuf,rpk:u64,rpn:u64)
  rph:u64 = call(rps,rpn) {"function":"f64dag_operand_header_v1"}
  rpo:u64 = const() {"value":1}
  rpheader:bool = compare.eq(rph,rpo)
  rpp:u64 = call(rps,rpn) {"function":"dptr"}
  rpco:u64 = const() {"value":8}
  rpca:u64 = int.add.wrap(rpp,rpco)
  rpc:u64 = call(rps,rpca) {"function":"getw"}
  rplimit:u64 = const() {"value":256}
  rpsmall:bool = compare.le(rpc,rplimit)
  rpzero:u64 = const() {"value":0}
  rpnonempty:bool = compare.ne(rpc,rpzero)
  rpsum:u64 = const() {"value":7}
  rpis_sum:bool = compare.eq(rpk,rpsum)
  rpcount:bool = bool.or(rpis_sum,rpnonempty)
  rpgeometry:bool = bool.and(rpsmall,rpcount)
  rpadmit:bool = bool.and(rpheader,rpgeometry)
  rpresult:u64 = select(rpadmit,rpo,rpzero)
  ret(rpresult)
''')
    modified[name] = text.encode()

    name = 'f64dag_step_v1'
    text = old[name].decode()
    needle = 'block start(start_s:mutbuf,start_node:u64,start_gradient:u64,start_retain:u64,start_table:u64,start_count:u64)\n'
    assert text.count(needle) == 1
    text = text.replace(needle, needle + '''  rsp:u64 = call(start_s,start_node) {"function":"dptr"}
  rsoff:u64 = const() {"value":40}
  rsa:u64 = int.add.wrap(rsp,rsoff)
  rsk:u64 = call(start_s,rsa) {"function":"getw"}
  rssum:u64 = const() {"value":7}
  rsmean:u64 = const() {"value":8}
  rs_is_sum:bool = compare.eq(rsk,rssum)
  rs_is_mean:bool = compare.eq(rsk,rsmean)
  rs_scalar:bool = bool.or(rs_is_sum,rs_is_mean)
  branch rs_scalar reduction_step(start_s,start_node,start_gradient,start_table,start_count) binary_step(start_s,start_node,start_gradient,start_retain,start_table,start_count)
block binary_step(start_s:mutbuf,start_node:u64,start_gradient:u64,start_retain:u64,start_table:u64,start_count:u64)
''')
    text = append_blocks(text, '''
block reduction_step(rss:mutbuf,rsn:u64,rsg:u64,rst:u64,rsc:u64)
  rsresult:u64 = call(rss,rsn,rsg,rst,rsc) {"function":"f64dag_reduction_step_v1"}
  ret(rsresult)
''')
    split = text.index('block binary_step(')
    entry_prefix = text[:split]
    for old_name in ('start_s', 'start_node', 'start_gradient', 'start_retain', 'start_table', 'start_count'):
        entry_prefix = re.sub(r'\b' + old_name + r'\b', 'dispatch_' + old_name[6:], entry_prefix)
    text = entry_prefix + text[split:]
    modified[name] = text.encode()

    # Keep this entry a binary-root predicate. Scalar-root reduction retains its
    # established outer backward wrapper, rather than accidentally changing all
    # callers of f64binaryad_node_valid when collector node kinds are extended.
    name = 'f64binaryad_node_valid'
    text = old[name].decode()
    needle = '''  dagv11:u64 = const() {"value":1}
  dagv12:u64 = const() {"value":0}
  dagv13:u64 = select(dagv10,dagv11,dagv12)
  ret(dagv13)
'''
    assert text.count(needle) == 1
    text = text.replace(needle, '''  branch dagv10 root_kind(start_s,start_node) no()
block root_kind(rks:mutbuf,rkn:u64)
  rkp:u64 = call(rks,rkn) {"function":"dptr"}
  rkoff:u64 = const() {"value":40}
  rka:u64 = int.add.wrap(rkp,rkoff)
  rkk:u64 = call(rks,rka) {"function":"getw"}
  rkone:u64 = const() {"value":1}
  rkfour:u64 = const() {"value":4}
  rklower:bool = compare.ge(rkk,rkone)
  rkupper:bool = compare.le(rkk,rkfour)
  rkbinary:bool = bool.and(rklower,rkupper)
  rkzero:u64 = const() {"value":0}
  rkresult:u64 = select(rkbinary,rkone,rkzero)
  ret(rkresult)
block no()
  absent:u64 = const() {"value":0}
  ret(absent)
''')
    modified[name] = text.encode()

    helper = '''fn f64dag_reduction_step_v1(s:mutbuf,node:u64,gradient:u64,table:u64,count:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64,gradient:u64,table:u64,count:u64)
  expanded:u64 = call(s,node,gradient) {"function":"f64scalarview_broadcast_v1"}
  zero:u64 = const() {"value":0}
  ready:bool = compare.ne(expanded,zero)
  branch ready retain(s,node,gradient,expanded,table,count) no()
block retain(rs:mutbuf,rn:u64,rg:u64,re:u64,rt:u64,rc:u64)
  retained:u64 = call(rs,rn,rg) {"function":"f64binaryad_retain"}
  one:u64 = const() {"value":1}
  okay:bool = compare.eq(retained,one)
  branch okay route(rs,rn,re,rt,rc) no()
block route(ts:mutbuf,tn:u64,te:u64,tt:u64,tc:u64)
  pointer:u64 = call(ts,tn) {"function":"dptr"}
  parent_offset:u64 = const() {"value":48}
  parent_address:u64 = int.add.wrap(pointer,parent_offset)
  parent:u64 = call(ts,parent_address) {"function":"getw"}
  routed:u64 = call(ts,tt,tc,parent,te) {"function":"f64dag_route_v1"}
  ret(routed)
block no()
  absent:u64 = const() {"value":0}
  ret(absent)
end

'''.encode()
    helper = helper.rstrip(b'\n') + b'\n'
    request = {'name': 'scalar-reductions-v1', 'basis_runtime_sha256': BASIS,
               'modified': {}, 'added': {}, 'moves': []}
    for name, body in modified.items():
        path = a.output / 'modified' / (name + '.hepta'); put(path, body)
        put(a.output / 'before' / (name + '.hepta'), old[name])
        request['modified'][name] = {'path': str(path), 'sha256': sha(body), 'before_sha256': sha(old[name])}
    for symbol, body in {**modified, 'f64dag_reduction_step_v1': helper}.items():
        emitted = body.decode()
        definitions = re.findall(r'^  ([A-Za-z_][A-Za-z_0-9]*):[^\n=]+ = ', emitted, re.M)
        parameters = []
        for block in re.finditer(r'^block [^(]+\(([^\n]*)\)', emitted, re.M):
            parameters += re.findall(r'([A-Za-z_][A-Za-z_0-9]*):', block[1])
        duplicates = {key: count for key, count in Counter(definitions + parameters).items() if count > 1}
        assert not duplicates, (symbol, duplicates)
    path = a.output / 'added/f64dag_reduction_step_v1.hepta'; put(path, helper)
    request['added']['f64dag_reduction_step_v1'] = {'path': str(path), 'sha256': sha(helper), 'unit': 'scan3920v1_18'}
    put(a.output / 'request.json', (json.dumps(request, indent=2, sort_keys=True) + '\n').encode())
    assert runtime_path.stat() == before_stat and runtime_path.read_bytes() == runtime
    print(json.dumps({'status': 'PREPARED_WHOLE_DELTA', 'modified': list(modified), 'added': list(request['added']),
                      'basis_sha256': BASIS, 'basis_physically_unchanged': True}), flush=True)


if __name__ == '__main__':
    main()
