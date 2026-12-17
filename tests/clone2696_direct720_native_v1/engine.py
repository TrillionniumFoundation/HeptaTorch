"""Execute or replay every fixed actual clone720 event; no host gradient arithmetic."""
import profile
import observer
from binding import need

OLD = None


def configure(original):
    global OLD
    OLD = original


def command(opcode, action, first=0, second=0, third=0):
    return (opcode, 1, action, first, second, third, 0, 0)


def clone_command(action, first=0, second=0, third=0):
    return command(profile.CLONE, action, first, second, third)


def retained_command(action, first=0, second=0, third=0):
    return command(profile.RETAINED, action, first, second, third)


def state(run, expected, leaf, alias, clone, seed, owned, label, differences):
    result = run.memory(label).state(leaf, alias, clone, seed, owned, owned)
    differences.extend(observer.compare_state(result, expected, label))
    return result


def compare_status(actual, expected, label, differences):
    observed = 'success' if actual == 0 else 'error'
    if observed != expected:
        differences.append(dict(path=label + '.status', native=observed, native_status=actual, torch=expected))


def prefix(run, commands, label):
    malformed = (profile.RETAINED, 2, 0, 0, 0, 0, 0, 0)
    status, replies = run.attempt([*commands, malformed], label + ':complete-prefix-rollback')
    need(status != 0 and replies == [], 'invalid suffix commits no partial result or native Owner mutation')
    return status


def acknowledge(replies):
    need(len(replies) == 1 and replies[0]['value'] == 1 and replies[0]['payload'] == b'',
         'literal complete existing native acknowledgement')


def retain(run, event, target, leaf, alias, clone, owned, label, differences):
    before = state(run, event['before'], leaf, alias, clone, None, owned, label + ':before', differences)
    request = retained_command(8, target)
    rollback = prefix(run, [request], label)
    status, replies = run.attempt([request], label + ':execute')
    compare_status(status, event['status'], label, differences)
    if not status:
        acknowledge(replies)
    after = state(run, event['after'], leaf, alias, clone, None, owned, label + ':after', differences)
    query_status, query = run.attempt([retained_command(9, target)], label + ':retains-query')
    if not query_status:
        current = run.memory(label + ':query-owner')
        current.population(owned, owned, include_gradients=True)
        need(len(query) == 1 and query[0]['value'] == int(current.tensor(target)['retains_grad'])
             and query[0]['payload'] == b'', 'public retains query equals the actual complete Tensor row')
    return dict(repetition=event['repetition'], before=before, after=after, native_status=status,
        prefix_status=rollback, query_status=query_status, query_value=None if query_status else query[0]['value'])


def getter(run, target, observed, owned, label):
    status, replies = run.attempt([retained_command(3, target)], label + ':getter')
    result = dict(native_status=status, value=None, stale_refusals=0)
    if status:
        return result
    need(len(replies) == 1 and replies[0]['payload'] == b'', 'complete nullable gradient getter response')
    token = replies[0]['value']
    result['value'] = token
    if token:
        need(observed is not None, 'published gradient corresponds to an actual bound descriptor')
        published = run.memory(label + ':published-gradient-identity').tensor(token)
        need(published['node'] == observed['native_identity']['node']
             and published['incarnation'] == observed['native_identity']['incarnation'],
             'publication preserves the complete bound descriptor and its live incarnation')
        need(all(published[key] == observed[key] for key in observer.VALUES),
             'publication preserves all physical bytes, geometry and Version')
        query, values = run.call([clone_command(5, token), clone_command(6, token)], label + ':query-values')
        OLD.base.base.old.check_wire(observed, token, query, values)
        public = list(dict.fromkeys([*owned, token]))
        run.memory(label + ':public-gradient-owner').population(public, public, include_gradients=True)
        run.call([clone_command(7, token)], label + ':release-gradient')
        run.call([clone_command(5, token)], label + ':released-gradient-handle', status=1)
        run.memory(label + ':private-gradient-owner').population(owned, owned, include_gradients=True)
        result['stale_refusals'] = 1
    else:
        need(observed is None, 'nullable getter agrees with all actual gradient binding words')
    return result


def execute(run, recipe, actual):
    need(OLD is not None, 'one shared complete original transport module')
    outcome = actual['outcome']
    need(actual['recipe'] == recipe and actual['actual_torch_executed'] is True
         and actual['native_executed'] is False and outcome['status'] == 'success'
         and len(outcome['leaf_retention']) == len(outcome['retention']) == 2
         and len(outcome['backward']) == 4, 'entire pre-frozen original actual clone recipe and event population')
    s, label = OLD.s, recipe['id']
    leaf = run.call([s.create(recipe['leaf'])], label + ':plain-leaf')[0]['value']
    alias = None
    if recipe['mutation'] is not None:
        alias = run.call([OLD.alias_command(leaf, recipe['leaf'])], label + ':detached-alias')[0]['value']
    run.call([(202, 1, 1, leaf)], label + ':leaf-requires-grad')
    seeds = [r['value'] for r in run.call([s.create(value) for value in recipe['seeds']], label + ':seeds')]
    owned = [leaf, *([] if alias is None else [alias]), *seeds]
    differences = []
    initial = state(run, actual['initial'], leaf, alias, None, None, owned, label + ':initial', differences)
    memory = run.memory(label + ':seeds-before')
    memory.population(owned, owned)
    seeds_before = [memory.snapshot(seed, leaf) for seed in seeds]
    for value, expected in zip(seeds_before, actual['seeds_before']):
        need(all(value[key] == expected[key] for key in observer.VALUES), 'every complete literal seed geometry and physical byte')
    leaf_retention = [retain(run, event, leaf, leaf, alias, None, owned,
        label + ':leaf-retain-' + str(event['repetition']), differences) for event in outcome['leaf_retention']]

    event = outcome['construction']
    before = state(run, event['before'], leaf, alias, None, None, owned, label + ':clone:before', differences)
    request = clone_command(1, leaf, recipe['native_clone_mode'])
    rollback = prefix(run, [request], label + ':clone')
    replies = run.call([request, clone_command(5, s.wire.reference(1)), clone_command(6, s.wire.reference(1))],
        label + ':clone:execute')
    clone = replies[0]['value']
    need(clone not in owned and event['status'] == 'success', 'actual new native clone and actual successful reference')
    owned.append(clone)
    after = state(run, event['after'], leaf, alias, clone, None, owned, label + ':clone:after', differences)
    OLD.base.base.old.check_wire(after['clone'], clone, replies[1], replies[2])
    construction = dict(before=before, after=after, native_status=0, prefix_status=rollback)
    constructed = state(run, outcome['after_construct'], leaf, alias, clone, None, owned,
        label + ':constructed', differences)
    retention = [retain(run, event, clone, leaf, alias, clone, owned,
        label + ':clone-retain-' + str(event['repetition']), differences) for event in outcome['retention']]
    mutation = None
    if outcome['mutation'] is not None:
        event = outcome['mutation']
        before = state(run, event['before'], leaf, alias, clone, None, owned, label + ':mutation:before', differences)
        request = (204, 1, 2, alias, 2, 9, 0, 0)
        rollback = prefix(run, [request], label + ':mutation')
        status, replies = run.attempt([request], label + ':mutation:execute')
        compare_status(status, event['status'], label + ':mutation', differences)
        after = state(run, event['after'], leaf, alias, clone, None, owned, label + ':mutation:after', differences)
        mutation = dict(before=before, after=after, native_status=status, prefix_status=rollback,
            replies=[dict(opcode=r['opcode'], value=r['value'], payload_hex=r['payload'].hex()) for r in replies])
    backward, stale = [], 0
    for index, (seed, event) in enumerate(zip(seeds, outcome['backward'])):
        step = label + ':backward-' + str(index)
        before = state(run, event['before'], leaf, alias, clone, seed, owned, step + ':before', differences)
        request = clone_command(2, clone, seed, int(recipe['retain_graph'][index]))
        rollback = prefix(run, [request], step)
        status, replies = run.attempt([request], step + ':execute')
        compare_status(status, event['status'], step, differences)
        if not status:
            acknowledge(replies)
        after = state(run, event['after'], leaf, alias, clone, seed, owned, step + ':after', differences)
        def public_snapshot(value):
            return None if value is None else {k: v for k, v in value.items()
                if k not in ('native_identity', 'native_complete_rows')}
        need(all(public_snapshot(before[key]) == public_snapshot(after[key])
                 for key in ('leaf', 'alias', 'clone', 'seed')) and before['relationships'] == after['relationships'],
             'backward changes neither forward Tensor bytes, geometry, Version nor public identity')
        reads = [getter(run, leaf, after['leaf_gradient'], owned, step + ':leaf-gradient'),
                 getter(run, clone, after['clone_gradient'], owned, step + ':clone-gradient')]
        stale += sum(item['stale_refusals'] for item in reads)
        value = dict(index=index, before=before, after=after, native_status=status,
            prefix_status=rollback, gradient_getters=reads, retain_graph=recipe['retain_graph'][index], create_graph=False)
        if index == recipe['clear_gradient_after_backward']:
            event_clear = event['clear_gradient']
            requests = [retained_command(4, leaf), retained_command(4, clone)]
            clear_before = state(run, event_clear['before'], leaf, alias, clone, seed, owned,
                step + ':clear:before', differences)
            clear_rollback = prefix(run, requests, step + ':clear')
            assignments = []
            for ordinal, request in enumerate(requests):
                clear_status, cleared = run.attempt([request], step + ':clear:execute-' + str(ordinal))
                if not clear_status:
                    acknowledge(cleared)
                assignments.append(dict(index=ordinal, native_status=clear_status, values=[r['value'] for r in cleared]))
            combined = next((r['native_status'] for r in assignments if r['native_status']), 0)
            compare_status(combined, event_clear['status'], step + ':clear', differences)
            clear_after = state(run, event_clear['after'], leaf, alias, clone, seed, owned,
                step + ':clear:after', differences)
            value['clear_gradient'] = dict(native_status=combined, prefix_status=clear_rollback,
                assignments=assignments, before=clear_before, after=clear_after)
        backward.append(value)
    final = state(run, actual['final'], leaf, alias, clone, None, owned, label + ':final', differences)
    memory = run.memory(label + ':seeds-after')
    memory.population(owned, owned, include_gradients=True)
    seeds_after = [memory.snapshot(seed, leaf) for seed in seeds]
    need(seeds_after == seeds_before, 'all four entire original seed Tensor, Storage, Version and identities unchanged')
    final_clear = []
    for target, name in ((leaf, 'leaf'), (clone, 'clone')):
        status, replies = run.attempt([retained_command(4, target)], label + ':final-clear-' + name)
        if not status:
            acknowledge(replies)
        final_clear.append(dict(target=name, native_status=status))
    run.call([clone_command(7, clone), clone_command(7, leaf),
        *([] if alias is None else [(147, 1, 5, alias)]), *[(147, 1, 5, seed) for seed in seeds]], label + ':release-all')
    run.memory(label + ':reclaimed').population([], [])
    for index, token in enumerate(owned):
        run.call([clone_command(5, token)], label + ':stale-' + str(index), status=1)
        stale += 1
    returns = leaf_retention + retention
    return dict(id=recipe['id'], recipe_sha256=OLD.s.sha(__import__('json').dumps(recipe, sort_keys=True,
        separators=(',', ':'), ensure_ascii=False).encode()), initial=initial, leaf_retention=leaf_retention,
        construction=construction, after_construct=constructed, retention=retention, mutation=mutation,
        backward=backward, final=final, seeds_before=seeds_before, seeds_after=seeds_after,
        final_clear=final_clear, actual_differences=differences, clone_constructions=1,
        retention_calls=len(returns), retention_success=sum(v['native_status'] == 0 for v in returns),
        retention_refusals=sum(v['native_status'] != 0 for v in returns), backward_calls=4,
        backward_success=sum(v['native_status'] == 0 for v in backward),
        backward_refusals=sum(v['native_status'] != 0 for v in backward), mutation_calls=int(mutation is not None),
        gradient_clear_calls=1, complete_frame_rollback_attempts=10 + int(mutation is not None),
        stale_refusals=stale, all_owners_reclaimed=True, native_executed=True,
        actual_torch_executed_this_run=False, host_tensor_arithmetic=False)


COUNT_FIELDS = ('clone_constructions', 'retention_calls', 'retention_success', 'retention_refusals',
    'backward_calls', 'backward_success', 'backward_refusals', 'mutation_calls', 'gradient_clear_calls',
    'complete_frame_rollback_attempts', 'stale_refusals')


def empty_counts():
    return dict(cases_attempted=0, cases_completed=0, full_agreements=0, actual_mismatches=0,
        capture_failures=0, **{key: 0 for key in COUNT_FIELDS})


def count_result(counts, result):
    counts['cases_completed'] += 1
    counts['full_agreements'] += int(not result['actual_differences'])
    counts['actual_mismatches'] += len(result['actual_differences'])
    for key in COUNT_FIELDS:
        counts[key] += result[key]
