#!/usr/bin/env python3
"""Actual OS-limited PReLU forward/backward allocation refusal and recovery."""
from pathlib import Path
import resource


def specification(cases, backward):
    shape = (256, 512) if backward else (64, 128)
    return cases.case(0, 'backward-resource' if backward else 'forward-resource',
        cases.tensor(shape, (shape[1] * 2, 1), 1, 'tracked-view', True),
        cases.tensor((shape[1],), (3,), 2, 'tracked-view', True, phase=3),
        cases.seed(shape, cases.contiguous(shape), 0, phase=5))


def reference(torch, strict, cases, gate, backward):
    spec = specification(cases, backward)
    return dict(spec=spec, reference=gate.observe(torch, strict, spec))


def create(state, native, expected, backward):
    ctx, gate = state['ctx'], state['gate']
    baseline = ctx['life'].counts(native.owner(), ctx['Memory'])
    prefix = 'backward-resource' if backward else 'resource'
    native.phase = 'prelu-' + prefix + '-create'
    spec, row = expected['spec'], expected['reference']
    roots, values, meta = gate.native_inputs(state, native, spec, row)
    for handle in dict.fromkeys(values.values()):
        state['project'].need(native.run([(93, handle)])[0]['value'] == 1, 'retain both resource-case inputs')
    target = seed = seed_root = None
    if backward:
        target = native.run([(3, gate.SELECTOR, values['input'], values['weight'])])[0]['value']
        seed_root, seed, _ = gate.native_seed(state, native, spec['seed'], row)
    gate.audit(state, native, 'resource-case complete two-input construction')
    return dict(roots=roots, values=values, meta=meta, target=target, seed=seed, seed_root=seed_root,
                baseline=baseline, prefix=prefix, backward=backward)


def refuse(state, native, handles, expected_attempt=None):
    gate, need, wire = state['gate'], state['project'].need, state['ctx']['wire']
    backward = handles['backward']
    packet = wire.packet([(29, handles['target'], handles['seed'])] if backward else
                          [(3, gate.SELECTOR, handles['values']['input'], handles['values']['weight'])])
    held, refusal = [], None
    native.phase = 'prelu-' + handles['prefix'] + '-pressure'
    for attempt in range(1, 2 if backward else 129):
        before = native.owner()
        status, rows = wire.parse(native.exchange(packet))
        if status:
            need(status == 3 and rows == [] and native.owner() == before,
                 'actual address-space refusal restores every original Owner byte')
            refusal = dict(attempt=attempt, frame=native.frames, status=status,
                           request_sha256=state['strict'].sha(packet))
            break
        need(not backward and len(rows) == 1 and rows[0]['opcode'] == 3,
             'backward must actually refuse; only forward pressure may allocate before refusal')
        held.append(rows[0]['value'])
    need(refusal is not None and (expected_attempt is None or refusal['attempt'] == expected_attempt),
         'bounded real native allocation pressure reaches the exact saved refusal')
    return held, refusal


def recover(state, native, expected, handles, held, counters):
    ctx, gate, strict, need = state['ctx'], state['gate'], state['strict'], state['project'].need
    spec, row = expected['spec'], expected['reference']
    roots, values, target, seed, seed_root = (handles[k] for k in ('roots', 'values', 'target', 'seed', 'seed_root'))
    native.phase = 'prelu-' + handles['prefix'] + '-recovery'
    if target is None:
        target = native.run([(3, gate.SELECTOR, values['input'], values['weight'])])[0]['value']
        seed_root, seed, _ = gate.native_seed(state, native, spec['seed'], row)
    gate.check_result(state, native, target, row['output'], 'allocation-recovery-forward', counters)
    need(native.run([(29, target, seed)])[0]['value'] == 1, 'both actual gradients after restoring the native limit')
    publications = []
    for role in gate.ROLES:
        for name, source in (('root', roots[role]), ('retained', values[role])):
            want = row['gradients'][role][name]
            handle = native.run([(91, source)])[0]['value']
            need(want is not None and handle != 0, 'both root and retained recovery gradients exist')
            gate.check_result(state, native, handle, want, 'resource-' + role + '/' + name, counters)
            publications.append(handle)
            if name == 'root':
                actual = native.run([(11, source)])[0]
                need(actual['value'] == want['numel'], 'complete recovered input/weight physical-root gradient')
                gate.compare(actual['payload'], bytes.fromhex(want['logical_hex']), 'resource-root-words', counters)
        strict.check_tensor(ctx, native, roots[role], row['roots'][role])
        strict.check_tensor(ctx, native, values[role], row['inputs'][role])
    strict.check_tensor(ctx, native, seed, row['seed'])
    strict.check_tensor(ctx, native, seed_root, row['seed_root'])
    gate.audit(state, native, 'both inputs and weight reduction after actual OOM recovery')
    native.phase = 'prelu-' + handles['prefix'] + '-release'
    strict.release(native, *dict.fromkeys([*held, *publications, target, seed, seed_root,
                                         *roots.values(), *values.values()]))
    terminal = ctx['life'].counts(native.owner(), ctx['Memory'])
    ctx['life'].assert_results(handles['baseline'], terminal, 0)
    gate.audit(state, native, 'complete OOM recovery release')
    return terminal


def execute(state, torch, native, output, counters, backward):
    strict, need = state['strict'], state['project'].need
    prefix = 'backward-resource' if backward else 'resource'
    expected = reference(torch, strict, state['cases_module'], state['gate'], backward)
    strict.dump(output / (prefix + '-reference.json'), expected)
    handles = create(state, native, expected, backward)
    before_limits = Path('/proc/%d/limits' % native.pid).read_bytes()
    before_status = Path('/proc/%d/status' % native.pid).read_bytes()
    (output / (prefix + '-limits-before.txt')).write_bytes(before_limits)
    (output / (prefix + '-status-before.txt')).write_bytes(before_status)
    original = resource.prlimit(native.pid, resource.RLIMIT_AS)
    restricted = strict.vm_size(native.pid) + 65536
    try:
        resource.prlimit(native.pid, resource.RLIMIT_AS, (restricted, original[1]))
        (output / (prefix + '-limits-restricted.txt')).write_bytes(Path('/proc/%d/limits' % native.pid).read_bytes())
        held, refusal = refuse(state, native, handles)
    finally:
        resource.prlimit(native.pid, resource.RLIMIT_AS, original)
    after = Path('/proc/%d/limits' % native.pid).read_bytes()
    (output / (prefix + '-limits-after.txt')).write_bytes(after)
    need(after == before_limits, 'native OS limit restored byte-for-byte')
    terminal = recover(state, native, expected, handles, held, counters)
    result = dict(**refusal, native_limit_bytes=restricted, successful_pressure_allocations=len(held),
                  recovery_forward_succeeded=True, recovery_backward_succeeded=True, terminal_counts=terminal)
    strict.dump(output / (prefix + '.json'), result)
    return result


def replay(state, native, expected, result, counters, backward):
    handles = create(state, native, expected, backward)
    held, refusal = refuse(state, native, handles, result['attempt'])
    terminal = recover(state, native, expected, handles, held, counters)
    state['project'].need(all(result[k] == value for k, value in refusal.items()) and
        result['successful_pressure_allocations'] == len(held) and result['recovery_forward_succeeded'] is True and
        result['recovery_backward_succeeded'] is True and result['terminal_counts'] == terminal,
        'every recorded real OOM, numeric recovery and release predicate replays exactly')
