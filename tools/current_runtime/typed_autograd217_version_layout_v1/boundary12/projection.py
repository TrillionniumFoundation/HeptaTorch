"""Unchanged complete physical-to-public projections from the original217 comparison."""
import itertools

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def strict_equal(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return set(left) == set(right) and all(strict_equal(left[k], right[k]) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(strict_equal(a, b) for a, b in zip(left, right))
    return left == right

def contiguous(shape, strides):
    if any(size == 0 for size in shape):
        return True
    stride = 1
    for size, actual in reversed(list(zip(shape, strides))):
        if size != 1:
            if actual != stride:
                return False
            stride *= size
    return True

def snapshot(value):
    descriptor = value['descriptor']
    need(value['rank'] == len(value['shape']) == len(value['strides']) == 5
         and value['dtype'] in (5, 6) and value['width'] == 2
         and descriptor[4] in (0, 1) and descriptor[5] in (0, 44)
         and descriptor[83] in (0, 1),
         'finite original typed leaf/view/noAD descriptor mapping')
    is_view = bool(descriptor[83])
    requires_grad = descriptor[4]
    return dict(shape=value['shape'], strides=value['strides'], numel=value['numel'],
        storage_offset=value['offset'] * value['width'], storage_bytes=value['storage_bytes'],
        version=value['version'], requires_grad=requires_grad,
        is_leaf=not requires_grad or descriptor[5] == 0,
        grad_fn=None if descriptor[5] == 0 else 'AsStridedBackward0',
        physical_hex=value['physical_hex'], logical_hex=value['logical_hex'],
        contiguous=contiguous(value['shape'], value['strides']), channels_last=False,
        dtype={5: 'torch.float16', 6: 'torch.bfloat16'}[value['dtype']],
        element_width=value['width'], is_view=is_view, base_is_none=not is_view)

def tensor_key(value):
    return value['node'], value['incarnation']

def relations(roles):
    return {
        left + '--' + right: dict(
            same_tensor=tensor_key(roles[left]) == tensor_key(roles[right]),
            same_storage=roles[left]['storage'] == roles[right]['storage'],
            left_version=roles[left]['version'], right_version=roles[right]['version'])
        for left, right in itertools.combinations(sorted(roles), 2)}

def canonical_relations(rows):
    result = {}
    for name, row in rows.items():
        parts = name.split('--')
        need(len(parts) == 2 and len(set(parts)) == 2
             and set(row) == {'same_tensor', 'same_storage', 'left_version', 'right_version'},
             'complete original pairwise identity and Version record')
        left, right = parts
        if left > right:
            left, right = right, left
            row = dict(same_tensor=row['same_tensor'], same_storage=row['same_storage'],
                       left_version=row['right_version'], right_version=row['left_version'])
        key = left + '--' + right
        need(key not in result, 'one canonical record for each relationship')
        result[key] = row
    return result

