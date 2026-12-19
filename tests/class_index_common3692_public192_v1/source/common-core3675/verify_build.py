#!/usr/bin/env python3
"""Execute every original builder inverse check and verify the complete new wrapper inverses."""
import ast
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def read(path):
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not path.is_symlink(), 'ordinary full source')
    raw = path.read_bytes()
    b = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in
         ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')),
         'whole stable source')
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    manifest_raw = read(HERE / 'native-source-manifest.json')
    manifest = json.loads(manifest_raw)
    source_lock = json.loads(read(HERE / 'source-lock.json'))
    expected = set(source_lock['files']) | {'source-lock.json', 'build.py', 'resource_build.py',
        'native-basis-process.py', 'native-basis-resource.py', 'native-builder-lock.json',
        'build-controller-derivations.json', 'verify_build.py', 'README.md'}
    need(set(manifest['files']) == expected and len(expected) == 86 and manifest['functions'] == 3675,
         'complete87-file production source population')
    inputs = {'native-source-manifest.json': manifest_raw}
    for name, want in manifest['files'].items():
        raw = read(HERE / name)
        need(pin(raw) == want, 'complete frozen production source: ' + name)
        inputs[name] = raw
    original = load(HERE / 'basis-core3670/verify_build.py', 'core3675_complete_original_build_inverse')
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        original.main()
    inherited = json.loads(stream.getvalue())
    need(inherited['status'] == 'PASS_COMPLETE_ORIGINAL_BUILD_AND_RESOURCE_INVERSES' and
         len(inherited['records']) == 6 and inherited['original_limits_and_failure_predicates_unchanged'] and
         all(row['complete_inverse'] for row in inherited['records']),
         'all six whole original builder inverses actually reexecuted')
    declaration = json.loads(inputs['build-controller-derivations.json'])
    need(declaration['inherited_records'] == 6 and declaration['new_records'] == 2 and
         len(declaration['records']) == 2, 'complete old and new inverse record population')
    results = []
    for row in declaration['records']:
        old = inputs[row['basis']]
        new = inputs[row['target']]
        need(pin(old) == row['original'] and pin(new) == row['derived'], 'whole new builder endpoints')
        text = old.decode()
        for edit in row['changes']:
            need(text.count(edit['before']) == edit['count'], 'whole new builder forward occurrence')
            text = text.replace(edit['before'], edit['after'])
        need(text.encode() == new, 'every new builder byte reproduced')
        for edit in reversed(row['changes']):
            need(text.count(edit['after']) == edit['count'], 'whole new builder inverse occurrence')
            text = text.replace(edit['after'], edit['before'])
        need(text.encode() == old, 'entire previous builder recovered')
        before, after = ast.parse(old), ast.parse(new)
        for variable in ('BAD', 'LIMITS', 'RESOURCE', 'SUPERVISOR'):
            def assignments(tree):
                return [ast.dump(node.value, include_attributes=False) for node in tree.body
                        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and
                           target.id == variable for target in node.targets)]
            need(assignments(before) == assignments(after), 'whole unchanged original ' + variable)
        results.append({'target': row['target'], 'original': row['original'], 'derived': row['derived'],
                        'complete_inverse': True})
    lock_raw = inputs['native-builder-lock.json']
    need(lock_raw == inputs['basis-core3670/native-builder-lock.json'], 'entire original builder lock unchanged')
    lock = json.loads(lock_raw)
    need(len(lock['builder_pins']) == 8, 'all eight complete original builders')
    for name, want in lock['builder_pins'].items():
        need(pin(inputs['basis-core3670/frozen-builder/' + name]) == want,
             'entire unchanged frozen builder: ' + name)
    for name in ('native-basis-process.py', 'native-basis-resource.py'):
        need(inputs[name] == inputs['basis-core3670/' + name], 'whole original implementation unchanged')
    partition = load(HERE / 'basis-core3670/partition.py', 'core3675_complete_partition_inverse')
    derived, proof = partition.derive(inputs['basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py'])
    need(proof == json.loads(inputs['basis-core3670/partition-inverse.json']) and
         proof['complete_original_file_inverse'] and proof['linker_patch_capacity_unchanged'] == 32768,
         'complete original partition outer inverse and original exact capacity')
    need(all(read(HERE / name) == raw for name, raw in inputs.items()), 'all complete87 source inputs reread')
    result = {'schema': 'heptatorch.core3675.complete-build-inverse-admission.v4',
              'status': 'PASS_COMPLETE_CORE3675_BUILD_SOURCE_ONLY', 'source_files': 87,
              'source_manifest': pin(manifest_raw), 'complete_original_six_inverse_report': inherited,
              'new_complete_inverses': results, 'total_build_inverses': 8,
              'all_eight_frozen_builders_unchanged': True,
              'whole_original_limits_and_terminal_predicates_unchanged': True,
              'whole_original_supervisor_and_resource_unchanged': True,
              'complete_original_partition_inverse': proof,
              'derived_partition_source': pin(derived), 'all_inputs_unchanged': True,
              'compiler_executed': False, 'linker_executed': False, 'runtime_executed': False,
              'numerical_qualification_granted': False}
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
