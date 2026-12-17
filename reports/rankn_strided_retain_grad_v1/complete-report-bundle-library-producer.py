#!/usr/bin/env python3
"""Bind the saved Library version to the whole original bundle and all 34 reports."""
import hashlib
import json
import os
from pathlib import Path
import stat

ROOT = Path(__file__).resolve().parent
ORIGINAL_SHA = '59853f89b2b3703898a60a88f980f35b6426718344806d962babe9cfb7507bd0'
ORIGINAL_SIZE = 36101176
NAME = 'HeptaTorch_Retained2478_Complete_Reports_20261215.json'


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    first = path.lstat()
    assert stat.S_ISREG(first.st_mode) and not path.is_symlink()
    raw = path.read_bytes()
    last = path.lstat()
    fields = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size, row.st_mtime_ns, row.st_ctime_ns)
    assert fields(first) == fields(last) and len(raw) == first.st_size
    return raw


def main():
    receipt_raw = read(ROOT / 'library-create-receipt.json')
    receipt = json.loads(receipt_raw)
    assert receipt['operation'] == 'create_library_file' and receipt['status'] == 'succeeded'
    assert receipt['file_name'] == NAME and receipt['file_size_bytes'] == ORIGINAL_SIZE
    assert receipt['current_version_number'] == 0
    assert receipt['library_file_id'] == 'libfile_fde3_f-2e3501a96f008191827097758bb3015f_8da960a3c0b48191a74898256d846263'
    assert receipt['file_id'] == 'file_00000000ca34821281aa514f179fd6a8'
    original, saved = ROOT / NAME, ROOT / 'saved-readback' / NAME
    original_raw, saved_raw = read(original), read(saved)
    assert original_raw == saved_raw and identity(saved_raw) == dict(bytes=ORIGINAL_SIZE, sha256=ORIGINAL_SHA)
    attrs = {row['name']: row['value'] for row in receipt['xattrs']}
    attrs['user.library-file-id'] = receipt['library_file_id']
    for path in (original, saved):
        for name, value in attrs.items():
            assert os.getxattr(path, name).decode() == value
    transport = json.loads(read(ROOT / 'transport-verification.json'))
    assert transport['status'] == 'PASS_COMPLETE_VERSION_PINNED_417_CHUNKS_AND_ORIGINAL_REPORT_BUNDLE'
    assert transport['original_bundle'] == identity(original_raw) and transport['complete_chunks'] == 417
    assert transport['complete_gzip_crc_and_eof'] is True
    reader = ROOT.parent / 'source/tests/rankn_strided_retain_grad_v1/report_bundle_read_xz.py'
    source_map = json.loads(read(ROOT.parent / 'complete-report-bundle-publication-map-v1.json'))
    reader_pin = [row for row in source_map['files'] if row['path'].endswith('/report_bundle_read_xz.py')]
    assert len(reader_pin) == 1 and identity(read(reader)) == {key: reader_pin[0][key] for key in ('bytes', 'sha256')}
    old_raw = read(ROOT.parent / 'report-bundle-final-v1/readback.json')
    assert identity(old_raw)['sha256'] == 'ecc4fbeaaa4b767dfb66e9fd761bbec696d339577d7290a4c983edaecd3e47e4'
    old = json.loads(old_raw)
    new_raw = read(ROOT / 'saved-original-readback.json')
    new = json.loads(new_raw)
    assert old['status'] == new['status'] == 'PASS_ALL_ORIGINAL_REPORT_BYTES_INDEPENDENTLY_RECOVERED'
    assert old['current_originals_compared'] is True and new['current_originals_compared'] is False
    assert old['bundle']['bytes'] == new['bundle']['bytes'] == ORIGINAL_SIZE
    assert old['bundle']['sha256'] == new['bundle']['sha256'] == ORIGINAL_SHA
    assert {key: value for key, value in old.items() if key not in ('bundle', 'current_originals_compared')} == {
        key: value for key, value in new.items() if key not in ('bundle', 'current_originals_compared')}
    assert new['report_count'] == 34 and new['unique_objects'] == 31
    assert new['total_original_report_bytes'] == 200108517
    extracted = ROOT / 'saved-originals'
    paths = sorted(extracted.rglob('*'))
    assert all(not path.is_symlink() and (path.is_dir() or path.is_file()) for path in paths)
    assert {path.relative_to(extracted).as_posix() for path in paths if path.is_file()} == set(new['every_original_path'])
    originals = {}
    for name, pin in sorted(new['every_original_path'].items()):
        raw = read(extracted / name)
        assert identity(raw) == {key: pin[key] for key in ('bytes', 'sha256')}
        json.loads(raw)
        originals[name] = dict(original_desktop_path=pin['path'], **identity(raw))
    process_records = {}
    for label in ('materializer', 'reader'):
        process_path = ROOT / (label + '-process.json')
        process_raw = read(process_path)
        process = json.loads(process_raw)
        assert process['exit_code'] == 0
        for channel in ('stdout', 'stderr'):
            assert identity(read(ROOT / (label + '.' + channel))) == process[channel]
        assert process['stderr']['bytes'] == 0
        process_records[label] = dict(path=str(process_path), **identity(process_raw), process=process)
    expected_reader_output = {key: new[key] for key in ('status', 'report_count', 'unique_objects', 'total_original_report_bytes')}
    assert json.loads(read(ROOT / 'reader.stdout')) == expected_reader_output
    result = dict(schema='heptatorch.retained2478.complete-reports-library-verification.v1',
        status='PASS_LIBRARY_SAVED_BYTES_AND_ALL_34_ORIGINAL_REPORTS',
        file_name=NAME, library_file_id=receipt['library_file_id'], file_id=receipt['file_id'], current_version_number=0,
        original_bundle=identity(original_raw), saved_bundle=identity(saved_raw),
        complete_saved_file_literal_byte_equality=True, returned_Library_identity_verified=True,
        Library_link='https://chatgpt.com/library?file_id=' + receipt['library_file_id'] + '&account_id=personal',
        scope=new['scope'], report_count=34, unique_objects=31, total_original_report_bytes=200108517,
        all_original_reports_independently_decompressed=True, all_original_reports_extracted_and_fully_rehashed=True,
        all_original_report_bytes_equal_to_the_previously_verified_desktop_originals=True,
        comparison_chain='Original desktop full byte comparison; the same exact bundle transferred, saved, independently downloaded and compared literally; unchanged complete reader restored every original report.',
        original_desktop_files_reopened_by_this_cloud_reader=False,
        original_desktop_readback=identity(old_raw), saved_original_readback=identity(new_raw),
        unchanged_reader=dict(path=str(reader), **identity(read(reader))),
        create_receipt=dict(path=str(ROOT / 'library-create-receipt.json'), **identity(receipt_raw)),
        transport_verification=dict(path=str(ROOT / 'transport-verification.json'), **identity(read(ROOT / 'transport-verification.json'))),
        processes=process_records, originals=originals,
        producer=dict(path=str(Path(__file__).resolve()), **identity(read(__file__))),
        full_raw_Owner_archive_claimed=False, numerical_qualification_reexecuted=False,
        native_executed=False, Torch_executed=False, original_files_modified=False)
    assert read(original) == read(saved) == original_raw
    with (ROOT / 'library-verification.json').open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({key: result[key] for key in ('status', 'file_name', 'library_file_id', 'file_id',
        'current_version_number', 'original_bundle', 'report_count', 'unique_objects', 'total_original_report_bytes')}, sort_keys=True))


if __name__ == '__main__':
    main()
