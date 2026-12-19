#!/usr/bin/env python3
"""Reassemble original native evidence without executing Torch or native code."""
import argparse,base64,hashlib,io,json,tarfile,zlib
from pathlib import Path
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--archive-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    metadata=json.loads((a.archive_directory/'reassembly.json').read_bytes())
    original=(a.archive_directory/'original-archive-report.json').read_bytes()
    need(pin(original)==metadata['original_archive_report'],'complete original archive manifest')
    report=json.loads(original);parts=[]
    for row in metadata['parts']:
        path=Path(row['path']);need(not path.is_absolute() and '..' not in path.parts and path.name==row['path'],'ordinary local part')
        raw=(a.archive_directory/path).read_bytes();need(pin(raw)==dict(bytes=row['bytes'],sha256=row['sha256']),'whole base64 part');parts.append(raw)
    compressed=base64.b64decode(b''.join(parts),validate=True);need(pin(compressed)==metadata['archive']==report['archive'],'whole original compressed bytes')
    decoder=zlib.decompressobj(16+zlib.MAX_WBITS);raw=decoder.decompress(compressed,32*1024*1024);raw+=decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(raw)==metadata['raw_tar_bytes'] and len(raw)<32*1024*1024,'single bounded gzip with CRC, ISIZE, and EOF')
    a.output.mkdir(parents=True,exist_ok=False);seen={}
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as archive:
        for member in archive:
            path=Path(member.name)
            need(member.isfile() and not path.is_absolute() and '..' not in path.parts and path.as_posix()==member.name and member.name in report['members'] and member.name not in seen,'ordinary declared member')
            data=archive.extractfile(member).read();wanted=report['members'][member.name]
            need(pin(data)==dict(bytes=wanted['bytes'],sha256=wanted['sha256']) and member.mode==wanted['original_mode'],'entire original member bytes and mode')
            output=a.output/path;output.parent.mkdir(parents=True,exist_ok=True)
            with output.open('xb') as stream:stream.write(data)
            output.chmod(member.mode);seen[member.name]=pin(data)
    need(set(seen)==set(report['members']) and len(seen)==130 and sum(r['bytes'] for r in seen.values())==14588344,'complete130 archive population')
    need(seen['native/report.json']==dict(bytes=2140300,sha256='c3116d504b471ce277293a972c7c21fb41405bd1b5547a3c0ac4ed2680e46b75'),'complete original native observation')
    need(seen['native/production-admission.json']==dict(bytes=318255,sha256='12583c273ff6d849fc2f7f2b2239867d0c3a06e0be6f35e10a6b3a9ca4a0976e'),'complete original production admission')
    print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL130_RECORDS',members=130,bytes=14588344,native=seen['native/report.json'],native_comparison='ORIGINAL_FAIL72_PRESERVED',new_native_executed=False)),flush=True)
if __name__=='__main__':main()
