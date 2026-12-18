#!/usr/bin/env python3
"""Bounded ordinary GitHub blob transport for explicit immutable archive intervals.

No refs, credentials, original files, qualification claims or native tasks change.
The caller must separately reconstruct and fully verify each complete archive.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import time
import traceback

REPOSITORY = 'TrillionniumFoundation/HeptaTorch'
MAX_INTERVAL = 1024**2
FLOOR = 20*1024**3

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def git_sha(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def write(path, raw):
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())

def pin(path):
    with path.open('rb') as f:
        return dict(bytes=path.stat().st_size, sha256=hashlib.file_digest(f,'sha256').hexdigest())

def physical(path):
    s=path.stat()
    need(not path.is_symlink() and stat.S_ISREG(s.st_mode) and s.st_nlink==1,
         'one unchanged regular original archive')
    return dict(dev=s.st_dev,ino=s.st_ino,bytes=s.st_size,mode=stat.S_IMODE(s.st_mode),
                mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,nlink=s.st_nlink)

def version(value):
    return ':'.join(str(value[x]) for x in ['dev','ino','bytes','mtime_ns','ctime_ns'])

class Transfer:
    def __init__(self, root):
        self.root=root; self.deadline=time.monotonic()+880
        self.gh=shutil.which('gh')
        need(self.gh is not None,'existing gh executable')
        self.calls=[]
    def api(self, label, method, endpoint, payload=None, allow_missing=False):
        directory=self.root/label; directory.mkdir()
        need(shutil.disk_usage(self.root).free>=FLOOR+100*1024**2,'20 GiB floor')
        remaining=self.deadline-time.monotonic(); need(remaining>0,'original fixed880 second internal budget')
        argv=[self.gh,'api','--hostname','github.com','--method',method,'repos/'+REPOSITORY+endpoint]
        if payload is not None: argv += ['--input',str(payload)]
        write(directory/'request.json',encoded(dict(argv=argv,timeout_seconds=remaining,automatic_retry=False)))
        environment=dict(os.environ); environment.pop('GH_DEBUG',None)
        result=None; error=None; start=time.monotonic()
        try:
            with (directory/'stdout').open('xb') as out,(directory/'stderr').open('xb') as err:
                result=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,
                                      timeout=remaining,env=environment,check=False)
        except BaseException:
            error=traceback.format_exc(); raise
        finally:
            record=dict(argv=argv,exit_code=None if result is None else result.returncode,
                        elapsed_seconds=time.monotonic()-start,error=error,
                        stdout=pin(directory/'stdout'),stderr=pin(directory/'stderr'),
                        stdout_EOF=True,stderr_EOF=True,automatic_retry=False)
            write(directory/'terminal.json',encoded(record));self.calls.append(record)
        raw=(directory/'stdout').read_bytes()
        if result.returncode != 0:
            if allow_missing:
                try: missing=json.loads(raw)
                except (ValueError,UnicodeError): missing=None
                stderr=(directory/'stderr').read_bytes()
                if (type(missing) is dict and missing.get('message')=='Not Found'
                    and str(missing.get('status'))=='404' and b'HTTP 404' in stderr):
                    return None
            raise RuntimeError('ordinary gh API failed without retry: '+label)
        return json.loads(raw)
    def full_blob_read(self, label, digest, expected_raw):
        reply=self.api(label,'GET','/git/blobs/'+digest)
        need(reply.get('sha')==digest and reply.get('encoding')=='base64'
             and reply.get('size')==len(expected_raw),'entire returned blob metadata')
        raw=base64.b64decode(''.join(reply['content'].split()),validate=True)
        need(raw==expected_raw and git_sha(raw)==digest,'entire immutable interval server readback')
        return raw

def one(row, transfer):
    need(type(row) is dict and set(row)=={'tag','path','bytes','sha256','version','intervals','lookup_whole'},
         'explicit exact source configuration fields')
    tag=row['tag'];need(type(tag) is str and re.fullmatch('[A-Za-z0-9_-]+',tag),'safe unique tag')
    source=Path(row['path']);need(source.resolve(strict=True)==source,'canonical original archive path')
    before=physical(source)
    need(version(before)==row['version'] and before['bytes']==row['bytes'],'entire original version/size')
    need(pin(source)==dict(bytes=row['bytes'],sha256=row['sha256']),'entire original archive SHA')
    need(type(row['lookup_whole']) is bool,'explicit immutable-object lookup flag')
    if row['lookup_whole']:
        original=source.read_bytes();whole_git=git_sha(original)
        reply=transfer.api(tag+'-whole-lookup','GET','/git/blobs/'+whole_git,allow_missing=True)
        write(transfer.root/(tag+'-whole-lookup-result.json'),encoded(dict(git_blob=whole_git,found=reply is not None)))
        if reply is not None:
            need(reply.get('sha')==whole_git and reply.get('encoding')=='base64' and reply.get('size')==len(original),
                 'complete preexisting whole blob metadata')
            returned=base64.b64decode(''.join(reply['content'].split()),validate=True)
            need(returned==original and sha(returned)==row['sha256'],'complete old unknown blob byte readback')
            write(transfer.root/(tag+'-whole-readback.bin'),returned)
            need(physical(source)==before and pin(source)==dict(bytes=row['bytes'],sha256=row['sha256']),
                 'original source unchanged')
            return dict(status='PASS_PREEXISTING_COMPLETE_ARCHIVE_BLOB_FULL_READBACK',original=row,
                        git_blob=whole_git,bytes=len(returned),sha256=sha(returned),intervals=[],
                        whole_archive_bytes=True,archive_members_revalidated_by_this_script=False)
    rows=[];seen=set()
    for index,interval in enumerate(row['intervals']):
        need(type(interval) is dict and set(interval)=={'offset','bytes'},'exact interval fields')
        offset,length=interval['offset'],interval['bytes']
        need(type(offset) is int and type(length) is int and offset>=0 and 0<length<=MAX_INTERVAL
             and offset+length<=row['bytes'] and (offset,length) not in seen,'bounded distinct actual interval')
        seen.add((offset,length))
        with source.open('rb') as f: f.seek(offset);raw=f.read(length)
        need(len(raw)==length and physical(source)==before,'every requested original byte, unchanged source')
        prefix=tag+'-'+str(index).zfill(4);digest=git_sha(raw)
        payload=transfer.root/(prefix+'-payload.json')
        write(payload,encoded(dict(encoding='base64',content=base64.b64encode(raw).decode('ascii'))))
        response=transfer.api(prefix+'-create','POST','/git/blobs',payload=payload)
        need(response.get('sha')==digest,'exact complete interval Git object created')
        returned=transfer.full_blob_read(prefix+'-readback',digest,raw)
        write(transfer.root/(prefix+'-verified.bin'),returned)
        item=dict(index=index,offset=offset,bytes=length,sha256=sha(raw),git_blob=digest,
                  original_sha256=row['sha256'],original_version=row['version'],
                  status='PASS_FIXED_ARCHIVE_INTERVAL_BLOB_AND_ENTIRE_SERVER_READBACK')
        write(transfer.root/(prefix+'-report.json'),encoded(item));rows.append(item)
        print(json.dumps(dict(tag=tag,interval=item),sort_keys=True),flush=True)
    need(pin(source)==dict(bytes=row['bytes'],sha256=row['sha256']) and physical(source)==before,
         'complete original bytes and physical identity unchanged after all intervals')
    return dict(status='PASS_EXPLICIT_ARCHIVE_INTERVALS_FULL_BLOB_READBACK',original=row,
                original_physical=before,intervals=rows,whole_archive_bytes=False,
                archive_members_revalidated_by_this_script=False)

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--configuration-json',required=True)
    a=p.parse_args();config=json.loads(a.configuration_json)
    need(type(config) is dict and set(config)=={'output','files'},'exact configuration')
    root=Path(config['output'])
    need(root.is_absolute() and root.resolve()==root and not root.exists() and root.parent.is_dir(),
         'fresh canonical independent transport root')
    need(shutil.disk_usage(root.parent).free>=FLOOR+512*1024**2,'20 GiB retained free floor')
    need(type(config['files']) is list and config['files'] and
         len({x['tag'] for x in config['files']})==len(config['files']),'complete unique configured sources')
    root.mkdir();write(root/'configuration.json',encoded(config))
    write(root/'upload_intervals.py',globals()['_transport_source'].encode())
    transfer=Transfer(root)
    report=dict(schema='heptatorch.original131.ordinary-gh-fixed-intervals.v1',status='RUNNING',
                repository=REPOSITORY,configuration=config,completed=[],refs_modified=False,
                credentials_read_or_forwarded=False,numerical_reexecution=False)
    try:
        repository=transfer.api('repository-permissions','GET','')
        need(repository.get('full_name')==REPOSITORY and repository.get('permissions',{}).get('push') is True,
             'existing authenticated repository push permission; no credential fallback')
        for row in config['files']: report['completed'].append(one(row,transfer))
        report['status']='PASS_EXPLICIT_ORIGINAL_ARCHIVE_TRANSPORT_INTERVALS_ONLY'
    except BaseException:
        report['status']='FAIL_FIXED_INTERVAL_TRANSPORT_NO_RETRY_OR_REF_CHANGE'
        report['error']=traceback.format_exc();raise
    finally:
        report['api_calls']=transfer.calls;write(root/'report.json',encoded(report))

if __name__=='__main__':main()
