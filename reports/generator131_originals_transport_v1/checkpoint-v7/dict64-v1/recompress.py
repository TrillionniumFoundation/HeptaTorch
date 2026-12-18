#!/usr/bin/env python3
"""Create additional lossless XZ transports; never modify the fixed old archives."""
import gzip
import hashlib
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import tarfile
import time
import traceback

ROOT = Path('/tmp/heptatorch-original131-dict64-transport-c10d-v1')
FLOOR = 20 * 1024**3
CHUNK = 1024**2
INPUTS = [
    dict(tag='original96', path='/tmp/heptatorch-generator131-lookup-hoist-preserved-xz-c10d-v2/HeptaTorch_Generator131_LookupHoist_DesktopOriginal96_CompleteOriginals_v2.tar.xz', bytes=17228048, sha256='47de50ee215b99696cff4a656bd5375e89cc7a8c4ed6836697f1b94973644e39', version='2050:37394684:17228048:1797528104097227439:1797528104097227439'),
    dict(tag='remaining35', path='/tmp/heptatorch-generator131-lookup-remaining35-xz-c10d-v1/results-v1/HeptaTorch_Generator131_LookupRemaining35_CompleteOriginals_v1.tar.xz', bytes=25427884, sha256='283e8b53b47ed981f535dec95e21c496ddbcfecdf0d286b4a2920feb11b9892a', version='2050:37015925:25427884:1797530594429715050:1797530594429715050'),
]

def need(ok, why):
    if not ok:
        raise ValueError(why)

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def physical(path):
    s = path.stat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink == 1,
         'one unchanged regular archive inode')
    return dict(dev=s.st_dev, ino=s.st_ino, bytes=s.st_size, mode=stat.S_IMODE(s.st_mode),
                mtime_ns=s.st_mtime_ns, ctime_ns=s.st_ctime_ns, nlink=s.st_nlink)

def version(s):
    return ':'.join(str(s[x]) for x in ('dev', 'ino', 'bytes', 'mtime_ns', 'ctime_ns'))

def write(path, raw):
    with path.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

class Reader:
    def __init__(self, stream, sink=None):
        self.stream, self.sink = stream, sink
        self.h, self.n = hashlib.sha256(), 0
    def read(self, size=-1):
        raw = self.stream.read(size)
        self.h.update(raw)
        self.n += len(raw)
        if raw and self.sink is not None:
            self.sink(raw)
        return raw

def census(reader):
    rows = {}
    with tarfile.open(fileobj=reader, mode='r|', bufsize=CHUNK) as archive:
        for member in archive:
            name = member.name
            path = PurePosixPath(name)
            need(not path.is_absolute() and '..' not in path.parts and '\0' not in name,
                 'safe original member name')
            need(name not in rows, 'unique complete original member population')
            row = dict(type=member.type.decode('latin1'), bytes=member.size, mode=member.mode,
                       uid=member.uid, gid=member.gid, uname=member.uname, gname=member.gname,
                       mtime=member.mtime, linkname=member.linkname, pax_headers=member.pax_headers)
            if member.isfile():
                h, count = hashlib.sha256(), 0
                with archive.extractfile(member) as source:
                    while True:
                        block = source.read(CHUNK)
                        if not block:
                            break
                        h.update(block)
                        count += len(block)
                need(count == member.size, 'complete member bytes and EOF')
                row['sha256'] = h.hexdigest()
            else:
                need(member.isdir() or member.issym() or member.islnk(),
                     'only original file, directory and link metadata; no extraction')
            rows[name] = row
    while reader.read(CHUNK):
        pass
    return rows, dict(bytes=reader.n, sha256=reader.h.hexdigest())

def strict_xz(path, expected_tar):
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    h, size = hashlib.sha256(), 0
    with path.open('rb') as source:
        while True:
            chunk = source.read(CHUNK)
            if not chunk:
                break
            need(not decoder.eof, 'no appended XZ stream or trailing bytes')
            block = decoder.decompress(chunk, max_length=CHUNK)
            h.update(block); size += len(block)
            while not decoder.eof and not decoder.needs_input:
                block = decoder.decompress(b'', max_length=CHUNK)
                h.update(block); size += len(block)
            need(not decoder.unused_data, 'exact single XZ stream EOF')
    need(decoder.eof and decoder.check == lzma.CHECK_CRC64,
         'complete CRC64 XZ stream and EOF')
    need(dict(bytes=size, sha256=h.hexdigest()) == expected_tar,
         'strict full XZ decode reproduces every original TAR byte')

def one(row):
    source = Path(row['path'])
    need(source.resolve(strict=True) == source, 'canonical unchanged original archive path')
    before = physical(source)
    need(version(before) == row['version'] and before['bytes'] == row['bytes'],
         'original archive version and size')
    need(digest(source) == row['sha256'] and physical(source) == before,
         'entire fixed old compressed SHA and unchanged physical identity')
    need(shutil.disk_usage(ROOT).free >= FLOOR + row['bytes'] + 4 * CHUNK,
         '20 GiB retained free floor before new compressed transport')
    output = ROOT / (row['tag'] + '-same-tar-dict64-transport-v1.tar.xz')
    compressor = lzma.LZMACompressor(format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64,
                                    preset=9)
    start = time.monotonic()
    with output.open('xb') as destination:
        def sink(raw):
            block = compressor.compress(raw)
            if block:
                destination.write(block)
            need(shutil.disk_usage(ROOT).free >= FLOOR, '20 GiB floor during compression')
        with lzma.open(source, 'rb') as decoded:
            original_rows, original_tar = census(Reader(decoded, sink))
        destination.write(compressor.flush())
        destination.flush()
        os.fsync(destination.fileno())
    strict_xz(source, original_tar)
    with lzma.open(output, 'rb') as decoded:
        restored_rows, restored_tar = census(Reader(decoded))
    need(restored_tar == original_tar and restored_rows == original_rows,
         'same entire TAR and all complete member bytes, modes and metadata')
    strict_xz(output, original_tar)
    need(digest(source) == row['sha256'] and physical(source) == before,
         'old archive complete bytes and physical identity remain unchanged')
    new = dict(path=str(output), bytes=output.stat().st_size, sha256=digest(output),
               physical=physical(output))
    new['version'] = version(new['physical'])
    members = encoded(original_rows)
    packed = gzip.compress(members, compresslevel=9, mtime=0)
    manifest = ROOT / (row['tag'] + '-all-original-members.json.gz')
    write(manifest, packed)
    need(gzip.decompress(manifest.read_bytes()) == members, 'complete member manifest readback')
    result = dict(status='PASS_ADDITIONAL_TRANSPORT_SAME_FULL_TAR_AND_ALL_ORIGINAL_MEMBERS',
                  original=row, original_physical=before, additional_transport=new,
                  complete_tar=original_tar, members=len(original_rows),
                  regular_files=sum(x['type'] in ('0', '\0', '7') for x in original_rows.values()),
                  manifest=dict(path=str(manifest), bytes=len(packed), sha256=digest(manifest),
                                raw_bytes=len(members), raw_sha256=hashlib.sha256(members).hexdigest()),
                  old_compressed_bytes_replaced=False, numerical_reexecution=False,
                  original_qualification_reassigned=False, new_preset=9,
                  all_original_and_new_XZ_CRC64_EOF_read=True, all_member_fields_equal=True,
                  elapsed_seconds=time.monotonic()-start)
    write(ROOT / (row['tag'] + '-report.json'), encoded(result))
    print(json.dumps(result, sort_keys=True), flush=True)
    return result

def main():
    need(not ROOT.exists(), 'fresh independent additional transport directory')
    need(shutil.disk_usage(ROOT.parent).free >= FLOOR + sum(x['bytes'] for x in INPUTS),
         '20 GiB output floor')
    ROOT.mkdir()
    source = globals().get('_transport_source')
    if source is not None:
        write(ROOT / 'recompress.py', source.encode())
    report = dict(schema='heptatorch.original131.additional-dict64-transport.v1',
                  status='RUNNING', fixed_inputs=INPUTS, completed=[])
    try:
        for row in INPUTS:
            report['completed'].append(one(row))
        report['status'] = 'PASS_BOTH_ADDITIONAL_TRANSPORTS_SAME_ENTIRE_ORIGINAL_TARS'
    except BaseException:
        report['status'] = 'FAIL_ADDITIONAL_TRANSPORT_ONLY_ORIGINALS_RETAINED'
        report['error'] = traceback.format_exc()
        raise
    finally:
        write(ROOT / 'report.json', encoded(report))

if __name__ == '__main__':
    main()
