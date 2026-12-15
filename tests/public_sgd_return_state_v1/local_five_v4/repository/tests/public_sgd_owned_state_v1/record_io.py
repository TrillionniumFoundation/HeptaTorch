"""Whole ordinary-file input records and exact, alias-free output populations."""
import json
import os
from pathlib import Path
import stat

from common import ROOT, need, pin, read

WHEEL_SHA='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'


def pinned_wheel(path,expected):
    """The one immutable official archive may retain its original hard links."""
    need(path==ROOT/'build/pytorch-reference-wheel.whl','one explicit wheel role only')
    wanted=expected if isinstance(expected,str)else expected.get('sha256')if isinstance(expected,dict)else None
    need(wanted==WHEEL_SHA,'independent original wheel SHA mandatory before special read')
    need(path.parent.resolve(strict=True)==path.parent,'canonical fixed wheel parent')
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink>=1,'ordinary original wheel with observed links preserved')
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        opened=os.fstat(fd)
        chunks=[]
        while True:
            part=os.read(fd,1<<20)
            if not part:
                break
            chunks.append(part)
        after=os.fstat(fd)
    finally:
        os.close(fd)
    named=path.lstat()
    need(identity(before)==identity(opened)==identity(after)==identity(named),'same complete original wheel metadata and nlink')
    raw=b''.join(chunks)
    need(len(raw)==209530490 and pin(raw)['sha256']==WHEEL_SHA,'whole independent official wheel bytes')
    return raw


def identity(state):
    return dict(device=state.st_dev,inode=state.st_ino,mode=stat.S_IMODE(state.st_mode),
        nlink=state.st_nlink,size=state.st_size,mtime_ns=state.st_mtime_ns,ctime_ns=state.st_ctime_ns)


class Inputs:
    def __init__(self):
        self.records={}

    def bind(self,path,expected=None):
        path=Path(path).absolute()
        before=identity(path.lstat())
        raw=pinned_wheel(path,expected)if path==ROOT/'build/pytorch-reference-wheel.whl'else read(path,expected)
        after=identity(path.lstat())
        need(before==after,'whole-file identity stable around full read')
        entry=dict(pin(raw),mode=after['mode'],metadata=after)
        key=str(path)
        need(key not in self.records or self.records[key]==entry,'original full input identity preserved')
        self.records[key]=entry
        return raw

    def json(self,path,expected=None):
        return json.loads(self.bind(path,expected))

    def recheck(self):
        errors=[]
        for path,row in list(self.records.items()):
            try:
                self.bind(path,row)
            except BaseException as error:
                errors.append(dict(path=path,error=repr(error)))
        return errors


def census(root,inputs,*,exclude=()):
    root=Path(root).absolute()
    need(root.resolve(strict=True)==root and root.is_dir(),'canonical complete record root')
    excluded=set(exclude)
    rows={}
    directories=[]
    for path in sorted(root.rglob('*')):
        state=path.lstat()
        relative=path.relative_to(root).as_posix()
        need(not stat.S_ISLNK(state.st_mode),'complete census rejects aliases, including aliases of admitted files')
        if stat.S_ISDIR(state.st_mode):
            directories.append(relative)
            continue
        need(stat.S_ISREG(state.st_mode)and state.st_nlink==1,'complete census rejects special and multi-link files')
        if relative in excluded:
            continue
        inputs.bind(path)
        rows[relative]=dict(inputs.records[str(path)])
    need(all(x not in rows for x in excluded),'exact manifest self-exclusion only')
    return dict(files=rows,directories=directories)


def exact_census(root,inputs,wanted):
    observed=census(root,inputs)
    need(observed==wanted,'complete original output file and directory census with exact identities')
    return observed
