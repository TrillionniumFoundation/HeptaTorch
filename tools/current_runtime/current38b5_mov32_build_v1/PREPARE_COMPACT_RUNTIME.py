#!/usr/bin/env python3
"""Bind the completed Adam runtime to the completed compact HIA compiler."""
from pathlib import Path
import hashlib
import json
import os
import resource
import signal
import time
import types

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
PACKAGE = ROOT / 'package'
TOOLS = ROOT / 'toolchain'
ORIGINAL_CONTROLLER = BASE / 'owner/adam-held-view-root-v2/RUN_38B5A8B2_LOCAL65_DIAGNOSTIC.py'

def pin(body):
    return {'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest()}

def main():
    start = time.monotonic()
    cpu = time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
    signal.alarm(90)
    os.nice(19)
    old_control = ORIGINAL_CONTROLLER.read_bytes()
    assert pin(old_control) == {'bytes': 12254, 'sha256': 'a104ca069ecde89b3212594cba186e516689b8c87f789b78ac773f831ee86b7d'}
    E = types.ModuleType('_original38b5_controller')
    E.__file__ = str(ORIGINAL_CONTROLLER)
    exec(compile(old_control, E.__file__, 'exec'), E.__dict__)
    assert not PACKAGE.exists() and not TOOLS.exists()
    parent, watched = E.inspect_inputs()
    before_profile = E.read(E.PACKAGE / 'PROFILE.json', E.EXPECTED_PROFILE)[0]
    before_builder = E.read(E.PACKAGE / parent['builder']['path'], parent['builder'])[0]
    new_builder = E.read(BASE / 'source/compact-constant-emitter-v1/controls/MOV32_BUILD.py', {'bytes': 18797, 'sha256': '6b9d620b5dae4ee5b7ba175018ed5086738dd3d0ee95c063b7e731033e885251'})[0]
    left = b'COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"\n'
    right = b'COMPILER = "fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"\n'
    assert before_builder.count(left) == new_builder.count(right) == 1
    assert before_builder.replace(left, right) == new_builder and new_builder.replace(right, left) == before_builder
    compiler, compiler_pin = E.read(BASE / 'source/compact-constant-emitter-v1/native-bootstrap-v1/products/mov32-generation-2-compiler', {'bytes': 716800, 'sha256': 'fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d'})
    profile = json.loads(before_profile)
    assert E.enc(profile) == before_profile
    profile['toolchain']['compiler'] = pin(compiler)
    profile['builder']['sha256'] = pin(new_builder)['sha256']
    after_profile = E.enc(profile)
    inverse = json.loads(after_profile)
    inverse['toolchain']['compiler'] = parent['toolchain']['compiler']
    inverse['builder']['sha256'] = parent['builder']['sha256']
    assert E.enc(inverse) == before_profile
    wanted = {**parent['files'], parent['builder']['path']: parent['builder'], parent['stack_inspector']['path']: parent['stack_inspector']}
    assert len(wanted) == 112
    rows = {}
    for name, expected in wanted.items():
        original = E.read(E.PACKAGE / name, expected)[0]
        rows[name] = E.put(PACKAGE / name, new_builder if name == parent['builder']['path'] else original)
    rows['PROFILE.json'] = E.put(PACKAGE / 'PROFILE.json', after_profile)
    assert len(rows) == 113
    assert sum(rows[name]['sha256'] != expected['sha256'] for name, expected in wanted.items()) == 1
    tools = {}
    for name, body in [('stack-module-compiler', compiler), ('stack-linker-session', E.read(E.TOOLS / 'stack-linker-session', parent['toolchain']['linker'])[0])]:
        path = TOOLS / name
        E.put(path, body)
        path.chmod(0o700)
        tools[name] = E.read(path)[1]
    M = types.ModuleType('_compact_bound_builder')
    M.__file__ = str(PACKAGE / parent['builder']['path'])
    exec(compile(new_builder, M.__file__, 'exec'), M.__dict__)
    assert M.LIMITS == parent['original14_limits'] and M.COMPILER == pin(compiler)['sha256']
    source = PACKAGE / 'source82/tools/current_runtime/source'
    runtime, units, summary = M.check_sources(json.loads((source / 'manifest.json').read_bytes()), source, lambda path, sha: E.read(Path(path), {'bytes': Path(path).stat().st_size, 'sha256': sha})[0])
    assert len(units) == 64 and summary['complete_core_bodies_matched'] == 4540
    assert all(summary[k] == v for k, v in parent['source_counts'].items()) and pin(runtime) == E.SOURCE
    new_control = old_control.decode('utf-8')
    replacements = [
        ('PACKAGE=Path(' + json.dumps(str(E.PACKAGE)) + ')', 'PACKAGE=Path(' + json.dumps(str(PACKAGE)) + ')'),
        ('TOOLS=Path(' + json.dumps(str(E.TOOLS)) + ')', 'TOOLS=Path(' + json.dumps(str(TOOLS)) + ')'),
        ('OUT=Path(__file__).resolve().parent/"native38b5a8b2-adam-held-view-root-local-v1"', 'OUT=Path(__file__).resolve().parent/"native38b5a8b2-mov32-local-v1"'),
        ('EXPECTED_PROFILE=' + json.dumps(E.EXPECTED_PROFILE, separators=(',', ':')), 'EXPECTED_PROFILE=' + json.dumps(pin(after_profile), separators=(',', ':'))),
        ('heptatorch.current38b5a8b2-adam-held-view-root.new-local-original65-diagnostic.v1', 'heptatorch.current38b5a8b2-mov32-adam-held-view-root.new-local-original65-diagnostic.v1'),
    ]
    edits = []
    for a, z in replacements:
        assert new_control.count(a) == 1 and z not in new_control
        new_control = new_control.replace(a, z)
        edits.append({'before': a, 'after': z, 'occurrences': 1})
    recovered = new_control
    for item in reversed(edits):
        assert recovered.count(item['after']) == 1
        recovered = recovered.replace(item['after'], item['before'])
    assert recovered.encode() == old_control
    control_path = ROOT / 'RUN_COMPACT_NATIVE65_ONCE.py'
    control = E.put(control_path, new_control.encode())
    N = types.ModuleType('_compact_native_controller')
    N.__file__ = str(control_path)
    exec(compile(new_control, N.__file__, 'exec'), N.__dict__)
    new_parent, new_watched = N.inspect_inputs()
    assert new_parent == profile and N.SOURCE == E.SOURCE and N.LIMITS == E.LIMITS
    relation = E.put(ROOT / 'COMPLETE_COMPILER_BINDING_INVERSE.json', {'schema': 'heptatorch.adam38b5-compact-compiler.complete-source-inverse.v1', 'before_profile_complete_utf8': before_profile.decode(), 'after_profile_complete_utf8': after_profile.decode(), 'before_builder_complete_utf8': before_builder.decode(), 'after_builder_complete_utf8': new_builder.decode(), 'before_controller_complete_utf8': old_control.decode(), 'after_controller_complete_utf8': new_control, 'controller_edits': edits, 'profile_fields_changed': ['toolchain.compiler', 'builder.sha256'], 'whole_forward_and_inverse': True, 'all111_other_bodies_equal': True, 'all_HIA_source_and_client_bytes_unchanged': True, 'all_original_resource_limits_preserved': True})
    for name, expected in watched.items():
        assert E.read(Path(name), expected)[1] == expected
    assert E.read(Path(compiler_pin['path']), compiler_pin)[1] == compiler_pin
    for expected in new_watched.values():
        assert E.read(Path(expected['path']), expected)[1] == expected
    report = {'schema': 'heptatorch.adam38b5-compact-compiler.preparation.v1', 'status': 'PASS_COMPLETE113_SOURCE_AND_COMPILER_BINDING_ONLY', 'original_inputs': watched, 'new113': rows, 'compiler_original': compiler_pin, 'tools': tools, 'source_check': summary, 'complete_relation': relation, 'controller': control, 'native_executed': False, 'runtime_qualified': False, 'full_pytorch_rewrite_complete': False, 'CPU_seconds': time.process_time() - cpu, 'wall_seconds': time.monotonic() - start, 'limits': {'CPU_seconds': 60, 'alarm_seconds': 90, 'AS_bytes': 2 << 30, 'nice': 19}}
    row = E.put(ROOT / 'PREPARATION_REPORT.json', report)
    print(json.dumps({'status': report['status'], 'report': row, 'profile': rows['PROFILE.json'], 'controller': control, 'CPU_seconds': report['CPU_seconds'], 'wall_seconds': report['wall_seconds']}, sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
