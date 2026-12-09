#!/usr/bin/env python3
"""Verify complete recorded public F64 entities from a portable lossless bundle.

This reader checks serialization and recorded-report consistency. The full
physical qualification reader remains component/readback.py in the archive;
it requires the complete retained capture and original installed-wheel inputs.
No archived source, native image, Torch module, or compiler is executed here.
"""
import argparse
import base64
import hashlib
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import tarfile

SELECTION_SHA256 = '__SELECTION_SHA256__'
SELECTION_BYTES = '__SELECTION_BYTES__'
SELECTED_FILES = '__SELECTED_FILES__'
SELECTED_BYTES = '__SELECTED_BYTES__'
PART_BYTES = 48000
REPORT_SHA256 = 'b3fa64d39ab5fff97d5b1dce08a8520c9d23c7cf7d3c92bd996d24d3ca84c0af'
CI_SHA256 = 'f611e29d78e2949a0c3b866192487ff45eb4ed0ba7a3c45b99cb97d57fdcb002'
PHYSICAL_SHA256 = '47179789f712aae5631cf259b2f667aa2fa959fe76afb9775cb660e834615572'
IMAGE = 'ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5'
SOURCE = '4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464'


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_sha(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, 'duplicate JSON key: ' + key)
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def regular(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and path.resolve(strict=True) == path,
         'regular unchanged physical input without symlink components')
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(after) and (expected is None or sha(raw) == expected),
         'complete physical input identity: ' + str(path))
    return raw


def header(name, size, mode):
    info = tarfile.TarInfo(name)
    info.type = tarfile.REGTYPE
    info.size, info.mode, info.uid, info.gid, info.mtime = size, mode, 0, 0, 0
    info.uname = info.gname = ''
    return info.tobuf(format=tarfile.USTAR_FORMAT, encoding='ascii', errors='strict')


def take_member(tar, at, name, size, mode):
    need(type(size) is int and size >= 0 and type(mode) is int and 0 <= mode <= 0o777,
         'complete regular member extent and mode')
    need(tar[at:at + 512] == header(name, size, mode), 'exact canonical regular TAR header: ' + name)
    start, end, padding = at + 512, at + 512 + size, (-size) % 512
    raw = tar[start:end]
    need(len(raw) == size and tar[end:end + padding] == bytes(padding), 'complete member and zero padding: ' + name)
    return raw, end + padding


def verify(bundle):
    bundle = Path(bundle).resolve(strict=True)
    raw_index = regular(bundle / 'archive.json')
    index = parse(raw_index)
    need(index['schema'] == 'heptatorch.f64-final972-279.selected-lossless-archive.v1'
         and index['selection_sha256'] == SELECTION_SHA256 and index['selection_bytes'] == SELECTION_BYTES
         and index['selected_files'] == SELECTED_FILES and index['selected_bytes'] == SELECTED_BYTES
         and index['part_raw_limit'] == PART_BYTES and index['tar_members'] == SELECTED_FILES + 1,
         'fixed complete selection and archive contract')
    need(index['encoding'] == 'strict-base64-parts-of-one-XZ-USTAR-stream'
         and index['complete_capture_included'] is index['complete_wheel_included'] is False
         and index['complete_input_snapshot_set_included'] is False,
         'explicit bounded publication scope')
    parts = index['parts']
    need(isinstance(parts, list) and 1 <= len(parts) <= 2048, 'bounded complete part census')
    compressed, seen, bound = bytearray(), set(), [(bundle / 'archive.json', sha(raw_index))]
    for ordinal, row in enumerate(parts):
        name = 'parts/selected-records.tar.xz.b64.part-%04d' % ordinal
        need(set(row) == {'index', 'path', 'bytes', 'sha256', 'git_blob_sha', 'raw_bytes', 'raw_sha256'}
             and row['index'] == ordinal and row['path'] == name and name not in seen,
             'exact unique contiguous part role')
        seen.add(name)
        text = regular(bundle / name, row['sha256'])
        need(0 < len(text) <= 64000 and len(text) == row['bytes'] and git_sha(text) == row['git_blob_sha'],
             'complete encoded part identity and bound')
        raw = base64.b64decode(text, validate=True)
        need(base64.b64encode(raw) == text and len(raw) == row['raw_bytes'] and sha(raw) == row['raw_sha256']
             and 0 < len(raw) <= PART_BYTES and (ordinal == len(parts) - 1 or len(raw) == PART_BYTES),
             'strict canonical base64 and complete compressed slice')
        compressed.extend(raw)
        bound.append((bundle / name, row['sha256']))
    need({str(p.relative_to(bundle)) for p in (bundle / 'parts').iterdir()} == seen,
         'all and only the indexed part files')
    compressed = bytes(compressed)
    need(len(compressed) == index['xz_bytes'] and sha(compressed) == index['xz_sha256'],
         'complete compressed archive identity')
    maximum_tar = SELECTED_BYTES + SELECTION_BYTES + (SELECTED_FILES + 1) * 1024 + 10240
    need(type(index['tar_bytes']) is int and SELECTED_BYTES < index['tar_bytes'] <= maximum_tar,
         'fixed bounded complete TAR extent')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=256 * 1024 * 1024)
    tar = decoder.decompress(compressed, max_length=index['tar_bytes'] + 1)
    need(decoder.eof and decoder.unused_data == b'' and len(tar) == index['tar_bytes']
         and sha(tar) == index['tar_sha256'], 'one complete XZ stream without concatenation or trailing input')
    selection_raw, at = take_member(tar, 0, 'selection.json', SELECTION_BYTES, 0o444)
    need(sha(selection_raw) == SELECTION_SHA256, 'complete fixed selection manifest')
    selection = parse(selection_raw)
    need(selection['schema'] == 'heptatorch.f64-final972-279.complete-selected-entities.v1'
         and selection['selected_files'] == len(selection['entries']) == SELECTED_FILES
         and selection['selected_bytes'] == SELECTED_BYTES
         and selection['complete_capture_included'] is selection['complete_wheel_included'] is False
         and selection['complete_input_snapshot_set_included'] is False,
         'complete selected source mapping and retained scope')
    names, total, kept = set(), 0, {}
    wanted = {'actual-run/ci.json', 'actual-run/qualification/result.json',
              'actual-run/physical-readback/readback.json', 'independent-review/report.json',
              'actual-run/qualification/oracle-inputs.bin', 'actual-run/qualification/torch-outputs.bin',
              'actual-run/qualification/native-outputs.bin', 'actual-run/qualification/strict-torch-mismatches.jsonl',
              'actual-run/qualification/rne-deviations.jsonl'}
    for ordinal, row in enumerate(selection['entries']):
        name = row['path']
        need(isinstance(name, str) and name not in names and not name.startswith('/')
             and '..' not in PurePosixPath(name).parts and str(PurePosixPath(name)) == name
             and Path(row['source_path']).is_absolute(), 'exact unique selected role and physical source mapping')
        names.add(name)
        raw, at = take_member(tar, at, 'entities/entry-%06d.bin' % ordinal, row['bytes'], row['source_mode'])
        need(sha(raw) == row['sha256'] and git_sha(raw) == row['git_blob_sha'],
             'complete selected original bytes, mode and two hashes: ' + name)
        if name in wanted:
            kept[name] = raw
        total += len(raw)
    expected_tar = ((at + 1024 + 10239) // 10240) * 10240
    need(total == SELECTED_BYTES and names >= wanted and len(tar) == expected_tar
         and tar[at:] == bytes(expected_tar - at), 'complete selected census and exact zero TAR terminator')
    need(sha(kept['actual-run/ci.json']) == CI_SHA256
         and sha(kept['actual-run/qualification/result.json']) == REPORT_SHA256
         and sha(kept['actual-run/physical-readback/readback.json']) == PHYSICAL_SHA256,
         'complete independently observed actual report anchors')
    ci, report, physical = [parse(kept[name]) for name in ('actual-run/ci.json', 'actual-run/qualification/result.json',
                                                        'actual-run/physical-readback/readback.json')]
    for value in (ci, report):
        need(value['status'] == 'SCOPED_PASS' and value['case_count'] == 279 and value['elements'] == 620524
             and value['protocol_frames'] == 8684 and value['source_sha256'] == SOURCE and value['native_sha256'] == IMAGE
             and value['native_exact_torch_qualification'] == 'PASS' and value['native_rne_qualification'] == 'FAIL'
             and value['rne_deviations'] == 10260 and value['canonical_credit'] is value['full_pytorch_rewrite_complete'] is False,
             'recorded exact-Torch success and independent RNE failure remain separate and unchanged')
    need(len(report['cases']) == 279 and sum(row['elements'] for row in report['cases']) == 620524
         and ci['actual_report_sha256'] == physical['actual_report_sha256'] == REPORT_SHA256
         and ci['readback_sha256'] == PHYSICAL_SHA256 and physical['status'] == 'PASS'
         and physical['complete_original_qualification_replayed'] is physical['all_inputs_unchanged'] is True
         and physical['native_or_Torch_or_compiler_executed'] is False,
         'full recorded matrix and actual physical-reader binding')
    stream_fields = [('oracle-inputs.bin', report['oracle_inputs_sha256']),
                     ('torch-outputs.bin', report['torch_outputs_sha256']),
                     ('native-outputs.bin', report['native_outputs_sha256']),
                     ('strict-torch-mismatches.jsonl', report['strict_torch_comparison']['mismatch_file_sha256']),
                     ('rne-deviations.jsonl', report['rne_deviations_sha256'])]
    for name, digest in stream_fields:
        need(sha(kept['actual-run/qualification/' + name]) == digest, 'complete original numeric stream: ' + name)
    need(kept['actual-run/qualification/torch-outputs.bin'] == kept['actual-run/qualification/native-outputs.bin']
         and kept['actual-run/qualification/strict-torch-mismatches.jsonl'] == b'', 'entire recorded exact-word output streams')
    deviations = kept['actual-run/qualification/rne-deviations.jsonl'].splitlines()
    need(len(deviations) == 10260 and all(isinstance(parse(line), dict) for line in deviations),
         'all complete recorded RNE deviation rows retained')
    independent = parse(kept['independent-review/report.json'])
    need(sha(kept['independent-review/report.json']) == '99ee51c0b7917f5b22a0a533cf77121282639a0d496c9e5d38d2872878463812'
         and independent['status'] == 'PASS_ACTUAL972_CI_AND_COMPLETE_REPLAY_RECORDS'
         and independent['actual_job_id'] == '1a259221b05-e37d-20602'
         and independent['complete_actual_and_replayed_report_field_equality'] is True
         and independent['all768_inputs_and_complete_snapshots_reverified'] is True
         and independent['Torch_or_HeptaTorch_or_compiler_executed_by_this_reader'] is False
         and independent['additional_numerical_or_physical_predicate_replay_executed_by_this_reader'] is False
         and independent['previous967_qualification_transferred'] is False
         and independent['actual_report_entities']['qualification']['sha256'] == REPORT_SHA256
         and independent['actual_report_entities']['physical']['sha256'] == PHYSICAL_SHA256,
         'independent complete972 report/five-stream/input-snapshot verification preserves its exact record-only scope')
    need(ci['functions'] == 972 and ci['objects'] == 21 and ci['frozen_inputs'] == 768,
         'actual final972 candidate and complete768 input freeze')
    need(len(independent['five_complete_stream_comparisons']) == 5
         and all(row['actual972_and_replay_byte_equal'] is True for row in independent['five_complete_stream_comparisons']),
         'all five actual972 and complete replay streams were compared')
    for path, digest in bound:
        regular(path, digest)
    return dict(schema='heptatorch.f64-final972-279.selected-archive-readback.v1',
                status='PASS_COMPLETE_SELECTED_RECORD_SERIALIZATION', selected_files=SELECTED_FILES,
                selected_bytes=SELECTED_BYTES, selection_sha256=SELECTION_SHA256,
                archive_json_sha256=sha(raw_index), xz_sha256=sha(compressed), xz_bytes=len(compressed),
                tar_sha256=sha(tar), tar_bytes=len(tar), strict_base64_parts=len(parts),
                all_selected_paths_modes_bytes_and_hashes_verified=True, single_XZ_stream=True,
                exact_regular_TAR_and_zero_tail=True, all_serialized_inputs_unchanged=True,
                actual_report_sha256=REPORT_SHA256, actual_ci_sha256=CI_SHA256,
                actual_physical_readback_sha256=PHYSICAL_SHA256,
                recorded_case_count=279, recorded_elements=620524, recorded_protocol_frames=8684,
                recorded_native_exact_torch_qualification='PASS', recorded_native_rne_qualification='FAIL',
                recorded_rne_deviations=10260, complete_original_numeric_streams_verified=True,
                complete_capture_included=False, complete_wheel_included=False,
                complete_input_snapshot_set_included=False, archived_source_executed=False,
                native_or_Torch_or_compiler_executed=False, numerical_qualification_reexecuted=False,
                full_physical_readback_reexecuted_here=False, canonical_credit=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    report = verify(args.bundle)
    raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    if args.output:
        with args.output.open('xb') as stream:
            stream.write(raw)
    print(json.dumps({key: report[key] for key in ('status', 'selected_files', 'selected_bytes',
                     'recorded_case_count', 'recorded_elements', 'recorded_native_exact_torch_qualification',
                     'recorded_native_rne_qualification', 'recorded_rne_deviations')}, sort_keys=True))


if __name__ == '__main__':
    main()
