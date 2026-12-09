#!/usr/bin/env python3
"""Create a new immutable serialization of the prior complete selected manifest."""
import base64
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import stat
import sys

B = Path('/home/qq/heptatorch-cbbf7222-20261208')
R = B / 'development'
Q = B / 'pool2d-spatial344-lossless-publication-v1'
ORIGINAL = B / 'pool2d-spatial344-publication-v1/manifest.json'
TARGET = R / 'tools/current_runtime/pool2d_no_grad_route/validation/read_publication_archive.py'


def save(path, raw, mode=0o444):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(mode)
    return dict(path=str(path), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), mode=mode,
                git_blob_sha=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def main():
    payload = json.loads(sys.stdin.read())
    Q.mkdir(exist_ok=False)
    (Q / 'parts').mkdir()
    reader = base64.b64decode(payload['reader'], validate=True)
    driver = base64.b64decode(payload['driver'], validate=True)
    compile(reader, str(Q / 'read_publication_archive.py'), 'exec', dont_inherit=True, optimize=0)
    compile(driver, str(Q / 'build_archive.py'), 'exec', dont_inherit=True, optimize=0)
    reader_record = save(Q / 'read_publication_archive.py', reader)
    save(Q / 'build_archive.py', driver)
    save(TARGET, reader)
    spec = importlib.util.spec_from_file_location('pool344_complete_selected_reader', Q / 'read_publication_archive.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    raw = module.regular(ORIGINAL, module.ORIGINAL_MANIFEST)
    manifest = module.parse(raw)
    module.need(stat.S_IMODE(ORIGINAL.stat().st_mode) == 0o444 and len(raw) == 83981,
                'complete original physical manifest bytes and mode')
    module.need(manifest['files'] == len(manifest['entries']) == 105 and manifest['raw_bytes'] == 24624242,
                'complete original selected file census')
    tar = bytearray()
    def member(name, data, mode):
        tar.extend(module.header(name, len(data), mode))
        tar.extend(data)
        tar.extend(bytes((-len(data)) % 512))
    member('original-publication-manifest.json', raw, 0o444)
    total = 0
    for ordinal, entry in enumerate(manifest['entries']):
        source = Path(entry['source_path'])
        data = module.regular(source, entry['sha256'])
        module.need(len(data) == entry['bytes'] and stat.S_IMODE(source.stat().st_mode) == entry['source_mode']
                    and module.git_sha(data) == entry['sha'], 'complete selected original entity')
        member('entities/entry-%06d.bin' % ordinal, data, entry['source_mode'])
        total += len(data)
    module.need(total == 24624242, 'all selected source bytes present')
    tar.extend(bytes(1024))
    tar.extend(bytes((-len(tar)) % 10240))
    tar = bytes(tar)
    compressed = lzma.compress(tar, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=6)
    binary = save(Q / 'selected-records.tar.xz', compressed)
    parts = []
    for ordinal, start in enumerate(range(0, len(compressed), module.PART_BYTES)):
        part = compressed[start:start + module.PART_BYTES]
        text = base64.b64encode(part)
        name = 'parts/selected-records.tar.xz.b64.part-%04d' % ordinal
        record = save(Q / name, text)
        parts.append(dict(index=ordinal, path=name, bytes=record['bytes'], sha256=record['sha256'],
                          git_blob_sha=record['git_blob_sha'], raw_bytes=len(part), raw_sha256=module.sha(part)))
    index = dict(schema='heptatorch.pool344.selected-records-lossless-archive.v1',
                 original_manifest_sha256=module.ORIGINAL_MANIFEST, original_manifest_bytes=len(raw),
                 original_manifest_mode=0o444, selected_files=105, selected_bytes=total,
                 retained_raw_files=4997, retained_raw_bytes=125084784,
                 complete_retained_raw_set_in_archive=False, combined938_numeric_credit=False,
                 encoding='strict-base64-parts-of-one-XZ-USTAR-stream', part_raw_limit=module.PART_BYTES,
                 parts=parts, xz_bytes=len(compressed), xz_sha256=module.sha(compressed),
                 tar_bytes=len(tar), tar_sha256=module.sha(tar), tar_members=106,
                 tar_member_mapping='Member zero is the complete pinned original publication manifest; the next105 members in original entries order are entities/entry-%06d.bin.',
                 source_manifest_path=str(ORIGINAL), standalone_relocated_historical_input_closure=False,
                 numerical_reexecution_performed_by_packager=False)
    index_record = save(Q / 'archive.json', encoded(index))
    readme = '''# Complete selected MaxPool 344 records — lossless serialization

This bundle contains all 105 files (24,624,242 bytes) selected by the original
publication manifest, plus the complete original manifest. These are full source,
build, execution, physical-comparison and retained-failure entities. The original
manifest maps every exact byte entity to its original source path, source mode,
publication path, SHA-256 and Git blob SHA-1. No report is replaced by a summary.

The source repair changes only the no-grad route in pool2d. The separate repaired
933-function image passed the actual original 344-case matrix, 347 native sessions
and independent replay of 62,064 assertions. The original failed runner and formally
fenced unknown copy request remain in the selected records. The separate 938-function
pool-plus-empty image has cold-build evidence only here; numerical credit is not
transferred between images.

The full 4,997-file, 125,084,784-byte raw capture set remains at the recorded remote
workspace paths and has a complete included census. That entire raw set is NOT in
this archive. The selected six-case before/after raw records are present. This
package is therefore not a standalone relocated historical-input closure.

## Portable readback

Run from a checkout with Python's standard library:

    python3 -I -S -B read_publication_archive.py . --output /tmp/pool344-selected-readback.json

The output path must not already exist. The reader decodes every strict base64
part, checks its complete byte and Git identity, joins the exact compressed bytes,
and admits one XZ stream with no concatenated stream or trailing input. It verifies
every exact regular USTAR header, complete member, original mode, SHA-256 and Git
blob identity, and the precise zero TAR terminator. All 105 selected entities and
their complete original manifest must be present. It never executes archived
source, Torch, native code or a compiler and does not rerun numerical qualification.

The successful status is PASS_COMPLETE_SELECTED_RECORD_SERIALIZATION. This means
the complete recorded selected entities survived serialization; the numerical
results remain the separately identified historical observations inside the archive.

The base64 text chunks under parts/ are independent slices of the same compressed
stream. Their canonical concatenated decoded bytes have the identity in archive.json.
No binary archive is required in the public checkout. The complete compressed
binary is also retained beside this package in the recorded workspace.
'''
    save(Q / 'README.md', readme.encode())
    for entry in manifest['entries']:
        source = Path(entry['source_path'])
        data = module.regular(source, entry['sha256'])
        module.need(len(data) == entry['bytes'] and stat.S_IMODE(source.stat().st_mode) == entry['source_mode'],
                    'all original selected entities unchanged after complete packing')
    module.regular(ORIGINAL, module.ORIGINAL_MANIFEST)
    receipt = dict(status='PREPARED_COMPLETE_SELECTED_LOSSLESS_ARCHIVE', source_manifest_sha256=module.ORIGINAL_MANIFEST,
                   selected_files=105, selected_bytes=total, binary=binary, index=index_record,
                   reader=reader_record, part_count=len(parts), tar_members=106,
                   native_or_Torch_or_compiler_executed=False, github_requests_performed=False,
                   git_ref_changed=False, all_original_inputs_unchanged=True,
                   complete_retained_raw_set_in_archive=False)
    result = save(Q / 'preparation.json', encoded(receipt))
    print(json.dumps(dict(receipt=result, archive=index_record, reader=reader_record, binary=binary,
                         part_count=len(parts), selected_files=105, selected_bytes=total), sort_keys=True))


if __name__ == '__main__':
    main()
