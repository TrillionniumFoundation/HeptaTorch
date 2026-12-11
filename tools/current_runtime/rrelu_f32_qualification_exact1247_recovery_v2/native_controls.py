#!/usr/bin/env python3
"""RReLU saved-input, mask layouts and gradients, aliases, release and OOM gates."""
import base64
import hashlib
import math
from pathlib import Path
import resource
import struct

SELECTOR = 65560
GRAPH = 81
MASK = (1 << 64) - 1
_state = None
_counters = None


def configure(state, counters):
    global _state, _counters
    _state, _counters = state, counters


def cstrides(shape):
 strides=[0]*len(shape);step=1
 for i in reversed(range(len(shape))):strides[i]=step;step*=max(1,shape[i])
 return strides


def specifications():
 rows=[];lo,hi=[struct.unpack('<Q',struct.pack('<d',v))[0]for v in(.125,1/3)]
 for training in(False,True):
  for label,shape,istr,gstr,extent in(('overlap',(33,6),(0,1),(1,33),6),('dense-singleton',(2,1,3),(1,100,2),(1,100,2),6),('empty',(2,0),(1,2),(1,2),4),('transposed',(3,4),(1,3),(1,3),12),('scalar-view',(),(),(),4)):
   for mode in('repeat','release-root-first','release-view-first','saved-version','output-version','late-error','default-saved-free','release-without-backward','saved-noise-version','release-generator-first','generator-state-change-after-forward'):
    rows.append(dict(index=len(rows),name=label,shape=list(shape),output_shape=list(shape),input_strides=list(istr),seed_strides=list(gstr),extent=extent,mode=mode,direct=False,training=training,wire_training=int(training),lower_word=lo,upper_word=hi,generator_seed=1729))
  for label,shape in(('tail33',(33,)),('empty',(0,)),('scalar',())):
   rows.append(dict(index=len(rows),name='direct-'+label,shape=list(shape),output_shape=list(shape),input_strides=cstrides(shape),seed_strides=cstrides(shape),extent=math.prod(shape),mode='repeat',direct=True,training=training,wire_training=int(training),lower_word=lo,upper_word=hi,generator_seed=1729))
 assert len(rows)==116;return rows


def observe_lifecycle(torch, strict):
    return _state['reference_controls'].observe_lifecycle(torch, strict, _state['reference_gate'])


def execute_lifecycle(state, native, expected, counters):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    rng = state['generator']
    wire, prod, life, memory, old = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory', 'old'))
    need, check, audit = project.need, state['check_result'], state['gate'].audit
    need([r['spec'] for r in expected] == specifications(), 'all116 fixed RReLU lifetime roles')
    results = []
    for row in expected:
        spec = row['spec']
        mode = spec['mode']
        first = native.frames + 1
        native.phase = 'rrelu-control-%02d-%s-create' % (spec['index'], mode)
        baseline = life.counts(native.owner(), memory)
        generator = rng.create(state, native, row['rng_before'], 'lifetime initial Generator')
        generator_live = True
        shape, out = spec['shape'], spec['output_shape']
        root = prod.create(wire, native, 0, shape if spec['direct'] else (spec['extent'],),
                           bytes.fromhex(row['source_hex']), 1)
        root_meta = strict.check_tensor(ctx, native, root, row['root_before'])
        view = root if spec['direct'] else native.run([old.view_packet(wire, root, shape, spec['input_strides'], 0)])[0]['value']
        strict.check_tensor(ctx, native, view, row['input_before'])
        need(native.run([(93, view)])[0]['value'] == 1, 'retain complete RReLU input cotangent')
        target = native.run([state['gate'].command(view, spec, generator)])[0]['value']
        actual_output = check(state, native, target, row['output_before'], 'control-forward', counters, (root_meta,))
        need(actual_output['graph_operation'] == GRAPH and actual_output['graph_parents'][0] != 0
             and actual_output['graph_parents'][1] != 0, 'two RReLU saved input/noise parents')
        after_forward = rng.check(state, native, generator, row['rng_after_forward'], 'lifetime full forward state')
        noise = native.run([(107, target, 1)])[0]['value']
        actual_noise = state['gate'].check_noise(state, native, noise, row, spec['training'], counters)
        seed_raw = bytes.fromhex(row['seed_root_hex'])
        seed_root = prod.create(wire, native, 0, out if spec['direct'] else (len(seed_raw) // 4,), seed_raw, 0)
        seed = seed_root if spec['direct'] else native.run([old.view_packet(wire, seed_root, out, spec['seed_strides'], 0)])[0]['value']
        seed_meta = strict.check_tensor(ctx, native, seed, row['seed'])
        audit(state, native, 'lifecycle forward and saved descriptors')
        root_live = view_live = True
        outputs, noises, publications, rounds = [target], [noise], [], []
        extra = {}
        current_rng = row['rng_after_forward']
        if mode == 'release-root-first':
            strict.release(native, root)
            root_live = False
            before = native.owner()
            native.error([(13, root)], 1)
            need(native.owner() == before, 'stale public tensor rejection preserves complete Owner')
        elif mode == 'release-view-first':
            strict.release(native, view)
            view_live = False
            before = native.owner()
            native.error([(13, view)], 1)
            need(native.owner() == before, 'stale public tensor rejection preserves complete Owner')
        elif mode in ('saved-version', 'saved-noise-version'):
            mutated = root if mode == 'saved-version' else noise
            old_version = prod.meta(wire, native, mutated)['version']
            need(native.run([(95, mutated, 0x3f800000)])[0]['value'] == mutated,
                 'real mutation of selected saved input or saved noise')
            before = native.owner()
            native.error([(29, target, seed)], 6)
            need(native.owner() == before and prod.meta(wire, native, mutated)['version'] == old_version + 1,
                 'saved input/noise Version refusal restores complete Owner')
            need(bool(row['saved_version_error']), 'original actual Torch saved Version refusal')
            rng.check(state, native, generator, current_rng, 'saved Version failure preserves complete RNG')
            target = native.run([state['gate'].command(view, spec, generator)])[0]['value']
            outputs.append(target)
            extra['recovery_output'] = check(state, native, target, row['recovery_output'],
                                             'same-view-new-forward-recovery', counters)
            current_rng = row['rng_after_recovery_forward']
            extra['rng_after_recovery_forward'] = rng.check(state, native, generator, current_rng,
                                                             'same-view recovery complete RNG')
            recovery_noise = native.run([(107, target, 1)])[0]['value']
            noises.append(recovery_noise)
            if spec['training']:
                extra['recovery_saved_noise'] = check(state, native, recovery_noise,
                    row['recovery_saved_noise'], 'same-view recovery complete saved noise', counters)
            else:
                extra['recovery_saved_noise'] = state['gate'].check_noise(
                    state, native, recovery_noise, row, False, counters)
            need(bool(row['old_saved_version_error_after_refresh']),
                 'old reference saved input/noise remains invalid after new same-view forward')
            before = native.owner()
            native.error([(29, outputs[0], seed)], 6)
            need(native.owner() == before, 'new graph does not repair the old saved Version')
            rng.check(state, native, generator, current_rng, 'old saved graph refusal preserves all RNG bytes')
        elif mode == 'output-version':
            need(native.run([(95, target, 0x3f800000)])[0]['value'] == target, 'mutate unsaved RReLU output')
            check(state, native, target, row['mutated_output'], 'mutated-output', counters)
        elif mode == 'late-error':
            for packet, code in (([state['gate'].command(view, spec, generator), (13, 0)], 1),
                                 ([(29, target, seed), (13, 0)], 1),
                                 ([state['gate'].command(view, spec, generator), (3, MASK, view)], 4)):
                before = native.owner()
                native.error(packet, code)
                need(native.owner() == before, 'valid forward/backward prefix restores every Owner byte')
                rng.check(state, native, generator, current_rng, 'late failure exact RNG rollback')
        elif mode == 'generator-state-change-after-forward':
            extra['rng_after_external_reseed'] = rng.seed(state, native, generator, 99173,
                row['rng_after_external_reseed'], 'real manual seed after forward')
            current_rng = row['rng_after_external_reseed']
        elif mode == 'release-generator-first':
            rng.release(state, native, generator)
            generator_live = False
            need(row['rng_after_all_backwards'] is None,
                 'reference deliberately releases Generator before backward')
        first_root_handle = first_retained_handle = None
        first_root_meta = None
        for reference in row['rounds']:
            default = mode == 'default-saved-free'
            command = (58, target, seed, 0) if default else (29, target, seed)
            need(native.run([command])[0]['value'] == (0 if default else 1), 'actual lifecycle RReLU backward')
            audit(state, native, 'lifecycle backward and full cotangent descriptors')
            actual = dict(round=reference['round'])
            if generator_live:
                need(current_rng == row['rng_after_all_backwards'], 'unchanged frozen backward RNG reference')
                actual['rng_after_backward'] = rng.check(state, native, generator, current_rng, 'lifetime backward consumes no RNG')
            if root_live:
                handle = native.run([(91, root)])[0]['value']
                publications.append(handle)
                result = check(state, native, handle, reference['root_gradient'], 'control-root', counters, (root_meta, seed_meta))
                actual['root_gradient'] = result
                if first_root_handle is None:
                    first_root_handle, first_root_meta = handle, result['metadata']
                else:
                    need(reference['same_root_object'] and handle == first_root_handle
                         and all(result['metadata'][k] == first_root_meta[k] for k in ('storage_id', 'version_id')),
                         'repeated backward mutates the same leaf gradient Storage and Version')
                    check(state, native, first_root_handle, reference['first_root_after'], 'first-root-alias', counters)
            if view_live:
                handle = native.run([(91, view)])[0]['value']
                publications.append(handle)
                result = check(state, native, handle, reference['retained_gradient'], 'control-retained', counters, (root_meta, seed_meta))
                actual['retained_gradient'] = result
                if first_retained_handle is None:
                    first_retained_handle = handle
                else:
                    need((handle == first_retained_handle) == reference['same_retained_object'],
                         'retained gradient handle follows actual reference object lifetime')
                    check(state, native, first_retained_handle, reference['first_retained_after'], 'first-retained-alias', counters)
            rounds.append(actual)
        if mode == 'default-saved-free':
            need(bool(row['default_saved_free_refusal']), 'actual Torch second default backward rejection')
            source_meta, target_meta = prod.meta(wire, native, root), prod.meta(wire, native, target)
            source_raw = prod.physical(native, memory, root, source_meta)[0]
            seed_before = prod.meta(wire, native, seed)
            seed_bytes = prod.physical(native, memory, seed, seed_before)[0]
            before = native.owner()
            native.error([(29, target, seed)], 10)
            need(native.owner() == before, 'atomic saved-free refusal restores complete Owner')
            engine = native.run([(58, target, seed, 0)])[0]
            need(engine['value'] == 10 and engine['payload'] == struct.pack('<4Q', 10, 0, 0, GRAPH),
                 'engine protocol preserves precise saved-free status and graph operation')
            check(state, native, first_root_handle, row['rounds'][-1]['root_gradient'], 'saved-free-root-unchanged', counters)
            check(state, native, first_retained_handle, row['rounds'][-1]['retained_gradient'], 'saved-free-retained-unchanged', counters)
            need(prod.meta(wire, native, root) == source_meta and prod.meta(wire, native, target) == target_meta
                 and prod.meta(wire, native, seed) == seed_before
                 and prod.physical(native, memory, root, source_meta)[0] == source_raw
                 and prod.physical(native, memory, seed, seed_before)[0] == seed_bytes,
                 'engine diagnostic progress preserves all public metadata, gradients and source/seed bytes')
            audit(state, native, 'saved-free error and successful diagnostic protocol')
        if root_live:
            strict.check_tensor(ctx, native, root, row['root_after'])
        if view_live:
            strict.check_tensor(ctx, native, view, row['input_after'])
        strict.check_tensor(ctx, native, seed, row['seed_after'])
        need(row['saved_input_shares_storage'] and row['saved_input'] == row['input_before'],
             'actual SavedTensor retains complete original input layout and Version')
        if generator_live:
            extra['rng_after_all_backwards'] = rng.check(state, native, generator,
                row['rng_after_all_backwards'], 'final lifetime complete Generator state')
        else:
            extra['rng_after_all_backwards'] = None
        if spec['direct']:
            need(len(row['rounds']) == 2 and [r['root_gradient']['version'] for r in row['rounds']] == [0, 1],
                 'fresh RReLU input gradient and real repeated leaf accumulation Versions')
            before = native.owner()
            native.error([(41, first_root_handle), (41, first_root_handle)], 1)
            need(native.owner() == before, 'duplicate publication release is an atomic rejection')
            check(state, native, first_root_handle, row['rounds'][-1]['root_gradient'], 'publication-after-refusal', counters)
        releases = publications + outputs + noises + [seed]
        if seed_root != seed:
            releases.append(seed_root)
        if view_live and view != root:
            releases.append(view)
        if root_live:
            releases.append(root)
        strict.release(native, *dict.fromkeys(releases))
        if generator_live:
            rng.release(state, native, generator)
        before = native.owner()
        native.error([state['gate'].command(view, spec, generator)], 1)
        need(native.owner() == before, 'stale RReLU input/Generator rejection preserves complete Owner')
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        audit(state, native, 'lifecycle complete release and stale handle rejection')
        results.append(dict(index=spec['index'], mode=mode, first_frame=first,
                            last_frame=native.frames, rounds=rounds, terminal_counts=terminal,
                            training=spec['training'], output=actual_output, saved_noise=actual_noise,
                            rng_after_forward=after_forward, **extra))
    need(len(results) == 116, 'all116 actual RReLU lifetime cases')
    return results


def lifecycle(torch, native, ctx, output):
    expected = observe_lifecycle(torch, _state['strict'])
    _state['strict'].dump(output / 'lifecycle-reference.json', expected)
    actual = execute_lifecycle(_state, native, expected, _counters)
    _state['strict'].dump(output / 'lifecycle.json', actual)
    return actual


def resource_reference(state, torch, training):
    return state['reference_controls'].resource_reference(torch, state['strict'], state['reference_gate'], training, 'forward')

def resource_create(state, native, expected):
    ctx = state['ctx']
    wire, prod, life, memory, old = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory', 'old'))
    baseline = life.counts(native.owner(), memory)
    native.phase = 'rrelu-forward-resource-create'
    generator = state['generator'].create(state, native, expected['rng_before'], 'resource initial Generator')
    root = prod.create(wire, native, 0, (expected['extent'],), bytes.fromhex(expected['source_hex']), 1)
    view = native.run([old.view_packet(wire, root, expected['shape'], expected['strides'], 0)])[0]['value']
    state['strict'].check_tensor(ctx, native, view, expected['input'])
    state['generator'].check(state, native, generator, expected['rng_before'], 'resource input construction RNG')
    state['gate'].audit(state, native, 'resource input and Generator construction')
    return root, view, generator, baseline

def resource_pressure(state,native,packet,expected_attempt=None):
    wire=state["ctx"]["wire"];need=state["project"].need
    held=[];refusal=None;native.phase="rrelu-forward-resource-pressure"
    for attempt in range(1,129):
        before=native.owner()
        status,records=wire.parse(native.exchange(packet))
        if status:
            need(status==3 and records==[] and native.owner()==before,
                 "real OOM status3 returns no records and restores the complete Owner")
            refusal=dict(attempt=attempt,frame=native.frames,status=status,owner_bytes=len(before['bytes']),owner_sha256=state['strict'].sha(before['bytes']));break
        need(len(records)==1 and records[0]["opcode"]==3,"actual successful pressure allocation")
        held.append(records[0]["value"])
    need(bool(held) and refusal is not None and (expected_attempt is None or refusal["attempt"]==expected_attempt),
         "bounded physical pressure reaches the exact recorded native allocation refusal")
    return held,refusal

def resource_recover(state, native, expected, root, view, generator, baseline, held, counters):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    wire, prod, life, memory = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory'))
    rng, gate, check = state['generator'], state['gate'], state['check_result']
    native.phase = 'rrelu-forward-resource-recovery'
    pressure_rng = exported_generator(state, native, generator)
    first_pressure = check(state, native, held[0], expected['forward'], 'first-successful-pressure-forward', counters)
    first_noise = native.run([(107, held[0], 1)])[0]['value']
    pressure_noise = check_resource_noise(state, native, first_noise, expected, 'first-pressure-saved-noise', counters)
    restored = rng.restore(state, native, generator, expected['rng_before'], 'explicit frozen RNG reset before recovery')
    target = native.run([gate.command(view, expected, generator)])[0]['value']
    actual_forward = check(state, native, target, expected['forward'], 'resource-forward', counters)
    forward_rng = rng.check(state, native, generator, expected['rng_after_forward'], 'recovery forward complete RNG')
    noise = native.run([(107, target, 1)])[0]['value']
    actual_noise = check_resource_noise(state, native, noise, expected, 'recovery-saved-noise', counters)
    seed = prod.create(wire, native, 0, expected['output_shape'], bytes.fromhex(expected['seed_raw_hex']), 0)
    strict.check_tensor(ctx, native, seed, expected['seed'])
    project.need(native.run([(29, target, seed)])[0]['value'] == 1, 'backward after real forward allocation refusal')
    backward_rng = rng.check(state, native, generator, expected['rng_after_backward'], 'recovery backward complete RNG unchanged')
    actual = native.run([(11, root)])[0]
    project.need(actual['value'] == expected['extent'], 'complete OOM recovery root cotangent')
    state['compare'](actual['payload'], bytes.fromhex(expected['root_gradient']['logical_hex']), 'resource-root-gradient', counters)
    grad = native.run([(91, root)])[0]['value']
    gradient = check(state, native, grad, expected['root_gradient'], 'resource-root-metadata', counters)
    strict.check_tensor(ctx, native, view, expected['input'])
    strict.check_tensor(ctx, native, seed, expected['seed'])
    gate.audit(state, native, 'forward resource exact RNG/noise/gradient recovery')
    native.phase = 'rrelu-forward-resource-release'
    strict.release(native, *dict.fromkeys([*held, first_noise, grad, noise, target, seed, view, root]))
    rng.release(state, native, generator)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    gate.audit(state, native, 'forward resource complete tensor and Generator release')
    return dict(terminal_counts=terminal, rng_after_pressure_observed=pressure_rng,
        pressure_rng_is_reference_observation=False, first_pressure_output=first_pressure,
        first_pressure_saved_noise=pressure_noise, rng_reset_before_recovery=restored,
        recovery_forward=actual_forward, recovery_saved_noise=actual_noise,
        rng_after_forward=forward_rng, rng_after_backward=backward_rng, root_gradient=gradient)

def forward_resource(state,torch,native,ctx,output,training):
    strict=state["strict"];need=state["project"].need
    need(state is _state and type(training) is bool,"one configured RReLU resource role")
    expected=resource_reference(state,torch,training);strict.dump(output/"resource-reference.json",expected)
    root,view,generator,baseline=resource_create(state,native,expected)
    packet=ctx["wire"].packet([state["gate"].command(view,expected,generator)])
    before_limits=Path("/proc/%d/limits"%native.pid).read_bytes()
    before_status=Path("/proc/%d/status"%native.pid).read_bytes()
    (output/"resource-limits-before.txt").write_bytes(before_limits)
    (output/"resource-status-before.txt").write_bytes(before_status)
    original_limit=resource.prlimit(native.pid,resource.RLIMIT_AS)
    restricted=strict.vm_size(native.pid)+65536
    try:
        resource.prlimit(native.pid,resource.RLIMIT_AS,(restricted,original_limit[1]))
        (output/"resource-limits-restricted.txt").write_bytes(Path("/proc/%d/limits"%native.pid).read_bytes())
        held,refusal=resource_pressure(state,native,packet)
    finally:resource.prlimit(native.pid,resource.RLIMIT_AS,original_limit)
    after_limits=Path("/proc/%d/limits"%native.pid).read_bytes()
    (output/"resource-limits-after.txt").write_bytes(after_limits)
    need(after_limits==before_limits,"actual native address-space limit restored exactly")
    recovered=resource_recover(state,native,expected,root,view,generator,baseline,held,_counters)
    result=dict(**refusal,request_sha256=strict.sha(packet),native_limit_bytes=restricted,
        successful_pressure_allocations=len(held),training=training,recovery_forward_succeeded=True,
        recovery_backward_succeeded=True,**recovered)
    strict.dump(output/"resource.json",result)
    return result

def replay_resource(state, native, expected, result, counters):
    root, view, generator, baseline = resource_create(state, native, expected)
    packet = state['ctx']['wire'].packet([state['gate'].command(view, expected, generator)])
    held, refusal = resource_pressure(state, native, packet, result['attempt'])
    recovered = resource_recover(state, native, expected, root, view, generator, baseline, held, counters)
    expected_result = dict(**refusal, request_sha256=state['strict'].sha(packet),
        native_limit_bytes=result['native_limit_bytes'], successful_pressure_allocations=len(held),
        training=expected['training'], recovery_forward_succeeded=True, recovery_backward_succeeded=True,
        **recovered)
    state['project'].need(result == expected_result,
        'entire original forward OOM, RNG/noise recovery and cleanup result replays exactly')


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


def exported_generator(state, native, handle):
    row = native.run([(63, handle)])[0]
    state['project'].need(row['value'] == 5056 and len(row['payload']) == 5056,
                          'entire actual pressure Generator observation')
    raw = row['payload']
    state['project'].need(native.run([(62, handle)])[0]['value'] == struct.unpack_from('<Q', raw)[0],
                          'observed initial seed agrees with all exported pressure-state bytes')
    return dict(bytes=5056, sha256=hashlib.sha256(raw).hexdigest(), base64=base64.b64encode(raw).decode())
