#!/usr/bin/env python3
"""Freeze a fully pinned manifest without changing any source or reader body."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import stat
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
BASIS = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-numeric-clone-release-recovery-v1')
DIRECT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-compatibility776-recovery3-v1/half-restored-originals-v1/restored-original-paths/var/tmp/HeptaTorch-root-original35-NG-direct-v1/actual-v1')
SOURCE = '36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5'
IMAGE = 'b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933'
MANIFEST = 'c0cb7c6ce3dac42e358bc3495c172338a6172cbd5d8cfb712560e6b4fd8fe83b'
BUILD = 'a43d56f4e710fa16154007e97755c0a2c68f7563d517d774655218335afda586'
BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
READER = 'e1369043489fad5aca8a6291f24187f564e4571774eb33b378df022587315dba'
ORIGINAL_READER = 'f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6'
COMPILER = 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
LINKER = '63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
INSPECTOR = '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
SUPERVISOR = 'd7e802fcae29fa6adc3826a7c70aa175ee3a70211fc3dee35676694452cdcfc3'
CACHE, INPUTS, OUTPUTS = {}, {}, {}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def identity(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'ordinary single-link file: ' + str(path))
    return dict(device=s.st_dev, inode=s.st_ino, mode=stat.S_IMODE(s.st_mode),
                bytes=s.st_size, mtime_ns=s.st_mtime_ns, ctime_ns=s.st_ctime_ns, links=s.st_nlink)


def read(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, 'canonical input: ' + str(path))
    before = identity(path)
    raw = path.read_bytes()
    need(identity(path) == before, 'input changed during complete read: ' + str(path))
    need(expected is None or sha(raw) == expected, 'complete input digest: ' + str(path))
    if str(path) in CACHE:
        need(CACHE[str(path)] == raw and INPUTS[str(path)]['physical'] == before,
             'input changed after first read: ' + str(path))
    CACHE[str(path)] = raw
    INPUTS[str(path)] = dict(bytes=len(raw), sha256=sha(raw), physical=before)
    return raw


def put(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
    path.chmod(mode)
    need(path.read_bytes() == raw, 'written complete bytes: ' + str(path))
    OUTPUTS[str(path.relative_to(HERE))] = dict(bytes=len(raw), sha256=sha(raw), physical=identity(path))


def copy(source, target, expected=None):
    raw = read(source, expected)
    put(target, raw, INPUTS[str(source)]['physical']['mode'])
    return raw


def body(raw, name):
    text = raw.decode()
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return ast.get_source_segment(text, node).encode()


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         'run with -I -S -B and assertions enabled')
    need(not (HERE / 'candidate').exists(), 'new separate candidate only')
    need(shutil.disk_usage(HERE).free >= 300_000_000, 'at least 300 MB free before input freezing')
    read(Path(__file__))
    old_source = BASIS / 'candidate-v2/tools/current_runtime/source'
    cold = BASIS / 'native-second-v1'
    built_raw = read(cold / 'build.json', BUILD)
    built = json.loads(built_raw)
    old_raw = read(old_source / 'manifest.json', MANIFEST)
    manifest = json.loads(old_raw)
    need(encoded(manifest) == old_raw, 'complete original manifest serialization')
    need(built['status'] == 'PASS_NATIVE_BUILD_ONLY' and built['source_sha256'] == SOURCE
         and built['native_sha256'] == IMAGE and built['manifest_sha256'] == MANIFEST,
         'exact existing build/source/image')
    need(built['functions'] == 3748 and built['units_planned'] == 31 and len(built['processes']) == 32
         and len(built['limits']) == 14 and built['objects_reused'] is False,
         'original complete cold populations and limits')
    need('expected_native_sha256' not in manifest, 'existing manifest has no native expectation')
    missing = [u['name'] for u in manifest['units'] if 'expected_object_sha256' not in u]
    need(missing == ['scan3920v1_04'], 'exact single missing object expectation')
    for spelling, row in built['inputs'].items():
        need(len(read(Path(spelling), row['sha256'])) == row['bytes'], 'all original producer input bytes')
    need(read(cold / 'manifest.json', MANIFEST) == old_raw, 'old producer manifest copy')
    native = read(cold / 'heptatorch', IMAGE)
    need(len(native) == built['native_bytes'] == 13815808, 'actual native byte count')
    commitments = []
    for entry, unit in zip(manifest['units'], built['units'], strict=True):
        need(entry['name'] == unit['name'] and entry['sha256'] == unit['source_sha256'], 'exact ordered units')
        obj = read(cold / (unit['name'] + '.o'), unit['object_sha256'])
        need(len(obj) == unit['object_bytes'], 'complete object length')
        if 'expected_object_sha256' in entry:
            need(entry['expected_object_sha256'] == sha(obj), 'existing expected object preserved')
        else:
            need(unit['name'] == 'scan3920v1_04'
                 and sha(obj) == 'c1b7640115b97fbb412210bb3fec299ecca573d02e07a01ec143c97bc134cc87',
                 'new actual unit04 commitment')
            entry['expected_object_sha256'] = sha(obj)
        commitments.append(dict(name=unit['name'], bytes=len(obj), sha256=sha(obj)))
    manifest['expected_native_sha256'] = IMAGE
    new_raw = encoded(manifest)
    inverse = json.loads(new_raw)
    del inverse['expected_native_sha256']
    del next(u for u in inverse['units'] if u['name'] == 'scan3920v1_04')['expected_object_sha256']
    need(encoded(inverse) == old_raw, 'two added fields invert to the entire original manifest')
    candidate = HERE / 'candidate'
    target_source = candidate / 'tools/current_runtime/source'
    copy(old_source / 'runtime.hepta', target_source / 'runtime.hepta', SOURCE)
    for entry in manifest['units']:
        rel = Path(entry['path'])
        need(not rel.is_absolute() and '..' not in rel.parts, 'contained unit source')
        copy(old_source / rel, target_source / rel, entry['sha256'])
    put(target_source / 'manifest.json', new_raw, 0o600)
    copy(BASIS / 'candidate-v2/tools/current_runtime/build.py', candidate / 'tools/current_runtime/build.py', BUILDER)
    copy(BASIS / 'candidate-v2/tools/stack_budget/inspect_stack.py', candidate / 'tools/stack_budget/inspect_stack.py', INSPECTOR)
    reader_path = DIRECT / 'candidate/tools/current_runtime/qualification.py'
    reader = copy(reader_path, candidate / 'tools/current_runtime/qualification.py', READER)
    new_link = ('LINKER = "' + LINKER + '"').encode()
    old_link = b'LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"'
    need(reader.count(new_link) == 1, 'single previously established linker literal')
    original_reader = reader.replace(new_link, old_link, 1)
    need(sha(original_reader) == ORIGINAL_READER
         and body(original_reader, 'admit_build') == body(reader, 'admit_build'),
         'entire original strict reader inverse and unchanged admission function')
    put(HERE / 'reference/original-qualification-reconstructed.py', original_reader)
    put(HERE / 'reference/previous-manifest.json', old_raw, 0o600)
    put(HERE / 'reference/previous-build.json', built_raw)
    tool_basis = BASIS / 'basis/frozen/original-paths/var/tmp/HeptaTorch-fixed3924-wrapper-H-v2/actual/restored/basis/toolchain'
    for name, digest in [('stack-module-compiler', COMPILER), ('stack-linker-session', LINKER)]:
        copy(tool_basis / name, HERE / 'toolchain' / name, digest)
    copy(BASIS / 'execute_command.py', HERE / 'execute_command.py', SUPERVISOR)
    put(HERE / 'manifest-inverse.json', encoded(dict(
        schema='heptatorch.source33.pinned-manifest-inverse.v1', status='PASS_TWO_ADDED_PINS_FULL_INVERSE',
        before=dict(bytes=len(old_raw), sha256=sha(old_raw)), after=dict(bytes=len(new_raw), sha256=sha(new_raw)),
        added_fields=['expected_native_sha256', 'units[scan3920v1_04].expected_object_sha256'],
        inverse_complete_bytes_equal=True, runtime_and_all31_unit_bytes_unchanged=True,
        builder_unchanged=True, original14_limits=built['limits'], qualifier_sha256=READER,
        original_qualifier_sha256=ORIGINAL_READER, entire_admit_build_unchanged=True,
        qualifier_difference_from_original='the one previously established linker literal only',
        native=dict(bytes=len(native), sha256=sha(native)), objects=commitments,
        prior_build_remains_unchanged=True, prior_build_admitted_as_new_pair_side=False,
        native_executed=False, compiler_executed=False, source33_qualified=False)))
    py = str(Path(sys.executable).resolve(strict=True))
    common = [py, '-I', '-S', '-B', str(candidate / 'tools/current_runtime/build.py'),
              '--manifest', str(target_source / 'manifest.json'), '--source-root', str(target_source)]
    commands = dict(check_only=common + ['--check-only', '--output', str(HERE / 'source-check')])
    for label in ('native-first', 'native-second'):
        commands[label] = common + ['--compiler', str(HERE / 'toolchain/stack-module-compiler'),
                                   '--linker', str(HERE / 'toolchain/stack-linker-session'),
                                   '--output', str(HERE / label)]
    put(HERE / 'commands.json', encoded(commands))
    for spelling, raw in list(CACHE.items()):
        need(read(Path(spelling), sha(raw)) == raw, 'all original physical inputs remain unchanged')
    report = dict(schema='heptatorch.source33.pinned-pair-input-preparation.v1',
                  status='PASS_PINNED_INPUT_PREPARATION_ONLY', source_sha256=SOURCE, expected_native_sha256=IMAGE,
                  expected_native_bytes=len(native), functions=3748, units=31, cold_builds_required=2,
                  expected_tool_processes=64, complete_product_pairs_required=66,
                  manifest_sha256=sha(new_raw), qualifier_sha256=READER, inputs=INPUTS, outputs=OUTPUTS,
                  all_inputs_unchanged=True, compiler_executed=False, native_executed=False,
                  Torch_executed=False, numerical_qualification_transferred=False,
                  source33_qualified=False, original35_qualified=False, default_modified=False,
                  free_after=shutil.disk_usage(HERE).free, time_ns=time.time_ns())
    put(HERE / 'input-preparation.json', encoded(report))
    print(json.dumps({k:report[k] for k in ('status', 'source_sha256', 'manifest_sha256',
                                           'qualifier_sha256', 'cold_builds_required', 'free_after')}, sort_keys=True))


if __name__ == '__main__':
    try:
        main()
    except BaseException:
        error = dict(status='FAIL_INPUT_PREPARATION', error=traceback.format_exc(), inputs=INPUTS,
                     outputs=OUTPUTS, compiler_executed=False, native_executed=False, time_ns=time.time_ns())
        if not (HERE / 'input-preparation-failed.json').exists():
            put(HERE / 'input-preparation-failed.json', encoded(error))
        raise
