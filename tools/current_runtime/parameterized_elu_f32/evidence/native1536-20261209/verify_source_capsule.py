#!/usr/bin/env python3
"""Verify or extract the exact ELU994 executed-source capsule.

This verifies all archived source bytes, the411 captured input-path bindings,
both build-report source inventories, and complete XZ/TAR structure. The capsule
does not contain the native ELF, object bytes, or the numeric/owner raw archive.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
import lzma

ARCHIVE='1e2e7d2981785426312dc5f5b30ee358ce19c78b4774f941ee8747e0cdc2952d'
MANIFEST='328a1ab0a16da425ffc554ea1792dd5056b34ddbe7e4e9edea8dcb649fd3d80e'
SOURCE='05fb69d8a2ef9e863b9af659fe2acc55a0bdd7746091d4b491543e24f97cfe4d'
NATIVE='1f67b44c5e1626c0496efa27ae1bfde7d43d8d3f069082ad2bce5b7be07b2611'
def need(value,message):
    if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def unique(pairs):
    result={}
    for key,value in pairs:
        need(key not in result,'duplicate JSON key');result[key]=value
    return result
def obj(raw):return json.loads(raw,object_pairs_hook=unique)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path);p.add_argument('--expected-sha256',required=True)
    p.add_argument('--extract',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    need(a.archive.is_file() and not a.archive.is_symlink() and a.archive.stat().st_nlink==1,'regular single-link archive')
    packed=a.archive.read_bytes()
    need(a.expected_sha256==ARCHIVE and sha(packed)==ARCHIVE and len(packed)==859456,'caller-pinned complete source archive')
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    expanded=decoder.decompress(packed,max_length=16998401)
    need(decoder.eof and decoder.unused_data==b'' and len(expanded)==16998400,'one complete bounded XZ stream through EOF')
    files={};last_end=0
    with tarfile.open(fileobj=io.BytesIO(expanded),mode='r:') as tar:
        for member in tar:
            path=PurePosixPath(member.name)
            need(member.name and not path.is_absolute() and '..' not in path.parts
                 and str(path)==member.name and '\\' not in member.name,'canonical relative member path')
            need(member.isfile() and member.type==tarfile.REGTYPE and member.name not in files,
                 'only unique regular source members')
            need(member.mode==0o644 and member.uid==member.gid==member.mtime==0
                 and member.uname==member.gname=='','exact deterministic source member metadata')
            raw=tar.extractfile(member).read()
            need(len(raw)==member.size,'full member EOF and declared size')
            end=member.offset_data+((member.size+511)//512)*512
            need(not any(expanded[member.offset_data+member.size:end]),'zero per-member TAR padding')
            last_end=end;files[member.name]=raw
    need(len(expanded)-last_end>=1024 and not any(expanded[last_end:]),'only complete zero TAR end padding')
    need(len(files)==421 and sha(files['MANIFEST.json'])==MANIFEST,'exact full421 member inventory and manifest identity')
    manifest=obj(files['MANIFEST.json'])
    need(manifest['schema']=='heptatorch.complete-executed-elu-source-capsule.v1'
         and manifest['files_count']==420 and manifest['bytes']==16559709
         and manifest['complete_executed_input_paths']==411 and manifest['native_units']==21
         and manifest['source_sha256']==SOURCE and manifest['native_sha256']==NATIVE
         and manifest['raw_numeric_captures_included'] is False
         and manifest['native_ELF_or_objects_included'] is False,'complete and explicit source-only manifest scope')
    rows=manifest['files']
    need(len(rows)==420 and len({x['path']for x in rows})==420
         and set(files)=={x['path']for x in rows}|{'MANIFEST.json'},'no missing or extra source archive member')
    for row in rows:
        raw=files[row['path']]
        need(row['mode']==0o644 and len(raw)==row['bytes'] and sha(raw)==row['sha256'],'complete per-file size/SHA/mode')
    runtime=files['runtime/runtime.hepta']
    need(sha(runtime)==SOURCE and len(re.findall(rb'(?m)^fn [A-Za-z_][A-Za-z_0-9]*\(',runtime))==994,'actual complete994 source')
    m=obj(files['runtime/manifest.json'])
    need(m['runtime']['path']=='runtime.hepta' and m['runtime']['sha256']==SOURCE and len(m['units'])==21,
         'complete buildable runtime source manifest')
    builds=[obj(files['builds/native-%d/build.json'%i])for i in (1,2)]
    for built in builds:
        need(built['status']=='PASS_NATIVE_BUILD_ONLY' and built['source_sha256']==SOURCE
             and built['native_sha256']==NATIVE and built['functions']==994 and built['objects_reused'] is False
             and built['units_planned']==21 and len(built['units'])==21,'actual cold build report identity')
        actual={row['name']:row for row in built['units']}
        for unit in m['units']:
            name=unit['name'];raw=files['runtime/'+unit['path']]
            need(unit['sha256']==sha(raw)==actual[name]['source_sha256'],'all21 unit sources equal both actual build records')
    need(builds[0]['units']==builds[1]['units'],'all reported21 object/source records equal')
    inputs=obj(files['executed-inputs/source-input-manifest.json'])
    need(len(inputs)==411 and len({x['path']for x in inputs})==411,'all411 unique original executed input paths')
    expected={'MANIFEST.json','runtime/runtime.hepta','runtime/manifest.json','source-admission.json',
              'builds/native-1/build.json','builds/native-2/build.json','executed-inputs/source-input-manifest.json'}
    expected.update('runtime/'+x['path']for x in m['units'])
    for row in inputs:
        need(re.fullmatch(r'source-inputs/[0-9a-f]{64}\.bin',row['snapshot']) is not None
             and row['snapshot']=='source-inputs/'+row['sha256']+'.bin','bound content-addressed input snapshot')
        path='executed-inputs/'+row['snapshot'];raw=files[path]
        need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'every original input path binds its entire captured bytes')
        expected.add(path)
    need(expected==set(files),'exact runtime/build/input source-capsule scope')
    proof=obj(files['source-admission.json'])
    need(proof['source_sha256']==SOURCE and proof['functions']==994
         and proof['complete_source_inverse_chain_verified'] is True,'original complete source-inverse report retained')
    if a.extract is not None:
        a.extract.mkdir(parents=True,exist_ok=False)
        for name,raw in sorted(files.items()):
            target=a.extract/name;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb')as stream:stream.write(raw)
    result=dict(schema='heptatorch.elu-source-capsule-portable-readback.v1',
        status='PASS_ALL421_SOURCE_MEMBERS_AND411_INPUT_BINDINGS',
        archive_sha256=ARCHIVE,archive_bytes=len(packed),manifest_sha256=MANIFEST,
        source_members=420,source_bytes=16559709,all_members=421,source_input_paths=411,native_units=21,
        source_sha256=SOURCE,reported_native_sha256=NATIVE,functions=994,
        complete_XZ_EOF_and_zero_TAR_tail=True,all_source_member_bytes_SHA_and_mode_verified=True,
        actual_native_ELF_or_object_bytes_checked_by_this_reader=False,
        numeric_or_owner_raw_archive_checked_by_this_reader=False,
        numerical_qualification_transferred=False,native_or_Torch_executed=False,
        original_source_inverse_report_hash_verified=True,
        source_inverse_algorithm_reexecuted_by_this_reader=False,
        extraction_directory=str(a.extract)if a.extract is not None else None)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x')as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
