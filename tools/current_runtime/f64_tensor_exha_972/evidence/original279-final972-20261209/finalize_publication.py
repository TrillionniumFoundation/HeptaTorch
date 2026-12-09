#!/usr/bin/env python3
"""Prepare immutable publication identities and a lossless transfer envelope."""
import base64
import hashlib
import json
import lzma
from pathlib import Path
import stat
import sys

B = Path('/home/qq/heptatorch-cbbf7222-20261208')
R = B / 'development'
H = R / 'tools/current_runtime/f64_tensor_exha_972'
Q = B / 'f64-final972-original279-publication-v1'
ACTUAL = B / 'f64-final972-original279-v1'
REVIEW = B / 'f64-final972-original279-record-review-v1'
PREFIX = 'tools/current_runtime/f64_tensor_exha_972'
EVIDENCE = PREFIX + '/evidence/original279-final972-20261209'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def gsha(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def stable(path):
    path = Path(path).absolute()
    a = path.lstat()
    assert stat.S_ISREG(a.st_mode) and not path.is_symlink() and path.resolve(strict=True) == path
    raw = path.read_bytes()
    b = path.lstat()
    fields = lambda v: (v.st_dev, v.st_ino, v.st_mode, v.st_size, v.st_mtime_ns, v.st_ctime_ns)
    assert fields(a) == fields(b)
    return raw, stat.S_IMODE(b.st_mode)


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(0o444)


def main():
    payload = json.loads(sys.stdin.read())
    put(Q / 'finalize_publication.py', payload['source'].encode())
    for name, pair in payload['processes'].items():
        terminal, read = pair['terminal'], pair['read']
        assert terminal['state'] == 'succeeded' and terminal['exit_code'] == 0
        assert terminal['output_complete'] and terminal['output_durable']
        put(Q / (name + '-terminal.json'), encoded(terminal))
        for channel in ('stdout', 'stderr'):
            raw = read[channel]['text'].encode()
            assert read[channel]['eof'] and len(raw) == terminal['log_bytes'][channel]['seen'] == terminal['log_bytes'][channel]['stored']
            assert channel != 'stderr' or raw == b''
            put(Q / (name + '.' + channel), raw)
    reader = json.loads(stable(Q / 'readback.json')[0])
    negative = json.loads(stable(Q / 'negative-controls.json')[0])
    assert reader['status'] == 'PASS_COMPLETE_SELECTED_RECORD_SERIALIZATION'
    assert reader['selected_files'] == 519 and reader['selected_bytes'] == 47125606
    assert reader['recorded_native_exact_torch_qualification'] == 'PASS'
    assert reader['recorded_native_rne_qualification'] == 'FAIL' and reader['recorded_rne_deviations'] == 10260
    assert negative['status'] == 'PASS_ALL_SIX_ISOLATED_SERIALIZATION_REFUSALS' and len(negative['controls']) == 6
    assert negative['complete_original_bundle_unchanged'] is True
    selection = json.loads(stable(Q / 'selection.json')[0])
    selected_by_source = {}
    for row in selection['entries']:
        existing = selected_by_source.setdefault(row['source_path'], row)
        assert all(existing[k] == row[k] for k in ('bytes', 'sha256', 'git_blob_sha', 'source_mode'))
    entries, contents, names = [], {}, set()

    def add(public_path, source):
        assert public_path not in names and not public_path.startswith('/') and '..' not in Path(public_path).parts
        names.add(public_path)
        source = Path(source).absolute()
        raw, mode = stable(source)
        selected = selected_by_source.get(str(source))
        if selected is not None:
            assert len(raw) == selected['bytes'] and sha(raw) == selected['sha256'] and gsha(raw) == selected['git_blob_sha'] and mode == selected['source_mode']
        row = dict(path=public_path, mode='100755' if mode & 0o111 else '100644', type='blob',
                   sha=gsha(raw), sha256=sha(raw), bytes=len(raw), source_path=str(source),
                   source_mode=mode, github_blob_uploaded=False)
        entries.append(row)
        contents[public_path] = raw
        return row

    for row in selection['entries']:
        if row['path'].startswith('component/'):
            add(row['public_path'], row['source_path'])
    ordinary = ('README.md', 'archive.json', 'selection.json', 'read_selected_archive.py',
                'read_selected_archive.template.py', 'reader-materialization.json',
                'prepare_publication.py', 'preparation.json', 'readback.json',
                'exercise_archive_controls.py', 'negative-controls.json',
                'negative-control-source-derivation.json', 'finalize_publication.py')
    for name in ordinary:
        add(EVIDENCE + '/' + name, Q / name)
    for name in ('publication-source-derivation.json', 'adapt_publication.py'):
        add(EVIDENCE + '/' + name, Q / 'management' / name)
    for name in payload['processes']:
        for suffix in ('-terminal.json', '.stdout', '.stderr'):
            add(EVIDENCE + '/' + name + suffix, Q / (name + suffix))
    for name, source in (
            ('actual-ci.json', ACTUAL / 'ci.json'),
            ('actual-qualification-report.json', ACTUAL / 'qualification/result.json'),
            ('actual-physical-readback.json', ACTUAL / 'physical-readback/readback.json'),
            ('independent-record-review.json', REVIEW / 'report.json')):
        add(EVIDENCE + '/' + name, source)
    for path in sorted((Q / 'parts').iterdir()):
        add(EVIDENCE + '/parts/' + path.name, path)
    assert len([row for row in entries if '/parts/' in row['path']]) == 99
    publication = dict(schema='heptatorch.f64-final972-279.publication.v1',
        status='PREPARED_COMPLETE_SELECTED_RECORDS_AND_SOURCE',
        entries=entries, files=len(entries), bytes=sum(row['bytes'] for row in entries),
        evidence_prefix=EVIDENCE, source_prefix=PREFIX,
        selected_files=519, selected_bytes=47125606,
        actual_source_sha256='4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464',
        actual_native_sha256='ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5',
        actual_numeric_job='1a259221b05-e37d-20602', actual_record_inspection_job='1a2593abf0c-e37d-209e4',
        recorded_case_count=279, recorded_elements=620524, recorded_protocol_frames=8684,
        recorded_native_exact_torch_qualification='PASS', recorded_native_rne_qualification='FAIL',
        recorded_rne_deviations=10260, complete_original_qualification_physically_replayed_by_actual_CI=True,
        additional_full_predicate_replay_executed_by_record_inspection=False,
        portable_reader_status=reader['status'], isolated_serialization_refusals=6,
        complete_capture_included=False, complete_input_snapshot_set_included=False,
        complete_wheel_included=False, native_ELF_and_object_bodies_included=False,
        previous967_qualification_transferred=False, archived_source_executed_by_publication=False,
        native_or_Torch_or_compiler_executed_by_publication=False,
        github_requests_performed=False, git_ref_changed=False,
        publication_manifest_self_excluded_from_entries=True)
    put(Q / 'publication.json', encoded(publication))
    add(EVIDENCE + '/publication.json', Q / 'publication.json')
    all_entries = list(entries)
    small_entries = [row for row in all_entries if '/parts/' not in row['path']]
    small = dict(schema='heptatorch.f64-final972-279.lossless-publication-transfer.v1',
                 files=[dict(row, content_base64=base64.b64encode(contents[row['path']]).decode()) for row in small_entries])
    small_raw = encoded(small)
    compressed = lzma.compress(small_raw, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=9)
    transfer_parts = []
    for ordinal, at in enumerate(range(0, len(compressed), 48000)):
        raw = compressed[at:at + 48000]
        text = base64.b64encode(raw)
        name = 'transfer/metadata.b64.part-%04d' % ordinal
        put(Q / name, text)
        transfer_parts.append(dict(index=ordinal, path=name, bytes=len(text), sha256=sha(text),
                                   git_blob_sha=gsha(text), raw_bytes=len(raw), raw_sha256=sha(raw)))
    index = dict(schema='heptatorch.f64-final972-279.transfer-index.v1',
        remote_root=str(Q), local_suggested_root='/tmp/heptatorch-f64-final972-publication-v1',
        all_files=len(all_entries), small_files=len(small_entries), archive_parts=99,
        metadata_parts=transfer_parts, metadata_xz_bytes=len(compressed), metadata_xz_sha256=sha(compressed),
        metadata_raw_bytes=len(small_raw), metadata_raw_sha256=sha(small_raw),
        publication_bytes=len(stable(Q / 'publication.json')[0]), publication_sha256=sha(stable(Q / 'publication.json')[0]),
        publication_git_blob_sha=gsha(stable(Q / 'publication.json')[0]),
        selected_archive_xz_sha256=reader['xz_sha256'], selected_archive_xz_bytes=reader['xz_bytes'],
        github_requests_performed=False, git_ref_changed=False)
    put(Q / 'transfer-index.json', encoded(index))
    for row in all_entries:
        raw, mode = stable(row['source_path'])
        assert raw == contents[row['path']] and mode == row['source_mode']
    receipt = dict(status='PREPARED_IMMUTABLE_PUBLICATION_AND_LOSSLESS_TRANSFER',
        files=len(all_entries), bytes=sum(row['bytes'] for row in all_entries),
        small_files=len(small_entries), archive_parts=99, transfer_metadata_parts=len(transfer_parts),
        publication_sha256=index['publication_sha256'], transfer_index_sha256=sha(encoded(index)),
        all_selected_direct_sources_unchanged=True, github_requests_performed=False, git_ref_changed=False)
    put(Q / 'finalization.json', encoded(receipt))
    print(json.dumps(receipt, sort_keys=True))


if __name__ == '__main__':
    main()
