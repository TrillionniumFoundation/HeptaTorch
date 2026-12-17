#!/usr/bin/env python3
"""Publish exact2696 HIA, ELF, paired-cold proof and all preserved predecessor failures."""
import argparse
import base64
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import stat
import time

HERE = Path(__file__).resolve().parent
ROOT = Path('/data/heptatorch-26f138-clone-view-release2696-candidate01')
NATIVE = Path('/data/heptatorch-26f138-clone-view-release2696-native-v1')
OLD_NATIVE = Path('/data/heptatorch-26f138-clone-view-base2692-native-v2')
SOURCE_SHA = '2d4c1bc3e5625eceef39f07e37349c5d2cb8ecc1934be05de29ba33e0e32377a'
ELF_SHA = '3091037b375bf81ec65bf96112b720bcac6f6fae0ee52a612e7621ccad86afd0'


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), 'whole ordinary original source or artifact')
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         'stable complete original byte stream')
    return raw


def save(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    readproof = NATIVE / 'mixed40-v1/build-before.json'
    print(json.dumps(dict(stage='awaiting-complete-independent2696-build-reader', path=str(readproof))), flush=True)
    while True:
        terminal = NATIVE / 'mixed40-v1.terminal.json'
        if readproof.is_file():
            try:
                proof = json.loads(whole(readproof))
            except (json.JSONDecodeError, ValueError):
                if terminal.exists():
                    raise
            else:
                break
        need(not terminal.exists(), 'full native gate exited before completing its independent build reader')
        time.sleep(2)
    need(proof['source_sha256'] == SOURCE_SHA and proof['native_sha256'] == ELF_SHA
         and proof['source_inverse_regenerated']
         and proof['counts'] == dict(native_products=332, native_processes=108, coordinator_processes=4),
         'complete independent source replay and every actual53-unit166-product paired cold build')
    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    publication = []
    prefix = 'reports/native_clone_view_release2696_source_v1/'

    def add(path, target):
        path = Path(path)
        publication.append(dict(local_path=str(path), path=target, **pin(whole(path))))

    for relative in ('tools/current_runtime/clone_view_release_v1', 'tests/clone_view_release_build_v1'):
        for path in sorted((ROOT / 'source' / relative).iterdir()):
            need(path.is_file(), 'no undeclared source entry')
            add(path, path.relative_to(ROOT / 'source').as_posix())
    for path in sorted((NATIVE / 'source/tests/clone_view_release_native_v1').iterdir()):
        need(path.is_file(), 'complete exact numerical producer files')
        add(path, 'tests/clone_view_release_native_v1/' + path.name)
    chain = Path('/data/heptatorch-26f138-clone2696-chain168-native-v1/source/tests/clone_chain_native_v1')
    for path in sorted(chain.iterdir()):
        need(path.is_file(), 'whole unchanged original chain168 engine and observer with exact image adapter')
        add(path, 'tests/clone2696_chain168_native_v1/' + path.name)
    direct = Path('/data/heptatorch-26f138-clone720-clonerelease2696-v1/source/tests/rankn_clone_retain_grad_common_v1')
    for path in sorted(direct.rglob('*')):
        if path.is_file():
            add(path, 'tests/clone2696_direct720_native_v1/' + path.relative_to(direct).as_posix())
    for path in sorted(HERE.iterdir()):
        need(path.is_file(), 'complete publication producer files')
        add(path, prefix + 'publication-producer/' + path.name)
    add(readproof, prefix + 'complete-build-reader-original.json')
    for relative, name in (
        ('paired-v1/report.json', 'paired-build-original.json'),
        ('paired-v1/composed/source-admission.json', 'source-admission-original.json'),
        ('paired-v1.terminal.json', 'paired-build-supervisor-original.json'),
        ('paired-v1.stdout', 'paired-build-stdout.bin'), ('paired-v1.stderr', 'paired-build-stderr.bin')):
        add(ROOT / relative, prefix + name)
    top = json.loads(whole(ROOT / 'paired-v1/report.json'))
    need(top['status'] == 'PASS_CLONE_VIEW_RELEASE_PAIRED_COLD_BUILD_ONLY' and top['functions'] == 2696
         and top['source']['sha256'] == SOURCE_SHA and top['native_sha256'] == ELF_SHA
         and top['complete_products_identical'] and top['paired_artifacts'] == 166,
         'exact source and paired-cold output result')
    artifacts = {}
    for role, path, expected in (
        ('aggregate-source', ROOT / 'paired-v1/native-first/runtime.hepta', SOURCE_SHA),
        ('native-elf', ROOT / 'paired-v1/native-first/heptatorch', ELF_SHA)):
        raw = whole(path)
        need(pin(raw)['sha256'] == expected, 'every original HIA or ELF completely pinned')
        compressed = lzma.compress(raw, preset=6)
        encoded = base64.b64encode(compressed)
        name = role + '.xz.base64'
        target = output / name
        target.write_bytes(encoded)
        decoder = lzma.LZMADecompressor()
        restored = decoder.decompress(base64.b64decode(whole(target), validate=True))
        need(decoder.eof and not decoder.unused_data and restored == raw and whole(path) == raw,
             'complete independent XZ/base64 restoration to original current bytes')
        artifacts[role] = dict(original_path=str(path), original=pin(raw), xz=pin(compressed),
                              base64=pin(encoded), file=name, complete_original_bytes_restored=True)
        add(target, prefix + name)
    save(output / 'byte-artifacts.json', artifacts)
    add(output / 'byte-artifacts.json', prefix + 'byte-artifacts.json')
    old = json.loads(whole(OLD_NATIVE / 'mixed40-v1/report.json'))
    need(old['image'] == 'clonebase2692' and old['kind'] == 'mixed40'
         and old['status'] == 'OPEN_COMPLETE_NATIVE_CLONE_CHAIN_DIFFERENTIAL'
         and old['counts']['cases_attempted'] == old['counts']['capture_failures'] == 40,
         'all forty original old2692-image native failures remain intact')
    for relative in ('mixed40-v1/report.json', 'mixed40-v1.terminal.json', 'mixed40-v1.stdout', 'mixed40-v1.stderr'):
        add(OLD_NATIVE / relative, prefix + 'failed2692-native/' + relative)
    diagnostic = Path('/data/heptatorch-26f138-clone-view-release2696-diagnostic-v1')
    diagnostic_report = json.loads(whole(diagnostic / 'diagnostic8-v1/report.json'))
    need(diagnostic_report['status'] == 'DIAGNOSTIC_COMPLETE_EIGHT_ACTUAL_AGREEMENTS'
         and not diagnostic_report['failures'] and len(diagnostic_report['results']) == 8
         and all(not row['actual_differences'] and row['all_owners_reclaimed'] for row in diagnostic_report['results']),
         'all eight actual normal-call diagnostic agreements preserve their complete original evidence')
    for relative in ('source/probe.py', 'diagnostic8-v1/report.json', 'diagnostic8-v1.stdout',
                     'diagnostic8-v1.stderr', 'diagnostic8-v1.terminal.json'):
        add(diagnostic / relative, prefix + 'diagnostic8-normal/' + relative)
    scope = dict(schema='heptatorch.clone2696.source-build-publication-scope.v1',
        source_sha256=SOURCE_SHA, native_sha256=ELF_SHA, parent_functions=2670, functions=2696,
        changed_parent_functions=13, unchanged_parent_functions=2657, complete_parent_aliases=13,
        added_native_helpers=13, whole_source_inverse=True, complete_readonly_structure_closure=True,
        complete_native_call_graph_acyclic=True, exact_base_graph_storage_version_census=True,
        paired_actual_units_each=53, paired_actual_products_each=166, all_paired_products_byte_identical=True,
        full_independent_build_reader_included=True, native_numerical_qualification_pending=True,
        actual_native_diagnostic_cases_passed=8, actual_native_diagnostic_cases_failed=0,
        full_normal_release_and_owner_reclamation_in_diagnostic=True,
        complete_diagnostic_owner_cas_archived_here=False,
        private_base_generation_pointer_and_full_clone_validation_preserved=True,
        runtime_numerical_qualified=False, previous_runtime_qualification_transferred=False,
        original2692_mixed40_failures_preserved=True,
        previous2692_source_and_failures_map="d76fec798c2ba317357a651d021cf507b2220451",
        complete_source_and_elf_bytes_archived=True, original2692_raw_owner_cas_archived_here=False,
        new_memory_fault_tests_started=False,
        mixed40_chain168_direct720_normal_regression_pending=True,
        full_pytorch_rewrite_complete=False, refs_changed=False)
    save(output / 'publication-scope.json', scope)
    add(output / 'publication-scope.json', prefix + 'publication-scope.json')
    config = dict(output=str(output / 'git-publication'), files=publication)
    save(output / 'upload-plan.json', config)
    print(json.dumps(dict(stage='all-source-cold-reader-and-original-failures-prepared', files=len(publication), scope=scope)), flush=True)
    spec = importlib.util.spec_from_file_location('immutable_original_upload', HERE / 'upload.py')
    uploader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(uploader)
    uploader.upload(config)


if __name__ == '__main__':
    main()
