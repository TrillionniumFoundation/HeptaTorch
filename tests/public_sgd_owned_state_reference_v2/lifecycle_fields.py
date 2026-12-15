"""Exact v2 lifecycle-record schema; this module does not execute Torch.

Captured Version, identities, Saved errors and weak-lifetime booleans are kept
verbatim. No native result or predicted Torch lifetime outcome is accepted.
"""
import json
import math
import struct

from common import HERE, need, read

FORMAT_SHA = '22e60e653744cd1988e28672dad94dc89b36fe55db802b2a5215c6e1562866e2'


def observation_contract():
    return json.loads(read(HERE / 'observation-contract.json', FORMAT_SHA))


def exact(value, keys, label):
    need(type(value) is dict and set(value) == set(keys), label + ' exact fields')


def integer(value, minimum, label):
    need(type(value) is int and value >= minimum, label + ' integer')


def boolean(value, label):
    need(type(value) is bool, label + ' boolean')


def tensor(value, label, counts):
    exact(value, ('shape', 'strides', 'storage_offset_bytes', 'storage_bytes',
          'dtype', 'requires_grad', 'is_leaf', 'version', 'binary32_words',
          'values', 'tensor_identity', 'storage_identity'), label)
    shape, strides = value['shape'], value['strides']
    need(type(shape) is list and type(strides) is list and len(shape) == len(strides),
         label + ' complete geometry')
    for axis, (size, stride) in enumerate(zip(shape, strides)):
        integer(size, 0, label + ' size ' + str(axis))
        integer(stride, 0, label + ' stride ' + str(axis))
    integer(value['storage_offset_bytes'], 0, label + ' byte offset')
    integer(value['storage_bytes'], 0, label + ' storage bytes')
    need(value['storage_offset_bytes'] % 4 == 0 and value['storage_bytes'] % 4 == 0
         and value['dtype'] == 'torch.float32', label + ' actual binary32 storage')
    boolean(value['requires_grad'], label + ' requires_grad')
    boolean(value['is_leaf'], label + ' is_leaf')
    integer(value['version'], 0, label + ' actual Version')
    for key in ('tensor_identity', 'storage_identity'):
        identity = value[key]
        need(type(identity) is str and identity.isascii() and identity.isdecimal()
             and int(identity) > 0 and str(int(identity)) == identity,
             label + ' actual decimal ' + key)
    elements = math.prod(shape)
    words, values = value['binary32_words'], value['values']
    need(type(words) is list and type(values) is list
         and len(words) == len(values) == elements, label + ' all raw words and values')
    if elements:
        last = value['storage_offset_bytes'] + 4 * sum((n - 1) * s for n, s in zip(shape, strides))
        need(last + 4 <= value['storage_bytes'], label + ' complete logical storage span')
    else:
        need(value['storage_offset_bytes'] <= value['storage_bytes'],
             label + ' empty logical storage span')
    for index, (word, number) in enumerate(zip(words, values)):
        need(type(word) is int and 0 <= word <= 0xffffffff,
             label + ' binary32 word ' + str(index))
        need(type(number) in (int, float) and math.isfinite(number),
             label + ' original finite JSON number ' + str(index))
        need(struct.pack('<f', number) == struct.pack('<I', word),
             label + ' actual value and raw binary32 agree at ' + str(index))
    counts['tensor_records'] += 1
    counts['tensor_fields'] += 12
    return value


def saved(value, label, counts):
    need(type(value) is dict and value.get('status') in ('UNPACKED', 'RAISED'),
         label + ' actual Saved outcome')
    if value['status'] == 'UNPACKED':
        exact(value, ('status', 'tensor'), label)
        tensor(value['tensor'], label + '/tensor', counts)
        counts['saved_unpacked'] += 1
    else:
        exact(value, ('status', 'error'), label)
        exact(value['error'], ('type', 'message', 'traceback'), label + '/error')
        need(all(type(value['error'][key]) is str for key in ('type', 'message', 'traceback'))
             and value['error']['type'] and value['error']['traceback'],
             label + ' full unmodified exception record')
        counts['saved_raised'] += 1
    return value


def capture(value, label, step, expect_new, counts):
    exact(value, ('label', 'step', 'old', 'old_alias', 'old_saved', 'new'), label)
    need(value['label'] == label and type(value['step']) is int and value['step'] == step,
         label + ' actual capture position')
    tensor(value['old'], label + '/old', counts)
    tensor(value['old_alias'], label + '/old_alias', counts)
    saved(value['old_saved'], label + '/old_saved', counts)
    if expect_new:
        exact(value['new'], ('tensor', 'alias', 'saved'), label + '/new')
        tensor(value['new']['tensor'], label + '/new/tensor', counts)
        tensor(value['new']['alias'], label + '/new/alias', counts)
        saved(value['new']['saved'], label + '/new/saved', counts)
    else:
        need(value['new'] is None, label + ' before first actual state return')
    counts['captures'] += 1
    return value


def saved_only(value, label, counts):
    exact(value, ('expired', 'saved'), label)
    boolean(value['expired'], label + ' actual weak Storage outcome')
    saved(value['saved'], label + '/saved', counts)


def schedule_lifecycle(observed, wanted):
    """Validate every recorded extension without predicting observed outcomes."""
    exact(observed, ('index', 'case', 'recipe', 'status', 'steps', 'initial',
          'state_lifecycle_initial', 'state_lifecycle_before_destruction',
          'state_lifecycle_final'), 'one complete v2 schedule row')
    counts = dict(captures=0, tensor_records=0, tensor_fields=0,
                  saved_unpacked=0, saved_raised=0, weak_observations=0)
    capture(observed['state_lifecycle_initial'], 'initial', 0, False, counts)
    for step, row in enumerate(observed['steps'], 1):
        before = capture(row['state_lifecycle_before_reset'], 'before-reset-' + str(step),
                         step, True, counts)
        after = capture(row['state_lifecycle_after_reset'], 'after-reset-' + str(step),
                        step, True, counts)
        state = row['after_step']['optimizer_state']['p']['fields']['momentum_buffer']['tensor']
        need(before['new']['tensor'] == state == after['new']['tensor'],
             'the raw public state is the same actual optimizer-returned tensor at step ' + str(step))
    capture(observed['state_lifecycle_before_destruction'], 'before-final-destruction',
            wanted['steps'], True, counts)
    final = observed['state_lifecycle_final']
    exact(final, ('optimizer_gone', 'old_alias_after_public_release', 'old_saved_only',
          'old_expired_after_saved_release', 'new_alias_before_public_release',
          'new_alias_after_public_release', 'new_saved_only',
          'new_expired_after_saved_release'), 'complete final release sequence')
    capture(final['optimizer_gone'], 'optimizer-gone-public-state-still-live', -1, True, counts)
    for key in ('old_alias_after_public_release', 'new_alias_before_public_release',
                'new_alias_after_public_release'):
        tensor(final[key], 'final/' + key, counts)
    for key in ('old_saved_only', 'new_saved_only'):
        saved_only(final[key], 'final/' + key, counts)
    for key in ('old_expired_after_saved_release', 'new_expired_after_saved_release'):
        boolean(final[key], 'final/' + key)
    counts['weak_observations'] = 4
    need(counts['captures'] == 2 * wanted['steps'] + 3,
         'all per-step, initial, pre-destruction and optimizer-gone captures')
    return counts
