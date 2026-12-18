#!/usr/bin/env python3
"""Check whole original preparation inverses and the actual FE reader derivation."""
import ast
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError('complete repaired preparation source: ' + message)


def check():
    inputs = {}
    physical_fields = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')

    def metadata(path):
        info = Path(path).stat()
        return tuple(getattr(info, field) for field in physical_fields)

    def read(path, expected=None):
        path = Path(path)
        a = metadata(path)
        raw = path.read_bytes()
        z = metadata(path)
        need(a == z and (expected is None or sha(raw) == expected), 'complete fixed physical source')
        row = (a, raw)
        need(str(path) not in inputs or inputs[str(path)] == row, 'repeated source identity')
        inputs[str(path)] = row
        return raw

    def module(path, name):
        raw = read(path)
        m = types.ModuleType(name)
        m.__file__ = str(path)
        exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), m.__dict__)
        return m

    def restore(current, inverse, keys):
        old_key, new_key = keys
        before = current
        for row in reversed(inverse['edits']):
            old, new = row[old_key].encode(), row[new_key].encode()
            need(before.count(new) == row.get('count', 1) == 1, 'unique whole source inverse')
            before = before.replace(new, old)
        check_forward = before
        for row in inverse['edits']:
            old, new = row[old_key].encode(), row[new_key].encode()
            need(check_forward.count(old) == row.get('count', 1) == 1, 'unique whole source forward')
            check_forward = check_forward.replace(old, new)
        need(check_forward == current, 'every original source byte in both directions')
        return before

    current_path = HERE / 'prepare_execution_generator_wheel_fe_v1.py'
    current = read(current_path, '753e43738009c61c95d681cfe5ca6cd75268942ee7ee8e811efe2175394dbcb1')
    inverse = json.loads(read(HERE / 'preparer-fe-inverse.json'))
    need(inverse['candidate'] == dict(bytes=len(current), sha256=sha(current))
         and len(inverse['edits']) == 5, 'all explicit FE and physical-provider transitions')
    basis = restore(current, inverse, ('before', 'after'))
    need(basis == read(HERE / 'basis-prepare_execution_generator_wheel_v1.py',
                      'f60aac3413bcfc7e896430ceca11e452a9f95e8e7340ea34977cbe1a127a8eea'),
         'the whole preceding Generator/wheel preparation source')
    prior_inverse = json.loads(read(HERE / 'prepare_execution_generator_wheel_inverse_v1.json',
                                   '935b89aea599ea987302c3135c5035e0b9a4cd6d5cfbbe4cb5b0cdb20ee968f1'))
    prior = restore(basis, prior_inverse, ('before', 'after'))
    old_path = ROOT / 'tools/current_runtime/training_f32_tanh_vjp_fma_full35_v1/prepare_execution.py'
    need(prior == read(old_path, '8a7e250569800bee35d3e7e9184fe792d07513cb4349c40ed0b3e80ac0ca1951'),
         'the whole previously executed complete206 preparer remains the original basis')
    preparer = module(current_path, 'current_FE_preparation_source_only')
    rewrite_path = ROOT / 'tools/current_runtime/canonical972_admission/metadata/rewrite.py'
    rewrite = module(rewrite_path, 'original_whole_source_inverse_reader')
    need(len(read(rewrite_path)) == 5584 and sha(read(rewrite_path)) == '0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df',
         'complete unchanged original rewrite reader')
    scope = dict(preparer.__dict__)
    scope.update(ROOT=ROOT, inputs=types.SimpleNamespace(bind=read), originals={}, extra_files={},
                 rewrite=rewrite, u=29, generated_runtime={})
    original_fe = ROOT / 'tools/current_runtime/canonical933_admission/fe_routes.py'
    scope['observer_pins'] = {original_fe.relative_to(ROOT).as_posix(): sha(read(original_fe))}
    text = current.decode()
    for start, finish in (
        ('    # Add the whole independently reviewed FE97 source proof', '    preparer.verify_derivations(originals, derived, records)\n'),
        ('    fe_path = ROOT / "tools/current_runtime/canonical933_admission/fe_routes.py"\n', '    generated_runtime["constructor.py"]'),
    ):
        a = text.index(start)
        z = text.index(finish, a)
        body = '\n'.join(line[4:] if line.startswith('    ') else line for line in text[a:z].splitlines()) + '\n'
        exec(compile(body, '<actual-complete-preparation-block>', 'exec', dont_inherit=True, optimize=0), scope)
    adapted = scope['generated_runtime']['fe_routes.py']
    proof = scope['fe_proof']
    need(len(proof['replacements']) == 6 and proof['whole_file_inverse_exact'] is True
         and len(adapted) == 6472 and sha(adapted) == '10b0831f0d37727389ce31ec45f38665016b46795c27822c4055b402029ee2cf',
         'all six whole original FE and real29-cold source transitions')
    for path, (before, raw) in inputs.items():
        need(metadata(path) == before
             and Path(path).read_bytes() == raw, 'all complete source inputs unchanged')
    return dict(status='PASS_COMPLETE_PREPARATION_AND_FE_SOURCE_INVERSES_ONLY',
                preparer=dict(bytes=len(current), sha256=sha(current)), original_preparer=dict(bytes=len(prior), sha256=sha(prior)),
                FE=proof, FE_source_inputs=len(scope['extra_files']), physical_source_inputs=len(inputs),
                all_complete_source_inputs_unchanged=True, entire_preparer_executed=False,
                native_executed=False, Torch_executed=False, original35_qualified=False)


if __name__ == '__main__':
    print(json.dumps(check(), sort_keys=True))
