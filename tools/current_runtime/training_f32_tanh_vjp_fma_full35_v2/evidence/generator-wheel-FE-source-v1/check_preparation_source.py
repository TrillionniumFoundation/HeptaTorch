#!/usr/bin/env python3
"""Execute the complete FE preparation blocks against their frozen inputs."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import types

HERE = Path(__file__).resolve().parent
PREFIX = HERE.parent
PEER = Path('/tmp/heptatorch-integration-fe97-v3')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path):
    result = types.ModuleType(path.stem)
    result.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), result.__dict__)
    return result


def main():
    source_path = HERE / 'prepare_execution_generator_wheel_fe_v1.py'
    source = source_path.read_bytes()
    basis = (HERE / 'basis-prepare_execution_generator_wheel_v1.py').read_bytes()
    inverse = json.loads((HERE / 'preparer-fe-inverse.json').read_bytes())
    current = basis
    for row in inverse['edits']:
        before, after = row['before'].encode(), row['after'].encode()
        need(current.count(before) == 1, 'unique complete preparation forward anchor')
        current = current.replace(before, after)
    need(current == source, 'whole preparation forward equality')
    for row in reversed(inverse['edits']):
        before, after = row['before'].encode(), row['after'].encode()
        need(current.count(after) == 1, 'unique complete preparation inverse anchor')
        current = current.replace(after, before)
    need(current == basis, 'whole existing Generator/wheel preparation inverse')
    preparer = load(source_path)
    rewrite = load(PREFIX / 'fe-original-rewrite.py')
    root = HERE / 'source-fixture'
    root.mkdir(exist_ok=False)
    manifest = json.loads((HERE / 'fe-publication-manifest.json').read_bytes())
    for row in manifest['files']:
        relative = Path(row['path'])
        if len(relative.parts) != 4 or relative.name in ('README.md', 'independent-i64-constructor-prefix-report.json'):
            continue
        raw = (PEER / relative.name).read_bytes()
        need((len(raw), sha(raw)) == (row['bytes'], row['sha256']), 'entire frozen FE helper')
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    capture_relative = Path(manifest['external_dependencies'][0]['path'])
    capture = (PREFIX / 'complete-constructor-and-FE-bodies.json.gz').read_bytes()
    need(len(capture) == 742919 and sha(capture) == '03d2e1ada23dfaa5fc533f53d06ba6b1d6fa9b7295458b58f325a65f4a4d892b', 'whole original physical capture')
    (root / capture_relative).parent.mkdir(parents=True, exist_ok=True)
    (root / capture_relative).write_bytes(capture)
    raw_fe = (PEER / 'basis-fe_routes.py').read_bytes()
    fe_relative = Path('tools/current_runtime/canonical933_admission/fe_routes.py')
    (root / fe_relative).parent.mkdir(parents=True, exist_ok=True)
    (root / fe_relative).write_bytes(raw_fe)
    bound = {}

    class Inputs:
        def bind(self, path, expected=None):
            path = Path(path)
            a = path.stat()
            raw = path.read_bytes()
            z = path.stat()
            need(a == z and (expected is None or sha(raw) == expected), 'entire physical source before/after identity')
            if str(path) in bound:
                need(bound[str(path)] == (a, raw), 'same physical source on repeated read')
            bound[str(path)] = (a, raw)
            return raw

    scope = dict(preparer.__dict__)
    scope.update(ROOT=root, inputs=Inputs(), originals={}, extra_files={}, rewrite=rewrite, u=29,
                 observer_pins={str(fe_relative): sha(raw_fe)}, generated_runtime={})
    text = source.decode()
    first = text.index('    # Add the whole independently reviewed FE97 source proof')
    end = text.index('    preparer.verify_derivations(originals, derived, records)\n', first)
    body = '\n'.join(line[4:] if line.startswith('    ') else line for line in text[first:end].splitlines()) + '\n'
    exec(compile(body, '<actual-complete-FE-input-block>', 'exec', dont_inherit=True, optimize=0), scope)
    first = text.index('    fe_path = ROOT / "tools/current_runtime/canonical933_admission/fe_routes.py"\n')
    end = text.index('    generated_runtime["constructor.py"]', first)
    body = '\n'.join(line[4:] if line.startswith('    ') else line for line in text[first:end].splitlines()) + '\n'
    exec(compile(body, '<actual-complete-FE-observer-block>', 'exec', dont_inherit=True, optimize=0), scope)
    adapted = scope['generated_runtime']['fe_routes.py']
    proof = scope['fe_proof']
    need(len(proof['replacements']) == 6, 'three full FE-domain and three unchanged actual cold adaptations')
    original = adapted
    for row in reversed(proof['replacements']):
        before, after = row['before'].encode(), row['after'].encode()
        need(original.count(after) == 1, 'unique complete final FE inverse')
        original = original.replace(after, before)
    need(original == raw_fe, 'entire original 10401-byte FE observer restored')
    compile(adapted, '<actual-FE-domain-and-29-cold-reader>', 'exec', dont_inherit=True, optimize=0)
    need(b"and profile['units'] == len(built['units']) == 29" in adapted,
         'the actual29 cold reader remains explicit')
    for path, (before, raw) in bound.items():
        need(Path(path).stat() == before and Path(path).read_bytes() == raw, 'all whole source inputs unchanged')
    (HERE / 'effective-fe_routes.py').write_bytes(adapted)
    (HERE / 'effective-fe-inverse.json').write_text(json.dumps(proof, indent=2, sort_keys=True) + '\n')
    report = dict(schema='heptatorch.full35.FE-preparation.source-preflight.v1', status='PASS_WHOLE_SOURCE_INVERSES_AND_ACTUAL_ADAPTER_BLOCKS',
        preparer=dict(bytes=len(source), sha256=sha(source)), original_preparer=dict(bytes=len(basis),sha256=sha(basis)),
        preparer_edits=len(inverse['edits']), original_FE=dict(bytes=len(raw_fe),sha256=sha(raw_fe)),
        effective_FE=dict(bytes=len(adapted),sha256=sha(adapted)), whole_FE_inverse=proof,
        original_rewrite=dict(bytes=len((PREFIX/'fe-original-rewrite.py').read_bytes()),sha256=sha((PREFIX/'fe-original-rewrite.py').read_bytes())),
        extra_files={n:dict(bytes=len(b),sha256=sha(b)) for n,b in scope['extra_files'].items()},
        whole_input_files=len(bound), all_whole_inputs_unchanged=True,
        entire_preparer_executed=False, physical_actual_FE_gate_executed=False, original33_executed=False,
        native_executed=False, Torch_executed=False, original35_qualified=False)
    (HERE / 'source-preflight.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({k:report[k] for k in ('status','preparer','effective_FE','whole_input_files','entire_preparer_executed','physical_actual_FE_gate_executed')}))


if __name__ == '__main__':
    main()
