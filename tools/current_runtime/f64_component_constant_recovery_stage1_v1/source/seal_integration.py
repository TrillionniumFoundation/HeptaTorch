"""Lossless, streaming custody for explicitly listed integration roots and inputs."""
import argparse
import collections
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import time

FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def physical(path):
    s=path.lstat();assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
    return {k:getattr(s,k)for k in FIELDS}
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:assert f.write(raw)==len(raw);f.flush();os.fsync(f.fileno())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);begin=time.monotonic();plan_raw=a.plan.read_bytes();plan=json.loads(plan_raw)
    rows=[];empty=[];snapshots={};seenlogical=set();groups=collections.defaultdict(list)
    for root in plan['roots']:
        source=Path(root['source']).resolve(strict=True);prefix=root['logical'];assert not PurePosixPath(prefix).is_absolute() and '..'not in PurePosixPath(prefix).parts
        if source.is_file():files=[source]
        else:
            files=sorted(q for q in source.rglob('*')if q.is_file());snapshots[str(source)]={str(q.relative_to(source))for q in files}
            for d in [source]+sorted(q for q in source.rglob('*')if q.is_dir()):
                if not any(d.iterdir()):empty.append(prefix+('/'+d.relative_to(source).as_posix()if d!=source else ''))
        for path in files:
            logical=prefix if source.is_file()else prefix+'/'+path.relative_to(source).as_posix()
            assert logical not in seenlogical;seenlogical.add(logical)
            before=physical(path);raw=path.read_bytes();assert physical(path)==before
            row={'logical':logical,'original':str(path),**pin(raw),'mode':stat.S_IMODE(before['st_mode']),'physical':before}
            rows.append(row);groups[row['sha256']].append(row)
    rows.sort(key=lambda r:r['logical']);index={'schema':'heptatorch.complete-originals.cas-index.v1','roots':plan['roots'],'count':len(rows),'bytes':sum(r['bytes']for r in rows),'files':rows,'empty_directories':sorted(empty),'scope_notes':plan['scope_notes']}
    index_raw=enc(index);write(a.output/'index.json',index_raw)
    archive=a.output/'complete-originals.tar.xz';tarhash=hashlib.sha256();tarn=0
    compressor=lzma.LZMACompressor(format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=3)
    with archive.open('xb')as out:
        class Sink:
            def write(self,raw):
                nonlocal tarn
                tarhash.update(raw);tarn+=len(raw);data=compressor.compress(raw)
                if data:assert out.write(data)==len(data)
                return len(raw)
            def flush(self):pass
        with tarfile.open(fileobj=Sink(),mode='w|',format=tarfile.PAX_FORMAT)as tf:
            def member(name,raw):
                info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname='';tf.addfile(info,io.BytesIO(raw))
            member('index.json',index_raw)
            for sha in sorted(groups):
                row=groups[sha][0];path=Path(row['original']);assert physical(path)==row['physical'];raw=path.read_bytes();assert pin(raw)=={k:row[k]for k in ('bytes','sha256')};assert physical(path)==row['physical'];member('blobs/'+sha,raw)
        data=compressor.flush();assert out.write(data)==len(data);out.flush();os.fsync(out.fileno())
    compressed=archive.read_bytes();decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);h=hashlib.sha256();n=0
    for at in range(0,len(compressed),65536):
        assert not decoder.eof;data=decoder.decompress(compressed[at:at+65536],max_length=1048576)
        while True:
            h.update(data);n+=len(data);assert n<=tarn
            if decoder.eof or decoder.needs_input:break
            data=decoder.decompress(b'',max_length=1048576)
        assert not decoder.unused_data
    assert decoder.eof and decoder.check==lzma.CHECK_CRC64 and n==tarn and h.hexdigest()==tarhash.hexdigest()
    archive_physical=physical(archive);restored_members=0
    with tarfile.open(archive,'r|xz')as tf:
        for member in tf:
            assert member.isfile();raw=tf.extractfile(member).read()
            if member.name=='index.json':assert raw==index_raw;continue
            assert member.name.startswith('blobs/');sha=member.name[6:];assert sha in groups
            assert pin(raw)=={k:groups[sha][0][k]for k in ('bytes','sha256')}
            for row in groups[sha]:
                path=Path(row['original']);assert physical(path)==row['physical'];assert path.read_bytes()==raw;assert physical(path)==row['physical'];restored_members+=1
    assert restored_members==len(rows) and physical(archive)==archive_physical
    for root,names in snapshots.items():assert {str(q.relative_to(root))for q in Path(root).rglob('*')if q.is_file()}==names
    report={'status':'PASS_COMPLETE_STREAMING_ARCHIVE','original_files':len(rows),'original_bytes':index['bytes'],
            'unique_blobs':len(groups),'unique_bytes':sum(v[0]['bytes']for v in groups.values()),
            'index':pin(index_raw),'archive':pin(compressed),'tar':{'bytes':tarn,'sha256':tarhash.hexdigest()},
            'all_original_bytes_modes_and_physical_unchanged':True,'full_container_single_EOF_CRC64':True,
            'all_complete_members_redecoded_and_compared':True,'plan':pin(plan_raw),
            'elapsed_seconds':time.monotonic()-begin,'new_native_execution':False,'new_Torch_execution':False}
    write(a.output/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
