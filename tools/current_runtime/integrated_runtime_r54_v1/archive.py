#!/usr/bin/env python3
"""Preserve every unified-source controller record and proof with whole-member readback."""
import argparse, hashlib, io, json, shutil, tarfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(),
                git_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
    if not v: raise ValueError(m)

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--work-root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True); args=parser.parse_args()
    root=args.work_root.resolve(); out=args.output.resolve()
    need(not out.exists() and out!=root, 'fresh publication directory')
    source=json.loads((root/'source-v1/SOURCE_INDEX.json').read_bytes())
    need(pin((root/'source-v1/SOURCE_INDEX.json').read_bytes())['sha256']==
         '2c09dfcb6810f219cc2f601c61cc36bfee7dedd26a78875dec8ab3f3a74a118e','exact qualified source index')
    report=json.loads((root/'source-v1/REPORT.json').read_bytes())
    need(report['status']=='PASS_INTEGRATED_RUNTIME_SOURCE_COMPOSITION','actual source composition PASS')
    selected=[]
    for name in ('prepared-v3','prepare-attempt-v1','prepare-attempt-v2','prepare-attempt-v3',
                 'compose-attempt-v1','restore-attempt-v1'):
        directory=root/name; need(directory.is_dir(),'complete records directory '+name)
        for p in sorted(directory.rglob('*')):
            need(not p.is_symlink(),'no record symlinks')
            if p.is_file(): selected.append(p)
    for p in sorted((root/'source-v1').iterdir()):
        need(not p.is_symlink(),'no source-result symlinks')
        if p.is_file():selected.append(p)
        else:need(p.name=='candidate','no omitted source-result directory')
    for name in ('RECOVERY.json','INPUT_RECOVERY.json','ORDER_DIAGNOSTIC.json','CHANGED_FILE_DIAGNOSTIC.json'):
        selected.append(root/name)
    contents={p.relative_to(root).as_posix():p.read_bytes() for p in selected}
    need(len(contents)==len(selected),'unique complete record names')
    for name, identity in source['files'].items():
        raw=(root/'source-v1/candidate'/name).read_bytes()
        need({k:pin(raw)[k] for k in ('bytes','sha256')}==identity,'all110 source final read')
    source_names={p.relative_to(root/'source-v1/candidate').as_posix()
                  for p in (root/'source-v1/candidate').rglob('*') if p.is_file()}
    need(source_names==set(source['files']) and len(source_names)==110,'exact source population final read')
    index=dict(schema='heptatorch.integrated-runtime.records.r54.v1',files={n:pin(b) for n,b in contents.items()},
        candidate_storage='reconstructed exactly from the published complete 6ca archive and whole-function recipe',
        candidate_files=source['files'],native_executed=False,original_SOURCE_gate_executed=False)
    index_raw=enc(index);contents['ARCHIVE_INDEX.json']=index_raw
    out.mkdir(parents=True);evidence=out/'evidence';evidence.mkdir()
    archive=evidence/'SOURCE_RECORDS.tar.xz'
    with tarfile.open(archive,'w:xz',format=tarfile.USTAR_FORMAT,preset=6) as tar:
        for name,raw in sorted(contents.items()):
            info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o600
            tar.addfile(info,io.BytesIO(raw))
    seen={}
    with tarfile.open(archive,'r:xz') as tar:
        for member in tar:
            need(member.isfile() and member.name not in seen,'unique regular preserved member')
            raw=tar.extractfile(member).read();need(raw==contents[member.name],'whole member readback')
            seen[member.name]=pin(raw)
    need(set(seen)==set(contents),'complete archive member population')
    for name in ('compose.py','prepare.py','restore_base.py','archive.py','README.md'):
        raw=(HERE/name).read_bytes();(out/name).write_bytes(raw)
    copies={'PATCH_SPEC.json.xz':'prepared-v3/PATCH_SPEC.json.xz',
            'evidence/SOURCE_INDEX.json':'source-v1/SOURCE_INDEX.json',
            'evidence/REPORT.json':'source-v1/REPORT.json','evidence/PREPARED.json':'prepared-v3/PREPARED.json'}
    for name,original in copies.items():(out/name).write_bytes((root/original).read_bytes())
    readback=dict(schema='heptatorch.integrated-runtime.archive-readback.r54.v1',archive=pin(archive.read_bytes()),
        members=seen,all_members_exact_bytes=True,all110_source_final_reads=True,
        native_executed=False,original_SOURCE_gate_executed=False)
    (evidence/'ARCHIVE_READBACK.json').write_bytes(enc(readback))
    for name,raw in contents.items():
        if name!='ARCHIVE_INDEX.json':need((root/name).read_bytes()==raw,'every original record final read')
    files={p.relative_to(out).as_posix():pin(p.read_bytes()) for p in sorted(out.rglob('*')) if p.is_file()}
    delivery=dict(schema='heptatorch.integrated-runtime.delivery.r54.v1',files=files,
                  bytes=sum(v['bytes'] for v in files.values()),record_members=len(seen))
    (out/'DELIVERY.json').write_bytes(enc(delivery))
    print(json.dumps(delivery,sort_keys=True))

if __name__=='__main__':main()
