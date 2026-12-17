def validate_rows(rows, recipes, validate_snapshot, digest, need):
    import copy
    import hashlib
    from pathlib import Path
    original = Path(__file__).resolve().parent.parent / 'rankn_strided_autograd_v1/observed_rows.py'
    raw = original.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == '6b2c675abd4c4ffc915a51d01c16cb1ea5ed5cdb4ecae034a58fbe50dde556b3',
         'whole frozen original complete Tensor and identity reader')
    prefix = raw[:raw.index(b'    def state(value, recipe):')]
    scope = {}
    exec(compile(prefix + b'    return tensor, warnings\n', str(original), 'exec'), scope)
    tensor, warnings = scope['validate_rows'](rows, recipes, validate_snapshot, digest, need)
    counts = dict(success=0, error=0, backward_success=0, backward_error=0)
    def outcome(value):
        need(value['status'] in ('success','error'), 'literal actual success or error')
        warnings(value['warnings'])
        if value['status'] == 'error':
            need(all(isinstance(value[k],str) for k in ('exception_type','exception_module','message')),
                 'complete original error provenance')
    def state(value, recipe, count):
        need(set(value) == {'leaf','alias','views','leaf_gradient','view_gradients','seed','external_leaf_hex',
            'external_seed_hex','relationships','observation_warnings'}, 'complete chained graph state')
        need(len(value['views']) == len(value['view_gradients']) == len(value['relationships']) == count,
             'every actual constructed intermediate is recorded')
        leaf = value['leaf']; tensor(leaf,leaf)
        need(all(leaf[k] == recipe['leaf'][k] for k in ('dtype','shape','strides','offset')),
             'complete original leaf geometry')
        need(leaf['identity']['requires_grad'] and leaf['identity']['is_leaf'] and
             leaf['identity']['base_tensor_impl'] is None and leaf['identity']['grad_fn'] is None,
             'original directly constructed differentiable leaf')
        need(value['external_leaf_hex'] == leaf['physical_hex'],
             'all original external input bytes unchanged')
        alias=value['alias']
        need((alias is not None) == (recipe['mutation'] is not None), 'exact detached alias population')
        if alias is not None:
            tensor(alias,leaf)
            need(all(alias[k] == leaf[k] for k in ('dtype','shape','strides','offset','physical_hex','logical_hex','storage_bytes','version')),
                 'entire alias geometry, physical Storage, values and shared Version')
            need(alias['identity']['storage_impl'] == leaf['identity']['storage_impl'] and
                 alias['identity']['tensor_impl'] != leaf['identity']['tensor_impl'] and
                 not alias['identity']['requires_grad'] and alias['identity']['is_leaf'] and
                 alias['identity']['base_tensor_impl'] is None and alias['identity']['grad_fn'] is None,
                 'actual detached alias identity and no graph ownership')
        for index,view in enumerate(value['views']):
            tensor(view,leaf); geometry=recipe['views'][index]
            need(all(view[k] == geometry[k] for k in ('dtype','shape','strides','offset')),
                 'entire actual geometry of each chain link')
            relationship = dict(view_base_is_leaf=view['identity']['base_tensor_impl'] == leaf['identity']['tensor_impl'],
                view_shares_storage=view['identity']['storage_impl'] == leaf['identity']['storage_impl'],
                view_and_leaf_version_equal=view['version'] == leaf['version'])
            need(value['relationships'][index] == relationship and all(relationship.values()),
                 'each true view shares the original root, Storage and Version')
            need(view['physical_hex'] == leaf['physical_hex'] and view['storage_bytes'] == leaf['storage_bytes']
                 and view['identity']['requires_grad'] and not view['identity']['is_leaf']
                 and view['identity']['grad_fn'] is not None,
                 'complete actual differentiable intermediate or output view')
            gradient=value['view_gradients'][index]
            if gradient is not None:
                tensor(gradient,leaf)
                need(gradient['shape']==view['shape'] and not gradient['identity']['requires_grad']
                     and gradient['identity']['grad_fn'] is None,
                     'complete actual first-order retained nonleaf gradient')
            if index not in recipe['retained_view_indices']:
                need(not view['identity']['retains_grad'] and gradient is None,
                     'an unselected view was never assigned or retained a gradient')
        for name in ('leaf_gradient','seed'):
            if value[name] is not None: tensor(value[name],leaf)
        gradient=value['leaf_gradient']
        if gradient is not None:
            need(gradient['shape'] == leaf['shape'] and not gradient['identity']['requires_grad']
                 and gradient['identity']['grad_fn'] is None, 'actual first-order leaf gradient')
        if value['seed'] is None:
            need(value['external_seed_hex'] is None, 'absent seed has no invented Storage')
        else:
            need(value['external_seed_hex'] == value['seed']['physical_hex']
                 and not value['seed']['identity']['requires_grad'], 'full actual constant seed Storage')
        warnings(value['observation_warnings'])
    def without_seed(value):
        return {k:v for k,v in value.items() if k not in ('seed','external_seed_hex')}
    def without_observation_warnings(value):
        return {k:v for k,v in value.items() if k!='observation_warnings'}
    need(len(rows) == len(recipes), 'all fixed actual rows without truncation')
    for recipe,row in zip(recipes,rows):
        need(set(row) == {'id','recipe','recipe_sha256','actual_torch_executed','native_executed','initial',
            'seeds_before','outcome','final','seeds_after','external_seeds_after_hex'}, 'complete literal actual row')
        need(row['id'] == recipe['id'] and row['recipe'] == recipe and row['recipe_sha256'] == digest(recipe)
             and row['actual_torch_executed'] is True and row['native_executed'] is False,
             'entire fixed input recipe and real Torch-only observation')
        state(row['initial'],recipe,0)
        need(row['initial']['leaf']['physical_hex'] == recipe['leaf']['physical_hex'], 'complete original leaf physical bytes before mutation')
        need(row['initial']['leaf_gradient'] is None and row['initial']['seed'] is None, 'original empty gradient state')
        need(len(row['seeds_before']) == len(row['seeds_after']) == len(row['external_seeds_after_hex']) == 4
             and row['seeds_before'] == row['seeds_after'], 'all original seeds and identities unchanged')
        for seed,expected,external in zip(row['seeds_before'],recipe['seeds'],row['external_seeds_after_hex']):
            tensor(seed,row['initial']['leaf'])
            need(all(seed[k] == expected[k] for k in ('dtype','shape','strides','offset','physical_hex'))
                 and external == expected['physical_hex'], 'all complete seed fixtures and external bytes')
        result=row['outcome']; outcome(result); counts[result['status']]+=1
        previous=row['initial']; count=0
        need(len(result['leaf_retention'])==recipe['repeat_retain_calls']==2,
             'all actual idempotent leaf retain_grad attempts')
        for repetition,event in enumerate(result['leaf_retention']):
            need(event['repetition']==repetition and event['before']==previous,
                 'every exact leaf-retention pre-state')
            outcome(event);state(event['after'],recipe,0)
            if event['status']=='success':
                need(event['return_is_none'] is True and without_observation_warnings(event['after'])==without_observation_warnings(previous),
                     'successful leaf retention returns None without changing Tensor state')
            previous=event['after']
        need(1 <= len(result['constructions']) <= len(recipe['views']), 'every attempted construction retained')
        for index,event in enumerate(result['constructions']):
            need(event['index'] == index and event['before'] == previous, 'exact graph construction order and pre-state')
            state(event['before'],recipe,count); outcome(event)
            if event['status'] == 'success': count+=1
            else: need(index == len(result['constructions'])-1, 'construction stops only at its actual first failure')
            state(event['after'],recipe,count)
            need(event['after']['leaf'] == previous['leaf'] and event['after']['leaf_gradient'] is None
                 and event['after']['views'][:index] == previous['views'], 'every existing chain prefix remains intact')
            previous=event['after']
        need(result['after_construct'] == previous and result['status'] == result['constructions'][-1]['status'],
             'literal complete post-construction outcome')
        if result['status'] == 'success':
            need(count == len(recipe['views']) and len(result['backward']) == 4, 'all fixed graph links and four backward attempts')
            plan=[(target,repetition) for target in recipe['retained_view_indices'] for repetition in range(2)]
            need(len(result['retention'])==len(plan), 'every prescribed retain_grad attempt retained')
            for event,(target,repetition) in zip(result['retention'],plan):
                need(event['target']==target and event['repetition']==repetition and event['before']==previous,
                     'exact selected nonleaf retention target and idempotent call order')
                outcome(event);state(event['after'],recipe,count)
                if event['status']=='success':
                    expected=copy.deepcopy(without_observation_warnings(previous))
                    expected['views'][target]['identity']['retains_grad']=True
                    need(event['return_is_none'] is True and without_observation_warnings(event['after'])==expected,
                         'successful nonleaf retention changes only its retained flag before any backward')
                previous=event['after']
            need((result['mutation'] is not None) == (recipe['mutation'] is not None), 'exact fixed shared-Version mutation')
            if result['mutation'] is not None:
                event=result['mutation']
                need(event['before'] == previous, 'entire immediately preceding chain state before alias fill')
                outcome(event);state(event['before'],recipe,count);state(event['after'],recipe,count)
                before,after=event['before'],event['after']
                need(after['leaf']['identity'] == dict(before['leaf']['identity'], version=after['leaf']['version']) and after['leaf_gradient'] is None and
                     after['alias']['identity'] == dict(before['alias']['identity'], version=after['alias']['version']) and
                     all(after['leaf'][k] == before['leaf'][k] for k in ('dtype','shape','strides','offset','storage_bytes')),
                     'mutation preserves original leaf, alias and Storage identities')
                if event['status'] == 'success':
                    need(after['leaf']['version'] == before['leaf']['version']+1 and
                         all(v['version'] == after['leaf']['version'] for v in after['views']),
                         'one successful alias fill increments the shared Version throughout the chain')
                previous=after
            for index,event in enumerate(result['backward']):
                need(event['index'] == index and event['retain_graph'] is recipe['retain_graph'][index]
                     and event['create_graph'] is False, 'original backward flags and order')
                state(event['before'],recipe,count)
                need(without_seed(event['before']) == without_seed(previous)
                     and event['before']['seed'] == row['seeds_before'][index], 'exact next input and original seed')
                outcome(event); counts['backward_'+event['status']]+=1; state(event['after'],recipe,count)
                need(all(event['after'][k] == event['before'][k] for k in
                    ('leaf','alias','views','seed','external_leaf_hex','external_seed_hex','relationships')),
                    'backward preserves every complete graph input and seed')
                previous=event['after']
                need(('clear_gradient' in event) == (index == recipe['clear_gradient_after_backward']), 'exact clear event')
                if 'clear_gradient' in event:
                    clear=event['clear_gradient']; outcome(clear); state(clear['after'],recipe,count)
                    need(all(clear['after'][k] == previous[k] for k in previous if k not in
                         ('leaf_gradient','view_gradients','observation_warnings')),
                         'clear preserves all graph inputs and original seeds')
                    if clear['status'] == 'success':
                        need(clear['after']['leaf_gradient'] is None and
                             all(g is None for g in clear['after']['view_gradients']),
                             'successful clear removes leaf and all selected retained gradients')
                    previous=clear['after']
        else:
            need('backward' not in result and 'retention' not in result and count < len(recipe['views']),
                 'no fabricated backward or nonleaf retention after a failed construction')
        state(row['final'],recipe,count)
        need(without_seed(row['final']) == without_seed(previous) and row['final']['seed'] is None,
             'entire final actual state equals the last executed event')
    need(original.read_bytes() == raw, 'whole original metadata reader remained unchanged')
    return counts
