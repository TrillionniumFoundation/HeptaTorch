#!/usr/bin/env python3
"""Captured-input integer replay and strict mutations; no native or Torch run."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    trace_root = args.root / 'empty-trace-v1'
    vm_module = load(trace_root / 'trace_hia.py', 'typed_public_actual_integer_vm')
    sha = vm_module.sha
    original = args.parent.read_bytes()
    candidate = args.candidate.read_bytes()
    assert sha(original) == '99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756'
    assert sha(candidate) == '5793b80c992bdceee8b6d0f5d990ad2d94de081a2e15d3bea9a6204f74e86c99'
    old = vm_module.Program(original, 2937)
    new = vm_module.Program(candidate, 2939)
    capture = args.root / 'attempt-v1/originals/bound-native/actual'
    population = json.loads((capture / 'owner-snapshots.json').read_bytes())
    original_owner = (args.root / 'attempt-v1/last-owner-before-empty.bin').read_bytes()
    assert sha(original_owner) == '47f16eef35c64b542825540053c574428e91c0a4da6adcf1c6bff79962ddfc96'
    requests = vm_module.frames(capture / 'case-0000/transport/requests.frames.bin', b'HTOWNR01')
    responses = vm_module.frames(capture / 'case-0000/transport/responses.frames.bin', b'HTOWNS01')
    assert len(requests) == len(responses) == 7
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []

    def snapshot(label):
        row = next(x for x in population if x['label'] == label)
        data = gzip.decompress((capture / 'owners' / (row['sha256'] + '.bin.gz')).read_bytes())
        assert len(data) == row['bytes'] and sha(data) == row['sha256']
        return data

    def state_call(program, raw, function, node=1):
        state = bytearray(raw)
        machine = vm_module.Machine(program, {'state': state})
        machine.watched.clear()
        result = machine.call(function, [state, node])
        return result, state, machine

    def pure_entry(program, raw, request):
        state = bytearray(raw)
        output = bytearray(1048576)
        scratch = bytearray(1048576)
        machine = vm_module.Machine(program, {'state': state, 'request': request, 'output': output, 'scratch': scratch})
        machine.watched.clear()
        n = machine.call('entry', [request, output, state, scratch])
        return n, state, output, machine

    def summary(machine):
        return {'steps': machine.steps, 'calls': dict(sorted(machine.calls.items())), 'first_terror': machine.first_terror}

    # Real preceding successful frame validates both the result and every Owner byte.
    n, state, output, machine = pure_entry(old, snapshot('first-leaf-gradient:before'), requests[5])
    assert bytes(output[:n]) == responses[5]
    assert bytes(state) == original_owner
    rows.append({'name': 'captured-success-frame6-full-response-and-owner', 'kind': 'positive',
                 'response_sha256': sha(output[:n]), 'owner_sha256': sha(state), **summary(machine)})

    # The captured refusal is replayed through entry and the fixed Owner failure branch.
    owners_raw = (trace_root / 'owners.hepta').read_bytes()
    assert sha(owners_raw) == 'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'
    step = re.search(rb'^fn step_impl\([^\n]*\n[\s\S]*?^end\n', owners_raw, re.M)[0]
    assert b'branch ok commit(old,next,n,rw_ordinary) refusal' in step
    assert b'branch retry10 retry(' in step and b' failed(' in step
    assert b'call(of,statusf) {"function":"reply_error"}' in step
    n, state, output, machine = pure_entry(old, original_owner, requests[6])
    assert n == 64 and int.from_bytes(output[24:32], 'little') == 9
    assert machine.first_terror['stack'][-2:] == ['u1542_rankn_adview_refresh', 'terror']
    assert machine.calls['rankn_wire_geometry_count'] == 0
    semantic = machine.call('native_targeted_grad_commit_error', [requests[6], output, n])
    assert semantic == 0
    status = int.from_bytes(output[24:32], 'little')
    assert status != 0 and status != 3
    result = machine.call('reply_error', [output, status])
    assert result == 32 and bytes(output[:result]) == responses[6]
    rows.append({'name': 'captured-failure-frame7-entry-and-owner-error-header', 'kind': 'positive',
                 'entry_result': n, 'owner_error_result': result, 'response_sha256': sha(output[:result]),
                 'owners_source_sha256': sha(owners_raw), 'step_impl_sha256': sha(step),
                 'owner_branch_method': 'complete fixed step_impl body plus evaluated semantic=0, status=9 != retry-status3, exact reply_error',
                 'full_owner_interpreter_claimed': False, **summary(machine)})

    n, model_owner, output, machine = pure_entry(new, original_owner, requests[6])
    assert n == 64 and int.from_bytes(output[24:32], 'little') == 0
    assert int.from_bytes(output[16:24], 'little') == 1
    assert int.from_bytes(output[48:56], 'little') == 4311744517
    assert machine.first_terror is None and machine.calls['rankn_wire_geometry_count'] > 0
    (args.output / 'candidate-frame7-model-owner.bin.gz').write_bytes(gzip.compress(bytes(model_owner), mtime=0))
    rows.append({'name': 'candidate-same-complete-frame7-succeeds-in-source-model', 'kind': 'positive',
                 'response_hex': output[:n].hex(), 'owner_sha256': sha(model_owner), **summary(machine)})

    for node in (1, 5):
        result, after, machine = state_call(new, model_owner, 'u1542_rankn_adview_public_state_valid', node)
        assert result == 1 and after == model_owner and not machine.writes
        rows.append({'name': 'new-model-leaf-and-empty-view-valid-' + str(node), 'kind': 'positive', **summary(machine)})

    # Existing successful pre-clone domain continues to use the original body.
    for label in ('leaf:after', 'enable-grad:after', 'first-seed:after'):
        raw = snapshot(label)
        a, ast, avm = state_call(old, raw, 'u1542_rankn_adview_public_state_valid')
        b, bst, bvm = state_call(new, raw, 'u1542_rankn_adview_public_state_valid')
        assert a == b and ast == bst
        if a == 1:
            assert bvm.calls['typedviewrefs2937_public_state'] == 0
        rows.append({'name': 'original-pre-clone-domain-' + label, 'kind': 'positive', 'old': a, 'candidate': b, **summary(bvm)})

    def node_pointer(raw, index):
        q = lambda at: struct.unpack_from('<Q', raw, at)[0]
        data = 139264 + 144 + 552 * q(139264 + 16)
        return data + (q(4096 + (index >> 8) * 8) & ((1 << 63) - 1)) + (index & 255) * 672

    negative = [
        ('leaf-direct-edges-missing', 1, 88, 0), ('leaf-direct-edges-extra', 1, 88, 2),
        ('leaf-root-count-extra', 1, 600, 1), ('leaf-ref-sum-missing', 1, 208, 0),
        ('leaf-ref-sum-extra', 1, 208, 2), ('leaf-not-live', 1, 304, 0),
        ('leaf-uid-zero', 1, 320, 0), ('leaf-gradient-missing', 1, 384, 0),
        ('leaf-gradient-uid-mismatch', 1, 392, 3), ('leaf-gradient-flag-mismatch', 1, 360, 0),
        ('leaf-active-target', 1, 424, 1), ('leaf-active-flag', 1, 432, 1),
        ('copy-parent-changed', 3, 48, 2), ('copy-disabled', 3, 32, 0),
        ('copy-opcode-changed', 3, 40, 44), ('copy-root-uid-changed', 3, 648, 2),
        ('gradient-owner-flag-changed', 4, 400, 0), ('gradient-uid-changed', 4, 320, 3),
    ]
    for name, node, offset, value in negative:
        raw = bytearray(original_owner)
        at = node_pointer(raw, node) + offset
        old_value = struct.unpack_from('<Q', raw, at)[0]
        assert old_value != value
        struct.pack_into('<Q', raw, at, value)
        result, after, machine = state_call(new, raw, 'u1542_rankn_adview_public_state_valid')
        assert result == 0, (name, result)
        assert after == raw and not machine.writes, name
        rows.append({'name': name, 'kind': 'rejection', 'mutation': {'node': node, 'field': offset, 'before': old_value, 'after': value},
                     'complete_mutated_owner_sha256': sha(raw), **summary(machine)})

    for offset, value in ((424, 1), (432, 1), (640, 2), (648, 2), (664, 0), (48, 2), (656, 1)):
        raw = bytearray(model_owner)
        at = node_pointer(raw, 5) + offset
        before = struct.unpack_from('<Q', raw, at)[0]
        assert before != value
        struct.pack_into('<Q', raw, at, value)
        result, after, machine = state_call(new, raw, 'u1542_rankn_adview_public_state_valid', 5)
        assert result == 0 and after == raw and not machine.writes, (offset, result)
        rows.append({'name': 'model-view-invalid-field-' + str(offset), 'kind': 'rejection',
                     'mutation': {'node': 5, 'field': offset, 'before': before, 'after': value},
                     'complete_mutated_owner_sha256': sha(raw), **summary(machine)})

    for family in (1, 216, 217, 218, 219, 220, 221, 255, 256, 512, 768, 65536, 1 << 63):
        raw = bytearray(original_owner)
        struct.pack_into('<Q', raw, 4088, family)
        a, ast, avm = state_call(old, raw, 'u1542_rankn_adview_public_state_valid')
        b, bst, bvm = state_call(new, raw, 'u1542_rankn_adview_public_state_valid')
        rejected, _, _ = state_call(new, raw, 'typedviewrefs2937_public_state')
        assert a == b and ast == bst and rejected == 0
        rows.append({'name': 'nonzero-family-retains-exact-old-result-' + str(family), 'kind': 'rejection',
                     'rejected_scope': 'new fallback only; original domain retained', 'old': a, 'candidate': b, **summary(bvm)})

    for dtype in (0, 1, 2, 3, 4, 7, (1 << 64) - 1):
        raw = bytearray(original_owner)
        struct.pack_into('<Q', raw, node_pointer(raw, 1) + 576, dtype)
        a, ast, _ = state_call(old, raw, 'u1542_rankn_adview_public_state_valid')
        b, bst, bvm = state_call(new, raw, 'u1542_rankn_adview_public_state_valid')
        assert a == b and ast == bst
        added, _, _ = state_call(new, raw, 'typedviewrefs2937_public_state')
        assert added == 0
        rows.append({'name': 'unselected-dtype-retains-exact-old-result-' + str(dtype), 'kind': 'rejection',
                     'rejected_scope': 'new fallback only; original domain retained', 'old': a, 'candidate': b, **summary(bvm)})

    # Explicit synthetic type-5 source-domain control; no Half numerical claim.
    raw = bytearray(original_owner)
    for node in range(1, struct.unpack_from('<Q', raw, 8)[0]):
        assert struct.unpack_from('<Q', raw, node_pointer(raw, node) + 576)[0] == 6
        struct.pack_into('<Q', raw, node_pointer(raw, node) + 576, 5)
    result, after, machine = state_call(new, raw, 'u1542_rankn_adview_public_state_valid')
    assert result == 1 and after == raw and not machine.writes
    rows.append({'name': 'synthetic-consistent-half-descriptors-source-domain', 'kind': 'positive',
                 'synthetic': True, 'numerical_equivalence_claimed': False, 'owner_sha256': sha(raw), **summary(machine)})

    report = {'schema': 'heptatorch.typed-public2939.source-controls.v1', 'status': 'PASS_CAPTURED_SOURCE_REPLAY_AND_MUTATIONS',
              'scope': 'integer interpretation, captured existing native frame replay, and explicit mutated source controls; no new native or Torch execution',
              'source_sha256': sha(candidate), 'parent_sha256': sha(original),
              'actual_before_owner_sha256': sha(original_owner), 'actual_request_sha256': sha(requests[6]),
              'positive_controls': sum(r['kind'] == 'positive' for r in rows),
              'rejection_controls': sum(r['kind'] == 'rejection' for r in rows), 'controls': rows,
              'native_executions': 0, 'torch_executions': 0,
              'all_source_inputs_unchanged': args.parent.read_bytes() == original and args.candidate.read_bytes() == candidate and (args.root / 'attempt-v1/last-owner-before-empty.bin').read_bytes() == original_owner}
    assert report['all_source_inputs_unchanged']
    raw = (json.dumps(report, sort_keys=True, indent=2) + '\n').encode()
    (args.output / 'report.json').write_bytes(raw)
    (args.output / 'report.json.gz').write_bytes(gzip.compress(raw, mtime=0))
    print(json.dumps({k: report[k] for k in ('status', 'positive_controls', 'rejection_controls', 'native_executions', 'torch_executions', 'all_source_inputs_unchanged')}))


if __name__ == '__main__':
    main()
