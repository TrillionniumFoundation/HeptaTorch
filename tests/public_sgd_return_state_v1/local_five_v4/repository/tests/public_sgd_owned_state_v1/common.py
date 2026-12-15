"""Strict byte binding for independent owned-SGD development qualification."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLAN_SHA = '899e57decc8244e8f207bd3057814c27470b9e4a697b737326f4ed968b32b1a2'
SOURCE = '7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a'
IMAGE = '061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14'


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())


def read(path, expected=None):
    path = Path(path).absolute()
    need(path.parent.resolve(strict=True) == path.parent, 'canonical input parent '+str(path))
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'single-link ordinary input '+str(path))
    flags=os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW
    fd=os.open(path,flags)
    try:
        opened=os.fstat(fd)
        chunks=[]
        while True:
            block=os.read(fd,1024*1024)
            if not block:
                break
            chunks.append(block)
        after=os.fstat(fd)
    finally:
        os.close(fd)
    named=path.lstat()
    identity=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(identity(before)==identity(opened)==identity(after)==identity(named), 'stable complete input '+str(path))
    raw=b''.join(chunks)
    need(len(raw)==after.st_size,'complete input length')
    if expected is not None:
        target={'sha256':expected} if isinstance(expected,str) else expected
        got=pin(raw)
        need(all(got[k]==v for k,v in target.items() if k in got), 'fixed input identity '+str(path))
    return raw


def module(path, name, expected):
    path=Path(path).absolute()
    raw=read(path,expected)
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    sys.modules[name]=value
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),value.__dict__)
    return value


def write(path, value):
    path=Path(path)
    raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
    try:
        os.fchmod(fd,0o644)
        at=0
        while at<len(raw):
            count=os.write(fd,raw[at:]);need(count>0,'complete result write');at+=count
        os.fsync(fd)
    finally:
        os.close(fd)
    need(read(path)==raw,'complete exclusive result readback')
    return pin(raw)


def plan():
    value=json.loads(read(HERE/'plan.json',PLAN_SHA))
    need(value['source']['sha256']==SOURCE and value['native']['sha256']==IMAGE,'actual successor identities')
    need(value['independent_groups']['original_owned_sgd16']['selected_indices']==list(range(1,14))+[15,18,19], 'fixed sixteen selected recipes')
    schedules=value['independent_groups']['original_schedule5']['schedules']
    need(len(schedules)==5 and [x['steps']for x in schedules]==[64,64,64,64,32], 'four64 plus prefix32 unchanged')
    return value
