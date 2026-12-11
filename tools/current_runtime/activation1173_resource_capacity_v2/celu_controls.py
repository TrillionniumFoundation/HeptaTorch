#!/usr/bin/env python3
"""CELU saved-input, saved-input layouts and gradients, aliases, release and OOM gates."""
import math
from pathlib import Path
import resource
import struct

SELECTOR = 65558
GRAPH = 79
MASK = (1 << 64) - 1
_state = None
_counters = None


def configure(state, counters):
    global _state, _counters
    _state, _counters = state, counters


def cstrides(shape):
    strides = [0] * len(shape)
    step = 1
    for axis in range(len(shape) - 1, -1, -1):
        strides[axis] = step
        step *= max(1, shape[axis])
    return strides


def specifications():
    rows = []
    for label, shape, istr, gstr, extent in (
        ('overlap', (33, 6), (0, 1), (1, 33), 6),
        ('dense-singleton', (2, 1, 3), (1, 100, 2), (1, 100, 2), 6),
        ('empty', (2, 0), (1, 2), (1, 2), 4),
        ('transposed', (3, 4), (1, 3), (1, 3), 12),
        ('scalar-view', (), (), (), 4)):
        for mode in ('repeat', 'release-root-first', 'release-view-first', 'saved-version',
                     'output-version', 'late-error', 'default-saved-free', 'release-without-backward'):
            rows.append(dict(index=len(rows), name=label, shape=list(shape), output_shape=list(shape),
                input_strides=list(istr), seed_strides=list(gstr), extent=extent,
                mode=mode, direct=False))
    for label, shape in (('tail33', (33,)), ('empty', (0,)), ('scalar', ())):
        rows.append(dict(index=len(rows), name='direct-' + label, shape=list(shape), output_shape=list(shape),
            input_strides=cstrides(shape), seed_strides=cstrides(shape), extent=math.prod(shape),
            mode='repeat', direct=True))
    assert len(rows) == 43
    original = rows
    rows = []
    for alpha_word in (0x3ff0000000000000, 0x3fe0000000000000):
        for source in original:
            rows.append(dict(source, index=len(rows), original_role=source['index'], alpha_word=alpha_word))
    assert len(rows) == 86
    return rows


def observe_lifecycle(torch, strict):
    rows = []
    for spec in specifications():
        shape, out = spec['shape'], spec['output_shape']
        raw = struct.pack('<f', -.5) * spec['extent']
        root = strict.tensor(torch, raw)
        if spec['direct']:
            root = root.reshape(shape)
        root.requires_grad_()
        view = root if spec['direct'] else torch.as_strided(root, shape, spec['input_strides'], 0)
        view.retain_grad()
        seed_extent = math.prod(out) if spec['direct'] else (
            4 if math.prod(out) == 0 else 1 + sum((n - 1) * s for n, s in zip(out, spec['seed_strides'])))
        seed_raw = struct.pack('<f', 2.) * seed_extent
        seed_root = strict.tensor(torch, seed_raw)
        seed = seed_root.reshape(out) if spec['direct'] else torch.as_strided(seed_root, out, spec['seed_strides'], 0)
        target = torch.nn.functional.celu(view, alpha=struct.unpack('<d', struct.pack('<Q', spec['alpha_word']))[0])
        saved = target.grad_fn._saved_self
        assert saved.untyped_storage()._cdata == view.untyped_storage()._cdata
        result = dict(spec=spec, source_hex=raw.hex(), seed_root_hex=seed_raw.hex(),
            input_before=strict.snapshot(view), root_before=strict.snapshot(root), seed=strict.snapshot(seed),
            output_before=strict.snapshot(target), saved_input=strict.snapshot(saved),
            saved_input_shares_storage=True, rounds=[])
        if spec['mode'] == 'saved-version':
            with torch.no_grad():
                root.add_(1)
            refusal = None
            try:
                target.backward(seed, retain_graph=True)
            except RuntimeError as exc:
                refusal = str(exc)
            assert refusal is not None and root.grad is None and view.grad is None
            result['saved_version_error'] = refusal
            old_target = target
            target = torch.nn.functional.celu(view, alpha=struct.unpack('<d', struct.pack('<Q', spec['alpha_word']))[0])
            result['recovery_output'] = strict.snapshot(target)
            refusal = None
            try:
                old_target.backward(seed, retain_graph=True)
            except RuntimeError as exc:
                refusal = str(exc)
            assert refusal is not None and root.grad is None and view.grad is None
            result['old_saved_version_error_after_refresh'] = refusal
        elif spec['mode'] == 'output-version':
            with torch.no_grad():
                target.add_(1)
            result['mutated_output'] = strict.snapshot(target)
        first_root = first_retained = None
        rounds = 0 if spec['mode'] == 'release-without-backward' else (2 if spec['mode'] == 'repeat' else 1)
        for number in range(rounds):
            target.backward(seed, retain_graph=spec['mode'] != 'default-saved-free')
            result['rounds'].append(dict(round=number + 1,
                root_gradient=strict.snapshot(root.grad), retained_gradient=strict.snapshot(view.grad),
                same_root_object=first_root is root.grad, same_retained_object=first_retained is view.grad,
                first_root_after=None if first_root is None else strict.snapshot(first_root),
                first_retained_after=None if first_retained is None else strict.snapshot(first_retained)))
            if first_root is None:
                first_root = root.grad
            if first_retained is None:
                first_retained = view.grad
        if spec['mode'] == 'default-saved-free':
            before = (strict.snapshot(root.grad), strict.snapshot(view.grad))
            refusal = None
            try:
                target.backward(seed)
            except RuntimeError as exc:
                refusal = str(exc)
            assert refusal is not None and before == (strict.snapshot(root.grad), strict.snapshot(view.grad))
            result['default_saved_free_refusal'] = refusal
        result.update(input_after=strict.snapshot(view), root_after=strict.snapshot(root),
                      seed_after=strict.snapshot(seed))
        rows.append(result)
    return rows


def execute_lifecycle(state, native, expected, counters):
    ctx, strict, project = state['ctx'], state['strict'], state['project']
    wire, prod, life, memory, old = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory', 'old'))
    need, check, audit = project.need, state['check_result'], state['gate'].audit
    need([r['spec'] for r in expected] == specifications(), 'all86 fixed CELU lifetime roles')
    results = []
    for row in expected:
        spec = row['spec']
        mode = spec['mode']
        first = native.frames + 1
        native.phase = 'celu-control-%02d-%s-create' % (spec['index'], mode)
        baseline = life.counts(native.owner(), memory)
        shape, out = spec['shape'], spec['output_shape']
        root = prod.create(wire, native, 0, shape if spec['direct'] else (spec['extent'],),
                           bytes.fromhex(row['source_hex']), 1)
        root_meta = prod.meta(wire, native, root)
        view = root if spec['direct'] else native.run([old.view_packet(wire, root, shape, spec['input_strides'], 0)])[0]['value']
        strict.check_tensor(ctx, native, view, row['input_before'])
        need(native.run([(93, view)])[0]['value'] == 1, 'retain complete CELU input cotangent')
        target = native.run([state['gate'].command(view, spec)])[0]['value']
        actual_output = check(state, native, target, row['output_before'], 'control-forward', counters, (root_meta,))
        need(actual_output['graph_operation'] == GRAPH and actual_output['graph_parents'][0] != 0
             and actual_output['graph_parents'][1] == 0, 'one CELU saved-input parent')
        seed_raw = bytes.fromhex(row['seed_root_hex'])
        seed_root = prod.create(wire, native, 0, out if spec['direct'] else (len(seed_raw) // 4,), seed_raw, 0)
        seed = seed_root if spec['direct'] else native.run([old.view_packet(wire, seed_root, out, spec['seed_strides'], 0)])[0]['value']
        seed_meta = strict.check_tensor(ctx, native, seed, row['seed'])
        audit(state, native, 'lifecycle forward and saved descriptors')
        root_live = view_live = True
        outputs, publications, rounds = [target], [], []
        if mode == 'release-root-first':
            strict.release(native, root)
            root_live = False
            native.error([(13, root)], 1)
        elif mode == 'release-view-first':
            strict.release(native, view)
            view_live = False
            native.error([(13, view)], 1)
        elif mode == 'saved-version':
            need(native.run([(95, root, 0x3f800000)])[0]['value'] == root, 'saved input mutation')
            before = native.owner()
            native.error([(29, target, seed)], 6)
            need(native.owner() == before and prod.meta(wire, native, root)['version'] == 1,
                 'saved-version rejection restores complete Owner')
            target = native.run([state['gate'].command(view, spec)])[0]['value']
            outputs.append(target)
            check(state, native, target, row['recovery_output'], 'same-view-new-forward-recovery', counters)
            need(bool(row['old_saved_version_error_after_refresh']), 'old reference saved input remains invalid')
            before = native.owner()
            native.error([(29, outputs[0], seed)], 6)
            need(native.owner() == before, 'same-view refresh preserves old saved-version refusal')
        elif mode == 'output-version':
            need(native.run([(95, target, 0x3f800000)])[0]['value'] == target, 'mutate unsaved CELU output')
            check(state, native, target, row['mutated_output'], 'mutated-output', counters)
        elif mode == 'late-error':
            for packet, code in (([state['gate'].command(view, spec), (13, 0)], 1),
                                 ([(29, target, seed), (13, 0)], 1),
                                 ([state['gate'].command(view, spec), (3, MASK, view)], 4)):
                before = native.owner()
                native.error(packet, code)
                need(native.owner() == before, 'valid forward/backward prefix restores every Owner byte')
        first_root_handle = first_retained_handle = None
        first_root_meta = None
        for reference in row['rounds']:
            default = mode == 'default-saved-free'
            command = (58, target, seed, 0) if default else (29, target, seed)
            need(native.run([command])[0]['value'] == (0 if default else 1), 'actual lifecycle CELU backward')
            audit(state, native, 'lifecycle backward and full cotangent descriptors')
            actual = dict(round=reference['round'])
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
        if spec['direct']:
            need(len(row['rounds']) == 2 and [r['root_gradient']['version'] for r in row['rounds']] == [0, 1],
                 'fresh CELU input gradient and real repeated leaf accumulation Versions')
            before = native.owner()
            native.error([(41, first_root_handle), (41, first_root_handle)], 1)
            need(native.owner() == before, 'duplicate publication release is an atomic rejection')
            check(state, native, first_root_handle, row['rounds'][-1]['root_gradient'], 'publication-after-refusal', counters)
        releases = publications + outputs + [seed]
        if seed_root != seed:
            releases.append(seed_root)
        if view_live and view != root:
            releases.append(view)
        if root_live:
            releases.append(root)
        strict.release(native, *dict.fromkeys(releases))
        native.error([state['gate'].command(view, spec)], 1)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        audit(state, native, 'lifecycle complete release and stale handle rejection')
        results.append(dict(index=spec['index'], mode=mode, first_frame=first,
                            last_frame=native.frames, rounds=rounds, terminal_counts=terminal))
    need(len(results) == 86, 'all86 actual CELU lifetime cases')
    return results


def lifecycle(torch, native, ctx, output):
    expected = observe_lifecycle(torch, _state['strict'])
    _state['strict'].dump(output / 'lifecycle-reference.json', expected)
    actual = execute_lifecycle(_state, native, expected, _counters)
    _state['strict'].dump(output / 'lifecycle.json', actual)
    return actual


def resource_reference(torch,strict,alpha_word):
    shape,strides,extent=(64,128),(256,1),16256
    source=struct.pack("<f",-0.5)*extent
    root=strict.tensor(torch,source).requires_grad_()
    view=torch.as_strided(root,shape,strides,0)
    target=torch.nn.functional.celu(view,alpha=struct.unpack('<d',struct.pack('<Q',alpha_word))[0])
    output_shape=shape
    seed_raw=struct.pack("<f",1.0)*math.prod(output_shape)
    seed=strict.tensor(torch,seed_raw).reshape(output_shape)
    target.backward(seed)
    return dict(alpha_word=alpha_word,shape=list(shape),output_shape=list(output_shape),strides=list(strides),extent=extent,source_hex=source.hex(),
        forward=strict.snapshot(target),seed_raw_hex=seed_raw.hex(),seed=strict.snapshot(seed),
        root_gradient=strict.snapshot(root.grad),input=strict.snapshot(view))

def resource_create(state,native,expected):
    ctx=state["ctx"];wire,prod,life,memory,old=(ctx[k] for k in ("wire","prod","life","Memory","old"))
    baseline=life.counts(native.owner(),memory)
    native.phase="celu-forward-resource-create"
    root=prod.create(wire,native,0,(expected["extent"],),bytes.fromhex(expected["source_hex"]),1)
    view=native.run([old.view_packet(wire,root,expected["shape"],expected["strides"],0)])[0]["value"]
    return root,view,baseline

def resource_pressure(state,native,packet,expected_attempt=None):
    wire=state["ctx"]["wire"];need=state["project"].need
    held=[];refusal=None;native.phase="celu-forward-resource-pressure"
    for attempt in range(1,129):
        before=native.owner()
        status,records=wire.parse(native.exchange(packet))
        if status:
            need(status==3 and records==[] and native.owner()==before,
                 "real OOM status3 returns no records and restores the complete Owner")
            refusal=dict(attempt=attempt,frame=native.frames,status=status);break
        need(len(records)==1 and records[0]["opcode"]==3,"actual successful pressure allocation")
        held.append(records[0]["value"])
    need(bool(held) and refusal is not None and (expected_attempt is None or refusal["attempt"]==expected_attempt),
         "bounded physical pressure reaches the exact recorded native allocation refusal")
    return held,refusal

def resource_recover(state,native,expected,root,view,baseline,held,counters):
    ctx,strict,project=state["ctx"],state["strict"],state["project"]
    wire,prod,life,memory=(ctx[k] for k in ("wire","prod","life","Memory"))
    native.phase="celu-forward-resource-recovery"
    target=native.run([state["gate"].command(view,expected)])[0]["value"]
    state["check_result"](state,native,target,expected["forward"],"resource-forward",counters)
    seed=prod.create(wire,native,0,expected["output_shape"],bytes.fromhex(expected["seed_raw_hex"]),0)
    strict.check_tensor(ctx,native,seed,expected["seed"])
    project.need(native.run([(29,target,seed)])[0]["value"]==1,"backward after real allocation refusal")
    actual=native.run([(11,root)])[0]
    project.need(actual["value"]==expected["extent"],"complete OOM recovery root cotangent")
    state["compare"](actual["payload"],bytes.fromhex(expected["root_gradient"]["logical_hex"]),
                     "resource-root-gradient",counters)
    grad=native.run([(91,root)])[0]["value"]
    state["check_result"](state,native,grad,expected["root_gradient"],"resource-root-metadata",counters)
    strict.check_tensor(ctx,native,view,expected["input"])
    native.phase="celu-forward-resource-release"
    strict.release(native,*held,grad,target,seed,view,root)
    terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0)
    return terminal

def forward_resource(torch,native,ctx,output,alpha_word):
    state=_state;strict=state["strict"];need=state["project"].need
    expected=resource_reference(torch,strict,alpha_word);strict.dump(output/"resource-reference.json",expected)
    root,view,baseline=resource_create(state,native,expected)
    packet=ctx["wire"].packet([state["gate"].command(view,expected)])
    before_limits=Path("/proc/%d/limits"%native.pid).read_bytes()
    before_status=Path("/proc/%d/status"%native.pid).read_bytes()
    (output/"resource-limits-before.txt").write_bytes(before_limits)
    (output/"resource-status-before.txt").write_bytes(before_status)
    original_limit=resource.prlimit(native.pid,resource.RLIMIT_AS)
    restricted=state["resource_capacity"].capture(native,output,"resource",before_limits,before_status,original_limit)["native_limit_bytes"]
    try:
        resource.prlimit(native.pid,resource.RLIMIT_AS,(restricted,original_limit[1]))
        (output/"resource-limits-restricted.txt").write_bytes(Path("/proc/%d/limits"%native.pid).read_bytes())
        held,refusal=resource_pressure(state,native,packet)
    finally:resource.prlimit(native.pid,resource.RLIMIT_AS,original_limit)
    after_limits=Path("/proc/%d/limits"%native.pid).read_bytes()
    (output/"resource-limits-after.txt").write_bytes(after_limits)
    need(after_limits==before_limits,"actual native address-space limit restored exactly")
    terminal=resource_recover(state,native,expected,root,view,baseline,held,_counters)
    result=dict(**refusal,request_sha256=strict.sha(packet),native_limit_bytes=restricted,
        successful_pressure_allocations=len(held),alpha_word=alpha_word,recovery_forward_succeeded=True,
        recovery_backward_succeeded=True,terminal_counts=terminal)
    strict.dump(output/"resource.json",result)
    return result

def replay_resource(state,native,expected,result,counters):
    root,view,baseline=resource_create(state,native,expected)
    packet=state["ctx"]["wire"].packet([state["gate"].command(view,expected)])
    held,refusal=resource_pressure(state,native,packet,result["attempt"])
    terminal=resource_recover(state,native,expected,root,view,baseline,held,counters)
    state["project"].need(all(result[k]==v for k,v in refusal.items())
        and result["request_sha256"]==state["strict"].sha(packet)
        and result["successful_pressure_allocations"]==len(held)
        and result["recovery_forward_succeeded"] is True
        and result["recovery_backward_succeeded"] is True
        and result["terminal_counts"]==terminal,"all original OOM, recovery and cleanup results")
    validate_resource_result(result,refusal,state["strict"].sha(packet),result["native_limit_bytes"],
        len(held),expected["alpha_word"],terminal)


def validate_resource_result(result, refusal, request_sha256, native_limit_bytes,
                             successful_pressure_allocations, alpha_word, terminal):
    expected = dict(**refusal, request_sha256=request_sha256, native_limit_bytes=native_limit_bytes,
        successful_pressure_allocations=successful_pressure_allocations, alpha_word=alpha_word,
        recovery_forward_succeeded=True, recovery_backward_succeeded=True, terminal_counts=terminal)
    if result != expected:
        raise AssertionError('entire forward resource result including every field')
