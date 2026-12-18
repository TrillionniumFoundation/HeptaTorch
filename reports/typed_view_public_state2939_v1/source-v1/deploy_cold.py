#!/usr/bin/env python3
"""Restore an exact source capsule and cold-build2939 from retained pinned tools."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
import traceback
import zipfile

PARENT = '99a4841957f8fed62323e2daf3e00e2a267377488c2b29e44abdefe112f52756'
COMPILER = 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
LINKER = '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
FEATURE = 'tools/current_runtime/typed_view_public_state2937_v1'
DIRECTORIES = ('tools/current_runtime/integrated_is_set_to1317_v1',
               'tools/current_runtime/linker_image16_v1',
               'tools/current_runtime/linker_input32_v1')
FILES = ('tools/stack_budget/inspect_stack.py', 'tests/native_extensions_v3/cold_pair.py')


def need(value, message):
    if not value:
        raise AssertionError(message)


def identity(s):
    return (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), ('regular input', str(path)))
    raw = path.read_bytes()
    need(identity(before) == identity(path.lstat()) and len(raw) == before.st_size,
         ('complete stable input', str(path)))
    return raw, {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
                 'mode': stat.S_IMODE(before.st_mode)}


def save(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, sort_keys=True, indent=2)
        stream.write('\n')


def put(path, raw, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(mode)
    copied, _ = read(path)
    need(copied == raw, ('complete copied byte inverse', str(path)))


def floor(path):
    v = os.statvfs(path)
    free = v.f_bavail * v.f_frsize
    need(free >= 20 * (1 << 30), ('original twenty GiB filesystem floor', free))
    return free


def population(repo):
    paths = set(FILES)
    for rel in DIRECTORIES:
        directory = repo / rel
        need(directory.is_dir() and not directory.is_symlink(), ('regular support root', rel))
        for path in directory.rglob('*'):
            need(not path.is_symlink(), ('no support symlinks', str(path)))
            if path.is_file():
                paths.add(str(path.relative_to(repo)))
            else:
                need(path.is_dir(), ('regular support population', str(path)))
    return sorted(paths)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('archive', 'target', 'previous'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--archive-sha256', required=True)
    a = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'original isolated execution flags')
    a.target.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    result = {'status': 'FAIL_PREPARATION', 'Torch_executed': False, 'runtime_qualified': False,
              'retained_tools_rebuilt': False, 'native_application_executed': False}
    try:
        result['free_before'] = floor(a.target)
        raw, archive_pin = read(a.archive)
        need(archive_pin['sha256'] == a.archive_sha256, 'entire source capsule')
        repo = a.target / 'repository'
        with zipfile.ZipFile(a.archive) as archive:
            names = archive.namelist()
            need(len(names) == len(set(names)), 'unique archive population')
            manifest = json.loads(archive.read('manifest.json'))
            need(set(names) == set(manifest['files']) | {'manifest.json'}, 'complete archive population')
            for rel, expected in manifest['files'].items():
                path = Path(rel)
                need(not path.is_absolute() and '..' not in path.parts and str(path).startswith(FEATURE + '/'),
                     ('exact feature subtree', rel))
                entry = archive.getinfo(rel)
                need(stat.S_ISREG(entry.external_attr >> 16), ('regular member', rel))
                body = archive.read(rel)
                need(len(body) == expected['bytes'] and hashlib.sha256(body).hexdigest() == expected['sha256'],
                     ('complete source member', rel))
                put(repo / rel, body, expected['mode'])
        save(a.target / 'source-capsule-manifest.json', manifest)
        previous_repo = a.previous / 'repository'
        original_paths = population(previous_repo)
        before = {}
        copied = {}
        for rel in original_paths:
            body, original = read(previous_repo / rel)
            put(repo / rel, body, original['mode'])
            before[str(previous_repo / rel)] = original
            copied[rel] = read(repo / rel)[1]
            need(copied[rel] == original, ('all support bytes and modes', rel))
        need(original_paths == population(previous_repo), 'whole original support population unchanged')
        need({path: read(path)[1] for path in before} == before, 'all source support inputs unchanged')
        fixed = {'parent2937.hepta': (a.previous / 'cold-v1/aggregate.hepta', PARENT),
                 'compiler': (a.previous / 'toolchain/compiler', COMPILER),
                 'linker_image16': (a.previous / 'toolchain/linker_image16', LINKER)}
        for name, (path, digest) in fixed.items():
            body, original = read(path)
            need(original['sha256'] == digest, ('whole fixed retained input', name))
            put(a.target / 'fixed-inputs' / name, body, original['mode'])
            before[str(path)] = original
        save(a.target / 'complete-retained-inputs.json',
             {'source': before, 'copied_support': copied, 'support_population': original_paths,
              'retained_bootstrap_tools_not_rebuilt': True, 'native_qualification_transferred': False})
        result['free_after_preparation'] = floor(a.target)
        argv = [sys.executable, '-I', '-S', '-B', str(repo / FEATURE / 'build.py'),
                '--parent', str(a.target / 'fixed-inputs/parent2937.hepta'),
                '--compiler', str(a.target / 'fixed-inputs/compiler'),
                '--linker-image16', str(a.target / 'fixed-inputs/linker_image16'),
                '--repo-root', str(repo), '--output', str(a.target / 'cold-v1')]
        save(a.target / 'cold-request.json', {'argv': argv, 'cwd': str(repo), 'outer_timeout_seconds': 900})
        result['status'] = 'FAIL_ACTUAL_COLD_BUILD'
        began = time.monotonic()
        with (a.target / 'cold.stdout').open('xb') as stdout, (a.target / 'cold.stderr').open('xb') as stderr:
            child = subprocess.run(argv, cwd=repo, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr, check=False)
        terminal = {'argv': argv, 'exit_code': child.returncode, 'stdout_EOF': True, 'stderr_EOF': True,
                    'stdout': read(a.target / 'cold.stdout')[1], 'stderr': read(a.target / 'cold.stderr')[1],
                    'elapsed_seconds': time.monotonic() - began}
        save(a.target / 'cold-terminal.json', terminal)
        result['terminal'] = terminal
        need(child.returncode == 0 and terminal['stderr']['bytes'] == 0, 'complete actual cold terminal')
        need({path: read(path)[1] for path in before} == before, 'every complete original input unchanged')
        need(population(previous_repo) == original_paths, 'complete original support population after cold')
        for rel, expected in manifest['files'].items():
            need(read(repo / rel)[1] == expected, ('complete feature input unchanged', rel))
        report = json.loads((a.target / 'cold-v1/build.json').read_bytes())
        need(report['status'] == 'PASS_COMPLETE_NATIVE_BUILD_ONLY' and report['functions'] == 2939,
             'actual complete2939 build')
        result.update(status='PASS_COMPLETE_TYPED_PUBLIC2939_COLD_ONLY', native=report['native'],
                      source=report['source'], units=report['units'], native_processes=report['native_processes'],
                      all_complete_retained_inputs_unchanged=True, archive=archive_pin)
        result['free_after'] = floor(a.target)
    except BaseException as error:
        result.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
    result['elapsed_seconds'] = time.monotonic() - start
    save(a.target / 'deployment-report.json', result)
    print(json.dumps({k: result.get(k) for k in ('status', 'source', 'native', 'units', 'native_processes', 'error')}), flush=True)
    return 0 if result['status'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
