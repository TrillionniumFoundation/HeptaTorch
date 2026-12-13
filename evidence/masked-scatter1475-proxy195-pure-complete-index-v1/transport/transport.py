#!/usr/bin/env python3
"""Lossless read-only transport of the frozen pure13d08 evidence-file index."""
from pathlib import Path
import base64
import hashlib
import json
import os
import stat
import sys
import zlib

BLOCK=1024*1024
PART=45000

def need(value,message):
    if not value:raise ValueError(message)

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def identity(s):
    return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mode=stat.S_IMODE(s.st_mode),
                type=stat.S_IFMT(s.st_mode),links=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)

def parents(path):
    need(path.is_absolute() and '..'not in path.parts,'fixed absolute path')
    for p in reversed(path.parents):
        need(stat.S_ISDIR(p.lstat().st_mode),'ordinary directory ancestor '+str(p))

def fixed_open(row):
    p=Path(row['path']);parents(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==row['bytes']
         and stat.S_IMODE(a.st_mode)==row['mode'],'complete fixed original file metadata '+str(p))
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);stream=os.fdopen(fd,'rb')
    need(identity(os.fstat(stream.fileno()))==identity(a),'same original file descriptor')
    return p,a,stream

def check_end(path,before,stream):
    need(identity(os.fstat(stream.fileno()))==identity(before)
         and identity(path.lstat())==identity(before),'whole original file identity unchanged')

def put(path,raw):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
    s=path.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o600
                        and path.read_bytes()==raw,'whole create-only metadata output')
    return dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=0o600)

def rehash(row):
    p,a,f=fixed_open(row);digest=hashlib.sha256();total=0
    with f:
        while True:
            block=f.read(BLOCK)
            if not block:break
            digest.update(block);total+=len(block)
        check_end(p,a,f)
    need(total==row['bytes']and digest.hexdigest()==row['sha256'],'full unchanged original bytes '+str(p))
    return identity(a)

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2]==(3,12),'fixed isolated Python3.12')
    raw_config=sys.stdin.buffer.read(32769);need(len(raw_config)<=32768,'bounded exact config')
    need(hashlib.sha256(raw_config).hexdigest()=='2a7c8997ab6d698115ba601110bbcc84b73e9f08557f9a2112010bf86f05f0fa','exact reviewed config bytes')
    config=json.loads(raw_config)
    need(config['schema']=='heptatorch.masked161.pure13d08-complete-evidence-index-transport-config.v1','fixed transport schema')
    source=Path(config['source_root']);out=Path(config['output']);parents(out)
    need(source!=out and out.parent==source.parent and not out.exists(),'one independent fresh evidence transport')
    rows=config['files'];names={'complete-evidence-files.json'}
    need(len(rows)==1 and {Path(r['path']).name for r in rows}==names
         and len({r['path']for r in rows})==1 and all(Path(r['path']).parent==source and r['mode']==384 for r in rows)
         and sum(r['bytes']for r in rows)==11755150,'one exact pure evidence index and whole extent')
    need(all(type(r['bytes'])is int and 0<=r['bytes']<=11755150 and len(r['sha256'])==64 for r in rows),'bounded original file extents')
    out.mkdir(mode=0o700);records=[]
    for number,row in enumerate(rows):
        directory=out/('object-%04d'%number);directory.mkdir(mode=0o700)
        packed_path=directory/'original.zlib';p,a,stream=fixed_open(row)
        need(':'.join(str(x)for x in(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns))==row['version'],
             'exact independent file_info version before reading')
        fd=os.open(packed_path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        raw_hash=hashlib.sha256();packed_hash=hashlib.sha256();count=0;packed_count=0;compressor=zlib.compressobj(9)
        with stream,os.fdopen(fd,'wb')as output:
            while True:
                block=stream.read(BLOCK)
                if not block:break
                count+=len(block);need(count<=row['bytes'],'original read cannot exceed fixed extent')
                raw_hash.update(block);packed=compressor.compress(block)
                output.write(packed);packed_hash.update(packed);packed_count+=len(packed)
            packed=compressor.flush();output.write(packed);packed_hash.update(packed);packed_count+=len(packed)
            output.flush();os.fsync(output.fileno());check_end(p,a,stream)
        need(count==row['bytes']and raw_hash.hexdigest()==row['sha256'],'complete original file and hash')
        # Independently decode the physical zlib file with a one-MiB output bound.
        restored_hash=hashlib.sha256();restored_count=0;decoded=zlib.decompressobj();second_packed_hash=hashlib.sha256();second_packed_count=0
        with packed_path.open('rb')as f:
            while True:
                packed=f.read(BLOCK)
                if not packed:break
                second_packed_hash.update(packed);second_packed_count+=len(packed)
                pending=packed
                while True:
                    raw=decoded.decompress(pending,BLOCK);restored_hash.update(raw);restored_count+=len(raw)
                    need(restored_count<=row['bytes'],'decoded bytes cannot exceed original extent')
                    pending=decoded.unconsumed_tail
                    need(not decoded.unused_data,'exact one zlib stream with no trailing input')
                    if not pending and len(raw)<BLOCK:break
            need(decoded.eof,'complete physical zlib EOF before flush')
            need(decoded.flush()==b'','all decoded output already consumed through bounded reads')
        need(decoded.eof and not decoded.unused_data and not decoded.unconsumed_tail
             and restored_count==row['bytes']and restored_hash.hexdigest()==row['sha256']
             and second_packed_count==packed_count and second_packed_hash.digest()==packed_hash.digest(),
             'complete physical compressed and decoded roundtrip')
        parts=[];offset=0;third_hash=hashlib.sha256()
        with packed_path.open('rb')as f:
            while True:
                packed=f.read(PART)
                if not packed:break
                text=base64.b64encode(packed);need(base64.b64decode(text,validate=True)==packed,'exact base64 roundtrip')
                receipt=put(directory/('part-%04d.b64'%len(parts)),text)
                parts.append(dict(index=len(parts),offset=offset,raw_bytes=len(packed),raw_sha256=hashlib.sha256(packed).hexdigest(),**receipt))
                third_hash.update(packed);offset+=len(packed)
        need(offset==packed_count and third_hash.digest()==packed_hash.digest(),'all transport chunks cover original zlib exactly')
        need(rehash(row)==identity(a),'input fully rehashed unchanged after transport')
        records.append(dict(original=row,original_identity=identity(a),codec='zlib-base64',
            compressed_path=str(packed_path),compressed_bytes=packed_count,compressed_sha256=packed_hash.hexdigest(),
            full_stream_roundtrip=True,parts=parts))
    for record in records:
        need(rehash(record['original'])==record['original_identity'],'the original pure index rechecked after its complete transport')
    index=dict(schema='heptatorch.masked161.pure13d08-lossless-evidence-index-transport.v1',original_pure_job=config['original_pure_job'],
               original_files=1,original_bytes=11755150,raw_part_max_bytes=PART,base64_part_max_bytes=60000,files=records,
               product_or_reference_reexecuted=False,pure_reexecuted=False,restoration_executed=False,original_files_unchanged=True)
    index_pin=put(out/'index.json',encode(index));config_pin=put(out/'request-config.json',raw_config)
    report=dict(status='PASS_READ_ONLY_PURE_EVIDENCE_INDEX_LOSSLESS_TRANSPORT',original_pure_job=config['original_pure_job'],
                files=1,original_bytes=11755150,compressed_bytes=sum(r['compressed_bytes']for r in records),
                parts=sum(len(r['parts'])for r in records),index=index_pin,config=config_pin,
                full_original_and_compressed_SHA_verified=True,all_roundtrips_complete=True,
                original_files_unchanged=True,restoration_executed=False,Torch_executed=False,native_executed=False,pure_executed=False)
    report_pin=put(out/'report.json',encode(report));print(json.dumps(dict(report=report_pin,result=report),sort_keys=True),flush=True)

if __name__=='__main__':main()
