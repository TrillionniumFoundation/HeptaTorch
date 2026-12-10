#!/usr/bin/env python3
"""GELU exact raw-word, metadata, repeat-backward and Owner predicates."""
import math
import struct
import hashlib
import json

SELECTOR = 65559
GRAPH = 80
MASK = (1 << 64) - 1


def counter():
    return dict(words=0, finite=0, NaN_bits=0, infinity_bits=0, zero_bits=0)


def compare(raw, expected, label, counters):
    if len(raw) != len(expected) or len(raw) % 4:
        raise AssertionError((label, 'complete F32 word count', len(raw), len(expected)))
    for offset in range(0, len(raw), 4):
        actual = struct.unpack_from('<I', raw, offset)[0]
        wanted = struct.unpack_from('<I', expected, offset)[0]
        if actual != wanted:
            raise AssertionError((label, offset // 4, 'exact raw F32 word', hex(actual), hex(wanted)))
        counters['words'] += 1
        magnitude = actual & 0x7fffffff
        if magnitude > 0x7f800000:
            counters['NaN_bits'] += 1
        elif magnitude == 0x7f800000:
            counters['infinity_bits'] += 1
        elif magnitude == 0:
            counters['zero_bits'] += 1
        else:
            counters['finite'] += 1


def command(handle, spec=None):
    spec = {} if spec is None else spec
    mode = spec.get('wire_mode', {'none': 0, 'tanh': 1}.get(spec.get('approximate', 'none')))
    if type(mode) is not int or not 0 <= mode <= MASK:
        raise AssertionError('explicit approximation enum must be one u64')
    return (3, SELECTOR, handle, mode)


def reference(torch, value, spec=None):
    spec = {} if spec is None else spec
    return torch.nn.functional.gelu(value, approximate=spec.get('approximate', 'none'))


def observation_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def verify_frozen_reference(expected, spec, frozen):
    """Purely recheck every required original word and logical metadata field."""
    assert frozen['specification'] == spec['original'] and frozen['status'] == 'OBSERVED_SUCCESS'
    assert expected['index'] == spec['index'] and expected['original_index'] == spec['original_index']
    assert expected['original_observation_sha256'] == observation_digest(frozen)
    for key, old_key in (('input', 'input'), ('seed', 'seed'), ('output', 'output'),
                         ('contribution', 'direct_gradient'), ('leaf_first', 'leaf_first'), ('leaf_second', 'leaf_second')):
        actual = expected[key]; old = frozen[old_key]; meta = old['metadata']
        raw = bytes.fromhex(actual['logical_hex'])
        assert len(raw) == 4*actual['numel']
        assert [item[0] for item in struct.iter_unpack('<I', raw)] == old['words'], (key, 'complete frozen F32 words')
        assert actual['shape'] == meta['shape'] and actual['strides'] == meta['strides']
        assert actual['storage_offset'] == meta['offset']*4 and actual['version'] == meta['version']
        assert actual['requires_grad'] == int(meta['requires_grad']) and meta['dtype'] == 'torch.float32'
    assert expected['root']['shape'] == spec['root_shape'] and expected['root']['physical_hex'] == spec['root_hex']
    assert expected['seed_root']['physical_hex'] == spec['seed_root_hex']
    assert expected['same_leaf_gradient_object'] is True
    assert expected['first_gradient_after_repeat'] == expected['leaf_second']
    assert expected['complete_original_reference_observation_unchanged'] is True


def observe(torch, strict, spec, study, frozen):
    original = spec['original']
    root = strict.tensor(torch, bytes.fromhex(spec['root_hex'])).reshape(spec['root_shape'])
    value = torch.as_strided(root, spec['shape'], spec['input_strides'], spec['input_offset'])
    value = value.detach().requires_grad_(True)
    seed_root = strict.tensor(torch, bytes.fromhex(spec['seed_root_hex']))
    seed = torch.as_strided(seed_root, spec['output_shape'], spec['seed_strides'], spec['seed_offset']).detach()
    assert value.is_leaf and root.grad is None
    minimal = dict(specification=original, input=study.capture(torch, value), seed=study.capture(torch, seed))
    output = reference(torch, value, spec)
    minimal.update(output=study.capture(torch, output), grad_fn=type(output.grad_fn).__name__)
    explicit = torch.ops.aten.gelu.default(value.detach(), approximate=spec['approximate'])
    assert study.capture(torch, explicit)['words'] == minimal['output']['words']
    assert list(explicit.stride()) == list(output.stride())
    minimal['explicit_forward_words_and_layout_equal'] = True
    contribution, = torch.autograd.grad(output, value, seed, retain_graph=True)
    minimal['direct_gradient'] = study.capture(torch, contribution)
    explicit_grad = torch.ops.aten.gelu_backward.default(seed, value.detach(), approximate=spec['approximate'])
    assert study.capture(torch, explicit_grad)['words'] == minimal['direct_gradient']['words']
    assert list(explicit_grad.stride()) == list(contribution.stride())
    minimal['explicit_backward_words_and_layout_equal'] = True
    result = dict(index=spec['index'], original_index=spec['original_index'],
                  root=strict.snapshot(root), input=strict.snapshot(value),
                  seed_root=strict.snapshot(seed_root), seed=strict.snapshot(seed),
                  output=strict.snapshot(output), contribution=strict.snapshot(contribution))
    output.backward(seed, retain_graph=True)
    first = value.grad
    result['leaf_first'] = strict.snapshot(first)
    minimal['leaf_first'] = study.capture(torch, first)
    output.backward(seed)
    result['leaf_second'] = strict.snapshot(value.grad)
    result['first_gradient_after_repeat'] = strict.snapshot(first)
    result['same_leaf_gradient_object'] = first is value.grad
    assert result['same_leaf_gradient_object'] and root.grad is None
    minimal['leaf_second'] = study.capture(torch, value.grad)
    minimal['erf_primitive'] = study.capture(torch, torch.erf(value.detach()))
    minimal['tanh_primitive'] = study.capture(torch, torch.tanh(value.detach()))
    minimal['status'] = 'OBSERVED_SUCCESS'
    assert minimal == frozen, ('fresh full reference differs from original5442', spec['original_index'])
    assert strict.snapshot(root) == result['root'] and strict.snapshot(value) == result['input']
    assert strict.snapshot(seed_root) == result['seed_root'] and strict.snapshot(seed) == result['seed']
    result['complete_original_reference_observation_unchanged'] = True
    result['original_observation_sha256'] = observation_digest(minimal)
    verify_frozen_reference(result, spec, frozen)
    return result


def execute(state, native, spec, expected, counters):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    wire, prod, life, memory, old = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory', 'old'))
    need = project.need
    baseline = life.counts(native.owner(), memory)
    first_frame = native.frames + 1
    native.phase = 'gelu-%04d-create' % spec['index']
    root_raw = bytes.fromhex(spec['root_hex'])
    root = prod.create(wire, native, 0, spec['root_shape'], root_raw, 0)
    value = native.run([old.view_packet(wire, root, spec['shape'], spec['input_strides'], spec['input_offset'])])[0]['value']
    need(native.run([(90, value, 1)])[0]['value'] == value, 'real GELU strided leaf requires_grad')
    root_meta = strict.check_tensor(ctx, native, root, expected['root'])
    input_meta = strict.check_tensor(ctx, native, value, expected['input'])
    need(native.run([(93, value)])[0]['value'] == 1, 'retain real GELU leaf gradient')
    audit(state, native, 'GELU input leaf and complete storage')
    native.phase = 'gelu-%04d-forward' % spec['index']
    target = native.run([command(value, spec)])[0]['value']
    actual = dict(index=spec['index'], original_index=spec['original_index'],
                  output=check_result(state, native, target, expected['output'],
                                      'GELU-forward', counters, (root_meta, input_meta)))
    need(actual['output']['graph_operation'] == GRAPH and
         actual['output']['graph_parents'][0] != 0 and actual['output']['graph_parents'][1] == 0,
         'one actual GELU saved-input graph parent')
    audit(state, native, 'GELU forward and saved input')
    seed_root_raw = bytes.fromhex(spec['seed_root_hex'])
    seed_root = prod.create(wire, native, 0, [spec['seed_extent']], seed_root_raw, 0)
    seed = native.run([old.view_packet(wire, seed_root, spec['output_shape'], spec['seed_strides'], spec['seed_offset'])])[0]['value']
    seed_meta = strict.check_tensor(ctx, native, seed, expected['seed'])
    strict.check_tensor(ctx, native, seed_root, expected['seed_root'])
    native.phase = 'gelu-%04d-first-backward' % spec['index']
    need(native.run([(29, target, seed)])[0]['value'] == 1, 'first actual GELU seeded backward')
    audit(state, native, 'GELU first backward')
    need(native.run([(91, root)])[0]['value'] == 0, 'detached strided leaf does not accumulate on physical base')
    gradient = native.run([(91, value)])[0]['value']
    actual['leaf_first'] = check_result(state, native, gradient, expected['leaf_first'],
                                        'GELU-first-leaf-gradient', counters, (input_meta, seed_meta))
    compare(bytes.fromhex(actual['leaf_first']['logical_hex']), bytes.fromhex(expected['contribution']['logical_hex']),
            'GELU-independent-direct-gradient-words', counters)
    first_meta = actual['leaf_first']['metadata']
    first_raw = native.run([(11, value)])[0]
    need(first_raw['value'] == expected['leaf_first']['numel'], 'complete first leaf gradient length')
    compare(first_raw['payload'], bytes.fromhex(expected['leaf_first']['logical_hex']), 'GELU-public-first-gradient', counters)
    native.phase = 'gelu-%04d-repeat-backward' % spec['index']
    need(native.run([(29, target, seed)])[0]['value'] == 1, 'second actual GELU seeded backward')
    audit(state, native, 'GELU repeated backward and retained publication')
    second_handle = native.run([(91, value)])[0]['value']
    actual['leaf_second'] = check_result(state, native, second_handle, expected['leaf_second'],
                                         'GELU-second-leaf-gradient', counters, (input_meta, seed_meta))
    need(expected['same_leaf_gradient_object'] and second_handle == gradient and
         all(actual['leaf_second']['metadata'][key] == first_meta[key] for key in ('storage_id', 'version_id')),
         'repeated GELU backward updates the same leaf gradient Storage and Version')
    actual['first_gradient_after_repeat'] = check_result(state, native, gradient,
        expected['first_gradient_after_repeat'], 'GELU-first-gradient-alias-after-repeat', counters)
    second_raw = native.run([(11, value)])[0]
    need(second_raw['value'] == expected['leaf_second']['numel'], 'complete repeated leaf gradient length')
    compare(second_raw['payload'], bytes.fromhex(expected['leaf_second']['logical_hex']), 'GELU-public-repeated-gradient', counters)
    need(native.run([(91, root)])[0]['value'] == 0, 'repeat backward keeps detached physical base without gradient')
    for handle, snapshot in ((root, expected['root']), (value, expected['input']),
                             (seed_root, expected['seed_root']), (seed, expected['seed'])):
        strict.check_tensor(ctx, native, handle, snapshot)
    need(prod.meta(wire, native, root) == root_meta and prod.physical(native, memory, root, root_meta)[0] == root_raw,
         'all source storage bytes, gaps and metadata unchanged')
    audit(state, native, 'GELU complete publications and unchanged inputs')
    native.phase = 'gelu-%04d-release' % spec['index']
    strict.release(native, *dict.fromkeys([gradient, second_handle, target, seed, seed_root, value, root]))
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    audit(state, native, 'GELU complete matrix case release')
    actual.update(first_frame=first_frame, last_frame=native.frames, terminal_counts=terminal)
    return actual


def observe_rejections(torch, strict, specifications, study, frozen):
    result = []
    for spec in specifications:
        if spec['dtype']:
            result.append(dict(spec=spec, explicit_bounded_F32_scope=True))
            continue
        observed = study.observe(torch, spec['original'])
        assert observed == frozen[spec['original_index']]
        assert observed['status'] == 'OBSERVED_REFERENCE_REFUSAL' and observed['error']['phase'] == 'forward'
        root = strict.tensor(torch, bytes.fromhex(spec['root_hex'])).reshape(spec['root_shape'])
        value = torch.as_strided(root, spec['shape'], spec['input_strides'], spec['input_offset']).detach().requires_grad_(True)
        result.append(dict(spec=spec, root=strict.snapshot(root), input=strict.snapshot(value),
                           original_reference=observed, complete_original_reference_observation_unchanged=True))
    return result


def execute_rejections(state, native, expected, specifications):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    wire, prod, life, memory, old = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory', 'old'))
    project.need([r['spec'] for r in expected] == specifications, 'all original GELU invalid modes and explicit dtype boundaries')
    results = []
    for row in expected:
        spec = row['spec']; first = native.frames + 1
        baseline = life.counts(native.owner(), memory)
        native.phase = 'gelu-refusal-%02d' % spec['index']
        if spec['dtype']:
            value, releases = create_refusal_input(state, native, spec['dtype'], spec['shape'], bytes.fromhex(spec['root_hex']))
        else:
            root = prod.create(wire, native, 0, spec['root_shape'], bytes.fromhex(spec['root_hex']), 0)
            value = native.run([old.view_packet(wire, root, spec['shape'], spec['input_strides'], spec['input_offset'])])[0]['value']
            project.need(native.run([(90, value, 1)])[0]['value'] == value, 'invalid-mode fixture has original real leaf')
            strict.check_tensor(ctx, native, root, row['root'])
            strict.check_tensor(ctx, native, value, row['input'])
            releases = [value, root]
        before = native.owner()
        native.error([command(value, spec)], spec['expected_status'])
        project.need(native.owner() == before, 'GELU refusal restores every Owner byte')
        if not spec['dtype']:
            strict.check_tensor(ctx, native, root, row['root'])
            strict.check_tensor(ctx, native, value, row['input'])
        audit(state, native, 'GELU actual parameter or dtype refusal')
        strict.release(native, *releases)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        results.append(dict(index=spec['index'], status=spec['expected_status'],
                            first_frame=first, last_frame=native.frames, terminal_counts=terminal))
    return results

def audit(state, native, label):
    state['project'].need(native.run([(53,)])[0]['value'] == 1,
                          'complete live Owner/Storage/Version/descriptor audit: ' + label)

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
