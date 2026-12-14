#!/usr/bin/env python3
"""Freeze completed1556 source and smoke records; do not consume ongoing runs."""
from pathlib import Path
import base64,hashlib,json,zlib

HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    report=json.loads((HERE/'model-wide-smoke-v1/report.json').read_bytes());owners=[]
    for row in report['whole_Owners']:
        raw=(HERE/'model-wide-smoke-v1'/row['compressed']['path']).read_bytes()
        need(pin(raw)=={k:row['compressed'][k]for k in ('bytes','sha256','git_blob_sha1')},'compressed full pin')
        d=zlib.decompressobj();whole=d.decompress(raw,row['whole']['bytes']+1)
        need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(whole)==row['whole'],'whole Owner stream')
        owners.append(dict(row,data_base64=base64.b64encode(raw).decode()))
    archive=js(dict(schema='heptatorch.complete-local-model-owner-archive.v1',owners=owners,full_raw_bytes=sum(x['whole']['bytes']for x in owners),source_model_report=pin((HERE/'model-wide-smoke-v1/report.json').read_bytes()),HIA_execution_not_repeated=True))
    with(HERE/'model-wide-smoke-v1/whole-Owners.json').open('xb')as f:f.write(archive)
    files=[]
    roots=[HERE/'source-v4',HERE/'original-parser-basis',HERE/'model-wide-smoke-v1']
    paths=[p for p in HERE.iterdir()if p.is_file()and p.name not in {'prepare_version_probe.py','publication-pack.json'}]
    paths += [p for root in roots for p in root.rglob('*')if p.is_file()and '__pycache__'not in p.parts and p.suffix!='.zlib']
    for p in sorted(paths):
        name=p.relative_to(HERE).as_posix()
        if name=='source-v4/aggregate.hepta':continue
        b=p.read_bytes();files.append(dict(path=name,text=b.decode(),**pin(b)))
    a=(HERE/'source-v4/aggregate.hepta').read_bytes();r=(HERE/'source-v4-reproduced/aggregate.hepta').read_bytes();need(a==r,'complete portable reproduction')
    result=dict(schema='heptatorch.floating1556.complete-source-smoke-publication.v1',files=files,whole_aggregate=dict(path='source-v4/aggregate.hepta',**pin(a)),whole_aggregate_parent_git='2266f170119869ce4e92df3c1c64c57b06e6a74f',whole_aggregate_reconstruct_from='source-v4/whole-derivation.json',source_files=len(files)+1,smoke_cases=[24,36],late_rollback_cases=[24,36],remaining46_not_complete_claimed=True,native_Torch_H_execution=False)
    raw=js(result)
    with(HERE/'publication-pack.json').open('xb')as f:f.write(raw)
    print(json.dumps(dict(files=len(files)+1,pack=pin(raw),aggregate=pin(a),complete_Owners=len(owners)),sort_keys=True))
if __name__=='__main__':main()
