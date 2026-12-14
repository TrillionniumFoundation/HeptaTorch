#!/usr/bin/env python3
"""Project only original fixed151e2 cases 36--39; preserve all original AD-view observations."""
import hashlib
import itertools
import json
import math
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
INDICES = (36, 37, 38, 39)
ROLES = ('input', 'alias_a', 'alias_b', 'control')
SNAPSHOT_FIELDS = frozenset(('shape', 'strides', 'numel', 'storage_offset', 'storage_bytes',
    'version', 'requires_grad', 'is_leaf', 'grad_fn', 'physical_hex', 'logical_hex',
    'contiguous', 'channels_last', 'dtype', 'element_width', 'is_view', 'base_is_none'))
REFERENCE_FILES = {
    'observations.jsonl': (1661133, '2e318b8d6eaeb97315f0ff73f664b7d85480966cf01cd939190d426a3499299a'),
    'runtime-rankn-fill163-semantic-inputs-v1.json': (74488, 'f6ac00d92a232053df4f020a496f87959a65425443d0c62ecd2fe08e8e45212c'),
    'runtime-rankn-fill163-semantic-diagnostic-v1.py': (19306, 'ccb4dd8b253c50a40267665ca75a3c7d7fa7c24805208d0f432a8d0448123587'),
    'leaf151e2-root-closure.json': (6946, 'f2b7ef0048a018dd002efef7857c0f96266c6cfcdbc009f44cc615f01b6eaa5a'),
    'leaf151e2-complete-custody-root.json': (16431, '8d5b76b01f68d30ad18624f0768ec9e6dbd08e9e42b407b4030d1397f23ff6d8'),
}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def snapshot(value):
    need(isinstance(value, dict) and set(value) == SNAPSHOT_FIELDS, 'complete original 17-field snapshot')
    for name in ('numel', 'storage_offset', 'storage_bytes', 'version', 'requires_grad', 'element_width'):
        need(type(value[name]) is int and value[name] >= 0, ('exact integer field', name))
    for name in ('is_leaf', 'contiguous', 'channels_last', 'is_view', 'base_is_none'):
        need(type(value[name]) is bool, ('exact bool field', name))
    need(value['dtype'] in ('torch.float16', 'torch.bfloat16') and value['element_width'] == 2,
         'the selected Half/BF16 AD-view rows')
    need(value['grad_fn'] in (None, 'AsStridedBackward0') and value['requires_grad'] in (0, 1),
         'only the exact original leaf or differentiable-view state')
    need(len(value['shape']) == len(value['strides']) == 5, 'original rank-five geometry')
    need(all(type(x) is int and x >= 0 for x in value['shape'] + value['strides']), 'exact geometry integers')
    need(math.prod(value['shape']) == value['numel'], 'original element count')
    need(len(bytes.fromhex(value['physical_hex'])) == value['storage_bytes'], 'complete physical bytes')
    need(len(bytes.fromhex(value['logical_hex'])) == value['numel'] * value['element_width'],
         'complete logical bytes')
    need(value['storage_offset'] % value['element_width'] == 0, 'byte offset alignment')
    return value

def positions(row):
    result = []
    for phase, group in (('before', row['before']), ('step-before', row['fill_steps'][0]['before']),
                         ('step-after', row['fill_steps'][0]['after']), ('after-all', row['after_all_fills'])):
        need(set(group) == set(ROLES), ('all four original roles', phase))
        result.extend((phase, role, snapshot(group[role])) for role in ROLES)
    for index, event in enumerate(row['release_events']):
        result.extend(('release-' + str(index), role, snapshot(event['survivors'][role]))
                      for role in ROLES if role in event['survivors'])
    need(len(result) == 22, 'all 22 original snapshots per selected row')
    return result

def scalar_word(row):
    spec = row['spec']['steps'][0]['scalar']
    need(spec == {'kind': 'float', 'text': '-0.0'}, 'unchanged exact negative-zero scalar recipe')
    need(row['spec']['input']['dtype'] in (5, 6), 'original two 16-bit public dtypes')
    return 0x8000

def source(here=HERE):
    root = Path(here) / 'reference'
    texts = {}
    for name, (size, digest) in REFERENCE_FILES.items():
        raw = (root / name).read_bytes()
        need(len(raw) == size and sha(raw) == digest, ('whole fixed reference identity', name))
        texts[name] = raw
    lines = texts['observations.jsonl'].splitlines(keepends=True)
    need(len(lines) == 48 and all(line.endswith(b'\n') for line in lines), 'whole original 48-line census')
    observations = [json.loads(line) for line in lines]
    inputs = json.loads(texts['runtime-rankn-fill163-semantic-inputs-v1.json'])
    need(inputs['case_count'] == 48 and len(inputs['cases']) == 48, 'complete original recipe denominator')
    need([row['spec']['index'] for row in observations] == list(range(48)), 'original ordered indices')
    need([row['spec'] for row in observations] == inputs['cases'], 'all original 48 recipes equal observations')
    selected = []
    for index in INDICES:
        row = observations[index]
        spec = row['spec']
        dtype = 5 if index < 38 else 6
        no_grad = bool(index % 2)
        need(spec['autograd'] == 'view' and spec['operation'] == 'fill_' and spec['input']['dtype'] == dtype,
             'exact original Half/BF16 differentiable view')
        need(spec['candidate_domain'] == 'AD_OBSERVATION_OUTSIDE_CANDIDATE_NOAD_DOMAIN',
             'retain original historical domain label; new qualification is a separate projection')
        need(spec['steps'] == [{'label': 'AD_boundary', 'no_grad': no_grad,
             'scalar': {'kind': 'float', 'text': '-0.0'}}],
             'unchanged single original fill step')
        need(row['stage'] == 'operator' and row['status'] == ('SUCCESS' if no_grad else 'REJECTED'),
             'the exact two successes and two upstream rejections')
        need(len(row['fill_steps']) == 1 and row['fill_steps'][0]['spec'] == spec['steps'][0],
             'same recorded step recipe')
        step = row['fill_steps'][0]
        if no_grad:
            need(step['return_is_input'] is True and step['status'] == 'SUCCESS', 'original in-place identity')
        else:
            need(step['status'] == 'REJECTED' and step['error_type'] == 'RuntimeError' and
                 step['message'] == 'a view of a leaf Variable that requires grad is being used in an in-place operation.',
                 'original differentiable-view AD refusal remains unchanged')
        expected_order = list(ROLES) if not no_grad else ['alias_a', 'input', 'alias_b', 'control']
        need([event['released'] for event in row['release_events']] == expected_order, 'original interleaved releases')
        alive = set(ROLES)
        for event in row['release_events']:
            alive.remove(event['released'])
            need(set(event['survivors']) == alive, 'complete surviving original roles')
            need(event['tensor_wrapper_alive'] == {name: name in alive for name in ROLES},
                 'original weak-wrapper observations; not a native Owner inference')
        need(row['all_tensor_wrappers_released_observed'] == {name: True for name in ROLES},
             'all four original per-role final weak-wrapper observations are retained')
        observed = positions(row)
        need(all(s['requires_grad'] == int(role == 'input') for _, role, s in observed),
             'only the view input is AD; all three other roles remain noAD')
        need(all((not s['is_leaf'] and not s['base_is_none'] and s['is_view']
                  and s['grad_fn'] == 'AsStridedBackward0') if role == 'input' else
                 (s['is_leaf'] and s['base_is_none'] and not s['is_view'] and s['grad_fn'] is None)
                 for _, role, s in observed), 'exact original AD view and detached noAD role distinction')
        need(spec['input']['shape'] == [2, 1, 2, 1, 2]
             and spec['input']['strides'] == [4, 4, 2, 2, 1]
             and spec['input']['offset'] == 0 and spec['input']['storage_elements'] == 10,
             'complete frozen rank-five geometry; no shape or offset widening')
        need(spec['input']['physical_hex'] == {
            5: '00000080003c00bc0100ff03000400000080003c',
            6: '00000080803f80bf01007f00800000000080803f'}[dtype],
             'complete original 20 physical bytes including the untouched tail')
        selected.append(dict(index=index, original_line_sha256=sha(lines[index]), original=row,
            scalar_word=scalar_word(row), expected_native_status=0 if no_grad else 5,
            original_snapshot_count=len(observed),
            native_base_release_order='view-first' if no_grad else 'base-first'))
    return selected

def plan(here=HERE):
    rows = source(here)
    total = sum(len(positions(x['original'])) for x in rows)
    ad = sum(s['requires_grad'] == 1 for x in rows for _, _, s in positions(x['original']))
    return dict(schema='adview1542-original151e2-four-case-plan-v1', indices=list(INDICES),
        cases=len(rows), successful_fill_calls=2, AD_view_grad_refusals=2,
        late_create_rollbacks=4, snapshot_positions=total, snapshot_fields=total * 17,
        AD_view_snapshots=ad, unchanged_noAD_snapshots=total-ad,
        reference_roles_per_case=4, native_hidden_base_roles_per_case=1,
        tensors_created=20, tensors_released=20, committed_views=4,
        base_first_orders=2, view_first_orders=2, lazy_refreshes=2, children=4,
        planned_exchange_frames=72, reference_original_cases=48,
        original_observations_sha256=REFERENCE_FILES['observations.jsonl'][1],
        source_only_not_native_qualification=True, candidate_wire=165,
        numerical_backward_implemented=False,
        model_fault_injection_is_not_native_allocator_failure=True,
        original_lines=[dict(index=x['index'], sha256=x['original_line_sha256']) for x in rows])
