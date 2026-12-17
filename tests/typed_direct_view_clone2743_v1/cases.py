"""Normal direct typed leaf-view to retained-clone recipes derived from original48 literal inputs."""
import copy
import hashlib
import json

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def cases(original):
    basis = original.cases()
    if len(basis) != 48:
        raise ValueError('all original48 literal source recipes are retained as the declared input basis')
    selected = [row for row in basis if row['leaf']['shape'][-2:] == [2, 3]]
    if len(selected) != 24:
        raise ValueError('exact 24 original dtype/rank/depth/clear combinations for one contiguous base shape')
    rows = []
    for parent in selected:
        rank = parent['rank']
        for kind in ('transpose', 'overlap-offset'):
            for private_view in (False, True):
                row = copy.deepcopy(parent)
                leaf = row['leaf']
                if kind == 'transpose':
                    view_shape = [1] * (rank - 2) + [3, 2]
                    view_strides = [6] * (rank - 2) + [1, 3]
                    view_offset = 1
                    seed_strides = [6] * (rank - 2) + [2, 1]
                else:
                    view_shape = [1] * (rank - 2) + [2, 2]
                    view_strides = [6] * (rank - 2) + [1, 1]
                    view_offset = 2
                    seed_strides = [4] * (rank - 2) + [2, 1]
                row['view'] = dict(leaf, shape=view_shape, strides=view_strides, offset=view_offset)
                row['seeds'] = [dict(seed, shape=list(view_shape), strides=list(seed_strides))
                                for seed in row['seeds']]
                row.update(id='typed-direct-view-clone-d%d-r%d-%s-c%d-m%d-p%d' %
                    (row['dtype'], rank, kind, row['clone_depth'], 1 in row['clear_after'], private_view),
                    source_recipe_id=parent['id'], source_population_sha256=original.digest(basis),
                    view_operation='as_strided', native_view_family=211,
                    view_kind=kind, view_retained=False,
                    release_view_before_backward=private_view,
                    release_order='held-gradients-then-reverse-clones-then-public-view-then-leaf-seeds',
                    numerical_expectations_computed=False)
                rows.append(row)
    if len(rows) != 96 or len({row['id'] for row in rows}) != 96:
        raise ValueError('entire new direct-view-clone96 input population')
    if original.cases() != basis:
        raise ValueError('all original48 input recipes unchanged')
    return rows

def coverage(rows):
    return dict(cases=len(rows), dtypes=[5, 6], ranks=[5, 64],
        leaf_shape_tail=[2, 3], view_kinds=['transpose', 'overlap-offset'],
        clone_depths=[1, 2, 3], release_view_before_backward=[False, True],
        clear_middle=[False, True], direct_view_calls=len(rows),
        clone_calls=sum(row['clone_depth'] for row in rows),
        retain_calls=2 * sum(row['clone_depth'] for row in rows),
        backward_calls=4 * len(rows),
        gradient_clear_calls=sum((row['clone_depth'] + 1) * len(row['clear_after']) for row in rows),
        view_retain_calls=0, nested_or_nonleaf_view_base=False,
        all_expected_values_require_actual_Torch=True)
