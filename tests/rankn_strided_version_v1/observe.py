def observe(torch, row):
    import warnings

    leaf, external = custody.make_tensor(torch, row['leaf'])
    alias = leaf.detach()
    leaf.requires_grad_(True)
    need(leaf.is_leaf and leaf._base is None and leaf.grad_fn is None,
         'actual contiguous AD leaf with its complete original Storage')
    seeds_and_external = [custody.make_tensor(torch, recipe) for recipe in row['seeds']]
    view = None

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

    def state(seed_index=None):
        seed = None if seed_index is None else seeds_and_external[seed_index][0]
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            leaf_gradient = leaf.grad
            view_gradient = None if view is None else view.grad
        return dict(leaf=tensor(leaf), alias=tensor(alias), view=tensor(view), leaf_gradient=tensor(leaf_gradient),
            view_gradient=tensor(view_gradient), seed=tensor(seed), external_leaf_hex=bytes(external).hex(),
            external_seed_hex=None if seed_index is None else bytes(seeds_and_external[seed_index][1]).hex(),
            relationships=dict(view_base_is_leaf=False if view is None else view._base is leaf,
                view_shares_storage=False if view is None else view.untyped_storage()._cdata == leaf.untyped_storage()._cdata,
                view_and_leaf_version_equal=False if view is None else view._version == leaf._version,
                alias_shares_storage=alias.untyped_storage()._cdata == leaf.untyped_storage()._cdata,
                alias_and_leaf_version_equal=alias._version == leaf._version),
            observation_warnings=warning_rows(captured))

    item = dict(id=row['id'], recipe=row, recipe_sha256=fixtures.digest(row),
        actual_torch_executed=True, native_executed=False, initial=state(),
        seeds_before=[tensor(seed) for seed, _ in seeds_and_external])
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter('always')
        try:
            geometry = row['view']
            view = leaf.as_strided(geometry['shape'], geometry['strides'], geometry['offset'])
        except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as error:
            outcome = dict(status='error', exception_type=type(error).__name__,
                           exception_module=type(error).__module__, message=str(error))
        else:
            outcome = dict(status='success')
    outcome['warnings'] = warning_rows(captured)
    outcome['after_construct'] = state()
    if outcome['status'] == 'success':
        mutation = dict(action=row['mutation']['action'], before=state())
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            try:
                alias.fill_(row['mutation']['scalar'])
            except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as error:
                mutation.update(status='error', exception_type=type(error).__name__,
                                exception_module=type(error).__module__, message=str(error))
            else:
                mutation['status'] = 'success'
        mutation.update(warnings=warning_rows(captured), after=state())
        outcome['mutation'] = mutation
        attempts = []
        for index, (retain, pair) in enumerate(zip(row['retain_graph'], seeds_and_external)):
            seed, seed_external = pair
            step = dict(index=index, retain_graph=retain, create_graph=row['create_graph'], before=state(index))
            with warnings.catch_warnings(record=True) as captured:
                warnings.simplefilter('always')
                try:
                    view.backward(seed, retain_graph=retain, create_graph=row['create_graph'])
                except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as error:
                    step.update(status='error', exception_type=type(error).__name__,
                                exception_module=type(error).__module__, message=str(error))
                else:
                    step['status'] = 'success'
            step['warnings'] = warning_rows(captured)
            step['after'] = state(index)
            if index == row['clear_gradient_after_backward']:
                with warnings.catch_warnings(record=True) as captured:
                    warnings.simplefilter('always')
                    try:
                        leaf.grad = None
                    except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as error:
                        clear = dict(status='error', exception_type=type(error).__name__,
                                     exception_module=type(error).__module__, message=str(error))
                    else:
                        clear = dict(status='success')
                clear.update(warnings=warning_rows(captured), after=state(index))
                step['clear_gradient'] = clear
            attempts.append(step)
        outcome['backward'] = attempts
    item.update(outcome=outcome, final=state(), seeds_after=[tensor(seed) for seed, _ in seeds_and_external],
                external_seeds_after_hex=[bytes(raw).hex() for _, raw in seeds_and_external])
    return item
