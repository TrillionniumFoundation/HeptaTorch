#!/usr/bin/env python3
"""C/F-seed Rsqrt backward allocation refusal and recovery with the frozen capacity algorithm."""
import math
from pathlib import Path
import resource
import struct


def backward_resource_reference(torch, strict, seed_layout):
    shape, strides = (256, 512), (1024, 1)
    extent = 1 + sum((n - 1) * s for n, s in zip(shape, strides))
    source = struct.pack('<f', .5) * extent
    root = strict.tensor(torch, source).requires_grad_()
    view = torch.as_strided(root, shape, strides, 0)
    target = torch.rsqrt(view)
    seed_raw = struct.pack('<f', 1.) * math.prod(target.shape)
    assert seed_layout in ('C', 'F'), 'two fixed Rsqrt seed layouts'
    seed_strides = (shape[1], 1) if seed_layout == 'C' else (1, shape[0])
    seed = torch.as_strided(strict.tensor(torch, seed_raw), shape, seed_strides, 0)
    target.backward(seed)
    return dict(seed_layout=seed_layout, shape=list(shape), strides=list(strides), output_shape=list(target.shape), extent=extent,
                source_hex=source.hex(), seed_raw_hex=seed_raw.hex(), seed_strides=list(seed_strides), seed=strict.snapshot(seed),
                forward=strict.snapshot(target), root_gradient=strict.snapshot(root.grad), input=strict.snapshot(view))


def backward_resource_create(state, native, expected):
    ctx = state['ctx']
    wire, prod, life, memory, old = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory', 'old'))
    baseline = life.counts(native.owner(), memory)
    native.phase = 'rsqrt-preserve-backward-resource-create'
    root = prod.create(wire, native, 0, (expected['extent'],), bytes.fromhex(expected['source_hex']), 1)
    view = native.run([old.view_packet(wire, root, expected['shape'], expected['strides'], 0)])[0]['value']
    target = native.run([state['gate'].command(view)])[0]['value']
    seed_root = prod.create(wire, native, 0, [math.prod(expected['output_shape'])], bytes.fromhex(expected['seed_raw_hex']), 0)
    seed = native.run([old.view_packet(wire, seed_root, expected['output_shape'], expected['seed_strides'], 0)])[0]['value']
    state['gate'].audit(state, native, 'backward pressure construction')
    return root, view, target, seed, seed_root, baseline


def backward_resource_refuse(state, native, target, seed):
    native.phase = 'rsqrt-preserve-backward-resource-pressure'
    packet = state['ctx']['wire'].packet([(29, target, seed)])
    before = native.owner()
    status, rows = state['ctx']['wire'].parse(native.exchange(packet))
    state['project'].need(status == 3 and rows == [] and native.owner() == before,
                         'actual backward allocation refusal restores all raw Owner bytes')
    return dict(status=status, frame=native.frames, request_sha256=state['strict'].sha(packet))


def backward_resource_recover(state, native, expected, root, view, target, seed, seed_root, baseline, counters):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    wire, prod, life, memory = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory'))
    native.phase = 'rsqrt-preserve-backward-resource-recovery'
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
    native.phase = 'rsqrt-preserve-backward-resource-release'
    strict.release(native, gradient, target, seed, seed_root, view, root)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    state['gate'].audit(state, native, 'backward OOM release')
    return terminal


def backward_resource(state, torch, native, output, counters, seed_layout):
    strict = state['strict']
    expected = backward_resource_reference(torch, strict, seed_layout)
    strict.dump(output / 'backward-resource-reference.json', expected)
    root, view, target, seed, seed_root, baseline = backward_resource_create(state, native, expected)
    before_limits = Path('/proc/%d/limits' % native.pid).read_bytes()
    before_status = Path('/proc/%d/status' % native.pid).read_bytes()
    (output / 'backward-resource-limits-before.txt').write_bytes(before_limits)
    (output / 'backward-resource-status-before.txt').write_bytes(before_status)
    original_limit = resource.prlimit(native.pid, resource.RLIMIT_AS)
    restricted = state["resource_capacity"].capture(native, output, "backward-resource", before_limits, before_status, original_limit)["native_limit_bytes"]
    try:
        resource.prlimit(native.pid, resource.RLIMIT_AS, (restricted, original_limit[1]))
        (output / 'backward-resource-limits-restricted.txt').write_bytes(Path('/proc/%d/limits' % native.pid).read_bytes())
        refusal = backward_resource_refuse(state, native, target, seed)
    finally:
        resource.prlimit(native.pid, resource.RLIMIT_AS, original_limit)
    after_limits = Path('/proc/%d/limits' % native.pid).read_bytes()
    (output / 'backward-resource-limits-after.txt').write_bytes(after_limits)
    state['project'].need(before_limits == after_limits, 'actual backward OS resource limit restored exactly')
    terminal = backward_resource_recover(state, native, expected, root, view, target, seed, seed_root, baseline, counters)
    result = dict(**refusal, seed_layout=seed_layout, native_limit_bytes=restricted, recovery_backward_succeeded=True, terminal_counts=terminal)
    strict.dump(output / 'backward-resource.json', result)
    return result


def replay_backward_resource(state, native, expected, result, counters):
    root, view, target, seed, seed_root, baseline = backward_resource_create(state, native, expected)
    refusal = backward_resource_refuse(state, native, target, seed)
    terminal = backward_resource_recover(state, native, expected, root, view, target, seed, seed_root, baseline, counters)
    state['project'].need(all(result[k] == v for k, v in refusal.items())
                         and result['recovery_backward_succeeded'] is True
                         and result['terminal_counts'] == terminal,
                         'all original actual backward OOM and recovery predicates replayed')
