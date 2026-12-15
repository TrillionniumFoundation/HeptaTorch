def validate_rows(rows, recipes, validate_snapshot, digest, need):
    counts = dict(success=0, error=0, backward_success=0, backward_error=0)
    tensor_fields = {'dtype', 'torch_dtype', 'shape', 'strides', 'offset', 'numel', 'width',
                     'storage_bytes', 'logical_hex', 'physical_hex', 'version', 'shares_storage', 'identity'}
    identity_fields = {'tensor_impl', 'storage_impl', 'storage_data_ptr', 'tensor_data_ptr', 'version',
                       'is_view', 'base_is_input', 'requires_grad', 'grad_fn', 'is_leaf',
                       'retains_grad', 'base_tensor_impl'}

    def warnings(value):
        need(isinstance(value, list), 'complete observed warning list')
        for row in value:
            need(set(row) == {'category', 'category_module', 'message', 'filename', 'lineno'}
                 and all(isinstance(row[key], str) for key in ('category', 'category_module', 'message', 'filename'))
                 and type(row['lineno']) is int and row['lineno'] > 0, 'literal original warning provenance')

    def tensor(value, leaf):
        need(set(value) == tensor_fields, 'all complete actual Tensor snapshot fields')
        validate_snapshot(value)
        need(value['dtype'] == 0 and value['torch_dtype'] == 'torch.float32', 'actual F32 observation')
        meta = value['identity']
        need(set(meta) == identity_fields, 'complete actual identity and AD flags')
        need(all(type(meta[key]) is int and meta[key] > 0 for key in ('tensor_impl', 'storage_impl'))
             and all(type(meta[key]) is int and meta[key] >= 0 for key in ('storage_data_ptr', 'tensor_data_ptr', 'version')),
             'actual implementation addresses, data pointers and Version')
        need(all(type(meta[key]) is bool for key in ('is_view', 'base_is_input', 'requires_grad', 'is_leaf', 'retains_grad')),
             'actual boolean view and autograd observations')
        need(meta['base_tensor_impl'] is None or type(meta['base_tensor_impl']) is int and meta['base_tensor_impl'] > 0,
             'literal actual base identity')
        need(meta['version'] == value['version']
             and (meta['grad_fn'] is None or isinstance(meta['grad_fn'], str))
             and meta['is_view'] == (meta['base_tensor_impl'] is not None), 'complete actual view/base metadata')
        need(meta['base_is_input'] == (meta['base_tensor_impl'] == leaf['identity']['tensor_impl'])
             and value['shares_storage'] == (meta['storage_impl'] == leaf['identity']['storage_impl']),
             'observed base and Storage relationships agree with actual identities')

    def state(value, recipe):
        need(set(value) == {'leaf', 'view', 'leaf_gradient', 'view_gradient', 'seed', 'external_leaf_hex',
                           'external_seed_hex', 'relationships', 'observation_warnings'}, 'complete actual AD state')
        leaf = value['leaf']
        tensor(leaf, leaf)
        need(all(leaf[key] == recipe['leaf'][key] for key in ('dtype', 'shape', 'strides', 'offset', 'physical_hex'))
             and leaf['identity']['requires_grad'] and leaf['identity']['is_leaf']
             and leaf['identity']['base_tensor_impl'] is None and leaf['identity']['grad_fn'] is None,
             'the padding-bearing requested leaf remains the actual AD root')
        need(value['external_leaf_hex'] == recipe['leaf']['physical_hex'] == leaf['physical_hex'],
             'all original external physical bytes remain bound to the actual leaf Storage')
        for name in ('view', 'leaf_gradient', 'view_gradient', 'seed'):
            if value[name] is not None:
                tensor(value[name], leaf)
        view = value['view']
        relationship = dict(view_base_is_leaf=False if view is None else view['identity']['base_tensor_impl'] == leaf['identity']['tensor_impl'],
            view_shares_storage=False if view is None else view['identity']['storage_impl'] == leaf['identity']['storage_impl'],
            view_and_leaf_version_equal=False if view is None else view['version'] == leaf['version'])
        need(value['relationships'] == relationship and all(type(v) is bool for v in relationship.values()),
             'all complete observed view/root relationships')
        if view is not None:
            need(all(view[key] == recipe['view'][key] for key in ('dtype', 'shape', 'strides', 'offset'))
                 and all(relationship.values()) and view['physical_hex'] == leaf['physical_hex']
                 and view['storage_bytes'] == leaf['storage_bytes']
                 and view['identity']['requires_grad'] and not view['identity']['is_leaf']
                 and not view['identity']['retains_grad'] and view['identity']['grad_fn'] is not None,
                 'actual complete direct-leaf differentiable AsStrided view')
        need(value['view_gradient'] is None, 'the original recipe never retains nonleaf gradient')
        gradient = value['leaf_gradient']
        if gradient is not None:
            need(gradient['shape'] == leaf['shape'] and not gradient['identity']['requires_grad']
                 and gradient['identity']['grad_fn'] is None, 'actual first-order leaf gradient')
        if value['seed'] is None:
            need(value['external_seed_hex'] is None, 'no invented absent seed Storage')
        else:
            need(value['external_seed_hex'] == value['seed']['physical_hex']
                 and not value['seed']['identity']['requires_grad'], 'entire actual first-order seed bytes')
        warnings(value['observation_warnings'])

    def outcome(value):
        need(value['status'] in ('success', 'error'), 'literal actual success or failure')
        warnings(value['warnings'])
        if value['status'] == 'error':
            need(all(isinstance(value[key], str) for key in ('exception_type', 'exception_module', 'message')),
                 'complete original exception without an expected result substitution')

    def without_seed(value):
        return {key: item for key, item in value.items() if key not in ('seed', 'external_seed_hex')}

    for recipe, row in zip(recipes, rows):
        need(set(row) == {'id', 'recipe', 'recipe_sha256', 'actual_torch_executed', 'native_executed',
                         'initial', 'seeds_before', 'outcome', 'final', 'seeds_after', 'external_seeds_after_hex'},
             'all complete actual reference row fields')
        need(row['id'] == recipe['id'] and row['recipe'] == recipe and row['recipe_sha256'] == digest(recipe)
             and row['actual_torch_executed'] is True and row['native_executed'] is False,
             'entire original recipe, original order and actual independent execution')
        state(row['initial'], recipe)
        need(row['initial']['view'] is None and row['initial']['leaf_gradient'] is None
             and row['initial']['seed'] is None, 'complete original pre-construction state')
        need(len(row['seeds_before']) == len(row['seeds_after']) == len(recipe['seeds']) == 4
             and row['seeds_before'] == row['seeds_after'], 'every original seed remains byte/identity unchanged')
        for seed, expected, external in zip(row['seeds_before'], recipe['seeds'], row['external_seeds_after_hex']):
            tensor(seed, row['initial']['leaf'])
            need(all(seed[key] == expected[key] for key in ('dtype', 'shape', 'strides', 'offset', 'physical_hex'))
                 and external == expected['physical_hex'], 'all complete seed recipes and backing bytes')
        result = row['outcome']
        outcome(result)
        counts[result['status']] += 1
        state(result['after_construct'], recipe)
        need(result['after_construct']['leaf'] == row['initial']['leaf']
             and result['after_construct']['leaf_gradient'] is None, 'construct preserves leaf and gradient absence')
        previous = result['after_construct']
        if result['status'] == 'success':
            need(previous['view'] is not None and len(result['backward']) == 4, 'all four backward attempts retained')
            for index, step in enumerate(result['backward']):
                need(step['index'] == index and step['retain_graph'] is recipe['retain_graph'][index]
                     and step['create_graph'] is False, 'exact backward flags and order')
                state(step['before'], recipe)
                need(without_seed(step['before']) == without_seed(previous)
                     and step['before']['seed'] == row['seeds_before'][index], 'previous state is next actual input')
                outcome(step)
                counts['backward_' + step['status']] += 1
                state(step['after'], recipe)
                need(all(step['after'][key] == step['before'][key] for key in
                         ('leaf', 'view', 'seed', 'external_leaf_hex', 'external_seed_hex', 'relationships')),
                     'actual backward preserves the complete forward and seed state')
                previous = step['after']
                need(('clear_gradient' in step) == (index == recipe['clear_gradient_after_backward']),
                     'clear only at the specified original event')
                if 'clear_gradient' in step:
                    clear = step['clear_gradient']
                    outcome(clear)
                    state(clear['after'], recipe)
                    need(all(clear['after'][key] == previous[key] for key in previous if key != 'leaf_gradient'),
                         'actual clear preserves every other recorded field')
                    if clear['status'] == 'success':
                        need(clear['after']['leaf_gradient'] is None, 'successful clear removes leaf gradient')
                    previous = clear['after']
        else:
            need('backward' not in result and result['after_construct']['view'] is None,
                 'failed construction has no fabricated view or backward result')
        state(row['final'], recipe)
        need(without_seed(row['final']) == without_seed(previous) and row['final']['seed'] is None,
             'entire final state equals the actual last completed attempt')
    return counts
