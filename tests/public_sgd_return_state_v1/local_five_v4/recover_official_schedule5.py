#!/usr/bin/env python3
"""Recover immutable original official observations from the complete original ZIP."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile
import zipfile

ZIP = (19606943, '8b06526aedd8b06246da8894b6c73155a3e6330e503c0efc06e33e986e4ab1a0')
REPORT = (15770403, 'b5290ea02b054e207c5a4cb1d6ac9cb7ce4f7df15ea378a73dc78b526851f5f5')
TARGET = 'runner-temp/successor2044-owned-sgd-reference-ci/reference/schedule5/observations.json'


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())


class DigestReader:
    def __init__(self, source):
        self.source = source
        self.digest = hashlib.sha256()
        self.count = 0

    def read(self, count=-1):
        data = self.source.read(count)
        self.count += len(data)
        self.digest.update(data)
        return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    original = args.input/'reference-zip.zip'
    report_path = args.input/'reference-report.json'
    data, metadata = original.read_bytes(), report_path.read_bytes()
    assert (len(data), hashlib.sha256(data).hexdigest()) == ZIP
    assert (len(metadata), hashlib.sha256(metadata).hexdigest()) == REPORT
    report = json.loads(metadata)
    output = args.output.absolute()
    assert output.parent.resolve(strict=True) == output.parent and not output.exists()
    output.mkdir()
    observed, selected = {}, None
    with zipfile.ZipFile(original) as zipped:
        assert set(zipped.namelist()) == {'native-evidence.tar', 'manifest.json', 'SHA256SUMS'}
        manifest_bytes = zipped.read('manifest.json')
        assert pin(manifest_bytes) == report['archive_manifest']
        sums = dict((name, digest) for digest, name in
                    (line.split() for line in zipped.read('SHA256SUMS').decode('ascii').splitlines()))
        assert sums['manifest.json'] == hashlib.sha256(manifest_bytes).hexdigest()
        with zipped.open('native-evidence.tar') as original_tar:
            stream = DigestReader(original_tar)
            with tarfile.open(fileobj=stream, mode='r|') as archive:
                for member in archive:
                    path = PurePosixPath(member.name)
                    assert not path.is_absolute() and '..' not in path.parts
                    assert member.name not in observed
                    if member.isfile():
                        source = archive.extractfile(member)
                        digest = hashlib.sha256()
                        total = 0
                        chunks = []
                        while True:
                            block = source.read(1 << 20)
                            if not block:
                                break
                            digest.update(block); total += len(block)
                            if member.name == TARGET:
                                chunks.append(block)
                        assert total == member.size
                        wanted = report['members'][member.name]
                        assert wanted['kind'] == 'file' and wanted['size'] == total
                        assert wanted['sha256'] == digest.hexdigest()
                        assert int(wanted['mode'], 8) == member.mode
                        observed[member.name] = dict(bytes=total, sha256=digest.hexdigest(), mode=member.mode)
                        if member.name == TARGET:
                            selected = b''.join(chunks)
                    elif member.issym():
                        wanted = report['members'][member.name]
                        assert wanted['kind'] == 'symlink' and wanted['target'] == member.linkname
                        assert wanted['target_sha256'] == hashlib.sha256(member.linkname.encode()).hexdigest()
                        assert int(wanted['mode'], 8) == member.mode
                        observed[member.name] = dict(symlink_target=member.linkname, materialized=False)
                    else:
                        assert member.isdir(), 'special archive objects are not materialized or followed'
                        observed[member.name] = dict(directory=True)
            while stream.read(1 << 20):
                pass
            assert stream.count == zipped.getinfo('native-evidence.tar').file_size
            assert stream.digest.hexdigest() == sums['native-evidence.tar']
        assert zipped.testzip() is None
    assert set(observed) == set(report['members']), 'the complete original archive population'
    assert selected is not None
    expected = report['retained_bodies'][TARGET]
    assert pin(selected) == {key: expected[key] for key in ('bytes', 'sha256', 'git_blob_sha1')}
    value = json.loads(selected)
    assert value['status'] == 'OBSERVED' and value['cases'] == 5 and value['steps'] == 288
    assert [len(row['steps']) for row in value['rows']] == [64, 64, 64, 64, 32]
    assert all(row['status'] == 'OBSERVED' for row in value['rows'])
    with (output/'observations.json').open('xb') as sink:
        sink.write(selected)
    receipt = dict(schema='heptatorch.original210.schedule5-recovery.v1',
                   status='PASS_COMPLETE_ORIGINAL_ZIP_AND_SELECTED_OBSERVATIONS',
                   original_zip=pin(data), original_receiver_report=pin(metadata),
                   original_tar_sha256=sums['native-evidence.tar'],
                   all_archive_members=len(observed), observation_member=TARGET,
                   observations=pin(selected), cases=5, steps=288,
                   Torch_executed=False, native_executed=False,
                   original_local_inode_equivalence_claimed=False)
    body=(json.dumps(receipt, sort_keys=True, indent=2)+'\n').encode()
    with (output/'recovery-report.json').open('xb') as sink:
        sink.write(body)
    print(json.dumps(receipt, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
