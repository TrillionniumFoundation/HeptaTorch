#!/usr/bin/env python3
"""Restore only the 41 pinned audit/actual files, with no evidence-code execution."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path,PurePosixPath
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def main():
    p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);q=p.parse_args()
    mr=(q.package/'MANIFEST.json').read_bytes();need(pin(mr)=={'bytes':9952,'sha256':'a3dacfddfdd99d10612bc6de2fb5634ccac81d72d8f1196431bc2758d8bbe7ef'},'exact complete manifest');m=json.loads(mr);chunks=[];offset=0
    for i,row in enumerate(m['parts']):
        b=(q.package/row['name']).read_bytes();need(pin(b)=={k:row[k]for k in ('bytes','sha256')},'whole part pin');v=json.loads(b)
        need(v['index']==i and v['offset']==offset and len(v['data_base64'])==row['data_base64_characters'],'complete ordered base64 parts');chunks.append(v['data_base64']);offset+=len(chunks[-1])
    compressed=base64.b64decode(''.join(chunks),validate=True);need(pin(compressed)==m['compressed'],'complete compressed pin')
    d=zlib.decompressobj();raw=d.decompress(compressed,m['decoded']['bytes']+1)
    need(len(raw)==m['decoded']['bytes'] and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b'','one complete bounded zlib stream');need(pin(raw)==m['decoded'],'whole decoded SHA')
    doc=json.loads(raw.decode('utf-8'));need(len(doc['files'])==41 and doc['original3043_qualification']is None,'complete original41 only')
    pending={}
    for row,expect in zip(doc['files'],m['preserved_members']):
        name=row['path'];p=PurePosixPath(name);need(name==str(p)and not p.is_absolute()and '..'not in p.parts and '\\'not in name and name not in pending,'safe unique complete relative path')
        b=row['whole_utf8'].encode();need(pin(b)=={k:row[k]for k in ('bytes','sha256')}=={k:expect[k]for k in ('bytes','sha256')}and name==expect['path'],'whole original UTF8 bytes');pending[name]=b
    need(not q.output.exists(),'fresh evidence restoration');q.output.mkdir(parents=True)
    for name,b in pending.items():
        target=q.output/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb')as f:f.write(b)
    need(all((q.output/n).read_bytes()==b for n,b in pending.items()),'all exact restoration reads')
    print(json.dumps({'status':'PASS_COMPLETE41_RESTORATION_ONLY','files':len(pending),'raw_member_bytes':sum(len(b)for b in pending.values()),'decoded':pin(raw),'original3043_qualification':None},sort_keys=True))
if __name__=='__main__':main()
