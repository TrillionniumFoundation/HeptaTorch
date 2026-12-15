#!/usr/bin/env python3
"""Restore every exact UTF8 member from the bounded immutable source carrier."""
import base64
import hashlib
import json
from pathlib import Path,PurePosixPath
import sys
import zlib

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def main():
    manifest=Path(sys.argv[1]).resolve(strict=True);parts=Path(sys.argv[2]).resolve(strict=True);out=Path(sys.argv[3])
    m=json.loads(manifest.read_bytes());expected=[];offset=0
    for i,row in enumerate(m['parts']):
        assert row['index']==i and row['offset']==offset
        raw=(parts/row['path']).read_bytes()
        assert pin(raw)=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')}
        expected.append(raw);offset+=len(raw)
    encoded=b''.join(expected);assert pin(encoded)==m['carrier']
    compressed=base64.b64decode(encoded,validate=True);assert pin(compressed)==m['compressed']
    decoder=zlib.decompressobj();raw=decoder.decompress(compressed,m['expanded_max_bytes']+1)
    assert len(raw)==m['expanded_max_bytes']and decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data
    assert decoder.flush()==b''and pin(raw)==m['raw']
    payload=json.loads(raw);assert payload['schema']=='heptatorch.formal2075.full-source-package-and-local-actual.v1'
    files=payload['files'];assert len(files)==m['member_count']
    assert not out.exists();out.mkdir(mode=0o700,parents=True)
    result={}
    for name,text in files.items():
        path=PurePosixPath(name);assert str(path)==name and not path.is_absolute()and '..'not in path.parts
        target=out.joinpath(*path.parts);target.parent.mkdir(parents=True,exist_ok=True);body=text.encode('utf-8')
        with target.open('xb')as stream:stream.write(body)
        assert target.read_bytes()==body;result[name]=pin(body)
    result=dict(schema='heptatorch.formal2075.assembler-result.v1',status='PASS_ALL_WHOLE_UTF8_MEMBERS',raw=m['raw'],parts=len(expected),files=result)
    report=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with (out/'assembler-result.json').open('xb')as stream:stream.write(report)
    print(json.dumps(dict(status=result['status'],members=len(files),raw_bytes=len(raw),result=pin(report)),sort_keys=True))

if __name__=='__main__':main()
