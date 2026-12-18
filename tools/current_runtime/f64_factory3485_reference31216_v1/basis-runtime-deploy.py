#!/usr/bin/env python3
"""Deploy a whole pinned reference interpreter into a new independent directory."""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
import tarfile
import time


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(st):
    return {k:getattr(st,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}


def strict(raw):
    def pairs(rows):
        result = {}
        for k,v in rows:
            need(k not in result, "duplicate JSON key")
            result[k]=v
        return result
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda value: (_ for _ in ()).throw(RuntimeError("non-finite JSON")))


def regular(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular single-link input: "+str(path))
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        need(identity(os.fstat(fd))==identity(before),"opened input identity")
        with os.fdopen(fd,"rb",closefd=False) as handle: raw=handle.read()
        need(identity(os.fstat(fd))==identity(before)==identity(path.lstat()) and len(raw)==before.st_size,"complete unchanged input")
    finally: os.close(fd)
    return raw,identity(before)


def census(root, rows):
    found={}
    for current, directories, files in os.walk(root,followlinks=False):
        directories.sort();files.sort()
        for name in directories+files:
            path=Path(current)/name;rel=path.relative_to(root).as_posix();st=path.lstat()
            need(rel in rows,"undeclared runtime member: "+rel)
            row=rows[rel];need(stat.S_IMODE(st.st_mode)==row['mode'],"exact member mode: "+rel)
            if row['kind']=='file':
                raw,physical=regular(path)
                need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],"whole deployed file: "+rel)
                found[rel]={"physical":physical,"bytes":len(raw),"sha256":sha(raw),"mode":row['mode'],"kind":"file"}
            elif row['kind']=='directory':
                need(stat.S_ISDIR(st.st_mode),"real deployed directory")
                found[rel]={"physical":identity(st),"mode":row['mode'],"kind":"directory"}
            elif row['kind']=='symlink':
                need(stat.S_ISLNK(st.st_mode) and os.readlink(path)==row['target'],"exact deployed relative link")
                need(path.resolve(strict=True).is_relative_to(root),"deployed link confined to runtime")
                found[rel]={"physical":identity(st),"mode":row['mode'],"kind":"symlink","target":row['target']}
            else: raise RuntimeError("unknown declared member kind")
    need(set(found)==set(rows),"entire deployed runtime census")
    return found


def deploy(archive,expected_sha,expected_bytes,expected_manifest_sha,output):
    output=output.absolute()
    need(output.parent==output.parent.resolve(strict=True),"canonical destination parent")
    need(not output.exists() and not output.is_symlink(),"destination must be absent")
    archive_raw,archive_physical=regular(archive)
    need(len(archive_raw)==expected_bytes and sha(archive_raw)==expected_sha,"caller-fixed entire archive")
    tar_raw=lzma.decompress(archive_raw)
    with tarfile.open(fileobj=io.BytesIO(tar_raw),mode='r:') as tar:
        members=tar.getmembers()
        need(len(members)>=2 and members[0].name=='manifest.json' and members[0].isfile() and members[1].name=='runtime' and members[1].isdir(),"exact manifest and root")
        need(len(set(m.name for m in members))==len(members),"unique archive names")
        manifest_raw=tar.extractfile(members[0]).read();need(sha(manifest_raw)==expected_manifest_sha,"caller-fixed whole member manifest")
        manifest=strict(manifest_raw)
        need(manifest['schema']=='heptatorch.reference-python31216.runtime-members.v1' and manifest['version']==[3,12,16] and manifest['third_party_packages_included'] is False,"exact reference interpreter package")
        rows={}
        for row in manifest['members']:
            rel=PurePosixPath(row['path'])
            need(str(rel)==row['path'] and not rel.is_absolute() and '..' not in rel.parts and row['path'] not in rows,"canonical unique member name")
            need(row['kind'] in ('file','directory','symlink') and type(row['mode']) is int and 0<=row['mode']<=0o777,"declared supported entry")
            rows[row['path']]=row
        need([m.name for m in members[2:]]==['runtime/'+rel for rel in rows],"complete ordered member population")
        output.mkdir(mode=0o700)
        runtime=output/'runtime';runtime.mkdir(mode=0o755)
        (output/'manifest.json').write_bytes(manifest_raw)
        for member in members[2:]:
            rel=member.name[len('runtime/'):];row=rows[rel];target=runtime/rel
            need(target.parent.resolve(strict=True).is_relative_to(runtime),"member parent confined before creation")
            need(not target.exists() and not target.is_symlink(),"new member only")
            need(member.mode==row['mode'] and member.uid==member.gid==member.mtime==0,"exact member archive metadata")
            if row['kind']=='directory':
                need(member.isdir(),"directory type");target.mkdir(mode=row['mode']);os.chmod(target,row['mode'])
            elif row['kind']=='file':
                need(member.isfile(),"regular file type");raw=tar.extractfile(member).read()
                need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],"complete archive member bytes")
                fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,row['mode'])
                with os.fdopen(fd,'wb') as handle: handle.write(raw)
                os.chmod(target,row['mode'])
            else:
                need(member.issym() and member.linkname==row['target'] and row['target'] and not os.path.isabs(row['target']),"relative original symlink")
                normalized=Path(os.path.normpath(target.parent/row['target']))
                need(normalized.is_relative_to(runtime),"symlink lexical confinement")
                os.symlink(row['target'],target)
    before=census(runtime,rows)
    program="import sys,json,ssl,sqlite3,ctypes,zlib,lzma,bz2,hashlib,math,decimal,unicodedata,resource; from pathlib import Path; assert tuple(sys.version_info[:3])==(3,12,16); assert Path(sys.prefix)==Path(sys.executable).parent.parent; assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode; ctypes.CDLL(None); print(json.dumps({'python_version':sys.version,'version_info':list(sys.version_info[:3]),'executable':sys.executable,'prefix':sys.prefix,'base_prefix':sys.base_prefix,'isolated':sys.flags.isolated,'no_site':sys.flags.no_site,'dont_write_bytecode':sys.flags.dont_write_bytecode,'stdlib_extensions':['ssl','sqlite3','ctypes','zlib','lzma','bz2','hashlib','math','decimal','unicodedata','resource'],'Torch_executed':False,'HIA_native_executed':False},sort_keys=True))"
    argv=[str(runtime/'bin/python3.12'),'-I','-S','-B','-c',program]
    request=dict(argv=argv,cwd=str(output),timeout_seconds=60,environment_inherited=True,system_python_replaced=False)
    (output/'probe-request.json').write_text(json.dumps(request,indent=2,sort_keys=True)+'\n')
    started=time.monotonic()
    try:
        result=subprocess.run(argv,cwd=output,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,check=False)
        terminal=dict(returncode=result.returncode,elapsed_seconds=time.monotonic()-started,timed_out=False,stdout_bytes=len(result.stdout),stderr_bytes=len(result.stderr))
        stdout=result.stdout;stderr=result.stderr
    except subprocess.TimeoutExpired as error:
        stdout=error.stdout or b'';stderr=error.stderr or b''
        terminal=dict(returncode=None,elapsed_seconds=time.monotonic()-started,timed_out=True,stdout_bytes=len(stdout),stderr_bytes=len(stderr))
    (output/'probe.stdout').write_bytes(stdout);(output/'probe.stderr').write_bytes(stderr)
    (output/'probe-terminal.json').write_text(json.dumps(terminal,indent=2,sort_keys=True)+'\n')
    need(terminal['returncode']==0 and not terminal['timed_out'] and not stderr,"actual relocated reference interpreter probe")
    observation=strict(stdout)
    need(observation['version_info']==[3,12,16] and observation['prefix']==str(runtime),"actual exact interpreter and independent prefix")
    after=census(runtime,rows);need(before==after,"entire deployed runtime unchanged by probe")
    final_raw,final_physical=regular(archive)
    need(final_raw==archive_raw and final_physical==archive_physical,"complete input archive unchanged")
    report=dict(schema='heptatorch.reference-python31216.runtime-deployment.v1',status='PASS_COMPLETE_RELOCATED_PYTHON31216_RUNTIME_ONLY',archive=dict(path=str(archive),bytes=len(archive_raw),sha256=sha(archive_raw),physical=archive_physical),manifest=dict(bytes=len(manifest_raw),sha256=sha(manifest_raw)),runtime_root=str(runtime),actual_probe=observation,probe_request=request,probe_terminal=terminal,members=after,all_runtime_members_unchanged=True,all_members_single_link_regular_or_declared_internal_symlink=True,Torch_executed=False,HIA_native_executed=False,reference_installation_qualified=False,original35_execution_qualified=False)
    raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();(output/'deployment-report.json').write_bytes(raw)
    print(json.dumps(dict(status=report['status'],runtime_root=str(runtime),executable=str(runtime/'bin/python3.12'),members=len(after),report_bytes=len(raw),report_sha256=sha(raw),manifest_sha256=sha(manifest_raw),Torch_executed=False,original35_execution_qualified=False),sort_keys=True))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--archive',type=Path,required=True)
    parser.add_argument('--expected-sha256',required=True)
    parser.add_argument('--expected-bytes',type=int,required=True)
    parser.add_argument('--expected-manifest-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    deploy(args.archive,args.expected_sha256,args.expected_bytes,args.expected_manifest_sha256,args.output)
