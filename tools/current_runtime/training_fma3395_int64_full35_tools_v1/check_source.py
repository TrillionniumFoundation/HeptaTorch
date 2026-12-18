#!/usr/bin/env python3
"""Verify complete original tool/preparer inverses against all three real sources."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent

def need(value, message):
    if not value:
        raise ValueError('complete Generator source: ' + message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def bodies(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name: b''.join(lines[node.lineno - 1:node.end_lineno])
            for node in ast.parse(raw).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--expected-source-lock-sha256', required=True)
    parser.add_argument('--actual-observer-root', type=Path, default=Path('/tmp/HeptaTorch-I64-full35-consumer-prepared-v5/candidate'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'all original isolated source semantics')
    need(not args.output.exists(), 'new source result directory')
    inputs = {}
    keys = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_nlink', 'st_mtime_ns', 'st_ctime_ns')
    def read(path, expected=None):
        path = Path(path)
        a = path.lstat()
        need(path.is_absolute() and path.resolve(strict=True) == path
             and stat.S_ISREG(a.st_mode) and a.st_nlink == 1, 'ordinary whole source')
        raw = path.read_bytes()
        z = path.lstat()
        need(all(getattr(a, key) == getattr(z, key) for key in keys), 'stable whole source')
        row = dict(**pin(raw), mode=stat.S_IMODE(z.st_mode), physical={key: getattr(z, key) for key in keys})
        if expected is not None:
            need(all(row[key] == value for key, value in expected.items()), 'fixed entire source ' + str(path))
        need(str(path) not in inputs or inputs[str(path)] == row, 'unchanged repeated source')
        inputs[str(path)] = row
        return raw
    lock_raw = read(HERE / 'source-lock.json', dict(sha256=args.expected_source_lock_sha256))
    lock = json.loads(lock_raw)
    sources = {name: read(HERE / name, row) for name, row in lock['files'].items()}
    inverses = {}
    for original, current, proof_name, changed in (
            ('basis-generator_tool_source.py', 'generator_tool_source.py', 'generator-source-inverse.json', ['_tools_portable', 'repository_sources']),
            ('basis-prepare_execution.py', 'prepare_execution.py', 'prepare-inverse.json', ['prepare'])):
        proof = json.loads(sources[proof_name])
        need(pin(sources[original]) == proof['original'] and pin(sources[current]) == proof['derived'], 'whole original and derived pins')
        text = sources[original].decode()
        for row in proof['edits']:
            need(row['count'] == 1 and text.count(row['before']) == 1, 'unique complete forward anchor')
            text = text.replace(row['before'], row['after'], 1)
        need(text.encode() == sources[current], 'whole forward equality')
        for row in reversed(proof['edits']):
            need(text.count(row['after']) == 1, 'unique complete inverse anchor')
            text = text.replace(row['after'], row['before'], 1)
        need(text.encode() == sources[original], 'whole original restored')
        old, new = bodies(sources[original]), bodies(sources[current])
        need(old.keys() == new.keys() and sorted(name for name in old if old[name] != new[name]) == sorted(changed),
             'only declared complete source functions change')
        inverses[current] = proof
    for name, raw in sources.items():
        if name.endswith('.py'):
            compile(raw, str(HERE / name), 'exec', dont_inherit=True, optimize=0)
    helper = types.ModuleType('actual_complete3395_generator_tool_source')
    helper.__file__ = str(HERE / 'generator_tool_source.py')
    exec(compile(sources['generator_tool_source.py'], helper.__file__, 'exec', dont_inherit=True, optimize=0), helper.__dict__)
    expected = json.loads(sources['actual-observer-inputs.json'])
    actual = {name: read(args.actual_observer_root / name, row) for name, row in expected.items()}
    result, observer_proof = helper.repository_sources(actual, pin(sources['generator_tool_source.py'])['sha256'])
    for name, raw in result.items():
        compile(raw, name, 'exec', dont_inherit=True, optimize=0)
    controls = []
    for name, source_name, before, after in (
            ('wrong-current-profile', 'tests/current_runtime_generator_fixtures.py', b'heptatorch.generator3395-original-qualification-source.v1', b'heptatorch.generator3394-original-qualification-source.v1'),
            ('missing-original-return', 'tests/current_runtime_generator_fixtures.py', b'    return output, file_modes, manifest, original_proof\n', b'    return (output, file_modes, manifest, original_proof)\n'),
            ('wrong-original-tool', 'tests/qualify_current_runtime.py', b'LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"', b'LINKER = "0000000000000000000000000000000000000000000000000000000000000000"'),
            ('changed-original-tool-path', 'tests/current_runtime_generator131.py', b"tools[str((build / 'toolchain/stack-linker-session').resolve())] = admission.LINKER", b"tools[str((build / 'toolchain/wrong-linker').resolve())] = admission.LINKER")):
        need(actual[source_name].count(before) == 1, 'one real negative-control anchor')
        damaged = dict(actual)
        damaged[source_name] = damaged[source_name].replace(before, after, 1)
        try:
            helper.repository_sources(damaged, pin(sources['generator_tool_source.py'])['sha256'])
        except ValueError as error:
            controls.append(dict(name=name, rejected=True, error=str(error)))
        else:
            raise ValueError('damaged full source accepted: ' + name)
    for path, row in list(inputs.items()):
        read(Path(path), {key: row[key] for key in ('bytes', 'sha256', 'mode')})
    report = dict(schema='heptatorch.I643395.complete-Generator-source-check.v1', status='PASS_COMPLETE_SOURCE_INVERSES_ONLY',
                  complete_inverses=inverses, actual_three_observer_inverse=observer_proof, refusals=controls,
                  unchanged_original_case_control_and_comparison_bodies=True, original_entry_deadline_seconds=30,
                  inputs=inputs, all_inputs_unchanged=True, native_executed=False, Torch_executed=False,
                  original33_executed=False, original35_qualified=False)
    args.output.mkdir(parents=True)
    raw = encoded(report)
    with (args.output / 'report.json').open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    print(json.dumps(dict(status=report['status'], report=pin(raw), physical_inputs=len(inputs), negative_controls=len(controls)), sort_keys=True))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
