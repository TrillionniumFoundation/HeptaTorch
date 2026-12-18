#!/usr/bin/env python3
"""Independent small-file source review; does not run the desktop admission gate."""
import ast
import hashlib
import itertools
import json
from pathlib import Path
import sys


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(tree):
    rows = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    assert len({n.name for n in rows}) == len(rows)
    return {n.name: n for n in rows}


def literal(tree, name):
    matches = [n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
               and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
               and n.targets[0].id == name]
    assert len(matches) == 1
    return ast.literal_eval(matches[0])


def addresses(shape, stride, offset):
    assert len(shape) == len(stride) and all(type(x) is int and x > 0 for x in shape)
    assert all(type(x) is int and x >= 0 for x in stride) and type(offset) is int and offset >= 0
    return [offset + sum(i * s for i, s in zip(indices, stride))
            for indices in itertools.product(*(range(n) for n in shape))]


def main():
    root = Path(__file__).resolve().parent
    source = root / 'repository/tests/typed_overlap_branch252_reference_v1'
    old = (source / 'basis/dual168.py').read_bytes()
    new = (source / 'producer.py').read_bytes()
    changes = json.loads((source / 'source-edits.json').read_bytes())
    population = json.loads((source / 'complete-population.json').read_bytes())
    assert (len(old), sha(old)) == (15806, '76ce083c0e505dca0ac686d4b3f091d6641da63ef832926e3e36a0e07bde697d')
    assert (len(new), sha(new)) == (22830, 'b282a6ba150615ad36a68e5eee8c71901343686b75cc0dbae4c8783a264060f1')
    for path in (source / 'basis/dual168.py', source / 'producer.py', source / 'check-source.py'):
        compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0)
    assert len(changes) == 10
    current = old.decode('ascii')
    for change in changes:
        a, b, offset = change['old'], change['new'], change['offset_at_edit']
        assert current.count(a) == 1 and current.index(a) == offset
        current = current[:offset] + b + current[offset + len(a):]
    assert current.encode('ascii') == new
    for change in reversed(changes):
        a, b, offset = change['old'], change['new'], change['offset_at_edit']
        assert current[offset:offset + len(b)] == b
        current = current[:offset] + a + current[offset + len(b):]
    assert current.encode('ascii') == old
    oldtree, newtree = ast.parse(old), ast.parse(new)
    before, after = functions(oldtree), functions(newtree)
    assert set(after) - set(before) == {'branch_population', 'clone_hook', 'observe_branch'}
    unchanged = []
    for name, node in before.items():
        if name == 'main':
            continue
        old_text = ast.get_source_segment(old.decode('ascii'), node)
        assert old_text == ast.get_source_segment(new.decode('ascii'), after[name])
        assert ast.dump(node, include_attributes=False) == ast.dump(after[name], include_attributes=False)
        unchanged.append(name)
    assert len(unchanged) == 15
    layouts = literal(newtree, 'layouts')
    assert layouts == literal(oldtree, 'layouts') and len(layouts) == 7
    targets = literal(newtree, 'target_names')
    assert targets == ['leaf', 'branch0-clone0', 'branch0-clone1', 'branch1-clone0', 'branch1-clone1']
    namespace = {'itertools': itertools}
    body = ast.Module(body=[after['view_population'], after['branch_population']], type_ignores=[])
    exec(compile(ast.fix_missing_locations(body), '<pure-population-functions>', 'exec'), namespace)
    expected_ids, actual_ids = [], []
    coincidences = []
    rows = population['cases']
    assert population['cases_count'] == len(rows) == 252 and population['planned_backward_calls'] == 756
    for dtype, leaf, indices, pattern in itertools.product((5, 6), layouts,
            itertools.combinations(range(4), 2), ('positive_integers', 'mixed_special', 'signed_zero')):
        leaf_addresses = addresses(leaf['shape'], leaf['stride'], 0)
        extent = max(leaf_addresses) + 1
        capacity = extent + 4
        pair_index = list(itertools.combinations(range(4), 2)).index(indices)
        views = namespace['view_population'](leaf, extent)
        pairs = namespace['branch_population'](leaf, extent)
        pair = pairs[pair_index]
        assert pair['pair_index'] == pair_index and tuple(pair['view_indices']) == indices
        assert pair['views'] == [views[i] for i in indices]
        selected = pair['views']
        wanted_id = 'd%d-%s-p%d-%s__%s-%s' % (dtype, leaf['label'], pair_index,
            selected[0]['label'], selected[1]['label'], pattern)
        row = rows[len(expected_ids)]
        expected_ids.append(wanted_id)
        actual_ids.append(row['id'])
        assert row['dtype'] == dtype and row['pattern'] == pattern and row['leaf'] == leaf
        assert row['views'] == selected and tuple(row['view_indices']) == indices and row['pair_index'] == pair_index
        assert row['leaf_relative_addresses'] == leaf_addresses
        assert row['leaf_extent'] == extent and row['original_leaf_capacity_words'] == capacity
        assert row['gradient_targets'] == targets and row['clone_depth_per_branch'] == 2
        all_addresses = [addresses(v['shape'], v['stride'], v['offset']) for v in selected]
        assert all(all(0 <= i < capacity for i in a) and len(set(a)) < len(a) for a in all_addresses)
        assert row['views_absolute_addresses'] == all_addresses
        same_metadata = all(selected[0][k] == selected[1][k] for k in ('shape', 'stride', 'offset'))
        assert row['view_metadata_equal'] is same_metadata and row['required_distinct_actual_view_objects'] is True
        if same_metadata:
            coincidences.append(wanted_id)
        assert row['actual_Torch_executed'] is False and row['native_candidate_qualified'] is False
        assert len(row['steps']) == 3
        visited = [False, False]
        holdings = 0
        hooks = [0] * 5
        for step, (branch, rotation) in enumerate(zip((0, 1, 0), (0, 5, 11))):
            observed = row['steps'][step]
            selected_targets = [0, 1 + 2 * branch, 2 + 2 * branch]
            visited[branch] = True
            present = [True, visited[0], visited[0], visited[1], visited[1]]
            holdings += sum(present)
            deltas = [int(i in selected_targets) for i in range(5)]
            hooks = [a + b for a, b in zip(hooks, deltas)]
            assert observed['step'] == step and observed['branch_index'] == branch and observed['rotation'] == rotation
            assert observed['gradient_presence'] == present and observed['visited_targets'] == selected_targets
            assert observed['hook_deltas'] == deltas and observed['held_observations_so_far'] == holdings
            assert observed['clear_all_five_after'] is (step == 1)
            view = selected[branch]
            stride, extent_now = [], 1
            for size in reversed(view['shape']):
                stride.insert(0, 2 * extent_now)
                extent_now *= size
            seed_addresses = addresses(view['shape'], stride, 1)
            assert observed['seed_shape'] == view['shape'] and observed['seed_stride'] == stride
            assert observed['seed_offset'] == 1 and observed['seed_addresses'] == seed_addresses
            assert observed['seed_capacity_words'] == max(seed_addresses) + 4
            if step == 1:
                visited = [False, False]
        assert hooks == [3, 2, 2, 1, 1] and holdings == 11
    assert expected_ids == actual_ids and len(set(actual_ids)) == 252
    assert len(coincidences) == 6 and all('rank6_all_zero-p4-' in cid for cid in coincidences)
    assert 'torch' not in sys.modules
    report = {
        'status': 'PASS_INDEPENDENT_CLOUD_PYTHON_SOURCE_REVIEW_ONLY',
        'candidate': {'bytes': len(new), 'sha256': sha(new)},
        'whole_parent_byte_inverse': True, 'whole_forward_bytes': True,
        'complete_edits': 10, 'compiled_Python_files': 3,
        'unchanged_original_functions': unchanged,
        'complete_population_cases_checked': len(rows), 'planned_backwards': 756,
        'five_gradient_targets_and_nullability_checked': True,
        'all_original_storage_capacities_preserved': True,
        'coincident_metadata_cases_retained': coincidences,
        'Torch_executed': False, 'HIA_executed': False,
        'reference_started': False, 'native_candidate_qualified': False,
        'original_desktop_20GiB_source_gate_executed': False,
        'scope': 'Read complete immutable small source files and execute only two pure integer population functions; no original desktop source admission, fixed reference, or native task was executed.'}
    (root / 'review.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
