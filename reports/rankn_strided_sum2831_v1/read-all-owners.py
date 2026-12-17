#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import json
from pathlib import Path

def need(value,message):
    if not value:raise ValueError(message)

def check(actual):
    index_path=actual/'owner-snapshots.json';original=index_path.read_bytes();rows=json.loads(original)
    expected={}
    for row in rows:
        sha=row['sha256'];size=row['bytes']
        need(len(sha)==64 and size>=0,'complete owner identity')
        need(sha not in expected or expected[sha]==size,'one exact length per owner SHA')
        expected[sha]=size
    files=sorted((actual/'owners').glob('*.bin.gz'))
    need({p.name[:-7] for p in files}==set(expected),'exact full unique owner population')
    total=0
    for path in files:
        before=path.stat();digest=hashlib.sha256();size=0
        with gzip.open(path,'rb') as stream:
            while True:
                chunk=stream.read(1<<20)
                if not chunk:break
                size+=len(chunk);digest.update(chunk)
        after=path.stat()
        need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==
             (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),
             'complete capsule unchanged while fully reading')
        sha=path.name[:-7]
        need(digest.hexdigest()==sha and size==expected[sha],'whole expanded bytes, SHA, CRC and EOF')
        total+=size
    need(index_path.read_bytes()==original,'entire reference index unchanged')
    report=json.loads((actual/'report.json').read_bytes())
    need(report['owner_snapshots']==len(rows) and report['owner_logical_bytes']==sum(row['bytes']for row in rows),
         'all original logical observation counters reproduced')
    return dict(actual_root=str(actual),unique_capsules=len(files),unique_expanded_bytes=total,
                owner_observations=len(rows),logical_referenced_bytes=sum(row['bytes']for row in rows),
                original_index_sha256=hashlib.sha256(original).hexdigest(),
                all_paths_lengths_SHA256_GZIP_CRC_and_EOF_verified=True)

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--root',type=Path,required=True)
    args=parser.parse_args();root=args.root.resolve(strict=True)
    names=('special48','strided72','rankn96','zero_rank72','zero_axis120','inline_view216')
    reports=[]
    for name in names:
        actual=root/name/'native-v1/actual'
        result=check(actual);result['population']=name;reports.append(result)
        print(json.dumps(result),flush=True)
    summary=dict(status='PASS_ALL_COMBINED2831_REGRESSION_ORIGINAL_OWNER_CAPSULES',populations=reports,
        unique_capsules=sum(r['unique_capsules']for r in reports),
        unique_expanded_bytes=sum(r['unique_expanded_bytes']for r in reports),
        owner_observations=sum(r['owner_observations']for r in reports),
        logical_referenced_bytes=sum(r['logical_referenced_bytes']for r in reports),
        full_pytorch_rewrite_complete=False)
    with (root/'complete-owner-readback.json').open('x')as stream:
        json.dump(summary,stream,sort_keys=True,indent=2);stream.write('\n')

if __name__=='__main__':main()
