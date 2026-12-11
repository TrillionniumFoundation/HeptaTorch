#!/usr/bin/env python3
"""Additional fixed seed layouts and actual backward allocation refusal/recovery."""
import math
from pathlib import Path
import resource
import struct


def backward_resource_reference(state, torch, training):
    return state['reference_controls'].resource_reference(torch, state['strict'], state['reference_gate'], training, 'backward')


def backward_resource_create(state, native, expected, counters):
    ctx, rng = state['ctx'], state['generator']
    wire, prod, life, memory, old = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory', 'old'))
    baseline = life.counts(native.owner(), memory)
    native.phase = 'rrelu-backward-resource-create'
    generator = rng.create(state, native, expected['rng_before'], 'backward resource initial Generator')
    root = prod.create(wire, native, 0, (expected['extent'],), bytes.fromhex(expected['source_hex']), 1)
    view = native.run([old.view_packet(wire, root, expected['shape'], expected['strides'], 0)])[0]['value']
    target = native.run([state['gate'].command(view, expected, generator)])[0]['value']
    state['check_result'](state, native, target, expected['forward'], 'before-backward-OOM-forward', counters)
    rng.check(state, native, generator, expected['rng_after_forward'], 'before-backward-OOM-full-RNG')
    noise = native.run([(107, target, 1)])[0]['value']
    check_resource_noise(state, native, noise, expected, 'before-backward-OOM-saved-noise', counters)
    seed = prod.create(wire, native, 0, expected['output_shape'], bytes.fromhex(expected['seed_raw_hex']), 0)
    state['strict'].check_tensor(ctx, native, view, expected['input'])
    state['strict'].check_tensor(ctx, native, seed, expected['seed'])
    state['gate'].audit(state, native, 'backward pressure construction and both Saved tensors')
    return root, view, target, noise, seed, generator, baseline


def backward_resource_refuse(state, native, target, seed):
    native.phase = 'rrelu-backward-resource-pressure'
    packet = state['ctx']['wire'].packet([(29, target, seed)])
    before = native.owner()
    status, rows = state['ctx']['wire'].parse(native.exchange(packet))
    state['project'].need(status == 3 and rows == [] and native.owner() == before,
                         'actual backward allocation refusal restores all raw Owner bytes')
    return dict(status=status, frame=native.frames, request_sha256=state['strict'].sha(packet),
                owner_bytes=len(before['bytes']), owner_sha256=state['strict'].sha(before['bytes']))


def backward_resource_recover(state, native, expected, root, view, target, noise, seed, generator, baseline, counters):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    wire, prod, life, memory = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory'))
    native.phase = 'rrelu-backward-resource-recovery'
    forward = state['check_result'](state, native, target, expected['forward'], 'backward-OOM-forward-unchanged', counters)
    saved_noise = check_resource_noise(state, native, noise, expected, 'backward-OOM-noise-unchanged', counters)
    before_rng = state['generator'].check(state, native, generator, expected['rng_after_forward'], 'failed backward RNG unchanged')
    strict.check_tensor(ctx, native, seed, expected['seed'])
    project.need(native.run([(29, target, seed)])[0]['value'] == 1, 'actual backward succeeds after restoring limit')
    after_rng = state['generator'].check(state, native, generator, expected['rng_after_backward'], 'recovery backward RNG unchanged')
    raw = native.run([(11, root)])[0]
    project.need(raw['value'] == expected['extent'], 'complete large root gradient including holes')
    state['compare'](raw['payload'], bytes.fromhex(expected['root_gradient']['logical_hex']),
                     'backward-OOM-full-root-gradient', counters)
    gradient = native.run([(91, root)])[0]['value']
    actual_gradient = state['check_result'](state, native, gradient, expected['root_gradient'], 'backward-OOM-gradient-metadata', counters)
    strict.check_tensor(ctx, native, view, expected['input'])
    strict.check_tensor(ctx, native, seed, expected['seed'])
    check_resource_noise(state, native, noise, expected, 'backward-OOM-noise-after-recovery', counters)
    state['gate'].audit(state, native, 'actual backward OOM recovery')
    native.phase = 'rrelu-backward-resource-release'
    strict.release(native, *dict.fromkeys([gradient, target, noise, seed, view, root]))
    state['generator'].release(state, native, generator)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    state['gate'].audit(state, native, 'backward OOM release')
    return dict(terminal_counts=terminal, forward_unchanged=forward, saved_noise_unchanged=saved_noise,
                rng_after_refusal=before_rng, rng_after_recovery=after_rng, root_gradient=actual_gradient)


def backward_resource(state, torch, native, output, counters, training):
    strict = state['strict']
    state['project'].need(type(training) is bool, 'one exact RReLU backward resource mode')
    expected = backward_resource_reference(state, torch, training)
    strict.dump(output / 'backward-resource-reference.json', expected)
    root, view, target, noise, seed, generator, baseline = backward_resource_create(state, native, expected, counters)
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
    recovered = backward_resource_recover(state, native, expected, root, view, target, noise, seed, generator, baseline, counters)
    result = dict(**refusal, training=training, native_limit_bytes=restricted, recovery_backward_succeeded=True, **recovered)
    strict.dump(output / 'backward-resource.json', result)
    return result


def replay_backward_resource(state, native, expected, result, counters):
    root, view, target, noise, seed, generator, baseline = backward_resource_create(state, native, expected, counters)
    refusal = backward_resource_refuse(state, native, target, seed)
    recovered = backward_resource_recover(state, native, expected, root, view, target, noise, seed, generator, baseline, counters)
    expected_result = dict(**refusal, training=expected['training'], native_limit_bytes=result['native_limit_bytes'],
                          recovery_backward_succeeded=True, **recovered)
    state['project'].need(result == expected_result,
                         'entire original backward OOM, RNG/noise and recovery result replays exactly')


def check_resource_noise(state, native, handle, expected, label, counters):
    if expected['training']:
        return state['check_result'](state, native, handle, expected['saved_noise'], label, counters)
    ctx = state['ctx']
    meta = ctx['prod'].meta(ctx['wire'], native, handle)
    physical, node = ctx['prod'].physical(native, ctx['Memory'], handle, meta)
    state['project'].need(node[72] == 0 and meta['requires_grad'] == 0
                         and len(physical) == meta['storage_bytes'],
                         'actual inference Saved-noise descriptor and entire storage extent')
    state['gate'].audit(state, native, 'resource inference Saved-noise physical consistency')
    return dict(metadata=meta, unused_inference_noise_words_compared=False,
                independent_resource_noise_reference_metadata_claimed=False)
