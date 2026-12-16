def validate_rows(rows, recipes, validate_snapshot, digest, need):
    counts = dict(success=0, error=0, backward_success=0, backward_error=0)
    tensor_fields = {'dtype', 'torch_dtype', 'shape', 'strides', 'offset', 'numel', 'width',
                     'storage_bytes', 'logical_hex', 'physical_hex', 'version', 'shares_storage', 'identity'}
    identity_fields = {'tensor_impl', 'storage_impl', 'storage_data_ptr', 'tensor_data_ptr', 'version',
                       'is_view', 'base_is_input', 'requires_grad', 'grad_fn', 'is_leaf',
                       'retains_grad', 'base_tensor_impl'}
    state_fields = {'leaf', 'alias', 'clone', 'leaf_gradient', 'clone_gradient', 'seed',
                    'external_leaf_hex', 'external_seed_hex', 'relationships', 'observation_warnings'}

    def warnings(value):
        need(isinstance(value, list), 'complete original warning list')
        for row in value:
            need(set(row) == {'category', 'category_module', 'message', 'filename', 'lineno'}
                 and all(isinstance(row[k], str) for k in ('category', 'category_module', 'message', 'filename'))
                 and type(row['lineno']) is int and row['lineno'] > 0, 'complete literal warning provenance')

    def tensor(value, leaf):
        need(set(value) == tensor_fields, 'complete actual Tensor fields')
        validate_snapshot(value)
        meta = value['identity']
        need(value['dtype'] == 0 and value['torch_dtype'] == 'torch.float32' and set(meta) == identity_fields,
             'actual F32 and complete identity fields')
        need(all(type(meta[k]) is int and meta[k] > 0 for k in ('tensor_impl', 'storage_impl'))
             and all(type(meta[k]) is int and meta[k] >= 0 for k in ('storage_data_ptr', 'tensor_data_ptr', 'version')),
             'literal observed implementation identities, pointers and Version')
        need(all(type(meta[k]) is bool for k in ('is_view', 'base_is_input', 'requires_grad', 'is_leaf', 'retains_grad')),
             'actual boolean graph metadata')
        need(meta['version'] == value['version'] and
             (meta['base_tensor_impl'] is None or type(meta['base_tensor_impl']) is int and meta['base_tensor_impl'] > 0)
             and (meta['grad_fn'] is None or isinstance(meta['grad_fn'], str)), 'actual base and grad-function metadata')
        need(meta['is_view'] == (meta['base_tensor_impl'] is not None)
             and meta['base_is_input'] == (meta['base_tensor_impl'] == leaf['identity']['tensor_impl'])
             and value['shares_storage'] == (meta['storage_impl'] == leaf['identity']['storage_impl']),
             'observed relationships agree with complete actual identities')

    def state(value, recipe):
        need(set(value) == state_fields, 'complete observed clone/retained state')
        leaf = value['leaf']; tensor(leaf, leaf)
        need(all(leaf[k] == recipe['leaf'][k] for k in ('dtype', 'shape', 'strides', 'offset'))
             and leaf['identity']['is_leaf'] and leaf['identity']['requires_grad']
             and leaf['identity']['grad_fn'] is None and leaf['identity']['base_tensor_impl'] is None,
             'unchanged direct parent geometry and actual leaf identity')
        need(value['external_leaf_hex'] == leaf['physical_hex'], 'complete external leaf Storage bytes')
        for name in ('alias', 'clone', 'leaf_gradient', 'clone_gradient', 'seed'):
            if value[name] is not None:
                tensor(value[name], leaf)
        alias, clone = value['alias'], value['clone']
        need((alias is not None) == (recipe['mutation'] is not None), 'fixed detached-alias creation')
        if alias is not None:
            need(alias['identity']['requires_grad'] is False and alias['identity']['grad_fn'] is None
                 and alias['identity']['storage_impl'] == leaf['identity']['storage_impl']
                 and alias['version'] == leaf['version'] and alias['physical_hex'] == leaf['physical_hex'],
                 'actual detached alias shares Storage and Version with leaf')
        relationship = dict(clone_is_leaf=False if clone is None else clone['identity']['tensor_impl'] == leaf['identity']['tensor_impl'],
            clone_shares_storage=False if clone is None else clone['identity']['storage_impl'] == leaf['identity']['storage_impl'],
            clone_base_is_leaf=False if clone is None else clone['identity']['base_tensor_impl'] == leaf['identity']['tensor_impl'],
            clone_and_leaf_version_equal=False if clone is None else clone['version'] == leaf['version'])
        need(value['relationships'] == relationship, 'all actual clone/root relationship observations')
        if clone is not None:
            need(clone['shape'] == leaf['shape'] and clone['identity']['requires_grad']
                 and not clone['identity']['is_leaf'] and clone['identity']['grad_fn'] is not None,
                 'actual differentiable clone shape and graph')
        for name, target in (('leaf_gradient', leaf), ('clone_gradient', clone)):
            gradient = value[name]
            if gradient is not None:
                need(target is not None and gradient['shape'] == target['shape']
                     and not gradient['identity']['requires_grad'] and gradient['identity']['grad_fn'] is None,
                     'actual first-order retained or leaf gradient')
        if value['seed'] is None:
            need(value['external_seed_hex'] is None, 'absent seed has no invented external bytes')
        else:
            need(value['seed']['physical_hex'] == value['external_seed_hex']
                 and not value['seed']['identity']['requires_grad'], 'complete actual first-order seed')
        warnings(value['observation_warnings'])

    def outcome(value):
        need(value['status'] in ('success', 'error'), 'literal actual success/error')
        warnings(value['warnings'])
        if value['status'] == 'error':
            need(all(isinstance(value[k], str) for k in ('exception_type', 'exception_module', 'message')),
                 'complete original exception without substituting a desired result')
        elif 'return_is_none' in value:
            need(type(value['return_is_none']) is bool, 'literal public return observation')

    def no_seed(value):
        return {k: v for k, v in value.items() if k not in ('seed', 'external_seed_hex')}

    def event(value, previous, recipe, seed=None):
        outcome(value)
        state(value['before'], recipe); state(value['after'], recipe)
        need(no_seed(value['before']) == no_seed(previous), 'complete previous state is the next input')
        need(value['before']['seed'] == seed, 'exact seed assigned to the actual event')
        return value['after']

    for row, recipe in zip(rows, recipes):
        need(set(row) == {'id', 'recipe', 'recipe_sha256', 'actual_torch_executed', 'native_executed',
            'initial', 'seeds_before', 'outcome', 'final', 'seeds_after', 'external_seeds_after_hex'}, 'complete original actual row')
        need(row['id'] == recipe['id'] and row['recipe'] == recipe and row['recipe_sha256'] == digest(recipe)
             and row['actual_torch_executed'] is True and row['native_executed'] is False,
             'fixed complete input, original order and actual execution')
        state(row['initial'], recipe)
        need(row['initial']['leaf']['physical_hex'] == recipe['leaf']['physical_hex']
             and row['initial']['clone'] is None and row['initial']['leaf_gradient'] is None
             and row['initial']['clone_gradient'] is None and row['initial']['seed'] is None, 'complete original initial state')
        need(len(row['seeds_before']) == len(row['seeds_after']) == len(recipe['seeds']) == 4
             and row['seeds_before'] == row['seeds_after'] and len(row['external_seeds_after_hex']) == 4,
             'all four original seeds remain byte/identity unchanged')
        for observed, wanted, external in zip(row['seeds_before'], recipe['seeds'], row['external_seeds_after_hex']):
            tensor(observed, row['initial']['leaf'])
            need(all(observed[k] == wanted[k] for k in ('dtype', 'shape', 'strides', 'offset', 'physical_hex'))
                 and external == wanted['physical_hex'], 'every original seed recipe and complete external Storage')
        result = row['outcome']; outcome(result); counts[result['status']] += 1
        previous = row['initial']
        need(len(result['leaf_retention']) == recipe['repeat_retain_calls'] == 2, 'both leaf retain attempts')
        for i, attempt in enumerate(result['leaf_retention']):
            need(attempt['repetition'] == i, 'leaf retention order')
            previous = event(attempt, previous, recipe)
        previous = event(result['construction'], previous, recipe)
        state(result['after_construct'], recipe)
        need(previous == result['after_construct'] and result['status'] == result['construction']['status'],
             'complete actual construction result and status')
        if result['status'] == 'success':
            need(previous['clone'] is not None and len(result['retention']) == 2, 'all actual clone-retention attempts')
            for i, attempt in enumerate(result['retention']):
                need(attempt['repetition'] == i, 'clone retention order')
                previous = event(attempt, previous, recipe)
            need((result['mutation'] is None) == (recipe['mutation'] is None), 'fixed requested mutation attempt')
            if result['mutation'] is not None:
                previous = event(result['mutation'], previous, recipe)
            need(len(result['backward']) == 4, 'all four actual backward attempts preserved')
            for i, attempt in enumerate(result['backward']):
                need(attempt['index'] == i and attempt['retain_graph'] is recipe['retain_graph'][i]
                     and attempt['create_graph'] is False, 'all literal backward arguments')
                previous = event(attempt, previous, recipe, row['seeds_before'][i])
                counts['backward_' + attempt['status']] += 1
                need(all(attempt['before'][k] == attempt['after'][k] for k in
                     ('leaf', 'alias', 'clone', 'seed', 'external_leaf_hex', 'external_seed_hex', 'relationships')),
                     'complete forward and seed state preserved by backward')
                need(('clear_gradient' in attempt) == (i == recipe['clear_gradient_after_backward']), 'fixed clear event position')
                if 'clear_gradient' in attempt:
                    previous = event(attempt['clear_gradient'], previous, recipe, row['seeds_before'][i])
                    if attempt['clear_gradient']['status'] == 'success':
                        need(previous['leaf_gradient'] is None and previous['clone_gradient'] is None,
                             'actual successful clearing of both gradients')
        else:
            need('backward' not in result and previous['clone'] is None, 'construction error retains original after-state only')
        state(row['final'], recipe)
        need(no_seed(row['final']) == no_seed(previous) and row['final']['seed'] is None, 'entire final state equals last actual event')
    return counts
