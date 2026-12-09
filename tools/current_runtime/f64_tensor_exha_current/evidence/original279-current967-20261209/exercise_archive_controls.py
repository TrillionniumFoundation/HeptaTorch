#!/usr/bin/env python3
"""Isolated malformed serialization controls; do not modify the original bundle."""
import base64
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import shutil

B = Path('/home/qq/heptatorch-cbbf7222-20261208')
Q = B / 'f64-public-current-original279-publication-v1'
OUT = Q / 'negative-controls'


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def put(path, raw):
    if path.exists():
        path.chmod(0o600)
    path.write_bytes(raw)
    path.chmod(0o444)


def main():
    OUT.mkdir(exist_ok=False)
    spec = importlib.util.spec_from_file_location('independent_f64_current279_archive_reader', Q / 'read_selected_archive.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    original = reader.parse(reader.regular(Q / 'archive.json'))
    reader.need(hashlib.sha256((Q / 'read_selected_archive.py').read_bytes()).hexdigest()
                == 'c4ae93b14aac149bd269f754272b95c03e542dd873b0e522d6c85951bd7d8f29',
                'exact independently selected reader source')
    bound = {str(p): reader.sha(reader.regular(p)) for p in [Q / 'archive.json', *sorted((Q / 'parts').iterdir())]}
    results = []
    compressed = b''.join(base64.b64decode((Q / row['path']).read_bytes(), validate=True) for row in original['parts'])
    def fixture(name):
        root = OUT / name
        root.mkdir()
        shutil.copy2(Q / 'archive.json', root / 'archive.json')
        shutil.copytree(Q / 'parts', root / 'parts')
        return root
    def reject(name, root, wanted_type, wanted_message):
        try:
            reader.verify(root)
        except Exception as error:
            reader.need(isinstance(error, wanted_type) and wanted_message in str(error),
                        'malformed control reached its intended refusal boundary: ' + name)
            results.append(dict(name=name, status='EXPECTED_REJECTION', exception=type(error).__name__,
                                message=str(error), isolated_directory=str(root)))
        else:
            raise AssertionError('malformed control was accepted: ' + name)
    def repartition(root, compressed, **changed):
        index = reader.parse((root / 'archive.json').read_bytes())
        for path in (root / 'parts').iterdir():
            path.unlink()
        rows = []
        for ordinal, start in enumerate(range(0, len(compressed), reader.PART_BYTES)):
            raw = compressed[start:start + reader.PART_BYTES]
            text = base64.b64encode(raw)
            name = 'parts/selected-records.tar.xz.b64.part-%04d' % ordinal
            put(root / name, text)
            rows.append(dict(index=ordinal, path=name, bytes=len(text), sha256=reader.sha(text),
                             git_blob_sha=reader.git_sha(text), raw_bytes=len(raw), raw_sha256=reader.sha(raw)))
        index.update(parts=rows, xz_bytes=len(compressed), xz_sha256=reader.sha(compressed), **changed)
        put(root / 'archive.json', encoded(index))
    root = fixture('missing-part')
    (root / original['parts'][0]['path']).unlink()
    reject('missing-part', root, FileNotFoundError, 'No such file')
    root = fixture('changed-part-byte')
    path = root / original['parts'][0]['path']
    data = bytearray(path.read_bytes()); data[0] = ord('A') if data[0] != ord('A') else ord('B')
    put(path, bytes(data))
    reject('changed-part-byte', root, ValueError, 'complete physical input identity')
    root = fixture('changed-selection-manifest')
    index = reader.parse((root / 'archive.json').read_bytes()); index['selected_files'] = 104
    put(root / 'archive.json', encoded(index))
    reject('changed-selection-manifest', root, ValueError, 'fixed complete selection and archive contract')
    root = fixture('invalid-base64-with-rebound-text-identity')
    index = reader.parse((root / 'archive.json').read_bytes()); first = index['parts'][0]
    path = root / first['path']; data = b'!' + path.read_bytes()[1:]; put(path, data)
    first.update(bytes=len(data), sha256=reader.sha(data), git_blob_sha=reader.git_sha(data))
    put(root / 'archive.json', encoded(index))
    import binascii
    reject('invalid-base64-with-rebound-text-identity', root, binascii.Error, 'Only base64 data')
    root = fixture('concatenated-XZ-with-rebound-container-identity')
    repartition(root, compressed + compressed)
    reject('concatenated-XZ-with-rebound-container-identity', root, ValueError, 'one complete XZ stream')
    root = fixture('extra-TAR-zero-record-with-rebound-container-identity')
    tar = lzma.decompress(compressed, format=lzma.FORMAT_XZ) + bytes(10240)
    extended = lzma.compress(tar, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=6)
    repartition(root, extended, tar_bytes=len(tar), tar_sha256=reader.sha(tar))
    reject('extra-TAR-zero-record-with-rebound-container-identity', root, ValueError, 'complete selected census and exact zero TAR terminator')
    for name, digest in bound.items():
        reader.regular(Path(name), digest)
    report = dict(schema='heptatorch.f64_current279.selected-records-negative-controls.v1',
                  status='PASS_ALL_SIX_ISOLATED_SERIALIZATION_REFUSALS', controls=results,
                  complete_original_bundle_unchanged=True, original_bound_file_count=len(bound),
                  native_or_Torch_or_compiler_executed=False, archived_source_executed=False,
                  numerical_qualification_reexecuted=False)
    raw = encoded(report)
    put(Q / 'negative-controls.json', raw)
    print(json.dumps(dict(status=report['status'], controls=len(results), bytes=len(raw),
                         sha256=reader.sha(raw), path=str(Q / 'negative-controls.json')), sort_keys=True))


if __name__ == '__main__':
    main()
