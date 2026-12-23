"""Whole owners support-source inverse; no executable or runtime result substitution."""
import hashlib
import json
from pathlib import Path
import re

CONTRACT = '32f36eec5b9d68a00eb47876273207537e4c9f1eb946a4419853fe2c42306fa8'
FUNCTION = re.compile(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n', re.M | re.S)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def split(raw, order):
    matches = list(FUNCTION.finditer(raw))
    need(matches and [m[1].decode() for m in matches] == order
         and len(set(order)) == len(matches) == 10, 'all ten ordered owners functions')
    prefix = raw[:matches[0].start()]
    bodies = {m[1].decode(): m[0] for m in matches}
    need(prefix + b''.join(bodies.values()) == raw, 'every owners source byte is covered')
    return prefix, bodies


def restore_owners(actual, bind):
    root = Path(__file__).resolve().with_name('current_runtime_generator_support')
    def read(name, expected):
        path = root / name
        need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
             'regular physical support-source input')
        raw = bind(path, expected)
        need(sha(raw) == expected, 'complete support-source identity')
        return raw
    contract = json.loads(read('CONTRACT.json', CONTRACT))
    need(contract['schema'] == 'heptatorch.generator131.owners-complete-source-inverse.v1'
         and contract['changed_functions'] == ['step_impl'],
         'one explicit complete owners body change')
    before = read(contract['before']['file'], contract['before']['sha256'])
    after = read(contract['after']['file'], contract['after']['sha256'])
    need(len(before) == contract['before']['bytes'] == 18082
         and len(after) == contract['after']['bytes'] == 20509
         and before != after and actual == after,
         'actual linked owners source and exact historical support source')
    old_prefix, old = split(before, contract['function_order'])
    new_prefix, new = split(after, contract['function_order'])
    need(sha(old_prefix) == contract['prefix_before_sha256']
         and sha(new_prefix) == contract['prefix_after_sha256']
         and old_prefix != new_prefix, 'complete explicit owners declaration inverse')
    need(set(contract['functions']) == set(old) == set(new)
         and [name for name in old if old[name] != new[name]] == ['step_impl']
         and [name for name in old if old[name] == new[name]] == contract['unchanged_functions']
         and len(contract['unchanged_functions']) == 9,
         'every remaining owners function stays byte-identical')
    for name in old:
        need(sha(old[name]) == contract['functions'][name]['before_sha256']
             and sha(new[name]) == contract['functions'][name]['after_sha256'],
             'entire original and actual owners function: ' + name)
    inverse = old_prefix + b''.join(old[name] if name == 'step_impl' else new[name] for name in old)
    forward = new_prefix + b''.join(new[name] if name == 'step_impl' else old[name] for name in new)
    need(inverse == before and forward == actual,
         'complete owners source inverse and round trip')
    return inverse, dict(
        schema=contract['schema'], contract_sha256=CONTRACT,
        original_source_sha256=sha(before), actual_source_sha256=sha(actual),
        functions=10, changed_functions=['step_impl'], unchanged_functions=contract['unchanged_functions'],
        whole_source_inverse_exact=True, whole_source_round_trip_exact=True,
        all_original_support_bytes_reconstructed=True,
        historical_source_only=True, actual_native_source_modified=False,
        historical_executable_or_object_substituted=False, historical_runtime_PASS_transferred=False)
