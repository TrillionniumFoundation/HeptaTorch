"""Freeze all prior H attempts with exact logical paths and deduplicated bodies."""
import argparse
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import stat
import tarfile
import time


def encoded(x):
    return (json.dumps(x, indent=2, sort_keys=True) + '\n').encode()


def physical(st):
    return [st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size,
            st.st_mtime_ns, st.st_ctime_ns]


def pin(path):
    assert not path.is_symlink()
    with path.open('rb') as stream:
        before = os.fstat(stream.fileno())
        assert stat.S_ISREG(before.st_mode)
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(65536), b''):
            h.update(chunk)
        assert physical(os.fstat(stream.fileno())) == physical(before)
    return dict(bytes=before.st_size, sha256=h.hexdigest(),
                mode=stat.S_IMODE(before.st_mode), physical=physical(before))


class Reader:
    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()
        self.count = 0

    def read(self, n=-1):
        data = self.stream.read(n)
        self.digest.update(data)
        self.count += len(data)
        return data


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--root', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    assert not a.output.exists()
    started = time.monotonic()
    selected = {x.relative_to(a.root).as_posix(): x for x in sorted(a.root.rglob('*'))
                if x.is_file() and a.output not in x.parents}
    selected['custody/seal_h_cas.py'] = Path(__file__).resolve()
    rows = [dict(path=n, original_path=str(f.resolve()), **pin(f))
            for n, f in sorted(selected.items())]
    unique = {}
    for row in rows:
        prior = unique.setdefault(row['sha256'], row)
        assert prior['bytes'] == row['bytes']
    index = dict(schema='heptatorch.retained-layout.complete-cas-index.v1',
                 members=rows, members_count=len(rows), unique_bodies=len(unique),
                 original_bytes=sum(r['bytes'] for r in rows),
                 unique_bytes=sum(r['bytes'] for r in unique.values()),
                 original_physical_identities_are_historical=True,
                 source33_qualified=False, original35_qualified=False, default_qualified=False)
    a.output.mkdir(parents=True)
    index_raw = encoded(index)
    (a.output/'complete-originals-index.json').write_bytes(index_raw)
    archive = a.output/'complete-originals.cas.tar.xz'
    with archive.open('xb') as raw:
        with lzma.LZMAFile(raw, 'w', format=lzma.FORMAT_XZ,
                           check=lzma.CHECK_CRC64, preset=1) as compressed:
            with tarfile.open(fileobj=compressed, mode='w|', format=tarfile.USTAR_FORMAT) as tar:
                entry = tarfile.TarInfo('index.json')
                entry.size, entry.mode, entry.mtime = len(index_raw), 0o600, 0
                tar.addfile(entry, io.BytesIO(index_raw))
                for digest, row in sorted(unique.items()):
                    with Path(row['original_path']).open('rb') as stream:
                        assert physical(os.fstat(stream.fileno())) == row['physical']
                        reader = Reader(stream)
                        header = tarfile.TarInfo('blobs/'+digest)
                        header.size, header.mode, header.mtime = row['bytes'], 0o600, 0
                        tar.addfile(header, reader)
                        assert reader.count == row['bytes'] and reader.digest.hexdigest() == digest
                        assert physical(os.fstat(stream.fileno())) == row['physical']
    seen = set()
    with tarfile.open(archive, 'r|xz') as tar:
        first = tar.next()
        assert first.name == 'index.json' and tar.extractfile(first).read() == index_raw
        while True:
            member = tar.next()
            if member is None:
                break
            assert member.isfile() and member.name.startswith('blobs/')
            digest = member.name[6:]
            assert digest in unique and digest not in seen and member.size == unique[digest]['bytes']
            reader = Reader(tar.extractfile(member))
            while reader.read(65536):
                pass
            assert reader.count == member.size and reader.digest.hexdigest() == digest
            seen.add(digest)
    assert seen == set(unique)
    dec = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    with archive.open('rb') as stream:
        for part in iter(lambda: stream.read(65536), b''):
            assert not dec.eof
            dec.decompress(part)
    assert dec.eof and not dec.unused_data and dec.check == lzma.CHECK_CRC64
    for row in rows:
        assert pin(Path(row['original_path'])) == {k: row[k] for k in ('bytes','sha256','mode','physical')}
    transport = a.output/'transport'
    transport.mkdir()
    files = []
    with archive.open('rb') as stream:
        while True:
            data = stream.read(48000)
            if not data:
                break
            name = 'part-%05d.b64' % len(files)
            text = base64.b64encode(data)+b'\n'
            (transport/name).write_bytes(text)
            files.append(dict(path=name,bytes=len(text),sha256=hashlib.sha256(text).hexdigest(),
                              decoded_bytes=len(data),decoded_sha256=hashlib.sha256(data).hexdigest()))
    manifest = dict(schema='heptatorch.retained-layout.cas-transport.v1',
                    archive=pin(archive), index=pin(a.output/'complete-originals-index.json'), parts=files)
    (transport/'manifest.json').write_bytes(encoded(manifest))
    report = dict(status='PASS_COMPLETE_CAS_CUSTODY_AND_FULL_STREAM_READBACK',
                  members=len(rows),original_bytes=index['original_bytes'],
                  unique_bodies=len(unique),unique_bytes=index['unique_bytes'],
                  archive=pin(archive),index=pin(a.output/'complete-originals-index.json'),
                  all_originals_physically_unchanged=True, all_unique_bodies_fully_read_back=True,
                  single_xz_stream_crc64=True, elapsed_seconds=time.monotonic()-started,
                  source='f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903',
                  native='3274a6f49c9a7ce08297bfba68de6831f93a8c2dd11decd352b2eb70ba1f25e2',
                  finite_tests={'layout4':4,'mean41':41,'regressions168':168,'extra6':6},
                  baseline_native_tests={'passed':3,'total':4}, actual_torch_reference_cases=4,
                  separate_peer8_and_root92_not_in_this_archive=True,
                  source33_qualified=False, original35_qualified=False, default_qualified=False)
    (a.output/'report.json').write_bytes(encoded(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
