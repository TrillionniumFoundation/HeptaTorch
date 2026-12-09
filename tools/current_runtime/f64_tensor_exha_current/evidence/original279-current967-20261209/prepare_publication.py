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
H = R / 'tools/current_runtime/f64_tensor_exha_current'
ORIGINAL = B / 'f64-public-current-original279-v1'
INDEPENDENT = B / 'f64-public-current-independent-review-v1'
BUILD = B / 'f64-public-current-two-cold-build-v2'
Q = B / 'f64-public-current-original279-publication-v1'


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
    history_scope = dict(source_preflight_v1=dict(job='1a258b36fe9-e37d-1f885', status='FAILED_SOURCE_PROOF',
                        reason='An overstrong check rejected nine inherited fixed rng03/cg support functions; exact two-statement and whole-source inverse review retained.',
                        native_numerical_execution=False),
                        helper_preflight_v1=dict(job='1a258dce1b8-e37d-1fe20', status='FAILED_HELPER_INPUT_PREFLIGHT',
                        reason='Guessed nonexistent half_logical/cases.py; fixed to actual source-directory census.',
                        native_or_Torch_or_compiler_execution=False),
                        historical_ci_without_output_bindings=dict(status='SOURCE_ONLY_NOT_EXECUTED',
                        numerical_failure_claimed=False),
                        exact_Torch_gate='PASS', independent_RNE_gate='FAIL', rne_deviations=10260)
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
    assert len(component) == 13, 'complete actual frozen component source/proof census'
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
    for root, prefix in ((ORIGINAL / 'physical-readback', 'actual-run/physical-readback'),
                         (INDEPENDENT / 'physical-readback', 'independent-review/physical-readback')):
        for name in ('readback.json', 'replayed-qualifier.py', 'source-derivation.json',
                     'replayed-qualification/observation/readback-state.json'):
            add(prefix + '/' + name, root / name)
    for path in sorted(INDEPENDENT.iterdir()):
        if path.is_file():
            add('independent-review/' + path.name, path)
    add('independent-review/actual-driver.py', B / 'f64-public-current-independent-review-driver-v1.py')
    for path in sorted(BUILD.iterdir()):
        if path.is_file():
            add('actual-builds/' + path.name, path)
    for name in ('native-1/build.json', 'native-2/build.json', 'native-1/runtime.hepta'):
        add('actual-builds/' + name, BUILD / name)
    for name in ('runtime.hepta', 'build.json'):
        add('original-parent933/' + name, B / 'native933-full32-preflight-v1/candidate/native' / name)
    for dirname in ('f64-public-current-source-history-v1', 'f64-public-observation-helpers-history-v1',
                    'f64-public-observation-helpers-preflight-v1', 'f64-public-observation-helpers-preflight-v2'):
        for path in sorted((B / dirname).rglob('*')):
            if path.is_file():
                add('history/' + dirname + '/' + str(path.relative_to(B / dirname)), path)
    for path in sorted(B.glob('f64-public-current*.py')):
        add('history/actual-drivers/' + path.name, path)
    profile_source = B / 'f64-public-profile-current-source-v1'
    for name in ('report.json', 'original933/projection.json'):
        add('source-projection/' + name, profile_source / name)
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
    assert len(capture['files']) == 2818 and sum(row['bytes'] for row in capture['files']) == 139790229
    for row, raw in selected:
        if row['path'] == 'actual-run/qualification/result.json':
            assert sha(raw) == '816cf2a78c246153d7c3ab60329dd3df4987570781e02f2a12d9bf438c25311b'
        if row['path'] == 'actual-run/ci.json':
            assert sha(raw) == 'd647a2fc8f1b9f3192505e2721678300e243d1ee10fec6b15ac98b6c35956116'
    selection = dict(schema='heptatorch.f64-current279.complete-selected-entities.v1',
                     entries=[row for row, raw in selected], selected_files=len(selected),
                     selected_bytes=sum(len(raw) for row, raw in selected),
                     actual_run_directory=str(ORIGINAL), independent_review_directory=str(INDEPENDENT),
                     recorded_native_functions=967, recorded_native_objects=21,
                     recorded_case_count=279, recorded_elements=620524, recorded_protocol_frames=8684,
                     recorded_native_exact_torch_qualification='PASS', recorded_native_rne_qualification='FAIL',
                     recorded_rne_deviations=10260, complete_capture_included=False,
                     captured_manifest_files=2818, captured_manifest_bytes=139790229,
                     complete_input_snapshot_set_included=False, frozen_input_records=298,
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
    archive = dict(schema='heptatorch.f64-current279.selected-lossless-archive.v1',
                   encoding='strict-base64-parts-of-one-XZ-USTAR-stream', part_raw_limit=48000, parts=parts,
                   selection_sha256=sha(selection_raw), selection_bytes=len(selection_raw),
                   selected_files=len(selected), selected_bytes=selection['selected_bytes'],
                   xz_bytes=len(compressed), xz_sha256=sha(compressed), tar_bytes=len(tar), tar_sha256=sha(tar),
                   tar_members=len(selected) + 1, complete_capture_included=False, complete_wheel_included=False,
                   complete_input_snapshot_set_included=False,
                   mapping='First regular USTAR member is selection.json; following complete members are entities/entry-%06d.bin in selection.entries order.')
    put('archive.json', encoded(archive))
    readme = '''# Complete selected public F64 279 records

This package preserves the complete selected original reports and source entities.
The actual 967-function image passed all279 original cases and620524 elements by
exact Torch word equality. The independent RNE gate remains FAIL with10260 complete
deviation rows. Both full physical reader processes produced identical reports.

The archive includes full reports, all five numerical streams, selected complete
build/source records, the source-only preflight failure, the helper-preflight
failure, and the never-executed earlier CI source with its distinct status. The
first TAR member is a full selection manifest mapping every complete entity to
its original source path, mode, size, SHA-256 and Git blob identity.

## Portable serialization verification

    python3 -I -S -B read_selected_archive.py . --output /tmp/f64-selected-records-readback.json

The output path must be new. This standard-library reader checks every strict
Base64 slice, one complete XZ stream with no trailing input, exact regular TAR
headers, modes and member bytes, the precise zero TAR terminator, every selected
entity hash, and the full original report/stream bindings. No archived program,
Torch module, native image or compiler is executed. This does not repeat numerical
qualification or the complete physical qualification reader.

The original capture manifest indexes2818 entities totaling139790229 bytes.
The entire capture, full298-input snapshot set, official209530490-byte wheel,
and12567 installed-wheel members totaling751277549 bytes are NOT included as
complete sets in this small publication. Their full manifests and selected
complete reports are retained. Main native ELF/object bodies are also omitted;
the full actual967 HIA aggregate and complete cold-build records are included.
The archive is not a relocated standalone historical-input closure.

The complete component README describes the original qualification, independent
RNE result, physical reader and retained failures. Main component source files
are published as normal files as well as preserved in the lossless archive.
'''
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
