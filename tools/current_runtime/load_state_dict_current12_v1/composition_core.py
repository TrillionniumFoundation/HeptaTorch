"""Compose the frozen loader onto metadata66 and replay only recorded native wire."""
import argparse
import ast
import difflib
import hashlib
import json
import os
import stat
import subprocess
import sys
import time
from pathlib import Path

FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = encoded(value)
    with path.open('xb') as out:
        assert out.write(raw) == len(raw)
        out.flush()
        os.fsync(out.fileno())

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root = args.root.resolve(strict=True)
    output = args.output.resolve()
    assert output != root and root not in output.parents
    output.mkdir(parents=True, exist_ok=False)
    inputs = root / 'inputs'
    source = inputs / 'source'
    ledger = json.loads((root / 'frozen-inputs.json').read_bytes())
    seen = {}

    def read(path):
        path = path.resolve(strict=True)
        before = path.lstat()
        assert stat.S_ISREG(before.st_mode)
        physical = {key: getattr(before, key) for key in FIELDS}
        raw = path.read_bytes()
        assert physical == {key: getattr(path.lstat(), key) for key in FIELDS}
        row = {**pin(raw), 'mode': stat.S_IMODE(before.st_mode), 'physical': physical}
        assert str(path) not in seen or seen[str(path)] == row
        seen[str(path)] = row
        return raw

    read(root / 'frozen-inputs.json')
    read(Path(__file__))
    for row in ledger['files']:
        raw = read(inputs / row['path'])
        assert pin(raw) == {key: row[key] for key in ('bytes', 'sha256')}
        assert seen[str((inputs / row['path']).resolve())]['mode'] == row['mode']
    assert len(ledger['files']) == ledger['count'] == 780
    assert sum(row['bytes'] for row in ledger['files']) == ledger['total_bytes']
    save(output / 'inputs-before.json', seen)
    processes = []

    def run(label, script, arguments, replay=False):
        script = script.resolve(strict=True)
        assert script.parent == source.resolve()
        if replay:
            assert '--replay' in arguments
        process_root = output / 'processes' / label
        process_root.mkdir(parents=True, exist_ok=False)
        argv = [sys.executable, '-I', '-S', '-B', str(script)] + [str(x) for x in arguments]
        save(process_root / 'request.json', {'argv': argv, 'cwd': '/tmp', 'timeout_seconds': 120,
            'offline_record_replay': replay, 'new_native_Torch_compiler_allowed': False})
        started = time.monotonic_ns()
        with (process_root / 'stdout.bin').open('xb') as stdout, (process_root / 'stderr.bin').open('xb') as stderr:
            child = subprocess.Popen(argv, cwd='/tmp', stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr)
            save(process_root / 'started.json', {'pid': child.pid, 'monotonic_ns': started})
            try:
                code = child.wait(timeout=120)
                timed_out = False
            except subprocess.TimeoutExpired:
                child.kill()
                code = child.wait()
                timed_out = True
        terminal = {'exit_code': code, 'timed_out': timed_out,
            'elapsed_seconds': (time.monotonic_ns() - started) / 1e9,
            'stdout': pin((process_root / 'stdout.bin').read_bytes()),
            'stderr': pin((process_root / 'stderr.bin').read_bytes()),
            'stdout_eof': True, 'stderr_eof': True, 'terminal_confirmed': True}
        save(process_root / 'terminal.json', terminal)
        processes.append({'name': label, **terminal})
        assert code == 0 and not timed_out, (label, terminal)
        assert terminal['stderr']['bytes'] == 0, (label, terminal)

    run('materialize', source / 'materialize_client.py', [
        '--basis', inputs / 'basis/heptatorch', '--source', source, '--output', output / 'client'])
    candidate = output / 'client/heptatorch'
    before = {p.name: read(p) for p in sorted((inputs / 'basis/heptatorch').glob('*.py'))}
    after = {p.name: p.read_bytes() for p in sorted(candidate.glob('*.py'))}
    assert len(before) == len(after) == 12 and set(before) == set(after)
    method = read(source / 'tensor_state_copy.py').decode()
    helper = read(source / 'incompatible_keys.py').decode()
    methods = read(source / 'module_load_state_dict.py').decode()
    old_import = 'from collections import OrderedDict\n'
    new_import = 'from collections import OrderedDict, namedtuple\n'
    tensor = after['_tensor.py'].decode()
    nn = after['nn.py'].decode()
    assert tensor.count(method + '\n') == 1
    assert nn.count(methods + '\n') == nn.count(helper) == nn.count(new_import) == 1
    assert tensor.replace(method + '\n', '', 1).encode() == before['_tensor.py']
    assert nn.replace(methods + '\n', '', 1).replace(helper, '', 1).replace(new_import, old_import, 1).encode() == before['nn.py']
    assert {name for name in before if before[name] != after[name]} == {'_tensor.py', 'nn.py'}
    published = inputs / 'published-delta/after'
    added = {'_tensor.py': {'Tensor': {'_copy_state_no_grad_'}},
             'nn.py': {'Module': {'_load_from_state_dict', 'load_state_dict'}}}
    for name, classes in added.items():
        current_tree = ast.parse(after[name])
        published_tree = ast.parse(read(published / name))
        for class_name, names in classes.items():
            current_class = next(n for n in current_tree.body if isinstance(n, ast.ClassDef) and n.name == class_name)
            published_class = next(n for n in published_tree.body if isinstance(n, ast.ClassDef) and n.name == class_name)
            for function_name in names:
                current_function = next(n for n in current_class.body if isinstance(n, ast.FunctionDef) and n.name == function_name)
                published_function = next(n for n in published_class.body if isinstance(n, ast.FunctionDef) and n.name == function_name)
                assert ast.dump(current_function) == ast.dump(published_function)
        if name == 'nn.py':
            a = next(n for n in current_tree.body if isinstance(n, ast.ClassDef) and n.name == '_IncompatibleKeys')
            b = next(n for n in published_tree.body if isinstance(n, ast.ClassDef) and n.name == '_IncompatibleKeys')
            assert ast.dump(a) == ast.dump(b)
    materialization = json.loads((output / 'client/report.json').read_bytes())
    assert materialization['status'] == 'PASS_WHOLE_FILE_AST_INVERSE'
    assert all(row['original_AST_unchanged'] for row in materialization['files'].values())
    patch = ''.join(''.join(difflib.unified_diff(before[name].decode().splitlines(True),
                   after[name].decode().splitlines(True), 'before/' + name, 'after/' + name))
                    for name in ('_tensor.py', 'nn.py'))
    (output / 'production.patch').write_text(patch)
    composition = {'status': 'PASS_EXACT_TWO_FILE_INVERSE_TEN_MODULES_UNCHANGED',
        'basis_commit': 'cd934cf660a83948dcd8c320c57b609fa54b752c',
        'files': {name: {'before': pin(before[name]), 'after': pin(after[name]),
                        'unchanged': before[name] == after[name]} for name in before},
        'published_added_definitions_unchanged': True,
        'metadata_unary_hooks_and_all_prior_AST_preserved': True,
        'only_added_definitions': ['Tensor._copy_state_no_grad_', '_IncompatibleKeys',
                                   'Module._load_from_state_dict', 'Module.load_state_dict'],
        'required_import_addition': 'collections.namedtuple',
        'native_executed': False, 'Torch_executed': False, 'compiler_executed': False}
    save(output / 'composition.json', composition)
    profiles = {}
    inverse_rows = []
    for name in ('candidate-v2.json', 'controls-v3.json', 'session-boundary-v1.json'):
        raw = read(inputs / 'profiles' / name)
        original = json.loads(raw)
        profile = dict(original)
        profile['bindings'] = str(candidate)
        profile['modules'] = {name: pin(raw) for name, raw in after.items()}
        assert {key for key in original if original[key] != profile[key]} == {'bindings', 'modules'}
        reverted = dict(profile)
        reverted['bindings'] = original['bindings']
        reverted['modules'] = original['modules']
        assert encoded(reverted) == raw
        target = output / 'profiles' / name
        save(target, profile)
        profiles[name] = target
        inverse_rows.append({'name': name, 'before': pin(raw), 'after': pin(target.read_bytes()),
            'only_changed_fields': ['bindings', 'modules'], 'complete_byte_inverse': True,
            'all_products_plan_observer_and_policy_unchanged': True})
    save(output / 'profile-inverse.json', {'status': 'PASS_EXACT_IDENTITY_ONLY_INVERSE', 'profiles': inverse_rows})

    run('replay74', source / 'run.py', [
        '--profile', profiles['candidate-v2.json'], '--plan', inputs / 'plans/plan.json',
        '--observer', source / 'observer.py', '--output', output / 'replay74',
        '--replay', inputs / 'records/native74'], replay=True)
    run('compare74', source / 'compare.py', [
        '--reference', inputs / 'records/torch74', '--native', output / 'replay74',
        '--plan', inputs / 'plans/plan.json', '--output', output / 'compare74'])
    run('replay18', source / 'run_controls.py', [
        '--profile', profiles['controls-v3.json'], '--plan', inputs / 'plans/native-controls.json',
        '--observer', source / 'controls_observer_v2.py', '--output', output / 'replay18',
        '--replay', inputs / 'records/controls18'], replay=True)
    run('verify18', source / 'verify_controls.py', [
        '--root', output / 'replay18', '--plan', inputs / 'plans/native-controls.json',
        '--output', output / 'verify18'])
    run('session', source / 'session_boundary.py', [
        '--profile', profiles['session-boundary-v1.json'], '--plan', inputs / 'plans/session-boundary-v1.json',
        '--replay-worker', source / 'run.py', '--output', output / 'session',
        '--replay', inputs / 'records/session'], replay=True)
    reports = {name: json.loads((output / name / 'report.json').read_bytes())
               for name in ('replay74', 'compare74', 'replay18', 'verify18', 'session')}
    assert reports['compare74']['passed'] == reports['compare74']['cases'] == 74
    assert reports['compare74']['compared_fields'] == 22003
    assert reports['verify18']['passed'] == reports['verify18']['cases'] == 18
    assert reports['verify18']['checks'] == 182
    assert reports['session']['cases'] == 1 and reports['session']['sessions'] == 2
    assert reports['session']['frames'] == 39 and reports['session']['no_copy_command_sent']
    assert reports['replay74']['frames'] == 11071 and reports['replay18']['frames'] == 766
    for name, report in reports.items():
        assert report['native_executed'] is False and report['Torch_executed'] is False
    for path in list(seen):
        read(Path(path))
    save(output / 'inputs-after.json', seen)
    summary = {'schema': 'heptatorch.loadstate.metadata66.composition.v1',
        'status': 'PASS_COMPOSITION_AND_FROZEN_WIRE_REPLAY', 'cases': 93, 'sessions_replayed': 94,
        'frames_replayed': 11876, 'strict_cases': 74, 'strict_fields': 22003,
        'controls': 18, 'control_checks': 182, 'cross_session_cases': 1,
        'all_frozen_inputs_bytes_modes_physical_unchanged': True,
        'all_observers_fixtures_policies_unchanged': True, 'no_source_or_HIA_change': True,
        'changed_python_files': ['_tensor.py', 'nn.py'], 'other_modules_byte_unchanged': 10,
        'production_files': {name: pin(after[name]) for name in ('_tensor.py', 'nn.py')},
        'new_native_executed': False, 'new_Torch_executed': False,
        'compiler_executed': False, 'main_or_ref_written': False,
        'processes': processes,
        'qualification_scope': 'Same frozen native observations replayed through the newly composed client; no new native capture.'}
    save(output / 'report.json', summary)
    print(json.dumps({key: summary[key] for key in ('status', 'cases', 'sessions_replayed', 'frames_replayed', 'production_files')}, sort_keys=True))

if __name__ == '__main__':
    main()
