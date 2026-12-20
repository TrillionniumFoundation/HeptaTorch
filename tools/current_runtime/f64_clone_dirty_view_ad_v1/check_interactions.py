"""Frozen native interactions between late dirty leaf views and tracked clone views."""
from pathlib import Path
import argparse, hashlib, importlib.util, itertools, json, struct, sys, traceback

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def need(condition, message):
    if not condition:
        raise AssertionError(message)

def save(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write('\n')

def packed(values):
    return struct.pack('<' + str(len(values)) + 'd', *values)

def cases():
    rows = []
    for route in ('subset111', 'transpose159'):
        for operation, modes in [('add', ('weighted', 'retained', 'repeat')),
                                 ('mul', ('weighted', 'retained', 'stale', 'rollback', 'freed'))]:
            for dirty_left in (True, False):
                for mode in modes:
                    rows.append(dict(name='%s_%s_dirty_%s_%s' % (route, operation, 'left' if dirty_left else 'right', mode),
                                     route=route, operation=operation, dirty_left=dirty_left, mode=mode,
                                     clone_depth=1 if dirty_left else 2))
    for dirty_left in (True, False):
        for mode in ('weighted', 'retained', 'stale', 'rollback', 'freed'):
            rows.append(dict(name='matmul_dirty_%s_%s' % ('left' if dirty_left else 'right', mode),
                             route='matrix_pair', operation='matmul', dirty_left=dirty_left,
                             mode=mode, clone_depth=1 if dirty_left else 2))
    need(len(rows) == 42, 'frozen interaction population')
    return rows

def geometry(spec, dirty):
    if spec['operation'] == 'matmul':
        transpose = spec['dirty_left'] if dirty else not spec['dirty_left']
        return ((3, 2), (1, 3), 0, 'transpose159') if transpose else ((2, 3), (3, 1), 0, 'identity111')
    if spec['route'] == 'transpose159':
        return (3, 2), (1, 3), 0, 'transpose159'
    return (2, 2), (3, 1), 1, 'subset111'

def addresses(shape, strides, offset, route):
    return [offset + sum(i*s for i,s in zip(coordinate, strides))
            for coordinate in itertools.product(*(range(d) for d in shape))]

def expected(spec):
    dg, cg = geometry(spec, True), geometry(spec, False)
    dm, cm = addresses(*dg), addresses(*cg)
    dv, cv = [8.] * len(dm), [float(i+1) for i in cm]
    if spec['operation'] == 'matmul':
        left, right = (dv, cv) if spec['dirty_left'] else (cv, dv)
        ls, rs = (dg[0], cg[0]) if spec['dirty_left'] else (cg[0], dg[0])
        need(ls[1] == rs[0], 'independent contraction dimensions')
        out, weights = [], []
        gl, gr = [0.] * len(left), [0.] * len(right)
        for i in range(ls[0]):
            for j in range(rs[1]):
                weight, value = float(len(out)+1), 0.
                for k in range(ls[1]):
                    li, ri = i*ls[1]+k, k*rs[1]+j
                    value += left[li]*right[ri]
                    gl[li] += weight*right[ri]
                    gr[ri] += weight*left[li]
                out.append(value)
                weights.append(weight)
        gd, gc = (gl, gr) if spec['dirty_left'] else (gr, gl)
        shape = (ls[0], rs[1])
    else:
        shape = dg[0]
        need(shape == cg[0], 'independent pointwise shapes')
        weights = [float(i+1) for i in range(len(dm))]
        if spec['operation'] == 'add':
            out = [a+b for a,b in zip(dv, cv)]
            gd, gc = weights[:], weights[:]
        else:
            out = [a*b for a,b in zip(dv, cv)]
            gd = [w*v for w,v in zip(weights, cv)]
            gc = [w*v for w,v in zip(weights, dv)]
    rd, rc = [0.]*6, [0.]*6
    for index, value in zip(dm, gd):
        rd[index] += value
    for index, value in zip(cm, gc):
        rc[index] += value
    return dict(dirty_geometry=dg, clone_geometry=cg, dirty_addresses=dm, clone_addresses=cm,
                output_shape=shape, output=out, weights=weights, dirty_view_gradient=gd,
                clone_view_gradient=gc, dirty_root_contribution=rd, clone_root_contribution=rc)

def view(root, spec):
    shape, strides, offset, route = spec
    return root.transpose(0, 1) if route == 'transpose159' else root.as_strided(shape, strides, offset)

def execute(session, spec, oracle, row):
    dirty_root = session.from_bytes(packed([2.,3.,4.,5.,6.,7.]), (2,3), dtype=ht.float64)
    dirty_view = view(dirty_root, oracle['dirty_geometry'])
    need(not dirty_root.requires_grad and not dirty_view.requires_grad, 'dirty view predates its leaf gradient flag')
    version = dirty_root.metadata().version
    C.fill(dirty_root, 8.)
    need(dirty_root.metadata().version == version+1, 'real shared Version changed before enable')
    dirty_root.requires_grad_(True)
    clone_root = session.from_bytes(packed([1.,2.,3.,4.,5.,6.]), (2,3), dtype=ht.float64, requires_grad=True)
    chain, clone = [], clone_root
    for _ in range(spec['clone_depth']):
        previous = clone
        clone = clone.clone()
        need(clone.requires_grad and not clone.is_leaf, 'each clone has an actual nonleaf edge')
        need(clone.metadata().storage_id != previous.metadata().storage_id and
             clone.metadata().version_id != previous.metadata().version_id, 'clones own independent Storage and Version')
        chain.append(clone)
    clone_view = view(clone, oracle['clone_geometry'])
    need(clone_view.requires_grad and not clone_view.is_leaf, 'ordinary tracked clone view remains nonleaf')
    dirty_root.grad = session.full((2,3), 11., dtype=ht.float64)
    clone_root.grad = session.full((2,3), 13., dtype=ht.float64)
    dirty_bound, clone_bound = dirty_root.grad, clone_root.grad
    row['last_completed_stage'] = 'inputs_prepared_without_enabled_dirty_view_query'
    left, right = (dirty_view, clone_view) if spec['dirty_left'] else (clone_view, dirty_view)
    result = left+right if spec['operation'] == 'add' else left*right if spec['operation'] == 'mul' else left@right
    row['last_completed_stage'] = 'native_mixed_consumer_completed'
    need(dirty_view.requires_grad and not dirty_view.is_leaf, 'consumer rebases the dirty leaf view')
    need(tuple(result.shape) == tuple(oracle['output_shape']) and result.to_bytes() == packed(oracle['output']),
         'native mixed forward output equals independent coordinate contraction')
    need(dirty_root.metadata().storage_id == dirty_view.metadata().storage_id and
         dirty_root.metadata().version_id == dirty_view.metadata().version_id, 'dirty view retains its real alias')
    need(clone.metadata().storage_id == clone_view.metadata().storage_id and
         clone.metadata().version_id == clone_view.metadata().version_id, 'clone view retains its real alias')
    retained = spec['mode'] == 'retained'
    if retained:
        for tensor in [dirty_view, clone_view, result] + chain:
            tensor.retain_grad()
    seed = session.from_bytes(packed(oracle['weights']), oracle['output_shape'], dtype=ht.float64)
    watch = dict(dirty_root=dirty_root, clone_root=clone_root, dirty_view=dirty_view,
                 clone_view=clone_view, result=result, seed=seed,
                 dirty_gradient=dirty_bound, clone_gradient=clone_bound)
    watch.update({'clone'+str(i):tensor for i,tensor in enumerate(chain)})
    if spec['mode'] == 'stale':
        C.fill(clone, 9.)
        before = C.snapshots(watch)
        C.refuses(6, lambda:result.backward(seed))
        need(C.snapshots(watch) == before and dirty_root.grad is dirty_bound and clone_root.grad is clone_bound,
             'mixed Saved refusal preserves both roots and all visible aliases')
        return dict(disposition='saved_refusal', status=6, observed=before)
    if spec['mode'] == 'rollback':
        before = C.snapshots(watch)
        C.refuses(6, lambda:session.native.request([C.fill_command(clone,9.), (57,result._handle,seed._handle,0)]))
        need(C.snapshots(watch) == before and dirty_root.grad is dirty_bound and clone_root.grad is clone_bound,
             'mixed mutation and Saved failure roll back the entire frame')
    result.backward(seed, retain_graph=retained)
    def check(factor):
        need(dirty_root.grad.to_bytes() == packed([11.+factor*x for x in oracle['dirty_root_contribution']]),
             'dirty root gradient equals the independently scattered Jacobian')
        need(clone_root.grad.to_bytes() == packed([13.+factor*x for x in oracle['clone_root_contribution']]),
             'clone root gradient crosses each clone edge exactly once')
        if retained:
            need(dirty_view.grad.to_bytes() == packed([factor*x for x in oracle['dirty_view_gradient']]), 'retained dirty-view coordinates')
            need(clone_view.grad.to_bytes() == packed([factor*x for x in oracle['clone_view_gradient']]), 'retained clone-view coordinates')
            need(result.grad.to_bytes() == packed([factor*x for x in oracle['weights']]), 'retained output seed')
            for tensor in chain:
                need(tensor.grad.to_bytes() == packed([factor*x for x in oracle['clone_root_contribution']]),
                     'each retained clone uses its owning dense coordinates')
        else:
            need(all(tensor.grad is None for tensor in chain), 'ordinary clone gradients remain unretained')
    check(1)
    if retained or spec['mode'] == 'repeat':
        result.backward(seed, retain_graph=retained)
        check(2)
    if spec['mode'] == 'freed':
        before = C.snapshots(watch)
        C.refuses(5, lambda:result.backward(seed))
        need(C.snapshots(watch) == before, 'mixed freed graph retry is atomic')
    row['last_completed_stage'] = 'coordinate_vjp_and_lifecycle_checked'
    return dict(disposition='supported_exact', observed=C.snapshots(watch))

def main():
    global ht, C
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('repository','binary','runtime-source','output'):
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    a = parser.parse_args()
    native = pin(a.binary.read_bytes())
    need(native['sha256'] == a.sha256, 'complete native identity')
    sys.path.insert(0, str(a.repository/'bindings/python'))
    import heptatorch as ht
    helper = a.repository/'tests/f64_detach_leaf_v1/check_versions.py'
    C = importlib.util.module_from_spec(importlib.util.spec_from_file_location('frozen_helpers', helper))
    exec(compile(helper.read_bytes(), str(helper), 'exec'), C.__dict__)
    paths = [Path(__file__).resolve(), helper, a.runtime_source]
    paths.extend(Path(module.__file__).resolve() for module in (ht,ht.optim,ht.nn,ht._tensor,ht._native,ht._tensor._rankn))
    sources = {str(path):pin(path.read_bytes()) for path in paths}
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output/'executed-sources').mkdir()
    for i,path in enumerate(paths):
        if path != a.runtime_source:
            (a.output/'executed-sources'/(str(i)+'-'+path.name)).write_bytes(path.read_bytes())
    matrix = [dict(spec=spec, expected=expected(spec)) for spec in cases()]
    save(a.output/'frozen-expected-matrix.json', matrix)
    rows = []
    for item in matrix:
        spec = item['spec']
        row = dict(case=spec['name'], status='FAIL', last_completed_stage='not_started', spec=spec)
        try:
            with ht.TensorSession(a.binary, expected_sha256=a.sha256, trace_directory=a.output/spec['name'], timeout=120) as session:
                row['observed'] = execute(session, spec, item['expected'], row)
                need(session.audit(), 'complete native object audit')
            row['status'] = 'PASS'
        except BaseException:
            row['error'] = traceback.format_exc()
        try:
            row['frames'] = C.check_trace(a.output/spec['name'], native)
        except BaseException:
            row['trace_error'] = traceback.format_exc()
            row['status'] = 'FAIL'
        save(a.output/(spec['name']+'.json'), row)
        rows.append(row)
        print(json.dumps({k:row[k] for k in ('case','status','last_completed_stage')}, sort_keys=True), flush=True)
    unchanged = pin(a.binary.read_bytes()) == native and all(pin(Path(name).read_bytes()) == identity for name,identity in sources.items())
    report = dict(schema='heptatorch.clone-dirty-view.interactions42.v1',
                  status='PASS' if unchanged and all(row['status']=='PASS' for row in rows) else 'FAIL',
                  passed=sum(row['status']=='PASS' for row in rows), total=len(rows),
                  cases=[{k:v for k,v in row.items() if k!='observed'} for row in rows],
                  native=native, sources=sources, all_inputs_unchanged=unchanged,
                  host_tensor_arithmetic_fallback=False, torch_or_numpy_executed=False,
                  dirty_parent_scope='dense owning tracked leaf only',
                  ordinary_clone_view_depths=[1,2], full_pytorch_rewrite_complete=False)
    save(a.output/'report.json', report)
    print(json.dumps({k:report[k] for k in ('status','passed','total')}, sort_keys=True), flush=True)
    return 0 if report['status']=='PASS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
