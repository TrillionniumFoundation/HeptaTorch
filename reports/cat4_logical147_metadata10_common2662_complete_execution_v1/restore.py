#!/usr/bin/env python3
"""Restore every frozen physical file and verify all archive and file identities."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tarfile
import lzma

MANIFEST_SHA='f6a9afc6cbdfca1a07b4fa10d7000707a7da1f7df1db5888424eb38d6e53a729'
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(path):
    h=hashlib.sha256();size=0
    with path.open('rb') as stream:
        while True:
            raw=stream.read(1024*1024)
            if not raw:break
            size+=len(raw);h.update(raw)
    return dict(bytes=size,sha256=h.hexdigest())
def restore(package,output):
    package=Path(package).resolve(strict=True);output=Path(output).absolute()
    manifest_raw=(package/'manifest.json').read_bytes()
    need(hashlib.sha256(manifest_raw).hexdigest()==MANIFEST_SHA,'complete pinned manifest')
    manifest=json.loads(manifest_raw)
    need(manifest['schema']=='heptatorch.common2662.complete-cat4-logical147-metadata10-archive.v1','explicit physical archive schema')
    output.mkdir(parents=True,exist_ok=False)
    joined=output/'.joined-archive.tar.xz'
    with joined.open('xb') as target:
        for row in manifest['parts']:
            need(Path(row['name']).name==row['name'],'ordinary archive part name')
            path=package/row['name'];need(path.is_file() and not path.is_symlink(),'ordinary complete archive part')
            need(identity(path)=={key:row[key] for key in ('bytes','sha256')},'complete archive part identity')
            with path.open('rb') as source:
                while True:
                    chunk=source.read(1024*1024)
                    if not chunk:break
                    target.write(chunk)
    need(identity(joined)==manifest['archive'],'entire archive concatenation identity')
    expected=manifest['files'];seen=set();total=0
    with tarfile.open(joined,mode='r|xz') as archive:
        for member in archive:
            name=member.name;relative=Path(name)
            need(member.isfile() and not relative.is_absolute() and '..' not in relative.parts,'ordinary bounded archive member')
            need(name in expected and name not in seen,'exact unique complete member census')
            row=expected[name];need(member.size==row['bytes'] and member.mode==row['mode'],'exact size and mode')
            target=output/relative;target.parent.mkdir(parents=True,exist_ok=True)
            reader=archive.extractfile(member);need(reader is not None,'complete original member stream')
            h=hashlib.sha256();size=0
            with target.open('xb') as stream:
                while True:
                    chunk=reader.read(1024*1024)
                    if not chunk:break
                    size+=len(chunk);h.update(chunk);stream.write(chunk)
            need(dict(bytes=size,sha256=h.hexdigest())=={key:row[key] for key in ('bytes','sha256')},'every original complete file restored')
            os.chmod(target,row['mode']);need(target.stat().st_mode&0o7777==row['mode'],'original file mode restored')
            seen.add(name);total+=size
    need(seen==set(expected) and len(seen)==manifest['complete_files'] and total==manifest['complete_bytes'],'whole physical population restored')
    joined.unlink()
    actual={p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()}
    need(actual==seen,'no missing or unexpected restored file')
    for name,row in expected.items():
        need(identity(output/name)=={key:row[key] for key in ('bytes','sha256')},'second complete independent file reread')
    owners={};owner_bytes=0
    expected_owners=manifest['complete_Owner_archive_files']
    actual_owners={name for name in expected if name.startswith(('cat4/original/','logical147/original/','metadata10/original/')) and name.endswith('.owner.xz')}
    need(actual_owners==set(expected_owners) and len(actual_owners)==457,'all457 complete captured original Owner XZ files')
    for name in sorted(actual_owners):
        packed=(output/name).read_bytes();decoder=lzma.LZMADecompressor();raw=decoder.decompress(packed)
        row=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        need(decoder.eof and not decoder.unused_data and row==expected_owners[name],
             'whole original Owner XZ CRC exact EOF and logical byte identity')
        if not name.startswith('cat4/'):
            need(Path(name).name==row['sha256']+'.owner.xz','original logical/metadata content-addressed Owner name')
        owners[name]=row;owner_bytes+=len(raw)
    need(owner_bytes==manifest['complete_Owner_logical_bytes']==370135248,'all original logical Owner bytes restored')
    result=dict(schema='heptatorch.common2662.complete-cat4-logical147-metadata10-restore.v1',
        status='PASS_ALL_COMPLETE_PHYSICAL_FILES_AND_MODES_RESTORED',complete_files=len(seen),
        complete_bytes=total,archive=manifest['archive'],manifest_sha256=MANIFEST_SHA,
        complete_Owner_archives=len(owners),complete_Owner_logical_bytes=owner_bytes,all_Owner_XZ_CRC_SHA_and_exact_EOF_verified=True,
        preserved_actual_outcomes=manifest['outcomes'],all_original_terminals_preserved=True,
        native_executed=False,Torch_executed=False,qualification_replayed=False,
        original_absolute_path_dependencies_rewritten=False,full_pytorch_rewrite_complete=False)
    (output/'restore-observed.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();print(json.dumps(restore(args.package,args.output),sort_keys=True),flush=True)
if __name__=='__main__':main()
