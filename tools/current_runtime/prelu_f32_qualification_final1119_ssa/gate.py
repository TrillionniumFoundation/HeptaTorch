#!/usr/bin/env python3
"""Two differentiable PReLU inputs, public gradients and complete Owner predicates."""
import math
import struct

SELECTOR = 65556
GRAPH = 77
MASK = (1 << 64) - 1
ROLES = ('input', 'weight')


def counter():
    return dict(words=0, finite=0, NaN_classification=0, infinity=0, zero_sign=0,
                max_absolute_error=0.0, max_relative_error=0.0)


def audit(state, native, label):
    state['project'].need(native.run([(53,)])[0]['value'] == 1,
        'complete live Owner/Storage/Version/descriptor audit: ' + label)


def reference_inputs(torch, strict, spec):
    roots, values = {}, {}
    for role in ROLES:
        source = spec[role]
        if role == 'weight' and spec['alias_mode'] == 'same-node':
            roots[role], values[role] = roots['input'], values['input']
            continue
        if role == 'weight' and spec['alias_mode'] == 'shared-storage':
            root = roots['input']
        else:
            root = strict.tensor(torch, bytes.fromhex(source['root_hex'])).reshape(source['root_shape']).clone()
            root.requires_grad_(bool(source['requires_grad'] and source['leaf_mode'] != 'view'))
        value = root if source['leaf_mode'] == 'root' else torch.as_strided(
            root, source['shape'], source['strides'], source['offset'])
        if source['leaf_mode'] == 'view':
            value.requires_grad_(source['requires_grad'])
        if source['leaf_mode'] != 'tracked-view' and not value.is_leaf:
            raise AssertionError('each declared direct input is an actual reference leaf')
        roots[role], values[role] = root, value
    return roots, values


def reference_seed(torch, strict, spec):
    root = strict.tensor(torch, bytes.fromhex(spec['root_hex'])).reshape(spec['root_shape'])
    value = torch.as_strided(root, spec['shape'], spec['strides'], spec['offset'])
    return root, value


def observe(torch, strict, spec):
    roots, values = reference_inputs(torch, strict, spec)
    seed_root, seed = reference_seed(torch, strict, spec['seed'])
    output = torch.nn.functional.prelu(values['input'], values['weight'])
    result = dict(index=spec['index'], roots={r: strict.snapshot(roots[r]) for r in ROLES},
        inputs={r: strict.snapshot(values[r]) for r in ROLES},
        input_storage_shared=values['input'].untyped_storage()._cdata == values['weight'].untyped_storage()._cdata,
        input_object_shared=values['input'] is values['weight'], seed_root=strict.snapshot(seed_root),
        seed=strict.snapshot(seed), output=strict.snapshot(output), gradients={}, contributions={})
    if spec['requires_grad']:
        unique = list(dict.fromkeys(values[r] for r in ROLES if spec[r]['requires_grad']))
        gradients = torch.autograd.grad(output, unique, seed, retain_graph=True)
        by_id = {id(value): gradient for value, gradient in zip(unique, gradients)}
        for value in unique:
            value.retain_grad()
        output.backward(seed)
        for role in ROLES:
            root, value = roots[role], values[role]
            result['gradients'][role] = dict(
                root=None if root.grad is None else strict.snapshot(root.grad),
                retained=None if not spec[role]['requires_grad'] else strict.snapshot(value.grad))
            if spec[role]['requires_grad']:
                result['contributions'][role] = strict.snapshot(by_id[id(value)])
            if spec[role]['leaf_mode'] == 'view' and root.grad is not None:
                raise AssertionError('independent strided leaf has no differentiable physical base')
    for role in ROLES:
        if strict.logical_raw(roots[role]).hex() != spec[role]['root_hex']:
            raise AssertionError('all source physical words, including holes, stay unchanged')
        if strict.snapshot(roots[role]) != result['roots'][role] or strict.snapshot(values[role]) != result['inputs'][role]:
            raise AssertionError('both complete input descriptors and shared Versions stay unchanged')
    if strict.logical_raw(seed_root).hex() != spec['seed']['root_hex'] or strict.snapshot(seed) != result['seed']:
        raise AssertionError('all original seed storage and metadata stay unchanged')
    return result


def native_inputs(state, native, spec, expected):
    ctx, strict, need = state['ctx'], state['strict'], state['project'].need
    wire, prod, old = (ctx[k] for k in ('wire', 'prod', 'old'))
    roots, values, metadata = {}, {}, {}
    for role in ROLES:
        source = spec[role]
        if role == 'weight' and spec['alias_mode'] == 'same-node':
            roots[role], values[role] = roots['input'], values['input']
            metadata[role] = metadata['input']
            continue
        root = roots['input'] if role == 'weight' and spec['alias_mode'] == 'shared-storage' else prod.create(
            wire, native, 0, source['root_shape'], bytes.fromhex(source['root_hex']),
            int(source['requires_grad'] and source['leaf_mode'] != 'view'))
        value = root if source['leaf_mode'] == 'root' else native.run([old.view_packet(
            wire, root, source['shape'], source['strides'], source['offset'])])[0]['value']
        if source['leaf_mode'] == 'view' and source['requires_grad']:
            need(native.run([(90, value, 1)])[0]['value'] == value,
                 'actual independently differentiable strided ' + role + ' leaf')
        roots[role], values[role] = root, value
        metadata[role] = dict(root=strict.check_tensor(ctx, native, root, expected['roots'][role]),
                              input=strict.check_tensor(ctx, native, value, expected['inputs'][role]))
    need((metadata['input']['input']['storage_id'] == metadata['weight']['input']['storage_id']) ==
         expected['input_storage_shared'], 'reference and native input Storage sharing')
    need((values['input'] == values['weight']) == expected['input_object_shared'],
         'same-node duplicate edges versus independent public input objects')
    return roots, values, metadata


def native_seed(state, native, spec, expected):
    ctx, strict = state['ctx'], state['strict']
    wire, prod, old = (ctx[k] for k in ('wire', 'prod', 'old'))
    root = prod.create(wire, native, 0, spec['root_shape'], bytes.fromhex(spec['root_hex']), 0)
    value = native.run([old.view_packet(wire, root, spec['shape'], spec['strides'], spec['offset'])])[0]['value']
    strict.check_tensor(ctx, native, root, expected['seed_root'])
    meta = strict.check_tensor(ctx, native, value, expected['seed'])
    return root, value, meta


def execute(state, native, spec, expected, counters):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    wire, prod, life, memory = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory'))
    baseline = life.counts(native.owner(), memory)
    first = native.frames + 1
    native.phase = 'prelu-%05d-create-two-inputs' % spec['index']
    roots, values, metadata = native_inputs(state, native, spec, expected)
    for value in dict.fromkeys(values[r] for r in ROLES if spec[r]['requires_grad']):
        project.need(native.run([(93, value)])[0]['value'] == 1, 'retain each differentiable PReLU input')
    audit(state, native, 'both independent leaves, aliases and input descriptors')
    native.phase = 'prelu-%05d-forward' % spec['index']
    output = native.run([(3, SELECTOR, values['input'], values['weight'])])[0]['value']
    previous = tuple(metadata[r]['input'] for r in ROLES)
    actual = dict(index=spec['index'], output=check_result(state, native, output, expected['output'],
                  'two-input-forward', counters, previous), gradients={})
    project.need(actual['output']['graph_operation'] == (GRAPH if spec['requires_grad'] else 0),
                 'actual PReLU graph operation and four requires-grad masks')
    if spec['requires_grad']:
        parents = actual['output']['graph_parents']
        project.need(all(parents) and (parents[0] == parents[1]) == (spec['alias_mode'] == 'same-node'),
                     'both real graph edges, including same-node double contribution')
    audit(state, native, 'forward and both saved input descriptors')
    releases = [output, *values.values(), *roots.values()]
    if spec['requires_grad']:
        seed_root, seed, seed_meta = native_seed(state, native, spec['seed'], expected)
        native.phase = 'prelu-%05d-backward-both-edges' % spec['index']
        project.need(native.run([(29, output, seed)])[0]['value'] == 1, 'actual two-input PReLU seeded backward')
        audit(state, native, 'input gradient, learned-weight reduction and retained gradients')
        for role in ROLES:
            row, handles = expected['gradients'][role], {}
            actual['gradients'][role] = {}
            for name, value in (('root', roots[role]), ('retained', values[role])):
                handle = native.run([(91, value)])[0]['value']
                if row[name] is None:
                    project.need(handle == 0, 'no public gradient on disabled or physical-base ' + role + '/' + name)
                    actual['gradients'][role][name] = None
                    continue
                result = check_result(state, native, handle, row[name], role + '/' + name, counters,
                                      previous + (seed_meta,))
                actual['gradients'][role][name] = result
                handles[name] = handle
                releases.append(handle)
                if name == 'root':
                    payload = native.run([(11, value)])[0]
                    project.need(payload['value'] == row[name]['numel'], 'complete root gradient including physical holes')
                    compare(payload['payload'], bytes.fromhex(row[name]['logical_hex']),
                            role + '-whole-physical-root-gradient', counters)
            if spec[role]['requires_grad']:
                compare(bytes.fromhex(actual['gradients'][role]['retained']['logical_hex']),
                        bytes.fromhex(expected['contributions'][role]['logical_hex']),
                        role + '-independent-autograd-grad', counters)
            if spec['alias_mode'] == 'same-node' and role == 'weight':
                project.need(actual['gradients']['input'] == actual['gradients']['weight'],
                             'one exact published total gradient for both same-node graph edges')
        strict.check_tensor(ctx, native, seed_root, expected['seed_root'])
        strict.check_tensor(ctx, native, seed, expected['seed'])
        releases += [seed, seed_root]
    else:
        for value in dict.fromkeys([*roots.values(), *values.values()]):
            project.need(native.run([(91, value)])[0]['value'] == 0, 'no gradients in the explicit no-grad boundary')
    for role in ROLES:
        strict.check_tensor(ctx, native, values[role], expected['inputs'][role])
        project.need(prod.meta(wire, native, roots[role]) == metadata[role]['root'] and
                     prod.physical(native, memory, roots[role], metadata[role]['root'])[0] == bytes.fromhex(spec[role]['root_hex']),
                     'all original source bytes and complete public metadata remain unchanged: ' + role)
    audit(state, native, 'complete sources, weight and gradient publication')
    native.phase = 'prelu-%05d-release' % spec['index']
    strict.release(native, *dict.fromkeys(releases))
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    audit(state, native, 'complete independent and shared input release')
    actual.update(first_frame=first, last_frame=native.frames, terminal_counts=terminal)
    return actual


def observe_rejections(torch, strict, specs):
    rows = []
    for spec in specs:
        if not spec['reference_parity_claimed']:
            rows.append(dict(spec=spec, explicit_bounded_F32_scope=True))
            continue
        x = strict.tensor(torch, bytes.fromhex(spec['input_hex'])).reshape(spec['shape'])
        w = strict.tensor(torch, bytes.fromhex(spec['weight_hex'])).reshape(spec['weight_shape'])
        before = [strict.snapshot(v) for v in (x, w)]
        error = None
        try:
            torch.nn.functional.prelu(x, w)
        except (RuntimeError, IndexError) as exc:
            error = dict(type=type(exc).__name__, message=str(exc))
        if error is None or before != [strict.snapshot(v) for v in (x, w)]:
            raise AssertionError(('PReLU rejection leaves both source tensors unchanged', spec))
        rows.append(dict(spec=spec, oracle_error=error, inputs=before))
    return rows


def execute_rejections(state, native, expected, specs):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    wire, prod, life, memory = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory'))
    project.need([row['spec'] for row in expected] == specs, 'all complete original PReLU refusal inputs')
    results = []
    for row in expected:
        spec = row['spec']
        first = native.frames + 1
        baseline = life.counts(native.owner(), memory)
        native.phase = 'prelu-refusal-%03d' % spec['index']
        x, x_releases = create_refusal_input(state, native, spec['input_dtype'], spec['shape'], bytes.fromhex(spec['input_hex']))
        w, w_releases = create_refusal_input(state, native, spec['weight_dtype'], spec['weight_shape'], bytes.fromhex(spec['weight_hex']))
        before = native.owner()
        native.error([(3, SELECTOR, x, w)], spec['expected_status'])
        project.need(native.owner() == before, 'invalid two-input PReLU restores every raw Owner byte')
        if spec['reference_parity_claimed']:
            strict.check_tensor(ctx, native, x, row['inputs'][0])
            strict.check_tensor(ctx, native, w, row['inputs'][1])
        audit(state, native, 'channel, weight rank or explicit dtype refusal')
        strict.release(native, *dict.fromkeys([*x_releases, *w_releases]))
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        results.append(dict(index=spec['index'], status=spec['expected_status'], first_frame=first,
                            last_frame=native.frames, terminal_counts=terminal))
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
