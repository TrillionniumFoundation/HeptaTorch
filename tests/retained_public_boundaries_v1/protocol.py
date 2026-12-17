"""Real public requests; no internal-memory mutation and no host gradient calculation."""
import hashlib


def owner_identity(value):
    raw = value['bytes']
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def boundaries(run, native, definitions, leaf, seed, views, owned, row, label):
    need = native.need
    target = views[-1]
    before = run.memory(label + ':live-gradients')
    need(before.tensor(leaf)['bound_gradient_node'] and before.tensor(target)['bound_gradient_node'],
         'public error frames start with actual nonnull leaf and retained gradients')
    temporary = run.call([native.s.create(row['leaf'])], label + ':temporary-plain-tensor')[0]['value']
    run.call([(147, 1, 5, temporary)], label + ':release-temporary')
    replacement = run.call([native.s.create(row['leaf'])], label + ':replacement-tensor')[0]['value']
    need(replacement != temporary, 'new allocation does not revive the old public token')
    live = [*owned, replacement]
    run.memory(label + ':replacement-owner').population(live, live, include_gradients=True)
    query_records = []
    for handle in (leaf, *views):
        expected = run.memory(label + ':readonly-expected-' + str(handle)).tensor(handle)
        first = run.owner(label + ':readonly-before-' + str(handle))
        replies = run.call([native.command(5, handle), native.command(6, handle), native.command(9, handle)],
                           label + ':readonly-query-' + str(handle))
        last = run.owner(label + ':readonly-after-' + str(handle))
        need(first['bytes'] == last['bytes'], 'successful public geometry/values/retention queries preserve the whole Owner')
        need(replies[2]['value'] == int(expected['retains_grad']) and replies[2]['payload'] == b'',
             'retention query matches the complete original Tensor row')
        query_records.append(dict(handle=handle, before=owner_identity(first), after=owner_identity(last),
                                  actual_retains=replies[2]['value'], all_owner_bytes_equal=True))
    definitions = definitions(native.OPCODE, target, seed, temporary)
    records = []
    for name, request, status in definitions:
        for prefix in (False, True):
            # The prefix really unbinds two live gradients before the failing
            # command. The original complete Runner verifies exact rollback.
            commands = ([native.command(4, leaf), native.command(4, target)] if prefix else []) + [request]
            tag = label + ':' + name + (':after-clear-prefix' if prefix else ':single')
            first = run.owner(tag + ':explicit-before')
            actual, replies = run.attempt(commands, tag)
            last = run.owner(tag + ':explicit-after')
            receipt = dict(name=name, mutating_clear_prefix=prefix, request=list(request),
                expected_status=status, actual_status=actual, replies=len(replies),
                before=owner_identity(first), after=owner_identity(last),
                all_owner_bytes_equal=first['bytes'] == last['bytes'])
            records.append(receipt)
            run.boundary_records.append(receipt)
            need(actual == status and replies == [], 'exact original public status and no partial response: ' + tag)
            need(first == last, 'complete original Owner pointer, length and bytes restored: ' + tag)
    run.call([(147, 1, 5, replacement)], label + ':release-replacement')
    run.memory(label + ':original-owners-restored').population(owned, owned, include_gradients=True)
    return dict(refusals=records, queries=query_records, stale_handle=temporary, replacement_handle=replacement,
        same_slot_reused=(temporary & 0xffffffff) == (replacement & 0xffffffff),
        internal_corrupt_rows_injected=False, malformed_stored_version_claimed=False)


def execute(run, item, actual, native, controls, definitions):
    row = item['recipe']
    leaf, seeds, views, owned = controls.setup(run, row)
    controls.mutate(run, row)
    differences = []
    steps = []
    boundary = None
    run.boundary_records = []
    for index, (seed, event) in enumerate(zip(seeds, actual['outcome']['backward'])):
        label = 'protocol:backward-' + str(index)
        before = native.state(run, row, event['before'], leaf, views, seed, owned, owned, label + ':before', differences)
        request = native.command(2, views[-1], seed, int(row['retain_graph'][index]))
        native.prefix(run, [request], label)
        run.call([request], label + ':execute')
        after = native.state(run, row, event['after'], leaf, views, seed, owned, owned, label + ':after', differences)
        step = dict(index=index, before=before, after=after)
        if index == 0:
            boundary = boundaries(run, native, definitions, leaf, seed, views, owned, row, 'protocol:boundaries')
            unchanged = native.state(run, row, event['after'], leaf, views, seed, owned, owned,
                                     label + ':after-all-errors', differences)
            need = native.need
            need(unchanged == after, 'all original mathematical and identity observations survive every rejected frame')
        if index == row['clear_gradient_after_backward']:
            requests = [native.command(4, leaf), *[native.command(4, views[t]) for t in row['retained_view_indices']]]
            native.prefix(run, requests, label + ':clear')
            run.call(requests, label + ':clear:execute')
            step['clear'] = native.state(run, row, event['clear_gradient']['after'], leaf, views, seed,
                                        owned, owned, label + ':clear:after', differences)
        steps.append(step)
    native.need(boundary is not None and len(steps) == 4 and not differences,
                'all four original actual Torch gradient/metadata comparisons remain exact')
    run.call([native.command(4, leaf), *[native.command(4, v) for v in views],
              *[native.command(7, v) for v in reversed(views)], native.command(7, leaf),
              *([] if run.alias is None else [(147, 1, 5, run.alias)]),
              *[(147, 1, 5, value) for value in seeds]], 'protocol:release-all')
    run.memory('protocol:complete-reclamation').population([], [])
    return dict(id=item['id'], profile=item['profile'], recipe_sha256=native.cases.digest(row),
                backward=steps, boundaries=boundary, actual_differences=differences,
                all_owners_reclaimed=True, additional_torch_population=False,
                public_request_errors=74, successful_readonly_query_frames=3)
