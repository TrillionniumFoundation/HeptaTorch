#!/usr/bin/env python3
"""Create a complete-manifest delta from the frozen 553-file resource7 seed."""
import copy
import hashlib
import io
import json
from pathlib import Path
import tarfile

ROOT=Path(__file__).resolve().parent
PREFIX='tools/current_runtime/successor_image16_v1/'
BEFORE='80278acb9942d9b7d5ac311cbfd48b3c2f53241f6567d5e5f0650ba87490e1af'
NAMES=('command_dispatch.py','command_route_domain.py','resource_mark_owner_binding.py',
       'resource_allocation_binding.py','resource_backward_mark_domain.py',
       'resource_backward_mark_owner_binding.py','resource_backward_binding_basis.py',
       'resource_backward_integration.py','resource_backward_sources.py','prepare_resource7.py')

def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def main():
    out=ROOT/'source-v7-package';out.mkdir(exist_ok=False)
    old_raw=(ROOT/'seed-v6-manifest.json').read_bytes();assert sha(old_raw)==BEFORE
    old=json.loads(old_raw);assert len(old['files'])==553 and sum(x['bytes'] for x in old['files'].values())==10240268
    new=copy.deepcopy(old);changes={};members={}
    for name in NAMES:
        path=ROOT/name if name in ('resource_backward_integration.py','resource_backward_sources.py','prepare_resource7.py') else ROOT/'repository'/PREFIX/name
        raw=path.read_bytes();compile(raw,str(path),'exec',dont_inherit=True)
        row=dict(bytes=len(raw),sha256=sha(raw),mode=0o644);relative=PREFIX+name
        assert old['files'].get(relative)!=row
        changes[relative]=dict(before=old['files'].get(relative),after=row)
        new['files'][relative]=row;members['repository/'+relative]=raw
    assert len(changes)==10 and sum(v['before'] is None for v in changes.values())==5
    new.update(file_count=len(new['files']),files_count=len(new['files']),bytes=sum(x['bytes'] for x in new['files'].values()),
        previous_manifest_sha256=BEFORE,native_execution_performed=False)
    new['explicit_source_changes']={name:new['files'][name] for name in sorted(set(old['explicit_source_changes'])|set(changes))}
    new['previous_top_level_count_metadata']=dict(file_count=old['file_count'],files_count=old['files_count'],bytes=old['bytes'],
        actual_files_dictionary_count=553,actual_files_dictionary_bytes=10240268,old_original_manifest_preserved_unchanged=True)
    new_raw=enc(new);after=sha(new_raw)
    delta=dict(schema='heptatorch.original7.complete-v7-source-delta.v1',before_manifest_sha256=BEFORE,after_manifest_sha256=after,
        before_members=553,after_members=558,files=changes,original194_manifest_retained=True,
        original37_and_original24_predicates_retained=True,native_executed=False)
    assert len(new['files'])==558
    members['seed-manifest.json']=new_raw;members['delta-manifest.json']=enc(delta)
    members['run_resource7_v7.py']=(ROOT/'run_resource7.py').read_bytes()
    members['runner-v7-inverse.json']=(ROOT/'final-source-controls-v2/run_resource7.py.inverse.json').read_bytes()
    runner=json.loads(members['runner-v7-inverse.json'])
    assert runner['actual_sha256']==sha(members['run_resource7_v7.py'])
    assert runner['original_sha256']==sha((ROOT/'before-run_resource7.py').read_bytes())
    archive=out/'resource7-v7-source-update.tar.xz'
    with tarfile.open(archive,'x:xz',format=tarfile.PAX_FORMAT,preset=6) as stream:
        for name,raw in sorted(members.items()):
            item=tarfile.TarInfo(name);item.size=len(raw);item.mode=0o644;item.mtime=0;item.uid=item.gid=0
            stream.addfile(item,io.BytesIO(raw))
    restored={}
    with tarfile.open(archive,'r:xz') as stream:
        for member in stream:
            assert member.isfile() and member.name not in restored and member.mode==0o644
            restored[member.name]=stream.extractfile(member).read()
    assert restored==members
    for name in ('seed-manifest.json','delta-manifest.json','runner-v7-inverse.json'):(out/name).write_bytes(members[name])
    report=dict(schema='heptatorch.original7.v7-source-package.v1',archive=dict(path=str(archive),bytes=archive.stat().st_size,sha256=sha(archive.read_bytes())),
        whole_original_manifest_sha256=BEFORE,new_manifest_sha256=after,new_seed_files=558,new_seed_bytes=new['bytes'],
        original_seed_files=553,added_files=5,modified_files=5,complete_tar_readback=True,
        members={name:dict(bytes=len(raw),sha256=sha(raw),mode=0o644) for name,raw in sorted(members.items())},
        source_only=True,actual_original7_executed=False)
    (out/'source-v7-package.json').write_bytes(enc(report));print(json.dumps({k:report[k] for k in ('archive','new_manifest_sha256','new_seed_files','new_seed_bytes')},sort_keys=True))

if __name__=='__main__':main()
