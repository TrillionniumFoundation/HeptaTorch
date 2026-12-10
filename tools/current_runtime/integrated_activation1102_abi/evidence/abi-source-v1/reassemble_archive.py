#!/usr/bin/env python3
"""Reassemble the exact two-part evidence archive after full hash verification."""
from pathlib import Path
import argparse,hashlib,json
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    here=Path(__file__).resolve().parent
    record=json.loads((here/'archive-split.json').read_bytes())
    assert record['schema']=='heptatorch.lossless-binary-archive-parts.v1'
    chunks=[]
    for part in record['parts']:
        data=(here/Path(part['path']).name).read_bytes()
        assert len(data)==part['bytes'] and hashlib.sha256(data).hexdigest()==part['sha256']
        chunks.append(data)
    complete=b''.join(chunks)
    assert len(complete)==record['archive_bytes']
    assert hashlib.sha256(complete).hexdigest()==record['archive_sha256']
    assert hashlib.sha1(b'blob '+str(len(complete)).encode()+b'\0'+complete).hexdigest()==record['archive_git_blob_sha1']
    destination=args.output or here/record['archive_name']
    with destination.open('xb') as stream:stream.write(complete)
    print(json.dumps({'path':str(destination),'bytes':len(complete),'sha256':hashlib.sha256(complete).hexdigest()},sort_keys=True))
if __name__=='__main__':main()
