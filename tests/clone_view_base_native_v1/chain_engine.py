"""Execute or reconstruct complete clone-chain observations without Tensor arithmetic."""
import struct
import chain_observer as observer

OLD = SHARED = None
need = observer.need


def configure(original, shared):
    global OLD, SHARED
    OLD, SHARED = original, shared
    shared.configure(original)


def command(opcode, action, first=0, second=0, third=0):
    return opcode, 1, action, first, second, third, 0, 0


def view_command(parent, geometry):
    words = [geometry['dtype'], len(geometry['shape']), geometry['offset'], geometry['storage_elements'],
             *geometry['shape'], *geometry['strides']]
    raw = struct.pack('<' + 'Q' * len(words), *words)
    return command(60025, 1, parent, OLD.s.wire.Payload(raw), len(raw))


def execute(run, recipe, actual):
    need(OLD is not None and actual['recipe'] == recipe and actual['actual_torch_executed']
         and not actual['native_executed'], 'complete literal actual reference case')
    label = recipe['id']
    leaf = run.call([OLD.s.create(recipe['leaf'])], label + ':leaf')[0]['value']
    run.call([(202, 1, 1, leaf)], label + ':requires-grad')
    seeds = [reply['value'] for reply in run.call([OLD.s.create(s) for s in recipe['seeds']], label + ':seeds')]
    nodes, owned = [leaf], [leaf, *seeds]
    differences, constructions, retention, backward, releases = [], [], [], [], []
    rollbacks = getters = stale = 0

    def state(expected, seed, event):
        result = run.memory(event).state(nodes, seed, owned, owned)
        differences.extend(observer.compare_state(result, expected, event))
        return result

    seed_memory = run.memory(label + ':complete-seeds-before')
    seed_memory.population(owned, owned)
    seed_before = [seed_memory.snapshot(seed, leaf) for seed in seeds]
    need([value['physical_hex'] for value in seed_before] == actual['final']['external_seeds_hex'],
         'every entire original external seed allocation')
    need(len(recipe['steps']) == len(actual['construction_steps']), 'all fixed ordered mixed construction events')
    for step_index, (step, event) in enumerate(zip(recipe['steps'], actual['construction_steps'])):
        kind, index = step['kind'], event['index']
        geometry = step.get('geometry')
        need(event['step_index'] == step_index and event['kind'] == kind, 'original actual mixed step identity')
        name = label + ':' + kind + '-' + str(index)
        before = state(event['before'], None, name + ':before')
        request = (view_command(nodes[-1], geometry) if kind == 'view'
                   else command(60020, 1, nodes[-1], recipe['native_clone_mode']))
        rollback = SHARED.prefix(run, [request], name); rollbacks += 1
        status, replies = run.attempt([request], name + ':execute')
        SHARED.compare_status(status, event['status'], name, differences)
        need(status == 0 and len(replies) == 1 and event['status'] == 'success',
             'actual chain construction admitted; preserve capture if native unexpectedly refuses')
        token = replies[0]['value']
        need(token not in owned and replies[0]['payload'] == b'', 'one new complete forward Tensor handle')
        nodes.append(token); owned.append(token)
        after = state(event['after'], None, name + ':after')
        query, values = run.call([command(60020, 5, token), command(60020, 6, token)], name + ':whole-public-query')
        OLD.base.base.old.check_wire(after['tensors'][-1], token, query, values)
        constructions.append(dict(kind=kind, index=index, before=before, after=after,
                                  native_status=status, prefix_status=rollback))
    need(len(nodes) == len(actual['retention']), 'every actual forward node receives one retain event')
    for token, event in zip(nodes, actual['retention']):
        name = label + ':retain-' + str(event['index'])
        before = state(event['before'], None, name + ':before')
        request = command(60025, 8, token)
        rollback = SHARED.prefix(run, [request], name); rollbacks += 1
        status, replies = run.attempt([request], name + ':execute')
        SHARED.compare_status(status, event['status'], name, differences)
        if not status:
            SHARED.acknowledge(replies)
        after = state(event['after'], None, name + ':after')
        retained = run.call([command(60025, 9, token)], name + ':retains-query')[0]
        need(retained['value'] == int(after['tensors'][event['index']]['identity']['retains_grad'])
             and retained['payload'] == b'', 'public retains query and complete Tensor row agree')
        retention.append(dict(index=event['index'], before=before, after=after,
                              native_status=status, prefix_status=rollback))
    for index, (seed, event) in enumerate(zip(seeds, actual['backward'])):
        name = label + ':backward-' + str(index)
        before = state(event['before'], seed, name + ':before')
        request = command(60020, 2, nodes[-1], seed, int(recipe['retain_graph'][index]))
        rollback = SHARED.prefix(run, [request], name); rollbacks += 1
        status, replies = run.attempt([request], name + ':execute')
        SHARED.compare_status(status, event['status'], name, differences)
        if not status:
            SHARED.acknowledge(replies)
        after = state(event['after'], seed, name + ':after')
        published = [SHARED.getter(run, token, gradient, owned, name + ':gradient-' + str(ordinal))
                     for ordinal, (token, gradient) in enumerate(zip(nodes, after['gradients']))]
        getters += len(published); stale += sum(value['stale_refusals'] for value in published)
        row = dict(index=index, before=before, after=after, native_status=status, prefix_status=rollback,
                   gradient_getters=published, retain_graph=recipe['retain_graph'][index], create_graph=False)
        if 'clear_gradient' in event:
            clearing = event['clear_gradient']
            clear_before = state(clearing['before'], seed, name + ':clear:before')
            requests = [command(60025, 4, token) for token in nodes]
            clear_rollback = SHARED.prefix(run, requests, name + ':clear'); rollbacks += 1
            clear_status, replies = run.attempt(requests, name + ':clear:execute')
            SHARED.compare_status(clear_status, clearing['status'], name + ':clear', differences)
            if not clear_status:
                need(len(replies) == len(nodes), 'every original gradient clear reply')
                for reply in replies:
                    SHARED.acknowledge([reply])
            clear_after = state(clearing['after'], seed, name + ':clear:after')
            row['clear_gradient'] = dict(before=clear_before, after=clear_after,
                                        native_status=clear_status, prefix_status=clear_rollback)
        backward.append(row)
    final = state(actual['final'], None, label + ':final')
    seed_memory = run.memory(label + ':complete-seeds-after')
    seed_memory.population(owned, owned, include_gradients=True)
    seed_after = [seed_memory.snapshot(seed, leaf) for seed in seeds]
    need(seed_before == seed_after, 'every whole input seed including native identity unchanged')
    # Explicit native handle lifetime is checked by exact whole Owner references.
    # Actual Python weak-wrapper observations are archived separately, not equated
    # to native handle ownership or treated as an expected native deletion model.
    leaf_first = recipe.get('release_order', 'output-first') == 'leaf-first'
    order = list(range(len(nodes))) if leaf_first else list(reversed(range(len(nodes))))
    public, live = list(owned), list(owned)
    for ordinal, index in enumerate(order):
        token = nodes[index]; name = label + ':release-' + str(index)
        run.call([command(60025, 7, token)], name)
        public.remove(token)
        if leaf_first:
            if ordinal + 1 == len(order):
                live = list(seeds)
        else:
            live.remove(token)
        current = run.memory(name + ':complete-owner-census')
        population = current.population(live, public, include_gradients=True)
        run.call([command(60020, 5, token)], name + ':stale-public-handle', status=1); stale += 1
        releases.append(dict(index=index, public=list(public), live=list(live),
                             complete_tensors={str(k): v for k, v in population.items()}))
    run.call([(147, 1, 5, seed) for seed in seeds], label + ':release-seeds')
    run.memory(label + ':reclaimed').population([], [])
    for index, seed in enumerate(seeds):
        run.call([command(60020, 5, seed)], label + ':stale-seed-' + str(index), status=1); stale += 1
    return dict(id=label, constructions=constructions, retention=retention, backward=backward,
        final=final, releases=releases, seeds_before=seed_before, seeds_after=seed_after,
        actual_differences=differences, all_owners_reclaimed=True,
        clone_constructions=recipe['clone_depth'], view_constructions=len(recipe.get('views', [])),
        retention_calls=len(retention), retention_success=sum(row['native_status'] == 0 for row in retention),
        backward_calls=len(backward), backward_success=sum(row['native_status'] == 0 for row in backward),
        complete_prefix_rollback_attempts=rollbacks, gradient_getter_calls=getters, stale_refusals=stale,
        native_owner_lifetimes_separate_from_python_wrapper_observations=True, host_tensor_arithmetic=False)
