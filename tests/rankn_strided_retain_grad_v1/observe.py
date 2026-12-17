def observe(torch, row):
    import warnings
    leaf, external = custody.make_tensor(torch, row['leaf'])
    alias = leaf.detach() if row['mutation'] is not None else None
    leaf.requires_grad_(True)
    need(leaf.is_leaf and leaf._base is None and leaf.grad_fn is None, 'actual direct root leaf')
    seeds = [custody.make_tensor(torch, recipe) for recipe in row['seeds']]
    views = []
    def warning_rows(captured):
        return [dict(category=w.category.__name__, category_module=w.category.__module__,
            message=str(w.message), filename=w.filename, lineno=w.lineno) for w in captured]
    def tensor(value):
        if value is None: return None
        result = custody.snapshot(value, 0, leaf)
        result['identity'] = custody.identity(value, leaf)
        result['identity'].update(is_leaf=value.is_leaf, retains_grad=value.retains_grad,
            base_tensor_impl=None if value._base is None else int(value._base._cdata))
        return result
    def state(index=None):
        seed = None if index is None else seeds[index][0]
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            gradient = leaf.grad
            view_gradients = [view.grad for view in views]
        return dict(leaf=tensor(leaf), alias=tensor(alias), views=[tensor(view) for view in views],
            leaf_gradient=tensor(gradient), view_gradients=[tensor(value) for value in view_gradients],
            seed=tensor(seed), external_leaf_hex=bytes(external).hex(),
            external_seed_hex=None if index is None else bytes(seeds[index][1]).hex(),
            relationships=[dict(view_base_is_leaf=view._base is leaf,
                view_shares_storage=view.untyped_storage()._cdata == leaf.untyped_storage()._cdata,
                view_and_leaf_version_equal=view._version == leaf._version) for view in views],
            observation_warnings=warning_rows(captured))
    item = dict(id=row['id'], recipe=row, recipe_sha256=fixtures.digest(row),
        actual_torch_executed=True, native_executed=False, initial=state(),
        seeds_before=[tensor(value) for value, _ in seeds])
    leaf_retention = []
    for repetition in range(row['repeat_retain_calls']):
        event = dict(repetition=repetition, before=state())
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            try:
                returned = leaf.retain_grad()
            except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as error:
                event.update(status='error', exception_type=type(error).__name__,
                    exception_module=type(error).__module__, message=str(error))
            else:
                event.update(status='success', return_is_none=returned is None)
        event.update(warnings=warning_rows(captured), after=state())
        leaf_retention.append(event)
    constructions = []
    for index, geometry in enumerate(row['views']):
        source = leaf if not views else views[-1]
        event = dict(index=index, before=state())
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            try:
                value = source.as_strided(geometry['shape'], geometry['strides'], geometry['offset'])
            except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as error:
                event.update(status='error', exception_type=type(error).__name__,
                    exception_module=type(error).__module__, message=str(error))
            else:
                views.append(value)
                event['status'] = 'success'
        event.update(warnings=warning_rows(captured), after=state())
        constructions.append(event)
        if event['status'] == 'error': break
    outcome = dict(status=constructions[-1]['status'], warnings=[],
        constructions=constructions, after_construct=state(), leaf_retention=leaf_retention)
    if outcome['status'] == 'error':
        for key in ('exception_type', 'exception_module', 'message'):
            outcome[key] = constructions[-1][key]
    else:
        retention = []
        for target in row['retained_view_indices']:
            for repetition in range(row['repeat_retain_calls']):
                event = dict(target=target, repetition=repetition, before=state())
                with warnings.catch_warnings(record=True) as captured:
                    warnings.simplefilter('always')
                    try:
                        returned = views[target].retain_grad()
                    except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as error:
                        event.update(status='error', exception_type=type(error).__name__,
                            exception_module=type(error).__module__, message=str(error))
                    else:
                        event.update(status='success', return_is_none=returned is None)
                event.update(warnings=warning_rows(captured), after=state())
                retention.append(event)
        outcome['retention'] = retention
        outcome['mutation'] = None
        if row['mutation'] is not None:
            event = dict(before=state())
            with warnings.catch_warnings(record=True) as captured:
                warnings.simplefilter('always')
                try:
                    alias.fill_(row['mutation']['value'])
                except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as error:
                    event.update(status='error', exception_type=type(error).__name__,
                        exception_module=type(error).__module__, message=str(error))
                else:
                    event['status'] = 'success'
            event.update(warnings=warning_rows(captured), after=state())
            outcome['mutation'] = event
        attempts = []
        for index, (retain, pair) in enumerate(zip(row['retain_graph'], seeds)):
            seed, _ = pair
            event = dict(index=index, retain_graph=retain, create_graph=row['create_graph'], before=state(index))
            with warnings.catch_warnings(record=True) as captured:
                warnings.simplefilter('always')
                try:
                    views[-1].backward(seed, retain_graph=retain, create_graph=row['create_graph'])
                except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as error:
                    event.update(status='error', exception_type=type(error).__name__,
                        exception_module=type(error).__module__, message=str(error))
                else:
                    event['status'] = 'success'
            event.update(warnings=warning_rows(captured), after=state(index))
            if index == row['clear_gradient_after_backward']:
                with warnings.catch_warnings(record=True) as captured:
                    warnings.simplefilter('always')
                    try:
                        leaf.grad = None
                        for target in row['retained_view_indices']:
                            views[target].grad = None
                    except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as error:
                        clear = dict(status='error', exception_type=type(error).__name__,
                            exception_module=type(error).__module__, message=str(error))
                    else:
                        clear = dict(status='success')
                clear.update(warnings=warning_rows(captured), after=state(index))
                event['clear_gradient'] = clear
            attempts.append(event)
        outcome['backward'] = attempts
    item.update(outcome=outcome, final=state(), seeds_after=[tensor(value) for value, _ in seeds],
        external_seeds_after_hex=[bytes(raw).hex() for _, raw in seeds])
    return item
