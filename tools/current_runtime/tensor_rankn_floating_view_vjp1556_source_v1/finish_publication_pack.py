#!/usr/bin/env python3
"""Attach the completed wide Version probes to the frozen source/smoke pack."""
from pathlib import Path
import base64,hashlib,json,zlib

HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    initial=(HERE/'publication-pack.json').read_bytes();pack=json.loads(initial);folder=HERE/'model-wide-version-v1';report=json.loads((folder/'report.json').read_bytes());owners=[]
    for case in report['cases']:
        for row in case['whole_Owners']:
            b=(folder/row['path']).read_bytes();assert pin(b)=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')}
            z=zlib.compress(b,9);assert zlib.decompress(z)==b
            owners.append(dict(uncompressed_path=row['path'],whole=pin(b),compressed=dict(path=row['path']+'.owner.zlib',**pin(z)),data_base64=base64.b64encode(z).decode()))
    archive=js(dict(schema='heptatorch.complete-local-model-owner-archive.v1',owners=owners,source_model_report=pin((folder/'report.json').read_bytes()),full_raw_bytes=sum(x['whole']['bytes']for x in owners),HIA_execution_not_repeated=True))
    with(folder/'whole-Owners.json').open('xb')as f:f.write(archive)
    files={r['path']:r for r in pack['files']}
    paths=[HERE/'README.md',HERE/'restore_model_owners.py',HERE/'finish_publication_pack.py']+sorted(folder.glob('*.json'))
    for p in paths:
        b=p.read_bytes();name=p.relative_to(HERE).as_posix();files[name]=dict(path=name,text=b.decode(),**pin(b))
    pack.update(files=[files[n]for n in sorted(files)],source_files=len(files)+1,previous_smoke_only_pack=pin(initial),completed_real_Version_cases=[24,36],completed_real_Version_Owner_originals=8)
    raw=js(pack)
    with(HERE/'publication-pack-final.json').open('xb')as f:f.write(raw)
    print(json.dumps(dict(files=len(files)+1,pack=pin(raw),completed_Version_cases=2,complete_Version_Owners=len(owners)),sort_keys=True))
if __name__=='__main__':main()
