#!/usr/bin/env python3
"""Invert only declared output paths and pins of seven complete physical reports."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('adam_order_exact_path_fields', HERE / 'physical_source_rebinding.py')
P = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(P)
C = ('complete_original_common3700_source_proof',)
M = C + ('complete_MSE_source_proof',)
O = ('complete_original_common3700_physical_admission',)
K = 'complete_original_partition_report'
SOURCE_KEY_FIELDS = (O + ('physical_inputs',), M + (K, 'inputs'), C + (K, 'inputs'), (K, 'inputs'))
SOURCE_VALUE_FIELDS = (O + ('physical_partitions', 0, 'root'), O + ('physical_partitions', 1, 'root'))
PHYSICAL_KEY_FIELDS = (('physical_inputs',), ('complete_original_common3700_admission', 'physical_inputs'))
PHYSICAL_VALUE_FIELDS = (('physical_partition', 'root'),
    ('complete_original_common3700_admission', 'physical_partitions', 0, 'root'),
    ('complete_original_common3700_admission', 'physical_partitions', 1, 'root'))
# This order is the complete acyclic dependency order; it is not discovered by matching hashes.
NODES = (
    ('mse_partition', 'previous3700/mse3697/partition/partition.json', M + (K,)),
    ('common_partition', 'previous3700/partition/partition.json', C + (K,)),
    ('new_partition', 'partition/partition.json', (K,)),
    ('mse_source', 'previous3700/mse3697/source-admission.json', M),
    ('common_source', 'previous3700/source-admission.json', C),
    ('common_physical', 'previous3700-complete-admission.json', O),
    ('new_source', 'source-admission.json', ()),
)
RELATIVE = {name: relative for name, relative, field in NODES}

def need(value, message):
    if not value:
        raise ValueError(message)

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def value(document, field):
    return P.field(document, field) if field else document

def assign(document, field, new):
    parent = value(document, field[:-1])
    need(field[-1] in parent, 'declared existing dependent identity field')
    parent[field[-1]] = new

def source_targets(root):
    ledger = O + ('physical_inputs',)
    return (
        ('mse_partition', M + ('partition_report_identity',), False),
        ('mse_partition', O + ('physical_partitions', 1, 'proof'), False),
        ('mse_partition', ledger + (root + '/' + RELATIVE['mse_partition'],), True),
        ('common_partition', C + ('partition_report_identity',), False),
        ('common_partition', O + ('physical_partitions', 0, 'proof'), False),
        ('common_partition', ledger + (root + '/' + RELATIVE['common_partition'],), True),
        ('new_partition', ('partition_report_identity',), False),
        ('mse_source', C + ('MSE_source_proof_identity',), False),
        ('mse_source', ledger + (root + '/' + RELATIVE['mse_source'],), True),
        ('common_source', ('original_common3700_source_proof_identity',), False),
        ('common_source', O + ('source_proof',), False),
        ('common_source', ledger + (root + '/' + RELATIVE['common_source'],), True),
        ('common_physical', ('original_common3700_physical_identity',), False),
    )

def physical_targets(root):
    old = ('complete_original_common3700_admission',)
    targets = [
        ('new_source', ('source_proof',), False),
        ('new_partition', ('physical_partition', 'proof'), False),
        ('common_source', old + ('source_proof',), False),
        ('common_partition', old + ('physical_partitions', 0, 'proof'), False),
        ('mse_partition', old + ('physical_partitions', 1, 'proof'), False),
    ]
    for name in ('mse_partition', 'common_partition', 'mse_source', 'common_source'):
        targets.append((name, old + ('physical_inputs', root + '/' + RELATIVE[name]), True))
    for name, relative, field in NODES:
        targets.append((name, ('physical_inputs', root + '/' + relative), True))
    return tuple(targets)

def identities(document):
    return {name: pin(encoded(value(document, field))) for name, relative, field in NODES}

def expected_identity(identity, ledger):
    return dict(identity, mode=0o644) if ledger else identity

def validate_identities(document, expected, targets):
    need(len({field for name, field, ledger in targets}) == len(targets), 'unique complete report identity fields')
    for name, field, ledger in targets:
        need(value(document, field) == expected_identity(expected[name], ledger),
             'complete actual child identity and unchanged mode at ' + repr(field))

def exact_occurrences(document, before, after, keys, values):
    # The prior helper checks prefix paths. This guard additionally rejects roots embedded in arbitrary text.
    def visit(item, field):
        if type(item) is dict:
            for key, child in item.items():
                need(type(key) is str, 'only string report keys')
                need(after not in key, 'reproduction root cannot preexist in original keys')
                if before in key:
                    need(field in keys and (key == before or key.startswith(before + '/')),
                         'every output-root key is an exact declared path')
                visit(child, field + (key,))
        elif type(item) is list:
            for index, child in enumerate(item):
                visit(child, field + (index,))
        elif type(item) is str:
            need(after not in item, 'reproduction root cannot preexist in original strings')
            if before in item:
                need(field in values and (item == before or item.startswith(before + '/')),
                     'every output-root string is an exact declared path field')
    visit(document, ())

def source_transform(document, before, after):
    original_identities = identities(document)
    validate_identities(document, original_identities, source_targets(before))
    exact_occurrences(document, before, after, SOURCE_KEY_FIELDS, SOURCE_VALUE_FIELDS)
    mapped, paths = P.transformed(document, before, after,
        key_fields=SOURCE_KEY_FIELDS, value_fields=SOURCE_VALUE_FIELDS)
    changes = []
    old_targets = source_targets(before)
    new_targets = source_targets(after)
    need(len(old_targets) == len(new_targets) == 13, 'exact thirteen declared source dependency slots')
    for name, relative, node_field in NODES:
        derived = pin(encoded(value(mapped, node_field)))
        for (old_name, old_field, ledger), (new_name, new_field, new_ledger) in zip(old_targets, new_targets):
            if old_name != name:
                continue
            need(new_name == name and new_ledger == ledger, 'same explicit dependency slot')
            old_pin = expected_identity(original_identities[name], ledger)
            need(value(mapped, new_field) == old_pin, 'unchanged original dependency before exact recomputation')
            new_pin = expected_identity(derived, ledger)
            assign(mapped, new_field, new_pin)
            changes.append({'node': name, 'relative_file': relative,
                'before_field': list(old_field), 'after_field': list(new_field),
                'before': old_pin, 'after': new_pin, 'complete_child_rehashed': True})
    validate_identities(mapped, identities(mapped), new_targets)
    return mapped, paths, changes

def physical_transform(document, before_source, after_source, before, after):
    old_pins, new_pins = identities(before_source), identities(after_source)
    validate_identities(document, old_pins, physical_targets(before))
    need(document['complete_original_common3700_admission'] == before_source[O[0]] and
         document['complete_focused_patch_admission'] == before_source['complete_focused_patch_proof'] and
         document['source'] == before_source['source'], 'entire original physical report joins the entire original source proof')
    exact_occurrences(document, before, after, PHYSICAL_KEY_FIELDS, PHYSICAL_VALUE_FIELDS)
    mapped, paths = P.transformed(document, before, after,
        key_fields=PHYSICAL_KEY_FIELDS, value_fields=PHYSICAL_VALUE_FIELDS)
    changes = []
    old_targets, new_targets = physical_targets(before), physical_targets(after)
    need(len(old_targets) == len(new_targets) == 16, 'exact sixteen declared physical dependency slots')
    for (name, old_field, ledger), (new_name, new_field, new_ledger) in zip(old_targets, new_targets):
        need(name == new_name and ledger == new_ledger, 'same explicit physical dependency slot')
        old_pin, new_pin = expected_identity(old_pins[name], ledger), expected_identity(new_pins[name], ledger)
        need(value(mapped, new_field) == old_pin, 'unchanged actual physical dependency before recomputation')
        assign(mapped, new_field, new_pin)
        changes.append({'node': name, 'relative_file': RELATIVE[name],
            'before_field': list(old_field), 'after_field': list(new_field),
            'before': old_pin, 'after': new_pin, 'complete_child_rehashed': True})
    validate_identities(mapped, new_pins, new_targets)
    need(mapped['complete_original_common3700_admission'] == after_source[O[0]],
         'entire mapped original physical child equals fully mapped source child')
    return mapped, paths, changes

def actual_source(raw, root, capture):
    P.canonical(root)
    need(type(raw) is bytes, 'whole raw source report bytes')
    document = json.loads(raw)
    need(encoded(document) == raw and document['schema'] == 'heptatorch.combined-core3700-adam-order.source.v1',
         'entire canonical actual successor source report')
    report_pins = identities(document)
    validate_identities(document, report_pins, source_targets(root))
    actual = []
    for name, relative, field in NODES:
        expected = encoded(value(document, field))
        physical = capture(Path(root) / relative, report_pins[name])
        need(type(physical) is bytes and physical == expected, 'entire physical child equals embedded complete report: ' + name)
        actual.append({'name': name, 'path': root + '/' + relative, **pin(physical), 'whole_embedded_bytes_equal': True})
    return document, actual

def actual_physical(raw, source, root):
    need(type(raw) is bytes, 'whole physical admission bytes')
    document = json.loads(raw)
    need(encoded(document) == raw and document['schema'] == 'heptatorch.core3700-adam-order.complete-build-source-admission.v1',
         'entire canonical actual physical admission')
    validate_identities(document, identities(source), physical_targets(root))
    need(document['complete_original_common3700_admission'] == source[O[0]] and
         document['complete_focused_patch_admission'] == source['complete_focused_patch_proof'] and
         document['source'] == source['source'], 'entire physical and source proof child joins')
    return document

def compare(original_raw, reproduced_raw, original_physical_raw, reproduced_physical_raw, before, after, capture):
    original, original_files = actual_source(original_raw, before, capture)
    reproduced, reproduced_files = actual_source(reproduced_raw, after, capture)
    original_physical = actual_physical(original_physical_raw, original, before)
    reproduced_physical = actual_physical(reproduced_physical_raw, reproduced, after)
    mapped, paths, dependencies = source_transform(original, before, after)
    need(encoded(mapped) == reproduced_raw, 'complete source forward equality after only declared paths and child-derived identities')
    restored, reverse_paths, reverse_dependencies = source_transform(reproduced, after, before)
    need(encoded(restored) == original_raw, 'complete source byte inverse restores every original field')
    physical, physical_paths, physical_dependencies = physical_transform(original_physical, original, reproduced, before, after)
    need(encoded(physical) == reproduced_physical_raw, 'complete physical forward equality after only declared dependencies')
    restored_physical, inverse_physical_paths, inverse_physical_dependencies = physical_transform(reproduced_physical, reproduced, original, after, before)
    need(encoded(restored_physical) == original_physical_raw, 'complete physical byte inverse restores every original field')
    need(len(paths) == len(reverse_paths) and len(dependencies) == len(reverse_dependencies) == 13 and
         len(physical_paths) == len(inverse_physical_paths) and
         len(physical_dependencies) == len(inverse_physical_dependencies) == 16,
         'complete forward and inverse dependency populations')
    return {'schema': 'heptatorch.adam-order3700.complete-report-rebinding.v1',
        'status': 'PASS_COMPLETE_ACTUAL_RAW_CHILD_BINDINGS_AND_FULL_REPORT_INVERSES',
        'original_root': before, 'reproduction_root': after,
        'original_source_proof': pin(original_raw), 'reproduced_source_proof': pin(reproduced_raw),
        'original_physical_admission': pin(original_physical_raw), 'reproduced_physical_admission': pin(reproduced_physical_raw),
        'source_proof_raw_bytes_equal': original_raw == reproduced_raw,
        'physical_admission_raw_bytes_equal': original_physical_raw == reproduced_physical_raw,
        'complete_original_child_files': original_files, 'complete_reproduced_child_files': reproduced_files,
        'source_key_fields': [list(x) for x in SOURCE_KEY_FIELDS],
        'source_value_fields': [list(x) for x in SOURCE_VALUE_FIELDS],
        'physical_key_fields': [list(x) for x in PHYSICAL_KEY_FIELDS],
        'physical_value_fields': [list(x) for x in PHYSICAL_VALUE_FIELDS],
        'source_path_changes': paths, 'source_dependency_changes': dependencies,
        'physical_path_changes': physical_paths, 'physical_dependency_changes': physical_dependencies,
        'complete_source_forward_equal': True, 'complete_source_inverse_equal': True,
        'complete_physical_forward_equal': True, 'complete_physical_inverse_equal': True,
        'all_undeclared_values_unchanged': True, 'all_source_object_image_pins_and_modes_unchanged': True,
        'only_seven_explicit_complete_report_file_identities_may_change': True,
        'all_dependency_pins_verified_from_complete_physical_raw_reports': True,
        'generic_string_replacement_performed': False, 'native_or_Torch_executed': False,
        'numerical_qualification_granted': False}
