def observe(torch, row):
    import warnings
    leaf, external = custody.make_tensor(torch, row['leaf'])
    alias = leaf.detach() if row['mutation'] is not None else None
    leaf.requires_grad_(True)
    need(leaf.is_leaf and leaf._base is None and leaf.grad_fn is None, 'actual direct leaf')
    seeds = [custody.make_tensor(torch, recipe) for recipe in row['seeds']]
    clone = None

    def warning_rows(captured):
        return [dict(category=w.category.__name__, category_module=w.category.__module__,
                     message=str(w.message), filename=w.filename, lineno=w.lineno) for w in captured]

    def tensor(value):
        if value is None:
            return None
        result = custody.snapshot(value, 0, leaf)
        result['identity'] = custody.identity(value, leaf)
        result['identity'].update(is_leaf=value.is_leaf, retains_grad=value.retains_grad,
            base_tensor_impl=None if value._base is None else int(value._base._cdata))
        return result

    def state(index=None):
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            leaf_gradient = leaf.grad
            clone_gradient = None if clone is None else clone.grad
        return dict(leaf=tensor(leaf), alias=tensor(alias), clone=tensor(clone),
            leaf_gradient=tensor(leaf_gradient), clone_gradient=tensor(clone_gradient),
            seed=None if index is None else tensor(seeds[index][0]),
            external_leaf_hex=bytes(external).hex(),
            external_seed_hex=None if index is None else bytes(seeds[index][1]).hex(),
            relationships=dict(clone_is_leaf=clone is leaf,
                clone_shares_storage=False if clone is None else clone.untyped_storage()._cdata == leaf.untyped_storage()._cdata,
                clone_base_is_leaf=False if clone is None else clone._base is leaf,
                clone_and_leaf_version_equal=False if clone is None else clone._version == leaf._version),
            observation_warnings=warning_rows(captured))

    def event(function, index=None):
        result = dict(before=state(index))
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            try:
                returned = function()
            except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as error:
                result.update(status='error', exception_type=type(error).__name__,
                    exception_module=type(error).__module__, message=str(error))
            else:
                result.update(status='success', return_is_none=returned is None)
        result.update(warnings=warning_rows(captured), after=state(index))
        return result

    item = dict(id=row['id'], recipe=row, recipe_sha256=fixtures.digest(row),
        actual_torch_executed=True, native_executed=False, initial=state(),
        seeds_before=[tensor(value) for value, _ in seeds])
    leaf_retention = []
    for repetition in range(row['repeat_retain_calls']):
        observed = event(leaf.retain_grad)
        observed['repetition'] = repetition
        leaf_retention.append(observed)

    def construct():
        nonlocal clone
        clone = leaf.clone(memory_format=getattr(torch, row['memory_format']))
        return clone

    construction = event(construct)
    outcome = dict(status=construction['status'], warnings=[], construction=construction,
                   leaf_retention=leaf_retention, after_construct=state())
    if construction['status'] == 'error':
        for name in ('exception_type', 'exception_module', 'message'):
            outcome[name] = construction[name]
    else:
        retention = []
        for repetition in range(row['repeat_retain_calls']):
            observed = event(clone.retain_grad)
            observed['repetition'] = repetition
            retention.append(observed)
        outcome['retention'] = retention
        outcome['mutation'] = None
        if row['mutation'] is not None:
            outcome['mutation'] = event(lambda: alias.fill_(row['mutation']['value']))
        backward = []
        for index, (retain_graph, pair) in enumerate(zip(row['retain_graph'], seeds)):
            observed = event(lambda: clone.backward(pair[0], retain_graph=retain_graph,
                                                    create_graph=row['create_graph']), index)
            observed.update(index=index, retain_graph=retain_graph, create_graph=row['create_graph'])
            if index == row['clear_gradient_after_backward']:
                def clear():
                    leaf.grad = None
                    clone.grad = None
                observed['clear_gradient'] = event(clear, index)
            backward.append(observed)
        outcome['backward'] = backward
    item.update(outcome=outcome, final=state(), seeds_after=[tensor(value) for value, _ in seeds],
                external_seeds_after_hex=[bytes(raw).hex() for _, raw in seeds])
    return item
