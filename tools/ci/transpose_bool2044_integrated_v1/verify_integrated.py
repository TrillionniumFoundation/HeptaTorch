#!/usr/bin/env python3
"""Verify one Bool2044 image, its complete derived gates, and all three finite results."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
EXPECTED = (8559, 'e8f87c0b05ba31f484091b489540fb42016fe4c4a6caf1129a1d5982f4c66cdf')
SOURCE = '7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a'
ELF = '061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14'
ELF_BYTES = 7864320
ARTIFACT_READER = ('tools/current_runtime/combined_transpose_autograd2044_v1/artifacts37.py',
    3967, '60325fbd36b940f922c4e349aa0fd815c8561ab747936780910cca69f279728b')

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def signature(row):
    return [row.st_dev, row.st_ino, row.st_size, row.st_mode,
            row.st_mtime_ns, row.st_ctime_ns, row.st_nlink, row.st_uid, row.st_gid]

def read(path, expected=None, ledger=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         ('ordinary complete input', str(path)))
    need(0 <= before.st_size <= 64 << 20, ('bounded complete input', str(path)))
    with path.open('rb') as stream:
        need(signature(os.fstat(stream.fileno())) == signature(before), 'same input descriptor')
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and stream.read(1) == b'', 'complete EOF')
        need(signature(os.fstat(stream.fileno())) == signature(before), 'stable descriptor')
    need(signature(path.lstat()) == signature(before), 'stable input path')
    identity = pin(raw)
    if expected is not None:
        need(identity == {key: expected[key] for key in ('bytes', 'sha256')},
             ('complete expected input', str(path)))
    if ledger is not None:
        value = dict(**identity, physical_metadata=signature(before))
        if str(path) in ledger:
            need(ledger[str(path)] == value, ('input identity unchanged', str(path)))
        ledger[str(path)] = value
    return raw

def dump(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(read(path) == raw, ('complete new report', str(path)))

def bind(root, repository, expected, ledger):
    for name, wanted in expected['files'].items():
        group, relative = name.split('/', 1)
        base = root / 'transpose-entry' if group == 'transpose72' else root / 'entries' / group
        read(base / relative, wanted, ledger)
    for group, base, extra in (
        ('typed', root / 'entries/typed', set()),
        ('reference4', root / 'entries/reference4', set()),
        ('transpose72', root / 'transpose-entry', {'derivation.json'})):
        names = {name.split('/', 1)[1] for name in expected['files'] if name.startswith(group + '/')}
        actual = set()
        for path in base.rglob('*'):
            row = path.lstat()
            if stat.S_ISDIR(row.st_mode):
                continue
            need(stat.S_ISREG(row.st_mode) and row.st_nlink == 1, ('ordinary derived member', str(path)))
            actual.add(path.relative_to(base).as_posix())
        need(actual == names | extra, ('entire exact derived source population', group))
    typed = json.loads(read(root / 'entries/derivation.json', ledger=ledger))
    need(typed['status'] == 'PASS_SOURCE_BINDING_ONLY'
         and typed['source'] == expected['source'] and typed['actual_ELF'] == expected['actual_ELF']
         and typed['numeric_predicates_unchanged'] and typed['original17_fields_unchanged']
         and not typed['native_executed'] and not typed['Torch_executed'],
         'complete actual typed source-only derivation')
    need(typed['output_files'] == {name: wanted for name, wanted in expected['files'].items()
                                  if not name.startswith('transpose72/')},
         'all twenty-four typed/reference output pins')
    changes = typed['changed_files']
    need(len(changes) == 5 and sum(len(row['edits']) for row in changes) == 14,
         'only declared fourteen typed source/ELF bindings')
    for row in changes:
        before, after = row['before']['text'], row['after']['text']
        current = before
        for edit in row['edits']:
            need(current.count(edit['before']) == 1, 'unique complete binding edit')
            current = current.replace(edit['before'], edit['after'], 1)
        need(current == after, 'whole forward source binding')
        for edit in reversed(row['edits']):
            need(current.count(edit['after']) == 1, 'unique complete inverse binding')
            current = current.replace(edit['after'], edit['before'], 1)
        need(current == before and read(root / 'entries' / row['group'] / row['path']) == after.encode(),
             'whole before/after inverse and actual bound source')
    transpose = json.loads(read(root / 'transpose-entry/derivation.json', ledger=ledger))
    need(transpose['status'] == 'FROZEN_SOURCE_ONLY' and transpose['binary_sha256'] == ELF
         and transpose['binary_bytes'] == ELF_BYTES and transpose['source_sha256'] == SOURCE
         and transpose['outputs'] == {name.split('/', 1)[1]: wanted
             for name, wanted in expected['files'].items() if name.startswith('transpose72/')}
         and transpose['original_plan_preserved'] and not transpose['observations_normalized']
         and not transpose['native_executed'] and not transpose['upstream_reference_reexecuted'],
         'all eleven transpose sources and three actual ELF bindings')
    original_inputs = json.loads(read(root / 'source-inputs.json', ledger=ledger))
    for name, wanted in original_inputs.items():
        read(repository / name, wanted, ledger)
    path, size, digest = ARTIFACT_READER
    raw = read(repository / path, dict(bytes=size, sha256=digest), ledger)
    reader = types.ModuleType('bool2044_original_complete117_binding')
    reader.__file__ = str(repository / path)
    exec(compile(raw, reader.__file__, 'exec', dont_inherit=True, optimize=0), reader.__dict__)
    current = reader.bind(root / 'cold/native', 2044, 'combined2044_v1', repository)
    original = json.loads(read(root / 'cold/report.json', ledger=ledger))
    need(original['status'] == 'PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY'
         and original['source_sha256'] == SOURCE and original['source_bytes'] == 6413558
         and {key: original['actual_native'][key] for key in ('bytes', 'sha256')} == dict(bytes=ELF_BYTES, sha256=ELF)
         and original['actual_native']['mode'] == 0o500 and original['actual_native']['physical'][-1] == 1
         and original['units'] == 37 and original['compile_link_processes'] == 38,
         'new exact cold source and actual image')
    need(current['artifacts'] == original['full_native_binding']['all117_artifacts']['artifacts']
         and len(current['artifacts']) == 117 and current['native_sha256'] == ELF
         and current['artifacts']['heptatorch']['bytes'] == ELF_BYTES,
         'all original117 artifacts and same actual executable')
    for name, wanted in current['artifacts'].items():
        read(root / 'cold/native' / name, wanted, ledger)
    read(root / 'cold/native/build.json', current['build_report'], ledger)
    read(root / 'cold/native/manifest.json', current['manifest'], ledger)
    return dict(files=len(expected['files']), cold_artifacts=117, binding=current,
                source_sha256=SOURCE, native_sha256=ELF, native_bytes=ELF_BYTES)

def results(root, ledger):
    def record(name):
        return json.loads(read(root / name, ledger=ledger))
    n72 = record('native72/report.json')
    c72 = record('comparison72.json')
    n4 = record('native4/report.json')
    c4 = record('comparison4/report.json')
    n12 = record('native12/report.json')
    p12 = record('replay12/report.json')
    need(n72['status'] == 'PASS_NATIVE_INTEGER_MODEL_AND_OWNER_ONLY'
         and n72['source_sha256'] == SOURCE and n72['binary_sha256'] == ELF
         and n72['cases'] == 72 and n72['lifecycle_instances'] == 144
         and n72['children'] == 145 and n72['successful_copy_calls'] == 144
         and n72['late_copy_transaction_rollbacks'] == 144 and n72['real_stale_handle_refusals'] == 144
         and n72['complete17_snapshots'] == 9936
         and len(n72['protocol']['refusals']) == 16 and n72['protocol']['real_AD_fixtures'] == 2,
         'complete original72, both releases, all protocol and Owner controls')
    need(c72['status'] == 'PASS_COMPLETE_OBSERVATION_EQUALITY'
         and c72['source_sha256'] == SOURCE and c72['native_sha256'] == ELF
         and c72['cases'] == 72 and c72['lifetime_instances'] == 144
         and c72['snapshot_fields'] == 17 and c72['compared_fields'] == 168912
         and c72['differences'] == [] and len(c72['comparisons']) == 144
         and all(row['equality'] for row in c72['comparisons']),
         'strict whole transpose equality, including all original480 Bool differences')
    need(n4['status'] == 'PASS_FINITE_NATIVE' and n4['source_sha256'] == SOURCE
         and n4['native_sha256'] == ELF and len(n4['cases']) == 4
         and n4['total_frames'] == 118 and n4['total_owners'] == 384
         and sum(len(row['snapshots']) for row in n4['cases']) == 106,
         'all four original complete native lifetimes')
    need(c4['status'] == 'PASS_INDEPENDENT_TORCH_COMPARISON' and c4['differences'] == []
         and c4['counts'] == c4['expected_counts']
         == dict(cases=4, successful_reference_cases=4, compared_checkpoints=98,
                 compared_snapshots=466, compared_fields=7922, shape_refusal_controls=4)
         and c4['native_record_proof']['full_record_replay'] is True
         and c4['native_record_proof']['native_sha256'] == ELF
         and c4['all_input_bodies_and_metadata_rechecked'] is True,
         'same image original4 full replay and all17-field independent comparison')
    wanted12 = dict(cases=12, frames=168, owners=588, checkpoints=168, snapshots=564, fields=9588)
    need(n12['status'] == 'PASS_BOUNDARY12_NATIVE_AND_REFERENCE'
         and n12['counts'] == wanted12 and n12['differences'] == 0
         and n12['source_sha256'] == SOURCE and n12['native_sha256'] == ELF
         and n12['native_bytes'] == ELF_BYTES and n12['all_complete_inputs_rechecked'] is True,
         'same image all12 layout/empty-view cases and exact actual official observations')
    need(p12['status'] == 'PASS_COMPLETE_BOUNDARY12_REPLAY_AND_REFERENCE'
         and p12['counts'] == wanted12 and p12['source_sha256'] == SOURCE
         and p12['native_sha256'] == ELF and p12['all_frames_Owners_eight_tables_and_results_replayed']
         and p12['all17_fields_compared_without_Version_or_stride_normalization']
         and p12['all_input_bodies_and_physical_metadata_rechecked'],
         'complete independent12 record replay without new native or Torch execution')
    return dict(status='PASS_SAME_BOOL2044_IMAGE_144_PLUS4_PLUS12',
        source_sha256=SOURCE, native_sha256=ELF, native_bytes=ELF_BYTES,
        transpose=dict(cases=72, lifetimes=144, native_children=145, snapshots=9936,
                       fields=168912, protocol_refusals=16, differences=0),
        original4=dict(cases=4, frames=118, owners=384, physical_snapshots=106,
                       common_checkpoints=98, common_snapshots=466, fields=7922, differences=0),
        separate12=wanted12, separate12_differences=0,
        all_three_native_gates_share_exact_source_and_ELF=True,
        original_failures_preserved=True, no_native_or_Torch_executed_by_this_verifier=True,
        complete_autograd_or_full_PyTorch_claimed=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--phase', choices=('bound', 'after', 'results'), required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated complete read-only verification')
    root = args.root.resolve(strict=True)
    repository = args.repository.resolve(strict=True)
    ledger = {}
    raw = read(HERE / 'expected-derived.json', dict(bytes=EXPECTED[0], sha256=EXPECTED[1]), ledger)
    expected = json.loads(raw)
    need(expected['source'] == dict(bytes=6413558, sha256=SOURCE)
         and expected['actual_ELF'] == dict(bytes=ELF_BYTES, sha256=ELF)
         and len(expected['files']) == 35, 'complete frozen actual source/ELF and derived35 manifest')
    if args.phase == 'bound':
        result = bind(root, repository, expected, ledger)
        result.update(status='PASS_BEFORE_ALL_NATIVE_SOURCE_AND117_BINDING', inputs=ledger)
        dump(root / 'bound-entries.json', result)
    elif args.phase == 'after':
        initial = json.loads(read(root / 'bound-entries.json'))
        result = bind(root, repository, expected, ledger)
        need(result['binding'] == initial['binding'] and ledger == initial['inputs'],
             'all complete original and derived sources retain exact bytes and physical metadata')
        result.update(status='PASS_AFTER_ALL_NATIVE_SOURCE_AND117_BINDING', inputs=ledger)
        dump(root / 'after-all-inputs.json', result)
    else:
        after = json.loads(read(root / 'after-all-inputs.json', ledger=ledger))
        need(after['status'] == 'PASS_AFTER_ALL_NATIVE_SOURCE_AND117_BINDING'
             and after['source_sha256'] == SOURCE and after['native_sha256'] == ELF,
             'complete post-execution source/cold evidence exists')
        result = results(root, ledger)
        for name, row in list(ledger.items()):
            read(Path(name), row, ledger)
        result['complete_result_inputs'] = ledger
        dump(root / 'integrated-result.json', result)
    print(json.dumps({key: value for key, value in result.items() if key not in
                      ('inputs', 'binding', 'complete_result_inputs')}, sort_keys=True), flush=True)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
