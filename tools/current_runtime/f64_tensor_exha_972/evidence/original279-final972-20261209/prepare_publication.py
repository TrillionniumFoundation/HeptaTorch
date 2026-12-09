#!/usr/bin/env python3
"""Collect full selected original279 records, preserve failures, serialize once."""
import base64
import hashlib
import json
import lzma
from pathlib import Path
import stat
import sys
import tarfile

B = Path('/home/qq/heptatorch-cbbf7222-20261208')
R = B / 'development'
H = R / 'tools/current_runtime/f64_tensor_exha_972'
ORIGINAL = B / 'f64-final972-original279-v1'
INDEPENDENT = B / 'f64-final972-original279-record-review-v1'
# Two independent final972 build paths are explicit below.
Q = B / 'f64-final972-original279-publication-v1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def gsha(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def stable(path):
    path = Path(path).absolute()
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and not path.is_symlink() and path.resolve() == path
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    assert fields(before) == fields(after)
    return raw, stat.S_IMODE(after.st_mode)


def put(name, raw):
    path = Q / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(0o444)
    return path


def header(name, size, mode):
    info = tarfile.TarInfo(name)
    info.type = tarfile.REGTYPE
    info.size, info.mode, info.uid, info.gid, info.mtime = size, mode, 0, 0, 0
    info.uname = info.gname = ''
    return info.tobuf(format=tarfile.USTAR_FORMAT, encoding='ascii', errors='strict')


def main():
    payload = json.loads(sys.stdin.read())
    Q.mkdir(exist_ok=False)
    (Q / 'parts').mkdir()
    for name in ('component-README.md', 'read_selected_archive.template.py', 'prepare_publication.py'):
        put(name, base64.b64decode(payload['sources'][name], validate=True))
    records = {}
    for name, item in payload['processes'].items():
        terminal, read = item['terminal'], item['read']
        assert terminal['output_complete'] and terminal['output_durable']
        assert terminal['state'] in ('succeeded', 'failed')
        put('management/' + name + '-terminal.json', encoded(terminal))
        for channel in ('stdout', 'stderr'):
            raw = read[channel]['text'].encode()
            assert read[channel]['eof'] and len(raw) == terminal['log_bytes'][channel]['seen'] == terminal['log_bytes'][channel]['stored']
            put('management/' + name + '.' + channel, raw)
    for name, source in payload['historical_drivers'].items():
        put('management/' + name, source.encode())
    history_scope = dict(
        original_local_generator=dict(status='FAILED_LOCAL_INVERSE_PRECHECK',
            numerical_or_native_execution=False, complete_failed_generator_preserved=True),
        source_preflight_v1=dict(job='1a2591a5f6a-e37d-2052a', status='PASS_SOURCE_AND_TWO_COLD_ONLY',
            ci_freeze_exercised=False, numerical_execution=False),
        path_interface_fix=dict(job='1a2591dff6e-e37d-20593', status='SOURCE_ONLY_INTERFACE_CORRECTION',
            reason='Project returned string keys while the inherited CI freeze sorted Path keys; explicit Path-key successor and whole-source inverse retained.',
            previous_complete11_sources_preserved=True, original_draft_numerical_CI_attempted=False),
        source_preflight_v2=dict(job='1a2591ecfd4-e37d-205a8',status='PASS_SOURCE_AND_ACTUAL_TWO_COLD_BUILDS_ONLY',
            ci_freeze_and_recheck_exercised=True,actual_frozen_inputs=768,numerical_execution=False),
        actual972_CI=dict(job='1a259221b05-e37d-20602',status='SCOPED_PASS',
            complete_original279_reexecuted_on_actual972=True,complete_original_physical_replay_executed=True),
        independent_record_review=dict(job='1a2593abf0c-e37d-209e4',status='PASS_ACTUAL972_CI_AND_COMPLETE_REPLAY_RECORDS',
            additional_physical_predicate_replay=False,numerical_execution=False),
        previous967_qualification_transferred=False,exact_Torch_gate='PASS',independent_RNE_gate='FAIL',rne_deviations=10260)
    put('management/history-scope.json', encoded(history_scope))
    selected = []
    paths = set()
    def add(name, path, public_path=None):
        assert name not in paths and not name.startswith('/') and '..' not in Path(name).parts
        paths.add(name)
        raw, mode = stable(path)
        row = dict(path=name, source_path=str(Path(path).absolute()), source_mode=mode,
                   bytes=len(raw), sha256=sha(raw), git_blob_sha=gsha(raw))
        if public_path is not None:
            row['public_path'] = public_path
        selected.append((row, raw))
    component = sorted(p for p in H.iterdir() if p.is_file() and p.suffix in ('.py', '.json'))
    assert len(component) == 11, 'complete actual frozen component source/proof census'
    for path in component:
        add('component/' + path.name, path, str(path.relative_to(R)))
    add('component/README.md', Q / 'component-README.md', str(H.relative_to(R) / 'README.md'))
    for path in sorted(ORIGINAL.iterdir()):
        if path.is_file():
            add('actual-run/' + path.name, path)
    for directory in ('execution', 'reader-execution'):
        for path in sorted((ORIGINAL / directory).iterdir()):
            if path.is_file() and path.name != 'supervisor-python.bin':
                add('actual-run/' + str(path.relative_to(ORIGINAL)), path)
    qualification = ORIGINAL / 'qualification'
    for path in sorted(qualification.iterdir()):
        if path.is_file():
            add('actual-run/qualification/' + path.name, path)
    for directory in ('oracle', 'profile'):
        for path in sorted((qualification / directory).rglob('*')):
            if path.is_file():
                add('actual-run/qualification/' + str(path.relative_to(qualification)), path)
    observation = qualification / 'observation'
    for path in sorted(observation.rglob('*')):
        if path.is_file() and (path.suffix in ('.json', '.maps') or path.name.startswith('torch-import.')):
            add('actual-run/qualification/' + str(path.relative_to(qualification)), path)
    ref_inputs = observation / 'pytorch76/reference-inputs'
    for path in sorted(ref_inputs.iterdir()):
        name = 'actual-run/qualification/' + str(path.relative_to(qualification))
        if path.is_file() and path.suffix != '.bin' and name not in paths:
            add(name, path)
    for directory in ('native', 'parent', 'resource'):
        for path in sorted((qualification / directory).rglob('*.json')):
            add('actual-run/qualification/' + str(path.relative_to(qualification)), path)
    root = ORIGINAL / 'physical-readback'
    for name in ('readback.json', 'replayed-qualifier.py', 'source-derivation.json',
                 'replayed-qualification/result.json',
                 'replayed-qualification/observation/readback-state.json'):
        add('actual-run/physical-readback/' + name, root / name)
    for path in sorted(INDEPENDENT.iterdir()):
        if path.is_file():
            add('independent-review/' + path.name, path)
    add('independent-review/actual-driver.py', B / 'f64-final972-review-actual-records-v1.py')
    for directory,label in ((B / 'canonical972-integrated-build-v1/native','first'),
                            (B / 'canonical972-second-cold-build-v1/native','second')):
        for name in ('build.json','manifest.json','runtime.hepta'):
            add('actual-builds/' + label + '/' + name, directory / name)
    add('actual-builds/two-cold-admission.json', B / 'canonical972-two-cold-admission-v1/report.json')
    add('actual-builds/second-cold-terminal.json', B / 'canonical972-second-cold-build-v1/terminal-status.json')
    for name in ('runtime.hepta', 'build.json'):
        add('original-parent933/' + name, B / 'native933-full32-preflight-v1/candidate/native' / name)
    for dirname in ('f64-final972-source-preparation-v1','f64-final972-source-path-interface-fix-v1',
                    'f64-final972-source-preflight-v1','f64-final972-source-preflight-v2'):
        for path in sorted((B / dirname).rglob('*')):
            relative=path.relative_to(B/dirname)
            if path.is_file() and 'inputs' not in relative.parts:
                add('history/' + dirname + '/' + str(relative),path)
    for path in sorted(B.glob('f64-final972-source-preflight-driver-*.py')):
        add('history/actual-drivers/' + path.name,path)
    for directory in ('canonical972_integration','canonical972_admission'):
        folder=R/'tools/current_runtime'/directory
        for path in sorted(folder.iterdir()):
            if path.is_file() and path.suffix in ('.py','.json'):
                add('actual-source-ancestry/' + directory + '/' + path.name,path)
    path=R/'tools/current_runtime/canonical972_integration/validation/verify_two_cold.py'
    add('actual-source-ancestry/canonical972_integration/validation/verify_two_cold.py',path)
    for path in sorted((R/'tools/current_runtime/f64_tensor_exha_current').iterdir()):
        if path.is_file() and path.suffix in ('.py','.json'):
            add('previous967-source-only/' + path.name,path)
    runtime = R / 'tools/current_runtime'
    for dirname in ('f64_sqrt_exha_amd', 'f64_sqrt'):
        for path in sorted((runtime / dirname).iterdir()):
            if path.is_file() and path.suffix in ('.py', '.json', '.c', '.h', '.bin', '.hepta'):
                add('original-reference-source/' + str(path.relative_to(R)), path)
    for name in ('readback.py', 'profile_admission.py', 'profile_guard.py', 'measured-profile-contract.json'):
        path = runtime / 'f64_packet_exha_amd' / name
        add('original-reference-source/' + str(path.relative_to(R)), path)
    for relative in ('tests/pinned_reference_custody.py', 'tests/f64_sqrt_integer.py', 'tests/pytorch_oracle.py',
                     'tests/half_logical/native.py', 'tests/integer_tensor_review/wire/protocol.py',
                     'tests/integer_tensor_review/wire/owner_client.py',
                     'compatibility/pytorch-official-wheel-members.json', 'compatibility/pytorch-oracle-lock.json',
                     'compatibility/upstream-lock.json', 'compatibility/pytorch-reference-requirements.txt',
                     'build/pytorch-install.json', 'build/pytorch-reference-support-install.json'):
        add('original-reference-source/' + relative, R / relative)
    for path in sorted((Q / 'management').iterdir()):
        add('management/' + path.name, path)
    source_manifest = json.loads((ORIGINAL / 'input-manifest.json').read_bytes())['files']
    for row, raw in selected:
        if row['source_path'] in source_manifest:
            frozen = source_manifest[row['source_path']]
            assert row['bytes'] == frozen['bytes'] and row['sha256'] == frozen['sha256'] and row['source_mode'] == frozen['mode']
    capture = json.loads((observation / 'manifest.json').read_bytes())
    assert len(capture['files']) == 2818 and sum(row['bytes'] for row in capture['files']) == 139789903
    for row, raw in selected:
        if row['path'] == 'actual-run/qualification/result.json':
            assert sha(raw) == 'b3fa64d39ab5fff97d5b1dce08a8520c9d23c7cf7d3c92bd996d24d3ca84c0af'
        if row['path'] == 'actual-run/ci.json':
            assert sha(raw) == 'f611e29d78e2949a0c3b866192487ff45eb4ed0ba7a3c45b99cb97d57fdcb002'
    selection = dict(schema='heptatorch.f64-final972-279.complete-selected-entities.v1',
                     entries=[row for row, raw in selected], selected_files=len(selected),
                     selected_bytes=sum(len(raw) for row, raw in selected),
                     actual_run_directory=str(ORIGINAL), independent_review_directory=str(INDEPENDENT),
                     recorded_native_functions=972, recorded_native_objects=21,
                     recorded_case_count=279, recorded_elements=620524, recorded_protocol_frames=8684,
                     recorded_native_exact_torch_qualification='PASS', recorded_native_rne_qualification='FAIL',
                     recorded_rne_deviations=10260, complete_capture_included=False,
                     captured_manifest_files=2818, captured_manifest_bytes=139789903,
                     complete_input_snapshot_set_included=False, frozen_input_records=768,
                     complete_wheel_included=False, official_wheel_bytes=209530490,
                     retained_installed_wheel_files=12567, retained_installed_wheel_bytes=751277549,
                     main_native_ELF_and_object_bodies_included=False,
                     retained_history_scope=history_scope, numerical_qualification_reexecuted_by_packager=False)
    selection_raw = encoded(selection)
    put('selection.json', selection_raw)
    template = (Q / 'read_selected_archive.template.py').read_text()
    substitutions = {"SELECTION_SHA256 = '__SELECTION_SHA256__'": 'SELECTION_SHA256 = ' + repr(sha(selection_raw)),
                     "SELECTION_BYTES = '__SELECTION_BYTES__'": 'SELECTION_BYTES = ' + str(len(selection_raw)),
                     "SELECTED_FILES = '__SELECTED_FILES__'": 'SELECTED_FILES = ' + str(len(selected)),
                     "SELECTED_BYTES = '__SELECTED_BYTES__'": 'SELECTED_BYTES = ' + str(selection['selected_bytes'])}
    reader = template
    for before, after in substitutions.items():
        assert reader.count(before) == 1
        reader = reader.replace(before, after, 1)
    restored = reader
    for before, after in reversed(list(substitutions.items())):
        assert restored.count(after) == 1
        restored = restored.replace(after, before, 1)
    assert restored == template
    compile(reader, str(Q / 'read_selected_archive.py'), 'exec', dont_inherit=True, optimize=0)
    put('read_selected_archive.py', reader.encode())
    put('reader-materialization.json', encoded(dict(template_sha256=sha(template.encode()),
        reader_sha256=sha(reader.encode()), substitutions=substitutions, whole_template_inverse_exact=True)))
    tar = bytearray()
    def member(name, raw, mode):
        tar.extend(header(name, len(raw), mode)); tar.extend(raw); tar.extend(bytes((-len(raw)) % 512))
    member('selection.json', selection_raw, 0o444)
    for ordinal, (row, raw) in enumerate(selected):
        member('entities/entry-%06d.bin' % ordinal, raw, row['source_mode'])
    tar.extend(bytes(1024)); tar.extend(bytes((-len(tar)) % 10240)); tar = bytes(tar)
    compressed = lzma.compress(tar, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=9)
    put('selected-records.tar.xz', compressed)
    parts = []
    for ordinal, start in enumerate(range(0, len(compressed), 48000)):
        raw = compressed[start:start + 48000]; text = base64.b64encode(raw)
        name = 'parts/selected-records.tar.xz.b64.part-%04d' % ordinal
        put(name, text)
        parts.append(dict(index=ordinal, path=name, bytes=len(text), sha256=sha(text), git_blob_sha=gsha(text),
                          raw_bytes=len(raw), raw_sha256=sha(raw)))
    archive = dict(schema='heptatorch.f64-final972-279.selected-lossless-archive.v1',
                   encoding='strict-base64-parts-of-one-XZ-USTAR-stream', part_raw_limit=48000, parts=parts,
                   selection_sha256=sha(selection_raw), selection_bytes=len(selection_raw),
                   selected_files=len(selected), selected_bytes=selection['selected_bytes'],
                   xz_bytes=len(compressed), xz_sha256=sha(compressed), tar_bytes=len(tar), tar_sha256=sha(tar),
                   tar_members=len(selected) + 1, complete_capture_included=False, complete_wheel_included=False,
                   complete_input_snapshot_set_included=False,
                   mapping='First regular USTAR member is selection.json; following complete members are entities/entry-%06d.bin in selection.entries order.')
    put('archive.json', encoded(archive))
    readme = """# Complete selected final972 public F64 279 records

The actual final972 image independently executed all279 original cases and
620524 elements, with8684 protocol frames and exact Torch word equality PASS.
The independent RNE gate remains FAIL with all10260 original deviation rows.
The CI's complete pure physical reader replayed all41 original assertions,
all288 actual Torch calls, three sessions, the entire report and five streams.
The separate post-run record inspection reread all768 source/snapshot pairs,
all complete reports, all five streams and transport receipts; it did not run
an additional numerical or physical-predicate replay. No967 result transferred.

This archive preserves every selected entity completely, including full actual
reports, all five streams, both actual972 build receipts and aggregates, the
complete two-cold report, source ancestry, unexecuted old Path-interface sources,
the explicit source fix and both source preflights. Each selected entity has its
original absolute source, mode, complete byte count, SHA256 and Git blob SHA1.

## Portable serialization verification

    python3 -I -S -B read_selected_archive.py . --output /tmp/final972-selected-readback.json

This stdlib-only reader verifies strict Base64 parts, one complete XZ stream
without trailing input, exact USTAR headers/member bytes/modes/zero tail, every
selected hash and the complete recorded report/stream identities. It executes
no archived source, Torch, native image or compiler and does not repeat the
original numerical or full physical qualification reader.

The actual complete capture indexes2818 entities totaling139789903 bytes.
This selected publication does NOT include that complete raw set, the complete
768 input snapshots totaling122435268 source bytes, the209530490-byte official
wheel or the12567 installed members totaling751277549 bytes. It retains their
full manifests and selected complete records. Main native ELF/object bodies
are omitted; both complete actual972 aggregate sources and cold-build receipts
are retained. This is not a relocated complete historical execution closure.

Previous967 source entities support the explicit whole-source successor only.
The original local generator precheck failure and the never-executed earlier
Path-interface draft are kept with their exact scope; neither is called a
native numerical failure. The original RNE deviations remain a separate FAIL.
"""
    put('README.md', readme.encode())
    for row, raw in selected:
        now, mode = stable(row['source_path'])
        assert now == raw and mode == row['source_mode'], 'selected original entity changed during packing'
    receipt = dict(status='PREPARED_COMPLETE_SELECTED_RECORD_ARCHIVE', selected_files=len(selected),
                   selected_bytes=selection['selected_bytes'], parts=len(parts), xz_bytes=len(compressed),
                   xz_sha256=sha(compressed), archive_json_sha256=sha(encoded(archive)),
                   selection_sha256=sha(selection_raw), reader_sha256=sha(reader.encode()),
                   all_original_selected_inputs_unchanged=True, native_or_Torch_or_compiler_executed=False,
                   github_requests_performed=False, git_ref_changed=False)
    put('preparation.json', encoded(receipt))
    print(json.dumps(receipt, sort_keys=True))


if __name__ == '__main__':
    main()
