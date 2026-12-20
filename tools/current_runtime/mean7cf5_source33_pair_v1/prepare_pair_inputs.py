#!/usr/bin/env python3
"""Freeze the measured mean successor with five output pins; keep source, limits and strict reader exact."""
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
BASIS = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-f64-mean-ad-v1')
DIRECT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-numeric-source33-pair-v1')
SOURCE = '6c5e734a3821ffae4b55b0b5e94e83e355785accb488b55415232ec007ca1ba1'
IMAGE = '7cf5f7b088a2a97d7515bbf910b5addaa547e145ded6d74b8c84e6580c887bae'
MANIFEST = 'd6d8d8bac102cb002a581f6b2facf6dc0fae0a982043cd525cf152d1f4e80ced'
BUILD = '92110493a154cd4ffa05a029bd52869c3dd83afa04aff2002a374bc49d13f14f'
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
    need(shutil.disk_usage(HERE).free >= 450_000_000, 'at least 450 MB free before input freezing, including shared reserve')
    read(Path(__file__))
    old_source = BASIS / 'candidate-v4/tools/current_runtime/source'
    cold = BASIS / 'native-successor-v1'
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
    need(missing == ['scan3920v1_03', 'scan3920v1_04', 'scan3920v1_18', 'scan3920v1_19'], 'exact four missing object expectations')
    snapshots = []
    for name, expected in [
            ('successor-inputs-before.json', '7dbcd1c891f1a7ba1e37916a2ff3cfe606b351429f3e9a3f9276b569fb1cc095'),
            ('successor-inputs-after.json', '69051a7c9d92c776a215baeddd30780d7d53d37dac6f7af66c5f24b972621605')]:
        raw = copy(BASIS / name, HERE / 'reference' / name, expected)
        snapshots.append(json.loads(raw))
    before, after = snapshots
    need(before['status'] == after['status'] == 'PASS_COMPLETE_INPUT_IDENTITIES'
         and before['source_sha256'] == after['source_sha256'] == SOURCE
         and before['files_count'] == after['files_count'] == 57
         and len(before['files']) == 57 and before['files'] == after['files']
         and after['matched_before'] is True, 'complete 57-input frozen before/after record')
    need(len(built['inputs']) == 37 and set(built['inputs']).issubset(before['files']),
         '37 original producer inputs are contained in the 57-file source/producer closure')
    for spelling, row in before['files'].items():
        path = Path(spelling)
        raw = read(path, row['sha256'])
        s = path.lstat()
        observed = [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]
        need(len(raw) == row['bytes'] and stat.S_IMODE(s.st_mode) == row['mode']
             and observed == row['physical'], 'all 57 current full bytes and physical identities match frozen observations')
    old_limits = json.loads(read(DIRECT / 'native-first/build.json',
        'a661181f1b2ca7a8700e4b4997e997d9ad25e34275b348c480fa18929cb4af38'))['limits']
    need(built['limits'] == old_limits and len(old_limits) == 14, 'all 14 original native limits are unchanged')
    resource = json.loads(copy(BASIS / 'build-resource-v2.json', HERE / 'reference/build-resource-v2.json',
        '13725b9d58723c3a3f972c1a165240b633f28e64f4c4015962c04b82b5c8745c'))
    need(resource['status'] == 'PASS_SOURCE_BUILD_RESOURCE_BINDING_ONLY'
         and resource['source_sha256'] == SOURCE and resource['native_sha256'] == IMAGE
         and resource['manifest_sha256'] == MANIFEST and resource['limits'] == old_limits,
         'complete observed source/build/resource identity, no qualification transfer')
    for spelling, row in built['inputs'].items():
        need(len(read(Path(spelling), row['sha256'])) == row['bytes'], 'all original producer input bytes')
    need(read(cold / 'manifest.json', MANIFEST) == old_raw, 'old producer manifest copy')
    native = read(cold / 'heptatorch', IMAGE)
    need(len(native) == built['native_bytes'] == 13819904, 'actual native byte count')
    commitments = []
    for entry, unit in zip(manifest['units'], built['units'], strict=True):
        need(entry['name'] == unit['name'] and entry['sha256'] == unit['source_sha256'], 'exact ordered units')
        obj = read(cold / (unit['name'] + '.o'), unit['object_sha256'])
        need(len(obj) == unit['object_bytes'], 'complete object length')
        if 'expected_object_sha256' in entry:
            need(entry['expected_object_sha256'] == sha(obj), 'existing expected object preserved')
        else:
            need(unit['name'] in missing and sha(obj) == unit['object_sha256'],
                 'new object commitment is the complete actual producer object')
            entry['expected_object_sha256'] = sha(obj)
        commitments.append(dict(name=unit['name'], bytes=len(obj), sha256=sha(obj)))
    manifest['expected_native_sha256'] = IMAGE
    new_raw = encoded(manifest)
    inverse = json.loads(new_raw)
    del inverse['expected_native_sha256']
    for name in missing:
        del next(u for u in inverse['units'] if u['name'] == name)['expected_object_sha256']
    need(encoded(inverse) == old_raw, 'five added fields invert to the entire original manifest')
    candidate = HERE / 'candidate'
    target_source = candidate / 'tools/current_runtime/source'
    copy(old_source / 'runtime.hepta', target_source / 'runtime.hepta', SOURCE)
    for entry in manifest['units']:
        rel = Path(entry['path'])
        need(not rel.is_absolute() and '..' not in rel.parts, 'contained unit source')
        copy(old_source / rel, target_source / rel, entry['sha256'])
    put(target_source / 'manifest.json', new_raw, 0o600)
    copy(BASIS / 'candidate-v4/tools/current_runtime/build.py', candidate / 'tools/current_runtime/build.py', BUILDER)
    copy(BASIS / 'candidate-v4/tools/stack_budget/inspect_stack.py', candidate / 'tools/stack_budget/inspect_stack.py', INSPECTOR)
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
    tool_basis = cold / 'toolchain'
    for name, digest in [('stack-module-compiler', COMPILER), ('stack-linker-session', LINKER)]:
        copy(tool_basis / name, HERE / 'toolchain' / name, digest)
    copy(DIRECT / 'execute_command.py', HERE / 'execute_command.py', SUPERVISOR)
    put(HERE / 'manifest-inverse.json', encoded(dict(
        schema='heptatorch.source33.pinned-manifest-inverse.v1', status='PASS_FIVE_ADDED_PINS_FULL_INVERSE',
        before=dict(bytes=len(old_raw), sha256=sha(old_raw)), after=dict(bytes=len(new_raw), sha256=sha(new_raw)),
        added_fields=['expected_native_sha256'] + ['units[' + name + '].expected_object_sha256' for name in missing],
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
    put(HERE / 'space-budget.json', encoded(dict(
        schema='heptatorch.mean-source33-pair.space-budget.v1',
        measured_existing66_product_bytes=72466565,
        maximum_planned_bytes_per_new_cold=80000000,
        new_prepared_inputs_budget=26000000,
        source_proof_later_budget=80000000,
        later_archive_and_sdk_budget=105000000,
        conservative_total_this_lane_budget=360000000,
        compatibility_pack_remaining_upper_bound=90000000,
        root_review_remaining_upper_bound=60000000,
        minimum_shared_free_reserve=100000000,
        first_cold_start_floor=410000000, second_cold_start_floor=330000000,
        later_phases_require_new_space_check=True,
        output_directories_created_only_once=True,
        current_free=shutil.disk_usage(HERE).free))))

    for spelling, raw in list(CACHE.items()):
        need(read(Path(spelling), sha(raw)) == raw, 'all original physical inputs remain unchanged')
    report = dict(schema='heptatorch.source33.pinned-pair-input-preparation.v1',
                  status='PASS_PINNED_INPUT_PREPARATION_ONLY', source_sha256=SOURCE, expected_native_sha256=IMAGE,
                  expected_native_bytes=len(native), functions=3748, units=31, cold_builds_required=2,
                  expected_tool_processes=64, complete_product_pairs_required=66,
                  original_frozen_input_files=57, original_direct_producer_inputs=37,
                  all57_original_frozen_identities_unchanged=True, all14_original_limits_unchanged=True,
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
