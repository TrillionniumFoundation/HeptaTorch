#!/usr/bin/env python3
"""Read every byte/member of one recovered original archive, without execution."""
import argparse
import gzip
import hashlib
import json
import lzma
import os
from pathlib import Path
import tarfile
import traceback
import types

ROOT=Path(__file__).resolve().parent
FIXED={
 'recompress.py':(9046,'89f962498d52f0871f701f396765d0e2d426dce5f099d16e0df885c7318f252a'),
 'complete-streams.json':(4014,'0dd6bc97f857b3604b4112d9dda5f86172a72bdb9f9aedd4c1c3edb673e24cbb'),
 'terminal.json':(954,'a6430eb562de823bdb3e8c94eba5bc1e700159c2edca40cef08433508bb56d3b'),
}

def need(v,m):
    if not v:raise RuntimeError(m)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def save(path,raw):
    with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need(path.read_bytes()==raw,'entire saved readback')

def unpack(value):
    if value.get('structuredContent') is not None:return value['structuredContent']
    need(len(value['content'])==1 and value['content'][0]['type']=='text','whole original tool response')
    return json.loads(value['content'][0]['text'])

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--tag',choices=['original96','remaining35'],required=True)
    p.add_argument('--archive',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    result=dict(schema='heptatorch.original131.complete-restored-archive-readback.v1',
        status='INCOMPLETE',tag=a.tag,new_numerical_execution=False,
        historical_physical_qualification_transferred=False)
    try:
        raw_sources={}
        for name,(size,sha) in FIXED.items():
            raw=(ROOT/'fixed-original-inputs'/name).read_bytes()
            need(pin(raw)==dict(bytes=size,sha256=sha),'whole fixed original '+name)
            raw_sources[name]=raw
        terminal=unpack(json.loads(raw_sources['terminal.json']))
        need(terminal['job_id']=='1a286c03a1f-774e-3d29' and terminal['exit_code']==0
             and terminal['state']=='succeeded' and terminal['output_complete']
             and terminal['output_durable'] and not terminal['timed_out'],'original census authority')
        streams=json.loads(raw_sources['complete-streams.json'])
        need(streams['dual_eof'] is True and streams['stderr']=='' and streams['stderr_bytes']==0
             and pin(streams['stdout'].encode())==dict(bytes=streams['stdout_bytes'],sha256=streams['stdout_sha256'])
             and streams['stdout_bytes']==3593,'complete original census streams')
        originals=[json.loads(line) for line in streams['stdout'].splitlines()]
        need(len(originals)==2 and {r['original']['tag'] for r in originals}=={'original96','remaining35'},'both original census reports')
        original=next(r for r in originals if r['original']['tag']==a.tag)
        need(original['status']=='PASS_ADDITIONAL_TRANSPORT_SAME_FULL_TAR_AND_ALL_ORIGINAL_MEMBERS'
             and original['all_member_fields_equal'] and original['all_original_and_new_XZ_CRC64_EOF_read'],
             'complete existing original census')
        module=types.ModuleType('fixed_original131_readonly_census')
        module.__file__=str(ROOT/'fixed-original-inputs/recompress.py')
        exec(compile(raw_sources['recompress.py'],module.__file__,'exec',dont_inherit=True,optimize=0),module.__dict__)
        path=a.archive.absolute();need(path.resolve(strict=True)==path,'canonical recovered file')
        before=module.physical(path)
        need(before['bytes']==original['original']['bytes'] and module.digest(path)==original['original']['sha256'],
             'all original compressed archive bytes')
        module.strict_xz(path,original['complete_tar'])
        with lzma.open(path,'rb') as stream:
            rows,tar_pin=module.census(module.Reader(stream))
        need(tar_pin==original['complete_tar'] and len(rows)==original['members']
             and len(rows)==original['regular_files'] and all(r['type'] in ('0','\0','7') for r in rows.values()),
             'whole original TAR and complete ordinary-file population')
        census=module.encoded(rows)
        need(pin(census)==dict(bytes=original['manifest']['raw_bytes'],sha256=original['manifest']['raw_sha256']),
             'every original member field equals the recorded full census')
        manifest_raw=None
        with lzma.open(path,'rb') as decoded:
            reader=module.Reader(decoded)
            with tarfile.open(fileobj=reader,mode='r|',bufsize=module.CHUNK) as tar:
                for member in tar:
                    if member.name=='manifest.json':
                        need(manifest_raw is None and member.isfile() and member.mode==0o644,'one complete embedded original manifest')
                        with tar.extractfile(member) as f:manifest_raw=f.read()
                        need(pin(manifest_raw)==dict(bytes=rows[member.name]['bytes'],sha256=rows[member.name]['sha256']),
                             'whole embedded original manifest bytes')
            while reader.read(module.CHUNK):pass
            need(dict(bytes=reader.n,sha256=reader.h.hexdigest())==original['complete_tar'],
                 'entire second manifest-reading TAR stream')
        need(manifest_raw is not None,'embedded original manifest exists')
        manifest=json.loads(manifest_raw);expected=manifest['members']
        need(type(expected)is list and len(expected)==manifest['original_files']==original['members']-1,
             'complete original manifest member population')
        names={};logical=0
        for item in expected:
            name=item['name'];need(name not in names and name in rows and name!='manifest.json','unique exact original manifest member')
            got=rows[name]
            need(got['bytes']==item['bytes'] and got['sha256']==item['sha256'] and got['mode']==item['mode'],
                 'every entire original file length, SHA and mode')
            names[name]=True;logical+=item['bytes']
        need(set(rows)==set(names)|{'manifest.json'} and logical==manifest['original_bytes'],
             'no missing or extra files and complete logical byte sum')
        need(module.physical(path)==before and module.digest(path)==original['original']['sha256'],
             'complete recovered compressed file physically unchanged')
        for name,raw in raw_sources.items():need((ROOT/'fixed-original-inputs'/name).read_bytes()==raw,'all fixed readers and evidence unchanged')
        save(a.output/'original-member-census.json.gz',gzip.compress(census,compresslevel=9,mtime=0))
        save(a.output/'original-embedded-manifest.json.gz',gzip.compress(manifest_raw,compresslevel=9,mtime=0))
        result.update(status='PASS_COMPLETE_ORIGINAL_ARCHIVE_ALL_BYTES_MEMBERS_MODES_CRC64_AND_EOF',
            archive=dict(path=str(path),**pin(path.read_bytes())),local_physical_identity=before,
            original_remote_archive=original['original'],complete_tar=tar_pin,
            members=len(rows),original_files=len(expected),original_bytes=logical,
            all_member_fields=pin(census),original_embedded_manifest=pin(manifest_raw),
            exact_original_census_reproduced=True,all_original_files_SHA_mode_length_verified=True,
            one_XZ_stream_CRC64_and_EOF_verified=True,original_execution_outcomes_reclassified=False,
            reader_sources={n:pin(b) for n,b in raw_sources.items()})
    except BaseException:
        result['status']='FAIL_COMPLETE_ORIGINAL_ARCHIVE_READBACK'
        result['error']=traceback.format_exc()
        raise
    finally:
        save(a.output/'report.json',(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
        print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)

if __name__=='__main__':main()
