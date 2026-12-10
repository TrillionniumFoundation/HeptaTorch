#!/usr/bin/env python3
"""Additional fixed seed layouts and actual backward allocation refusal/recovery."""
import math
from pathlib import Path
import resource
import struct


def seed_cases(original):
    base = original.cases()
    selected = [row for row in base if row['requires_grad'] and row.get('layout') == 'reversed-order'
                and ((row['family'] == 'rank-axis-layout' and row['seed_layout'] == 'contiguous' and row['dim'] < 0)
                     or row['family'] == 'strided-direct-leaf')]
    rows = []
    values = [original.word(x) for x in (1., -.5, 2., -2., .125)]
    for source in selected:
        out = source['output_shape']
        modes = [('zero-stride-seed', [0] * len(out), 2),
                 ('noncontiguous-offset-seed', [2 * s for s in original.ordered(out, range(len(out)))], 3),
                 ('last-axis-broadcast-seed', original.contiguous(out)[:-1] + [0], 1)]
        for name, strides, offset in modes:
            row = dict(source)
            size = original.extent(out, strides, offset) + 2
            words = [values[(i + len(rows)) % len(values)] for i in range(size)]
            row.update(index=len(base) + len(rows), family='additional-seed-layout',
                       seed_layout=name, seed_strides=strides, seed_offset=offset,
                       seed_root_hex=original.raw(words), original_case_index=source['index'])
            rows.append(row)
    return rows


def backward_resource_reference(torch, strict):
    shape, strides = (256, 512), (1024, 1)
    extent = 1 + sum((n - 1) * s for n, s in zip(shape, strides))
    source = struct.pack('<f', .5) * extent
    root = strict.tensor(torch, source).requires_grad_()
    view = torch.as_strided(root, shape, strides, 0)
    target = torch.nn.functional.glu(view, dim=1)
    seed_raw = struct.pack('<f', 1.) * math.prod(target.shape)
    seed = strict.tensor(torch, seed_raw).reshape(target.shape)
    target.backward(seed)
    return dict(shape=list(shape), strides=list(strides), output_shape=list(target.shape), extent=extent,
                source_hex=source.hex(), seed_raw_hex=seed_raw.hex(), seed=strict.snapshot(seed),
                forward=strict.snapshot(target), root_gradient=strict.snapshot(root.grad), input=strict.snapshot(view))


def backward_resource_create(state, native, expected):
    ctx = state['ctx']
    wire, prod, life, memory, old = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory', 'old'))
    baseline = life.counts(native.owner(), memory)
    native.phase = 'glu-backward-resource-create'
    root = prod.create(wire, native, 0, (expected['extent'],), bytes.fromhex(expected['source_hex']), 1)
    view = native.run([old.view_packet(wire, root, expected['shape'], expected['strides'], 0)])[0]['value']
    target = native.run([(3, 65554, view, 1)])[0]['value']
    seed = prod.create(wire, native, 0, expected['output_shape'], bytes.fromhex(expected['seed_raw_hex']), 0)
    state['gate'].audit(state, native, 'backward pressure construction')
    return root, view, target, seed, baseline


def backward_resource_refuse(state, native, target, seed):
    native.phase = 'glu-backward-resource-pressure'
    packet = state['ctx']['wire'].packet([(29, target, seed)])
    before = native.owner()
    status, rows = state['ctx']['wire'].parse(native.exchange(packet))
    state['project'].need(status == 3 and rows == [] and native.owner() == before,
                         'actual backward allocation refusal restores all raw Owner bytes')
    return dict(status=status, frame=native.frames, request_sha256=state['strict'].sha(packet))


def backward_resource_recover(state, native, expected, root, view, target, seed, baseline, counters):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    wire, prod, life, memory = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory'))
    native.phase = 'glu-backward-resource-recovery'
    state['check_result'](state, native, target, expected['forward'], 'backward-OOM-forward-unchanged', counters)
    strict.check_tensor(ctx, native, seed, expected['seed'])
    project.need(native.run([(29, target, seed)])[0]['value'] == 1, 'actual backward succeeds after restoring limit')
    raw = native.run([(11, root)])[0]
    project.need(raw['value'] == expected['extent'], 'complete large root gradient including holes')
    state['compare'](raw['payload'], bytes.fromhex(expected['root_gradient']['logical_hex']),
                     'backward-OOM-full-root-gradient', counters)
    gradient = native.run([(91, root)])[0]['value']
    state['check_result'](state, native, gradient, expected['root_gradient'], 'backward-OOM-gradient-metadata', counters)
    strict.check_tensor(ctx, native, view, expected['input'])
    strict.check_tensor(ctx, native, seed, expected['seed'])
    state['gate'].audit(state, native, 'actual backward OOM recovery')
    native.phase = 'glu-backward-resource-release'
    strict.release(native, gradient, target, seed, view, root)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    state['gate'].audit(state, native, 'backward OOM release')
    return terminal


def backward_resource(state, torch, native, output, counters):
    strict = state['strict']
    expected = backward_resource_reference(torch, strict)
    strict.dump(output / 'backward-resource-reference.json', expected)
    root, view, target, seed, baseline = backward_resource_create(state, native, expected)
    before_limits = Path('/proc/%d/limits' % native.pid).read_bytes()
    before_status = Path('/proc/%d/status' % native.pid).read_bytes()
    (output / 'backward-resource-limits-before.txt').write_bytes(before_limits)
    (output / 'backward-resource-status-before.txt').write_bytes(before_status)
    original_limit = resource.prlimit(native.pid, resource.RLIMIT_AS)
    restricted = strict.vm_size(native.pid) + 65536
    try:
        resource.prlimit(native.pid, resource.RLIMIT_AS, (restricted, original_limit[1]))
        (output / 'backward-resource-limits-restricted.txt').write_bytes(Path('/proc/%d/limits' % native.pid).read_bytes())
        refusal = backward_resource_refuse(state, native, target, seed)
    finally:
        resource.prlimit(native.pid, resource.RLIMIT_AS, original_limit)
    after_limits = Path('/proc/%d/limits' % native.pid).read_bytes()
    (output / 'backward-resource-limits-after.txt').write_bytes(after_limits)
    state['project'].need(before_limits == after_limits, 'actual backward OS resource limit restored exactly')
    terminal = backward_resource_recover(state, native, expected, root, view, target, seed, baseline, counters)
    result = dict(**refusal, native_limit_bytes=restricted, recovery_backward_succeeded=True, terminal_counts=terminal)
    strict.dump(output / 'backward-resource.json', result)
    return result


def replay_backward_resource(state, native, expected, result, counters):
    root, view, target, seed, baseline = backward_resource_create(state, native, expected)
    refusal = backward_resource_refuse(state, native, target, seed)
    terminal = backward_resource_recover(state, native, expected, root, view, target, seed, baseline, counters)
    state['project'].need(all(result[k] == v for k, v in refusal.items())
                         and result['recovery_backward_succeeded'] is True
                         and result['terminal_counts'] == terminal,
                         'all original actual backward OOM and recovery predicates replayed')
