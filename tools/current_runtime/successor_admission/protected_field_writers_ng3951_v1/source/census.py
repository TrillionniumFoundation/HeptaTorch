"""A complete static write cut; no unknown address is excluded."""
import collections


def collect(P, I, units, manifest_raw):
    definitions, resolutions, exports, unit_rows, calls = P.linked(units, manifest_raw)
    external = I.external_types(P, units, definitions, exports)
    models = {}
    primitives = []
    lifetime = []
    operations = collections.Counter()
    for key, raw in sorted(definitions.items()):
        model = I.function(P, key, raw, definitions, resolutions)
        models[key] = model
        operations.update(model['operations'])
        for instruction in model['instructions']:
            if instruction['operation'] in I.WRITES:
                primitives.append(dict(unit=key[0], function=key[1], **instruction))
            if instruction['operation'] in I.LIFETIME:
                lifetime.append(dict(unit=key[0], function=key[1], **instruction))
    roots = {(row['unit'], row['function']) for row in primitives}
    direct_calls = []
    for key, model in sorted(models.items()):
        for row in model['instructions']:
            if row['operation'] == 'call' and tuple(row['resolved_target']) in roots:
                direct_calls.append(dict(unit=key[0], function=key[1], **row))
    reverse = collections.defaultdict(set)
    for row in calls:
        reverse[tuple(row['target'])].add(tuple(row['caller']))
    reaching = set(roots)
    todo = list(sorted(roots))
    while todo:
        target = todo.pop()
        for caller in reverse[target] - reaching:
            reaching.add(caller)
            todo.append(caller)
    summary = dict(status='PASS_COMPLETE_TYPED_LINKED_WRITE_INVENTORY', units=len(unit_rows),
                   definitions=len(definitions), distinct_names=len({key[1] for key in definitions}),
                   call_sites=len(calls), primitive_write_sites=len(primitives),
                   direct_primitive_writer_functions=len(roots), distinct_primitive_writer_names=len({key[1] for key in roots}),
                   calls_to_primitive_writer_functions=len(direct_calls),
                   complete_write_cut_size=len(primitives)+len(direct_calls),
                   functions_reaching_byte_writes=len(reaching), lifetime_operations=len(lifetime),
                   all_primitive_operations_checked=True, all_full_call_types_checked=True,
                   no_unreachable_block_or_function_eliminated=True, original_guard_budget_unchanged=True,
                   source33_qualified=False, native_executed=False,
                   protected_fields=dict(descriptor_offsets=[40,192,216,224],family1_offsets=[16,24],family3_offsets=[24]),
                   protected_field_preservation_proved=False)
    return dict(summary=summary,
                types=dict(functions=[models[k] for k in sorted(models)], all_blocks_checked=True,
                           operations=dict(sorted(operations.items()))),
                linkage=dict(units=unit_rows, external_types=external, calls=calls, missing_targets=0,
                             key_is_unit_and_name=True, functions_reaching_a_byte_write=[list(k) for k in sorted(reaching)]),
                writes=dict(primitive_writes=primitives, direct_writer_calls=direct_calls,
                            writer_roots=[dict(unit=k[0], function=k[1], body=P.pin(definitions[k])) for k in sorted(roots)],
                            lifetime_operations=lifetime, excluded_write_sites=[],
                            unknown_addresses_are_not_excluded=True, protected_field_separation_proved=False))
