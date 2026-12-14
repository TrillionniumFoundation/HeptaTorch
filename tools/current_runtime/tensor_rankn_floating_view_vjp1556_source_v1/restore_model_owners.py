#!/usr/bin/env python3
"""Restore complete finite-model Owners without executing candidate code."""
from pathlib import Path
import base64,hashlib,json,sys,zlib

def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def main():
    need(len(sys.argv)==3,'owner-archive.json fresh-output-directory')
    source=Path(sys.argv[1]);dest=Path(sys.argv[2]);archive=json.loads(source.read_bytes())
    need(archive['schema']=='heptatorch.complete-local-model-owner-archive.v1','archive schema')
    rows=archive['owners'];need(type(rows)is list and len(rows)<=1024,'finite owner population')
    decoded=[];names=set()
    for row in rows:
        name=row['compressed']['path'];need(name==Path(name).name and name not in names and name.endswith('.owner.zlib'),'unique local owner basename');names.add(name)
        raw=base64.b64decode(row['data_base64'],validate=True);need(base64.b64encode(raw).decode()==row['data_base64'],'canonical base64')
        need(pin(raw)=={k:row['compressed'][k]for k in ('bytes','sha256','git_blob_sha1')},'complete compressed pin')
        size=row['whole']['bytes'];need(type(size)is int and 0<=size<=64*1024*1024,'finite whole Owner size')
        d=zlib.decompressobj();whole=d.decompress(raw,size+1)
        need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(whole)==row['whole'],'one whole exact Owner')
        decoded.append((name,raw))
        if 'uncompressed_path'in row:
            original=row['uncompressed_path'];need(original==Path(original).name and original not in names and original.endswith('.bin'),'unique original Owner basename');names.add(original)
            decoded.append((original,whole))
    dest.mkdir(mode=0o700,exist_ok=False)
    for name,raw in decoded:
        with(dest/name).open('xb')as f:f.write(raw)
        need((dest/name).read_bytes()==raw,'whole restored bytes')
    print(json.dumps(dict(status='RESTORED_COMPLETE_MODEL_OWNER_BYTES_ONLY',files=len(decoded)),sort_keys=True))
if __name__=='__main__':main()
