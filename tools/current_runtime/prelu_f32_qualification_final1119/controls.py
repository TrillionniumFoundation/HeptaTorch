#!/usr/bin/env python3
"""Both PReLU SavedTensor lifetimes, aliasing, repeated backward and rollback."""
import math
import struct

SELECTOR, GRAPH = 65556, 77
ROLES = ('input', 'weight')
_cases = None
_gate = None


def configure(cases, gate):
    global _cases, _gate
    _cases, _gate = cases, gate


def specifications():
    c = _cases
    rows = []
    shapes = [('matrix', (2, 3), (3, 1)), ('transpose', (2, 3), (1, 2)),
              ('singleton', (2, 1, 6), (1, 100, 2)), ('overlap', (4, 3), (0, 1)),
              ('empty', (2, 0, 3), (3, 3, 1))]
    def add(label, shape, strides, mode, gx=True, gw=True, leaf='tracked-view', alias='distinct'):
        channel = shape[1] if len(shape) > 1 else 1
        x = c.tensor(shape, strides, 1, leaf, gx, phase=1)
        w = c.tensor((channel,), (3,), 2, leaf, gw, phase=4)
        if alias == 'same-node':
            x = c.tensor(shape, mode='root', requires=gx, words=[c.word(-.5)])
            w = dict(x)
        elif alias == 'shared-storage':
            n = max(c.extent(shape, strides, 1), c.extent((channel,), (3,), 2)) + 2
            words = [c.word((i % 7 - 3) / 4) for i in range(n)]
            x = c.tensor(shape, strides, 1, 'view', gx, words)
            w = c.tensor((channel,), (3,), 2, 'view', gw, words)
        g = c.seed(shape, c.ordered(shape, range(len(shape))), 1, phase=3)
        rows.append(dict(index=len(rows), name=label, mode=mode,
                         case=c.case(len(rows), 'lifecycle', x, w, g, alias)))
    for label, shape, strides in shapes:
        for mode in ('repeat', 'release-input-root-first', 'release-input-view-first',
                     'release-weight-root-first', 'release-weight-view-first', 'output-version',
                     'late-error', 'default-saved-free', 'release-without-backward'):
            add(label, shape, strides, mode)
        for changed in ROLES:
            for gx, gw in ((True, False), (False, True), (True, True)):
                add(label, shape, strides, 'saved-' + changed, gx, gw)
    for shape in ((), (1,)):
        for mode in ('repeat', 'saved-input', 'saved-weight', 'default-saved-free', 'late-error'):
            add('same-node', shape, c.contiguous(shape), mode, alias='same-node')
    for label, shape, strides in shapes[:3]:
        for mode in ('repeat', 'saved-input', 'saved-weight', 'default-saved-free'):
            add('direct-' + label, shape, strides, mode, leaf='view')
    for label, shape, strides in (shapes[0], shapes[-1]):
        for mode in ('repeat', 'saved-input', 'saved-weight'):
            add('shared-' + label, shape, strides, mode, alias='shared-storage')
    return rows


def observe_lifecycle(torch, strict):
    rows = []
    for spec in specifications():
        case, mode = spec['case'], spec['mode']
        roots, values = _gate.reference_inputs(torch, strict, case)
        seed_root, seed = _gate.reference_seed(torch, strict, case['seed'])
        for value in dict.fromkeys(values[r] for r in ROLES if case[r]['requires_grad']):
            value.retain_grad()
        target = torch.nn.functional.prelu(values['input'], values['weight'])
        saved = {role: getattr(target.grad_fn, name) for role, name in
                 (('input', '_saved_self'), ('weight', '_saved_weight'))}
        shares = {role: saved[role].untyped_storage()._cdata == values[role].untyped_storage()._cdata
                  and saved[role]._version == values[role]._version for role in ROLES}
        assert all(shares.values())
        result = dict(spec=spec, roots={r: strict.snapshot(roots[r]) for r in ROLES},
            inputs={r: strict.snapshot(values[r]) for r in ROLES},
            input_storage_shared=values['input'].untyped_storage()._cdata == values['weight'].untyped_storage()._cdata,
            input_object_shared=values['input'] is values['weight'],
            seed_root=strict.snapshot(seed_root), seed=strict.snapshot(seed), output=strict.snapshot(target),
            saved={r: strict.snapshot(saved[r]) for r in ROLES}, saved_storage_version_sharing=shares, rounds=[])
        if mode in ('saved-input', 'saved-weight'):
            changed = mode.removeprefix('saved-')
            with torch.no_grad():
                roots[changed].add_(1)
            error = None
            try:
                target.backward(seed, retain_graph=True)
            except RuntimeError as exc:
                error = str(exc)
            assert error is not None
            assert all(roots[r].grad is None and (not case[r]['requires_grad'] or values[r].grad is None) for r in ROLES)
            result['saved_version_error'] = error
            old = target
            target = torch.nn.functional.prelu(values['input'], values['weight'])
            result['recovery_output'] = strict.snapshot(target)
            error = None
            try:
                old.backward(seed, retain_graph=True)
            except RuntimeError as exc:
                error = str(exc)
            assert error is not None
            assert all(roots[r].grad is None and (not case[r]['requires_grad'] or values[r].grad is None) for r in ROLES)
            result['old_saved_version_error_after_refresh'] = error
        elif mode == 'output-version':
            with torch.no_grad():
                target.add_(1)
            result['mutated_output'] = strict.snapshot(target)
        first_objects = {}
        rounds = 0 if mode == 'release-without-backward' else (2 if mode == 'repeat' else 1)
        for number in range(rounds):
            target.backward(seed, retain_graph=mode != 'default-saved-free')
            gradients = {}
            for role in ROLES:
                gradients[role] = {}
                for name, value in (('root', roots[role]), ('retained', values[role])):
                    gradient = value.grad if name == 'root' or case[role]['requires_grad'] else None
                    key = (role, name)
                    gradients[role][name] = None if gradient is None else dict(
                        current=strict.snapshot(gradient), same_object=first_objects.get(key) is gradient,
                        first_after=None if key not in first_objects else strict.snapshot(first_objects[key]))
                    if gradient is not None and key not in first_objects:
                        first_objects[key] = gradient
            result['rounds'].append(dict(round=number+1, gradients=gradients))
        if mode == 'default-saved-free':
            before = {key: strict.snapshot(value) for key, value in first_objects.items()}
            error = None
            try:
                target.backward(seed)
            except RuntimeError as exc:
                error = str(exc)
            assert error is not None and before == {key: strict.snapshot(value) for key, value in first_objects.items()}
            result['default_saved_free_error'] = error
        result.update(roots_after={r: strict.snapshot(roots[r]) for r in ROLES},
                      inputs_after={r: strict.snapshot(values[r]) for r in ROLES}, seed_after=strict.snapshot(seed))
        rows.append(result)
    return rows


def execute_lifecycle(state, native, expected, counters):
    ctx, strict, need = state['ctx'], state['strict'], state['project'].need
    gate = state['gate']
    wire, prod, life, memory = (ctx[k] for k in ('wire', 'prod', 'life', 'Memory'))
    need([row['spec'] for row in expected] == specifications(), 'all frozen two-SavedTensor lifecycle cases')
    results = []
    for row in expected:
        spec, case = row['spec'], row['spec']['case']
        mode = spec['mode']
        baseline = life.counts(native.owner(), memory)
        first = native.frames + 1
        native.phase = 'prelu-lifetime-%03d-%s-create' % (spec['index'], mode)
        roots, values, metadata = gate.native_inputs(state, native, case, row)
        for value in dict.fromkeys(values[r] for r in ROLES if case[r]['requires_grad']):
            need(native.run([(93, value)])[0]['value'] == 1, 'retain both enabled PReLU input gradients')
        target = native.run([(3, SELECTOR, values['input'], values['weight'])])[0]['value']
        forward = gate.check_result(state, native, target, row['output'], 'lifetime-forward', counters)
        need(forward['graph_operation'] == GRAPH and all(forward['graph_parents']) and
             (forward['graph_parents'][0] == forward['graph_parents'][1]) == (case['alias_mode'] == 'same-node'),
             'both recorded input edges and same-node duplicates')
        seed_root, seed, seed_meta = gate.native_seed(state, native, case['seed'], row)
        gate.audit(state, native, 'both actual SavedTensor lifetimes')
        live = {(r, name): True for r in ROLES for name in ('root', 'retained')}
        releases, outputs, publications = [seed, seed_root], [target], []
        if mode.startswith('release-') and mode.endswith('-first'):
            role = 'weight' if 'weight' in mode else 'input'
            name = 'root' if '-root-' in mode else 'retained'
            handle = roots[role] if name == 'root' else values[role]
            strict.release(native, handle)
            live[(role, name)] = False
            native.error([(13, handle)], 1)
        elif mode in ('saved-input', 'saved-weight'):
            changed = mode.removeprefix('saved-')
            need(native.run([(95, roots[changed], 0x3f800000)])[0]['value'] == roots[changed],
                 'mutate the actual saved ' + changed + ' shared Version')
            before = native.owner()
            native.error([(29, target, seed)], 6)
            need(native.owner() == before and bool(row['saved_version_error']),
                 'either SavedTensor version refusal restores every Owner byte')
            target = native.run([(3, SELECTOR, values['input'], values['weight'])])[0]['value']
            outputs.append(target)
            gate.check_result(state, native, target, row['recovery_output'], 'both-input-view-refresh', counters)
            before = native.owner()
            native.error([(29, outputs[0], seed)], 6)
            need(native.owner() == before and bool(row['old_saved_version_error_after_refresh']),
                 'refreshing either current view preserves old target saved-version rejection')
        elif mode == 'output-version':
            need(native.run([(95, target, 0x3f800000)])[0]['value'] == target, 'mutate unsaved output Version')
            gate.check_result(state, native, target, row['mutated_output'], 'mutated-unsaved-output', counters)
        elif mode == 'late-error':
            for packet, status in (
                ([(3, SELECTOR, values['input'], values['weight']), (13, 0)], 1),
                ([(29, target, seed), (13, 0)], 1),
                ([(3, SELECTOR, values['input'], values['weight']), (3, (1 << 64)-1, values['input'])], 4)):
                before = native.owner()
                native.error(packet, status)
                need(native.owner() == before, 'valid two-input forward/backward prefix full raw Owner rollback')
        first_handles, first_metas = {}, {}
        rounds = []
        for reference in row['rounds']:
            default = mode == 'default-saved-free'
            command = (58, target, seed, 0) if default else (29, target, seed)
            need(native.run([command])[0]['value'] == (0 if default else 1), 'actual two-input lifecycle backward')
            gate.audit(state, native, 'all learned input and weight gradients')
            actual = dict(round=reference['round'], gradients={})
            for role in ROLES:
                actual['gradients'][role] = {}
                for name, value in (('root', roots[role]), ('retained', values[role])):
                    key = (role, name)
                    if not live[key]:
                        continue
                    want = reference['gradients'][role][name]
                    handle = native.run([(91, value)])[0]['value']
                    if want is None:
                        need(handle == 0, 'no gradient on disabled input or nondifferentiable physical base')
                        actual['gradients'][role][name] = None
                        continue
                    got = gate.check_result(state, native, handle, want['current'], role+'/'+name, counters)
                    actual['gradients'][role][name] = got
                    publications.append(handle)
                    if key in first_handles:
                        need((handle == first_handles[key]) == want['same_object'],
                             'public gradient handles follow actual reference object reuse')
                        if want['same_object']:
                            need(all(got['metadata'][field] == first_metas[key][field]
                                     for field in ('storage_id', 'version_id')),
                                 'actual in-place gradient accumulation keeps Storage and Version identity')
                        gate.check_result(state, native, first_handles[key], want['first_after'],
                                          role+'/'+name+'/first-publication-alias', counters)
                    else:
                        first_handles[key], first_metas[key] = handle, got['metadata']
            rounds.append(actual)
        if mode == 'default-saved-free':
            need(bool(row['default_saved_free_error']), 'fixed reference second default backward is rejected')
            public = dict.fromkeys([target, seed, seed_root, *roots.values(), *values.values()])
            before_public = {handle: prod.meta(wire, native, handle) for handle in public}
            before_public = {handle: (meta, prod.physical(native, memory, handle, meta)[0])
                             for handle, meta in before_public.items()}
            before = native.owner()
            native.error([(29, target, seed)], 10)
            need(native.owner() == before, 'atomic saved-free backward restores full Owner bytes')
            result = native.run([(58, target, seed, 0)])[0]
            need(result['value'] == 10 and result['payload'] == struct.pack('<4Q', 10, 0, 0, GRAPH),
                 'engine protocol exact saved-free status and graph77 payload')
            for handle, (meta, physical) in before_public.items():
                need(prod.meta(wire, native, handle) == meta and prod.physical(native, memory, handle, meta)[0] == physical,
                     'engine diagnostics preserve all public descriptors and source/seed/output bytes')
            for (role, name), handle in first_handles.items():
                gate.check_result(state, native, handle, row['rounds'][-1]['gradients'][role][name]['current'],
                                  role+'/'+name+'/saved-free-unchanged', counters)
            gate.audit(state, native, 'saved-free engine diagnostics and unchanged public gradients')
        if publications:
            handle = publications[-1]
            before = native.owner()
            native.error([(41, handle), (41, handle)], 1)
            need(native.owner() == before, 'duplicate public gradient release is an atomic whole Owner refusal')
        for role in ROLES:
            need(row['saved_storage_version_sharing'][role], 'actual reference saved Storage and Version sharing')
            for name, handle, snapshot in (('root', roots[role], row['roots_after'][role]),
                                          ('retained', values[role], row['inputs_after'][role])):
                if live[(role, name)]:
                    strict.check_tensor(ctx, native, handle, snapshot)
                    releases.append(handle)
        strict.check_tensor(ctx, native, seed, row['seed_after'])
        strict.check_tensor(ctx, native, seed_root, row['seed_root'])
        strict.release(native, *dict.fromkeys(releases + outputs + publications))
        native.error([(3, SELECTOR, values['input'], values['weight'])], 1)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        gate.audit(state, native, 'complete two-SavedTensor and publication release')
        results.append(dict(index=spec['index'], mode=mode, first_frame=first, last_frame=native.frames,
                            rounds=rounds, terminal_counts=terminal))
    return results
