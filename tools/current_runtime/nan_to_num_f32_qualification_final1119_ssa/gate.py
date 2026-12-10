#!/usr/bin/env python3
"""NanToNum observations and native predicates, separable for complete pure replay."""
import math
import struct

SELECTOR = 65557
GRAPH = 78
MASK = (1 << 64) - 1


def counter():
    return dict(words=0, finite=0, NaN_classification=0, infinity=0, zero_sign=0,
                max_absolute_error=0.0, max_relative_error=0.0)


def audit(state, native, label):
    state['project'].need(native.run([(53,)])[0]['value'] == 1,
                          'complete live Owner/Storage/Version/descriptor audit: ' + label)


def command(handle, spec=None):
    spec = {} if spec is None else spec
    return (3, SELECTOR, handle, spec.get('nan_u64', 0), spec.get('posinf_u64', 0),
            spec.get('neginf_u64', 0), spec.get('present', 0), spec.get('reserved', 0))


def reference(torch, value, spec=None):
    spec = {} if spec is None else spec
    kwargs = {}
    for bit, name in enumerate(('nan', 'posinf', 'neginf')):
        if spec.get('present', 0) & (1 << bit):
            kwargs[name] = struct.unpack('<d', struct.pack('<Q', spec[name + '_u64']))[0]
    return torch.nan_to_num(value, **kwargs)


def observe(torch, strict, spec):
    root = strict.tensor(torch, bytes.fromhex(spec['root_hex'])).reshape(spec['root_shape']).clone()
    root.requires_grad_(bool(spec['requires_grad'] and spec['leaf_mode'] != 'view'))
    view = root if spec['leaf_mode'] == 'root' else torch.as_strided(
        root, spec['shape'], spec['input_strides'], spec['input_offset'])
    if spec['leaf_mode'] == 'view':
        view.requires_grad_(bool(spec['requires_grad']))
    seed_root = strict.tensor(torch, bytes.fromhex(spec['seed_root_hex']))
    seed = torch.as_strided(seed_root, spec['output_shape'], spec['seed_strides'], spec['seed_offset'])
    output = reference(torch, view, spec)
    result = dict(index=spec['index'], direct_leaf=bool(spec['direct_leaf']),
                  root=strict.snapshot(root), input=strict.snapshot(view),
                  seed_root=strict.snapshot(seed_root), seed=strict.snapshot(seed),
                  output=strict.snapshot(output))
    if spec['direct_leaf'] and not view.is_leaf:
        raise AssertionError('the reference input is an actual direct leaf')
    if spec['requires_grad']:
        contribution, = torch.autograd.grad(output, view, seed, retain_graph=True)
        view.retain_grad()
        output.backward(seed)
        result.update(contribution=strict.snapshot(contribution),
                      root_gradient=None if root.grad is None else strict.snapshot(root.grad),
                      retained_gradient=strict.snapshot(view.grad))
        if spec['leaf_mode'] == 'view' and root.grad is not None:
            raise AssertionError('the no-grad physical base is not an autograd parent of its new leaf')
    if strict.logical_raw(root).hex() != spec['root_hex'] or root._version != 0 or view._version != 0:
        raise AssertionError('actual Torch source bytes and shared Version remain unchanged')
    if strict.logical_raw(seed_root).hex() != spec['seed_root_hex'] or seed._version != 0:
        raise AssertionError('actual Torch complete seed bytes and Version remain unchanged')
    return result


def execute(state, native, spec, expected, counters):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    wire, prod, life, memory, old = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory', 'old'))
    baseline = life.counts(native.owner(), memory)
    start = native.frames + 1
    native.phase = 'nan_to_num-%04d-create' % spec['index']
    raw = bytes.fromhex(spec['root_hex'])
    root = prod.create(wire, native, 0, spec['root_shape'], raw,
                       int(spec['requires_grad'] and spec['leaf_mode'] != 'view'))
    view = root if spec['leaf_mode'] == 'root' else native.run([old.view_packet(
        wire, root, spec['shape'], spec['input_strides'], spec['input_offset'])])[0]['value']
    if spec['leaf_mode'] == 'view' and spec['requires_grad']:
        project.need(native.run([(90, view, 1)])[0]['value'] == view,
                     'public requires_grad_ creates the real strided leaf')
    root_meta = strict.check_tensor(ctx, native, root, expected['root'])
    view_meta = strict.check_tensor(ctx, native, view, expected['input'])
    if spec['requires_grad']:
        project.need(native.run([(93, view)])[0]['value'] == 1, 'retain actual NanToNum input gradient')
    audit(state, native, 'input and leaf construction')
    native.phase = 'nan_to_num-%04d-forward' % spec['index']
    output = native.run([command(view, spec)])[0]['value']
    actual = dict(index=spec['index'], direct_leaf=bool(spec['direct_leaf']),
                  output=check_result(state, native, output, expected['output'],
                                      'forward-preserved-shape', counters, (root_meta, view_meta)))
    project.need(actual['output']['graph_operation'] == (GRAPH if spec['requires_grad'] else 0),
                 'real NanToNum graph operation and no-grad boundary')
    if spec['requires_grad']:
        parents = actual['output']['graph_parents']
        project.need(parents[0] != 0 and parents[1] == 0,
                     'one actual saved-input NanToNum parent, its complete saved input')
    audit(state, native, 'forward output and saved input')
    releases = [output, view, root]
    if spec['requires_grad']:
        seed_raw = bytes.fromhex(spec['seed_root_hex'])
        seed_root = prod.create(wire, native, 0, (len(seed_raw) // 4,), seed_raw, 0)
        seed = native.run([old.view_packet(wire, seed_root, spec['output_shape'],
                          spec['seed_strides'], spec['seed_offset'])])[0]['value']
        seed_meta = strict.check_tensor(ctx, native, seed, expected['seed'])
        strict.check_tensor(ctx, native, seed_root, expected['seed_root'])
        native.phase = 'nan_to_num-%04d-backward' % spec['index']
        project.need(native.run([(29, output, seed)])[0]['value'] == 1, 'actual NanToNum seeded backward')
        audit(state, native, 'masked cotangent after backward')
        if expected['root_gradient'] is not None:
            gradient = native.run([(11, root)])[0]
            project.need(gradient['value'] == len(raw) // 4, 'complete root gradient with physical gaps')
            compare(gradient['payload'], bytes.fromhex(expected['root_gradient']['logical_hex']),
                    'root-gradient-both-halves', counters)
            root_gradient = native.run([(91, root)])[0]['value']
            actual['root_gradient'] = check_result(state, native, root_gradient,
                expected['root_gradient'], 'root-gradient-metadata', counters, (root_meta, seed_meta))
            actual['root_gradient_hex'] = gradient['payload'].hex()
            releases.append(root_gradient)
        else:
            project.need(native.run([(91, root)])[0]['value'] == 0,
                         'strided leaf does not create a gradient on its no-grad physical base')
            actual['root_gradient'] = None
        retained = native.run([(91, view)])[0]['value']
        actual['retained_gradient'] = check_result(state, native, retained,
            expected['retained_gradient'], 'retained-isfinite-mask-gradient', counters, (view_meta, seed_meta))
        compare(bytes.fromhex(actual['retained_gradient']['logical_hex']),
                bytes.fromhex(expected['contribution']['logical_hex']),
                'independent-autograd-grad-isfinite-mask-values', counters)
        strict.check_tensor(ctx, native, seed, expected['seed'])
        strict.check_tensor(ctx, native, seed_root, expected['seed_root'])
        releases += [retained, seed, seed_root]
    strict.check_tensor(ctx, native, view, expected['input'])
    project.need(prod.meta(wire, native, root) == root_meta
                 and prod.physical(native, memory, root, root_meta)[0] == raw,
                 'all original physical source bytes and public metadata remain unchanged')
    audit(state, native, 'all published gradients and unchanged source descriptors')
    native.phase = 'nan_to_num-%04d-release' % spec['index']
    strict.release(native, *dict.fromkeys(releases))
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    audit(state, native, 'complete case release')
    actual.update(first_frame=start, last_frame=native.frames, terminal_counts=terminal)
    return actual


def observe_rejections(torch, strict, specifications):
    rows = []
    for spec in specifications:
        if spec['dtype']:
            rows.append(dict(spec=spec, explicit_bounded_F32_scope=True))
        else:
            value = strict.tensor(torch, bytes.fromhex(spec['root_hex'])).reshape(spec['shape'])
            rows.append(dict(spec=spec, wire_contract_refusal=True, input=strict.snapshot(value)))
    return rows


def execute_rejections(state, native, expected, specifications):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    wire, prod, life, memory = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory'))
    project.need([r['spec'] for r in expected] == specifications, 'all frozen rejection inputs')
    results = []
    for row in expected:
        spec = row['spec']
        start = native.frames + 1
        baseline = life.counts(native.owner(), memory)
        native.phase = 'nan_to_num-rejection-%02d' % spec['index']
        value, releases = create_refusal_input(state, native, spec['dtype'], spec['shape'], bytes.fromhex(spec['root_hex']))
        before = native.owner()
        native.error([command(value, spec)], spec['expected_status'])
        project.need(native.owner() == before, 'rejection restores every raw Owner byte')
        if spec['dtype'] == 0:
            strict.check_tensor(ctx, native, value, row['input'])
        audit(state, native, 'shape/dim/dtype rejection')
        strict.release(native, *releases)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        results.append(dict(index=spec['index'], status=spec['expected_status'],
                            first_frame=start, last_frame=native.frames, terminal_counts=terminal))
    return results


def compare(raw, expected, label, counters):
    if len(raw) != len(expected) or len(raw) % 4:
        raise AssertionError((label, "complete F32 word count", len(raw), len(expected)))
    for index in range(0, len(raw), 4):
        a_bits = struct.unpack_from("<I", raw, index)[0]
        b_bits = struct.unpack_from("<I", expected, index)[0]
        actual = struct.unpack_from("<f", raw, index)[0]
        wanted = struct.unpack_from("<f", expected, index)[0]
        counters["words"] += 1
        if math.isnan(actual) or math.isnan(wanted):
            if not (math.isnan(actual) and math.isnan(wanted)):
                raise AssertionError((label,index//4,"NaN classification",hex(a_bits),hex(b_bits)))
            counters["NaN_classification"] += 1
        elif math.isinf(actual) or math.isinf(wanted):
            if actual != wanted:
                raise AssertionError((label,index//4,"infinity sign/classification",hex(a_bits),hex(b_bits)))
            counters["infinity"] += 1
        elif actual == 0.0 or wanted == 0.0:
            if a_bits != b_bits:
                raise AssertionError((label,index//4,"zero sign",hex(a_bits),hex(b_bits)))
            counters["zero_sign"] += 1
        else:
            difference = abs(actual-wanted)
            limit = 2e-7 + 2e-6 * abs(wanted)
            if difference > limit:
                raise AssertionError((label,index//4,"frozen finite tolerance",hex(a_bits),hex(b_bits),
                                      difference,limit))
            counters["finite"] += 1
            counters["max_absolute_error"] = max(counters["max_absolute_error"],difference)
            if wanted:
                counters["max_relative_error"] = max(counters["max_relative_error"],difference/abs(wanted))


def check_result(state, native, handle, expected, label, counters, fresh_from=()):
    ctx, project = state["ctx"], state["project"]
    meta = ctx["prod"].meta(ctx["wire"], native, handle)
    rank = len(expected["shape"])
    project.need(meta["rank"] == rank and meta["numel"] == expected["numel"]
        and meta["shape"][:rank] == expected["shape"] and meta["strides"][:rank] == expected["strides"]
        and all(meta[key] == expected[key] for key in
                ("storage_offset","storage_bytes","version","requires_grad")),
        "complete dtype/shape/stride/offset/storage/version/gradient metadata: " + label)
    physical, node = ctx["prod"].physical(native, ctx["Memory"], handle, meta)
    project.need(node[72] == 0, "actual F32 result descriptor")
    logical = native.run([(98,handle,0,expected["numel"])])[0]
    project.need(logical["value"] == expected["numel"], "complete actual result length")
    compare(physical,bytes.fromhex(expected["physical_hex"]),label+"-physical",counters)
    compare(logical["payload"],bytes.fromhex(expected["logical_hex"]),label+"-logical",counters)
    for old in fresh_from:
        project.need(meta["storage_id"] != old["storage_id"] and meta["version_id"] != old["version_id"],
                     "fresh independent native Storage and Version")
    return dict(metadata=meta,physical_hex=physical.hex(),logical_hex=logical["payload"].hex(),
                graph_operation=node[5], graph_parents=list(node[6:8]))


def create_refusal_input(state, native, dtype, shape, raw):
    """Use the actual public factory or the canonical private scalar114/107 path."""
    ctx, need = state['ctx'], state['project'].need
    wire, prod, memory = (ctx[key] for key in ('wire', 'prod', 'Memory'))
    if dtype == 3:
        need(shape == [] and len(raw) == 8, 'private scalar3 has one rank-zero F64 word')
        parent = prod.create(wire, native, 0, [1], struct.pack('<I', 0x3f800000), 1)
        product = native.run([(114, parent, struct.unpack('<Q', raw)[0])])[0]['value']
        value = native.run([(107, product, 1)])[0]['value']
        releases = [value, product, parent]
    else:
        value = prod.create(wire, native, dtype, shape, raw, 0)
        releases = [value]
    meta = prod.meta(wire, native, value)
    physical, node = prod.physical(native, memory, value, meta)
    need(node[72] == dtype and meta['rank'] == len(shape)
         and meta['shape'][:len(shape)] == list(shape)
         and meta['numel'] == math.prod(shape) and meta['storage_bytes'] == len(raw)
         and meta['storage_offset'] == meta['version'] == meta['requires_grad'] == 0
         and physical == raw, 'constructed refusal input has exact dtype, shape, bytes and Version')
    return value, releases
