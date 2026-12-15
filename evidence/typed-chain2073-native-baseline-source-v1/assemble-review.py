#!/usr/bin/env python3
"""Reassemble only declared immutable UTF8/base64 review parts; verify every full byte."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def need(ok,message):
    if not ok:raise AssertionError(message)
def main():
    p=argparse.ArgumentParser();p.add_argument('manifest',type=Path);p.add_argument('--parts',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    m=json.loads(a.manifest.read_bytes());need(m['schema']=='heptatorch.typed-chain2073.native-ci-review-transport.v1','exact review transport')
    encoded=bytearray();offset=0
    for i,row in enumerate(m['parts']):
        need(row['index']==i and row['offset']==offset,'all parts in exact complete order')
        name=row['name'];need(Path(name).name==name,'one local part basename')
        raw=(a.parts/name).read_bytes();need(pin(raw)==row['identity'],'complete original UTF8 part bytes/SHA/Git')
        encoded.extend(raw);offset+=len(raw)
    need(pin(encoded)==m['base64'],'whole original base64 transport')
    compressed=base64.b64decode(encoded,validate=True);need(pin(compressed)==m['compressed'],'whole compressed identity')
    decoder=zlib.decompressobj();raw=decoder.decompress(compressed,m['review']['bytes']+1)
    need(decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data,'whole bounded single zlib stream')
    need(pin(raw)==m['review'],'entire original JSON review bytes/SHA/Git')
    text=raw.decode('utf8');value=json.loads(text);need(value['schema']=='heptatorch.typed-chain2073.native-baseline-complete-review.v1','complete expected review')
    with a.output.open('xb')as f:f.write(raw)
    print(json.dumps(dict(status='PASS_WHOLE_REVIEW_RECONSTRUCTION',parts=len(m['parts']),review=m['review']),sort_keys=True))
if __name__=='__main__':main()
