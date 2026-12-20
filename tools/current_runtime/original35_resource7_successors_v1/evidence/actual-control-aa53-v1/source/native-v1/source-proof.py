"""Conditional source admission for the unchanged original seven resource recipes.

This module proves source relations. It supplies no tensor oracle, changes no
allocation bound, and does not qualify a native execution. The original seven
recipes and an independent post-execution domain reader are still required.
"""
import hashlib
import re

SOURCE = '8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
CANONICAL = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'

def need(value, message):
    if not value:
        raise ValueError('original resource7 source: ' + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def functions(raw):
    matches = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\(.*?^end\n', raw, re.M | re.S))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(result) == len(matches), 'unique complete HIA bodies')
    return result

def blocks(raw):
    matches = list(re.finditer(rb'^block ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\)\n', raw, re.M))
    return {match[1].decode(): raw[match.start():matches[i + 1].start() if i + 1 < len(matches) else len(raw) - 4]
            for i, match in enumerate(matches)}

def block_inverse(actual, original, changed, added=()):
    a, h = blocks(actual), blocks(original)
    need(set(a) == set(h) | set(added), 'complete declared block population')
    need({name for name in h if a[name] != h[name]} == set(changed), 'all and only declared complete changed blocks')
    restored, edits = actual, []
    for name in changed:
        need(restored.count(a[name]) == 1, 'one complete changed block')
        restored = restored.replace(a[name], h[name], 1)
        edits.append(dict(block=name, actual=a[name].decode(), original=h[name].decode()))
    for name in added:
        need(name not in h and restored.count(a[name]) == 1, 'one complete added block')
        restored = restored.replace(a[name], b'', 1)
        edits.append(dict(block=name, actual=a[name].decode(), original=''))
    need(restored == original, 'entire function byte inverse')
    return dict(actual_sha256=sha(actual), original_sha256=sha(original), edits=edits, entire_byte_inverse=True)

def alias_inverse(a, h, alias, name):
    body = a[alias]
    need(body.count(('fn ' + alias + '(').encode()) == 1, 'one complete alias header')
    need(body.replace(('fn ' + alias + '(').encode(), ('fn ' + name + '(').encode(), 1) == h[name],
         'entire retained alias body: ' + alias)
    return dict(alias=alias, actual_sha256=sha(body), original=name, original_sha256=sha(h[name]), exact_header_inverse=True)

def prove(source, canonical, G, lookup_proof):
    need(sha(source) == SOURCE and sha(canonical) == CANONICAL, 'complete actual3632 and historical800 identities')
    a, h = functions(source), functions(canonical)
    need(len(a) == 3632 and len(h) == 800, 'entire function populations')
    unchanged = ('getw', 'putw', 'dptr', 'terror', 'tensor_dtype', 'gradient_parent_count',
        'gradient_parent_at', 'graph_parent_at', 'graph_edge_enabled', 'incoming_same_shape',
        'incoming_reserve_preserve_storage', 'ensure_backward_work', 'scalar_previous_typed_descriptor',
        'gradient_workspace_size', 'history_prepare_leaf', 'gradient_new', 'descriptor',
        'descriptor_page', 'alloc', 'storage_capacity', 'dview_previous_mark_preserve_targets',
        'binary_saved_command', 'wrapped_scalar_mul')
    need(all(a[name] == h[name] for name in unchanged), 'complete unchanged allocation, graph, primitive, and wrapped-multiply bodies')
    need(lookup_proof['status'] == 'PASS_COMPLETE_OLD_LOOKUPS_AND_ORIGINAL_RANK_WRAPPERS'
         and lookup_proof['original_rank_domain'] == [0, 4]
         and lookup_proof['original_public_flag_domain'] == [0, 1], 'complete independently proved lookup domain')
    aliases = {name: alias_inverse(a, h, alias, name) for name, alias in (
        ('binary_saved_get', 'softmin_output_previous_saved_get'),
        ('history_backward_root', 'softmin_output_previous_backward_root'),
        ('typed_descriptor', 'f64ad_previous_typed_descriptor'),
        ('incoming_mark_preserve_targets', 'layout_previous_incoming_mark_preserve_targets'))}
    records = {}
    public_flag_paths = []
    for flag in (0, 1, 2):
        vm = G.GuardVM(a, inline={'native_softmin_protocol_public_count'})
        value = vm.run('native_softmin_protocol_public_count', (flag,))
        need((value != 0) == (flag == 1), 'old public/private flag predicate is unchanged')
        public_flag_paths.append(dict(flag=flag, result=value, evidence=vm.evidence()))
    state, node, pointer = G.Symbol('original-state'), G.Symbol('original-node', minimum=1, maximum=65535), G.Symbol('original-descriptor')
    result = G.Symbol('entire-original-result')

    # The entire u64 slot word is retained. The frozen recipes obtain Saved
    # values only from their command114 op3 roots, so neither new softmin case
    # is selected, including the original literal invalid-slot control.
    saved_rows = []
    for lower, upper in ((0, 19), (21, 83), (85, G.U64_MAX)):
        opcode = G.Symbol('original-operation', minimum=lower, maximum=upper)
        slot = G.Symbol('entire-original-slot-word')
        calls = []
        def dptr(args):
            need(args == (state, node), 'Saved original node')
            return pointer
        def getw(args):
            need(args == (state, G.add(pointer, 40)), 'Saved sole operation read')
            return opcode
        def old(args):
            need(args == (state, node, slot), 'entire original Saved arguments')
            calls.append(args)
            return result
        vm = G.GuardVM(a, inline={'binary_saved_get'}, readers={'dptr': dptr, 'getw': getw},
                       delegates={'softmin_output_previous_saved_get': old})
        need(vm.run('binary_saved_get', (state, node, slot)) == result and len(calls) == 1,
             'unchanged original Saved result and no added write')
        saved_rows.append(dict(operation_bounds=[lower, upper], evidence=vm.evidence()))
    records['binary_saved_get'] = dict(alias_inverse=aliases['binary_saved_get'], paths=saved_rows,
        required_actual_recipe_root_operation=3, entire_slot_domain=[0, G.U64_MAX])

    descriptor_rows = []
    for dtype in (G.Symbol('original-dtype', minimum=0, maximum=3), 0):
        arguments = (state, G.Symbol('rank'), G.Symbol('shape'), G.Symbol('requires'), G.Symbol('own'), dtype)
        calls = []
        f32 = type(dtype) is int
        terminal = 'scalar_previous_typed_descriptor' if f32 else 'f64ad_previous_typed_descriptor'
        def old(args):
            need(args == arguments, 'all six descriptor arguments unchanged')
            calls.append(args)
            return result
        inline = {'typed_descriptor', 'unifiedhalf2876_previous_typed_descriptor'}
        if f32:
            inline.add('f64ad_previous_typed_descriptor')
        vm = G.GuardVM(a, inline=inline, delegates={terminal: old})
        need(vm.run('typed_descriptor', arguments) == result and len(calls) == 1,
             'old dtype path adds no allocation, mutation, or argument change')
        descriptor_rows.append(dict(dtype_domain=[0, 0] if f32 else [0, 3], evidence=vm.evidence()))
    scalar_original = a['scalar_previous_typed_descriptor'].replace(b'fn scalar_previous_typed_descriptor(', b'fn typed_descriptor(', 1)
    need(sha(scalar_original) == 'eed87bc2f1ff9db405584a249d0548a47703d73a8df4df3f0a6c3cb386925ff2', 'entire original R3 descriptor')
    records['typed_descriptor'] = dict(alias_inverse=aliases['typed_descriptor'], paths=descriptor_rows,
        complete_original_R3_sha256=sha(scalar_original), allocation_order_changed=False)

    history_rows = []
    for accepted in (False, True):
        for lower, upper in ((0, 83), (85, G.U64_MAX)):
            inherited, calls = (node if accepted else 0), []
            def old(args):
                need(args == (state, node), 'same original backward root arguments')
                calls.append(args)
                return inherited
            def dptr(args):
                need(args == (state, node), 'original returned backward root')
                return pointer
            def getw(args):
                need(args == (state, G.add(pointer, 40)), 'only old root operation read')
                return G.Symbol('original-root-operation', minimum=lower, maximum=upper)
            vm = G.GuardVM(a, inline={'history_backward_root'},
                delegates={'softmin_output_previous_backward_root': old}, readers={'dptr': dptr, 'getw': getw})
            need(vm.run('history_backward_root', (state, node)) == inherited and len(calls) == 1,
                 'same old backward root and error result')
            history_rows.append(dict(accepted=accepted, operation_bounds=[lower, upper], evidence=vm.evidence()))
    records['history_backward_root'] = dict(alias_inverse=aliases['history_backward_root'], paths=history_rows,
        required_actual_backward_root_operation=3)

    for name in ('public_node', 'scalar_peek_public'):
        old = lookup_proof['functions'][name]
        need(old['actual_sha256'] == sha(a[name]) and old['complete_original_sha256'] == sha(h[name]), 'same complete lookup subject')
        records[name] = dict(complete_lookup_proof=old, rank_domain=[0, 4], public_flag_domain=[0, 1, 2],
            complete_public_and_private_flag_paths=public_flag_paths)

    typed_inverse = block_inverse(a['view_previous_typed_command'], h['view_previous_typed_command'], ['b23'])
    new_call = b'  v479:u64 = call(v416,v422,v421,v423) {"function":"publicmetadata3604_lookup"}\n'
    old_call = b'  v479:u64 = call(v416,v422) {"function":"public_node"}\n'
    need(a['view_previous_typed_command'].count(new_call) == 1
         and a['view_previous_typed_command'].replace(new_call, old_call, 1) == h['view_previous_typed_command'],
         'entire original typed command differs only by the explicit lookup call')
    metadata_rows = []
    choices = [(G.Symbol('opcode-before96', minimum=0, maximum=95), G.Symbol('mode')),
        (G.Symbol('opcode-after96', minimum=97), G.Symbol('mode')),
        (96, G.Symbol('nonzero-mode', minimum=1)), (96, 0)]
    for accepted in (False, True):
        for opcode, mode in choices:
            handle, inherited, calls = G.Symbol('original-handle'), (node if accepted else 0), []
            def old(args):
                need(args == (state, handle), 'same original public lookup arguments')
                calls.append(args)
                return inherited
            def dptr(args):
                need(args == (state, node), 'same old admitted descriptor')
                return pointer
            def getw(args):
                need(args == (state, pointer), 'only old rank read')
                return G.Symbol('original-rank', minimum=0, maximum=4)
            vm = G.GuardVM(a, inline={'publicmetadata3604_lookup', 'publicmetadata3604_node'},
                readers={'dptr': dptr, 'getw': getw},
                delegates={'public_node': old, 'rankn_previous_public_node': old})
            need(vm.run('publicmetadata3604_lookup', (state, handle, opcode, mode)) == inherited and len(calls) == 1,
                 'all opcode/mode words retain original bounded-rank lookup')
            metadata_rows.append(dict(accepted=accepted, evidence=vm.evidence()))
    records['view_previous_typed_command'] = dict(whole_inverse=typed_inverse, paths=metadata_rows,
        complete_original_lookup_proof_required=True)

    audit_inverse = block_inverse(a['so_audit_records'], h['so_audit_records'], ['b58'],
        ['rankn_ordinary_hold', 'rankn_geometry_record'])
    audit_rows = []
    for lower, upper in ((0, 3), (5, G.U64_MAX)):
        outcomes = []
        row_pointer, kind, index = G.Symbol('original-Hold-row'), G.Symbol('kind'), G.Symbol('index')
        for role, bodies in (('actual', a), ('canonical', h)):
            def get(args):
                need(args == (state, G.add(row_pointer, 32)), 'only original Hold tag read')
                return G.Symbol('original-Hold-tag', minimum=lower, maximum=upper)
            vm = G.GuardVM(bodies, inline={'so_audit_records'}, readers={'so_uget': get})
            vm.terminal_blocks = {('so_audit_records', 'b59'), ('so_audit_records', 'b60')}
            outcome = vm.run('so_audit_records', (state, kind, index, row_pointer), entry='b58')
            outcomes.append((outcome, vm.evidence()))
        need(outcomes[0][0] == outcomes[1][0], 'same entire original Hold audit continuation')
        audit_rows.append(dict(tag_bounds=[lower, upper], actual=outcomes[0][1], canonical=outcomes[1][1]))
    records['so_audit_records'] = dict(whole_inverse=audit_inverse, paths=audit_rows,
        required_original_Hold_tags=[0, 1, 2, 3], extra_tag4_domain_is_excluded=True)

    marker_name = 'scalar_previous_incoming_mark_preserve_targets'
    marker_inverse = block_inverse(a[marker_name], h[marker_name], ['b8'])
    marker_rows = []
    for operation in (0, 3, 44):
        outcomes = []
        for role, bodies in (('actual', a), ('canonical', h)):
            def get(args):
                need(args == (state, G.add(pointer, 40)), 'only original marker operation read')
                return operation
            vm = G.GuardVM(bodies, inline={marker_name}, readers={'getw': get})
            vm.terminal_blocks = {(marker_name, 'b10'), (marker_name, 'b11')}
            outcome = vm.run(marker_name, (state, G.Symbol('highest'), G.Symbol('epoch'), node, pointer), entry='b8')
            outcomes.append((outcome, vm.evidence()))
        need(outcomes[0][0] == outcomes[1][0], 'same complete original marker branch and arguments')
        marker_rows.append(dict(operation=operation, actual=outcomes[0][1], canonical=outcomes[1][1]))
    original_r3_marker = h[marker_name].replace(b'fn scalar_previous_incoming_mark_preserve_targets(', b'fn incoming_mark_preserve_targets(', 1)
    need(sha(original_r3_marker) == '58071702960c733dab18cea23b8fce23018242ae36f0aa80d6416f1abc0eac50', 'entire original R3 marker inverse')
    records[marker_name] = dict(whole_inverse=marker_inverse, paths=marker_rows,
        complete_original_R3_sha256=sha(original_r3_marker))

    merge = 'native_incoming_mark_merge_preserve_targets'
    closure, todo = {}, [merge]
    primitives = {'getw', 'putw', 'dptr'}
    while todo:
        name = todo.pop()
        if name in closure:
            continue
        body = a[name]
        closure[name] = sha(body)
        calls = re.findall(rb'\{"function":"([^"]+)"\}', body)
        if name in primitives:
            need(body == h[name], 'unchanged primitive semantics')
            continue
        need(not any(word in body for word in (b'heap.', b'buffer.alloc', b'buffer.resize', b'alloca')), 'no hidden allocation instruction')
        todo.extend(call.decode() for call in calls)
    expected_closure = {merge, 'native_f32_mul_same_shape_operand', 'gradient_parent_count', 'gradient_parent_at',
        'graph_parent_at', 'graph_edge_enabled', 'tensor_dtype', 'incoming_same_shape', 'terror', 'getw', 'putw', 'dptr'}
    need(set(closure) == expected_closure, 'complete finite nonallocating merge call closure')
    writes = {}
    for block, raw in blocks(a[merge]).items():
        if b'{"function":"putw"}' in raw:
            writes[block] = raw.decode()
    need(set(writes) == {'first', 'preserve', 'cleanup_zero', 'done'}, 'all and only four explicit merge write sites')
    need(sha(a[merge]) == 'c87bf7b4533c62999c01eddf530658bccd5bfd72000cdc780ca7f0edab37af01', 'complete reviewed merge body')
    wrapper_rows = []
    for previous in (0, 1):
        arguments = (state, G.Symbol('highest'), G.Symbol('epoch'))
        calls = []
        def old(args):
            need(args == arguments, 'same complete original marker arguments')
            calls.append('original')
            return previous
        def new(args):
            need(args == arguments, 'same highest and epoch for finite merge scan')
            calls.append('merge')
            return result
        vm = G.GuardVM(a, inline={'incoming_mark_preserve_targets'},
            delegates={'layout_previous_incoming_mark_preserve_targets': old, merge: new})
        got = vm.run('incoming_mark_preserve_targets', arguments)
        need(got == (result if previous else 0) and calls == (['original', 'merge'] if previous else ['original']),
             'original marker runs first and its failure is retained')
        wrapper_rows.append(dict(previous=previous, evidence=vm.evidence()))
    records['incoming_mark_preserve_targets'] = dict(alias_inverse=aliases['incoming_mark_preserve_targets'],
        wrapper_paths=wrapper_rows, complete_nonallocating_merge_closure=closure,
        complete_merge_write_blocks=writes, extra_scan_can_write_temporary_and_permanent_marks=True,
        extra_scan_has_no_payload_or_descriptor_allocation=True,
        source_domain_obligations=[
            'All enabled parents are live members of the actual reachable set and have the current backward epoch.',
            'R3 actual live descriptors are F32 op0/op44; the unchanged recipe checks every reachable edge and every candidate preserve capacity.',
            'The unchanged R3 bound already includes every reachable node: Psmall <= E and L <= E, regardless of additional marks.',
            'The original marker runs first, retaining its large op44-parent mark; the new scan only clears temporary value2 and never clears permanent value1.',
            'The backward recipe has exactly one enabled F32 leaf and its direct op3 scalar multiply, with the second edge disabled.',
            'Its old scalar-preserve scan marks that only enabled parent before the new scan; no additional active preserve target exists.',
            'Neither scan changes graph edges, dtype, shape, capacities, allocation tables, or the frozen numerical budget.'
        ], original_numeric_budget_unchanged=True)

    for name, record in records.items():
        record.update(name=name, actual_sha256=sha(a[name]), canonical_sha256=sha(h[name]))
    return dict(schema='heptatorch.original-resource7.complete-source-successors.v1',
        status='PASS_CONDITIONAL_SOURCE_ONLY_ORIGINAL_NATIVE_RECIPES_REQUIRED', source_sha256=SOURCE,
        canonical_source_sha256=CANONICAL, functions=3632, canonical_functions=800,
        unchanged_functions={name: sha(a[name]) for name in unchanged}, obligations=records,
        complete_original_guard_inverse=G.complete_source_inverse,
        required_original_dtype_domain=[0, 1, 2, 3], required_original_rank_bounds=[0, 4],
        required_original_public_flags=[0, 1, 2], independent_actual_domain_reader_required=True,
        original_cases=7, actual_allocation_controls_required=3, original_RLIMIT_AS_bytes=134217728,
        original_worker_timeout_seconds=900, original_outer_timeout_seconds=1200,
        native_or_Torch_executed=False, original_numeric_or_resource_assertions_modified=False,
        resource7_qualification_transferred=False, full_pytorch_rewrite_complete=False)
