#!/usr/bin/env python3
"""Repack one immutable complete ZIP without changing its original files."""
import argparse
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import tarfile
import zipfile

def need(ok, message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def digest(path):
    h = hashlib.sha256(); size = 0
    with path.open('rb') as stream:
        while block := stream.read(1 << 20): h.update(block); size += len(block)
    return dict(bytes=size, sha256=h.hexdigest())
def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and path.resolve(strict=True) == path,
         'one canonical physical original archive')
    return {k:getattr(s,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
def safe(name):
    p = PurePosixPath(name)
    need(name and str(p) == name and not p.is_absolute() and '..' not in p.parts and '\\' not in name,
         'canonical contained member')
def save(path, value):
    with path.open('x') as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False); stream.write('\n')
        stream.flush(); os.fsync(stream.fileno())
def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--source-sha256',required=True)
    p.add_argument('--manifest-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    a = p.parse_args()
    source = a.source.absolute(); before = physical(source); source_pin = digest(source)
    need(source_pin['sha256'] == a.source_sha256 and physical(source) == before,'fixed whole original ZIP')
    need(source_pin == dict(bytes=170704730,sha256='129aef6043c0ecd0aef29fe7b8920c0cb9a9c75cdfc64eb3a7dc3586c0970d9f')
         and a.manifest_sha256 == '92c924c5298dbc2b79f8a1cf9dbdc13d9edd4d229f9327b51c242b189d07e475',
         'fixed complete actual remaining35 original ZIP and manifest')
    output = a.output.absolute()
    need(not output.exists() and output.resolve() == output and not source.is_relative_to(output),'new disjoint destination')
    output.mkdir(parents=True)
    producer = Path(__file__).read_bytes(); (output/'producer.py').write_bytes(producer)
    archive = output/'HeptaTorch_Generator131_LookupRemaining35_CompleteOriginals_v1.tar.xz'
    with zipfile.ZipFile(source) as z:
        manifest_raw = z.read('manifest.json')
        need(sha(manifest_raw) == a.manifest_sha256,'whole original unmodified manifest')
        manifest = json.loads(manifest_raw); rows = manifest['members']
        need(len(manifest_raw) == 32093139 and manifest['original_files'] == 49152
             and manifest['original_bytes'] == 430916582,
             'complete original remaining35 member census and byte extents')
        names = [r['name'] for r in rows]
        need(len(names) == len(set(names)) == manifest['original_files'],'entire original member census')
        need(set(z.namelist()) == set(names)|{'manifest.json'} and len(z.infolist()) == len(rows)+1,'no duplicate or extra ZIP entries')
        need(sum(r['bytes'] for r in rows) == manifest['original_bytes'],'all original byte extents')
        need(shutil.disk_usage(output).free > 20*(1<<30)+2*manifest['original_bytes'],'original preservation space floor')
        (output/'manifest.json').write_bytes(manifest_raw)
        with archive.open('xb') as raw:
            with lzma.LZMAFile(raw,'w',format=lzma.FORMAT_XZ,preset=7,check=lzma.CHECK_CRC64) as xz:
                with tarfile.open(fileobj=xz,mode='w|',format=tarfile.PAX_FORMAT) as tar:
                    for row in rows:
                        name = row['name']; safe(name); info = z.getinfo(name)
                        need(stat.S_ISREG(info.external_attr >> 16)
                             and stat.S_IMODE(info.external_attr >> 16) == row['mode']
                             and info.file_size == row['bytes'],'complete original ZIP type/mode/extent')
                        body = z.read(name)
                        need(len(body) == row['bytes'] and sha(body) == row['sha256'],'entire original member SHA and CRC through EOF')
                        member = tarfile.TarInfo(name); member.size = len(body); member.mode = row['mode']
                        tar.addfile(member,io.BytesIO(body))
                    member = tarfile.TarInfo('manifest.json'); member.size = len(manifest_raw); member.mode = 0o644
                    tar.addfile(member,io.BytesIO(manifest_raw))
            raw.flush(); os.fsync(raw.fileno())
        need(z.testzip() is None,'all original ZIP CRCs')
    seen = set()
    with lzma.open(archive,'rb') as xz:
        with tarfile.open(fileobj=xz,mode='r|') as tar:
            expected = {r['name']:r for r in rows}
            for member in tar:
                need(member.isfile() and member.name not in seen,'all and only ordinary distinct TAR members')
                seen.add(member.name); body = tar.extractfile(member).read()
                if member.name == 'manifest.json':
                    need(body == manifest_raw and member.mode == 0o644,'byte-identical entire original manifest')
                else:
                    need(member.name in expected,'no additional original file')
                    row = expected[member.name]
                    need(len(body) == row['bytes'] and sha(body) == row['sha256']
                         and member.mode == row['mode'],'every original whole SHA/mode after XZ readback')
        need(not xz.read().strip(b'\0'),'only TAR padding follows complete members')
    need(seen == set(names)|{'manifest.json'},'complete49153 logical member coverage')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ); decoded = 0
    with archive.open('rb') as stream:
        while chunk := stream.read(1 << 20):
            need(not decoder.eof,'no concatenated stream after XZ EOF')
            block = decoder.decompress(chunk,max_length=1 << 20); decoded += len(block)
            while not decoder.needs_input and not decoder.eof:
                block = decoder.decompress(b'',max_length=1 << 20); decoded += len(block)
            need(not decoder.unused_data,'no bytes after the one original XZ stream')
    need(decoder.eof and decoder.check == lzma.CHECK_CRC64 and not decoder.unused_data,'full XZ CRC64 and exact EOF')
    need(physical(source) == before and digest(source) == source_pin,'whole original ZIP physically unchanged after all reads')
    result = dict(schema='heptatorch.complete-original-zip-to-xz.v1',
        status='PASS_ALL_ORIGINAL_BYTES_MODES_MANIFEST_CRC64_EOF_AND_UNCHANGED_ZIP',
        source_archive=dict(path=str(source),**source_pin),source_physical=before,
        archive=dict(path=str(archive),**digest(archive)),producer=dict(bytes=len(producer),sha256=sha(producer)),
        original_manifest=dict(bytes=len(manifest_raw),sha256=sha(manifest_raw)),
        original_files=len(rows),original_bytes=manifest['original_bytes'],archive_members=len(seen),tar_bytes=decoded,
        original_zip_unchanged=True,original_file_bytes_and_modes_unchanged=True,
        original_outcomes_reclassified=False,native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
    save(output/'readback.json',result)
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__ == '__main__': main()
