#!/usr/bin/env python3
"""Fixed-reference byte custody helpers. No Torch import or tensor execution."""
import csv
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat

LOCK_PIN = {"bytes":16386,"sha256":"a61b0c31ad35b0d92dc8cb64fdf6ea738d5a3a7c1a4c27f12b3443a876d0d2d6"}
OLD_MANIFEST_PIN = {"bytes":5195588,"sha256":"87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352"}

def need(condition, message):
    if not condition:
        raise ValueError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def canonical(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def pairs(rows):
    out={}
    for key,value in rows:
        need(key not in out,"duplicate JSON key")
        out[key]=value
    return out

def parse(raw):
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite JSON "+x)))

def version(st):
    return [st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns]

def plain_path(path):
    path=Path(os.path.abspath(path))
    need(all(not p.is_symlink() for p in (path,*path.parents)),"symlink path "+str(path))
    return path

def member_name(name):
    p=PurePosixPath(name)
    need(name and not p.is_absolute() and "\\" not in name and "\0" not in name
         and all(x not in ("","..",".") for x in name.split("/")),"noncanonical member path")
    need(p.as_posix()==name,"member path normalization")
    return name

def read(path, expected=None, *, maximum=1073741824, retain=True):
    path=plain_path(path)
    fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        first=os.fstat(fd)
        need(stat.S_ISREG(first.st_mode) and 0<=first.st_size<=maximum,"bounded regular file")
        if expected is not None:
            need(first.st_size==expected["bytes"],"fixed file size "+str(path))
        h=hashlib.sha256();chunks=[];n=0
        while True:
            block=os.read(fd,1048576)
            if not block:
                break
            n+=len(block);need(n<=maximum,"file grew beyond limit")
            h.update(block)
            if retain: chunks.append(block)
        last=os.fstat(fd)
        need(version(first)==version(last)==version(path.lstat()),"physical file changed "+str(path))
        out={"bytes":n,"sha256":h.hexdigest(),"physical":version(last),"full_EOF":True}
        need(n==last.st_size,"file short read")
        if expected is not None:
            need({k:out[k] for k in ("bytes","sha256")}=={k:expected[k] for k in ("bytes","sha256")},"full file pin "+str(path))
        return (b"".join(chunks) if retain else None),out
    finally:
        os.close(fd)

def put(path, raw):
    path=plain_path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    actual,identity=read(path,pin(raw),maximum=max(1,len(raw)))
    need(actual==raw,"whole output readback")
    return identity

def load_lock(root):
    raw,identity=read(Path(root)/"FIXED_INPUTS.json",LOCK_PIN)
    lock=parse(raw)
    need(len(lock["archives"])==10 and len({x["file"] for x in lock["archives"]})==10,"exact10 archives")
    need(lock["old_site_files"]==15400 and lock["old_site_bytes"]==794430212,"original full site population")
    return lock,identity

def inventory(root):
    """Read each full file via one stable no-follow directory descriptor."""
    root=plain_path(root);out={}
    flags=os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_DIRECTORY
    root_fd=os.open(root,flags)
    try:
        first_root=os.fstat(root_fd)
        need(stat.S_ISDIR(first_root.st_mode),"site directory")
        def walk(directory_fd,prefix):
            before=os.fstat(directory_fd)
            need(stat.S_ISDIR(before.st_mode),"plain directory descriptor")
            with os.scandir(directory_fd) as stream:
                names=sorted(entry.name for entry in stream)
            for name in names:
                key=member_name(prefix+name)
                observed=os.stat(name,dir_fd=directory_fd,follow_symlinks=False)
                if stat.S_ISDIR(observed.st_mode):
                    child=os.open(name,flags,dir_fd=directory_fd)
                    try:
                        need(version(os.fstat(child))==version(observed),"directory changed before open")
                        walk(child,key+"/")
                        need(version(os.fstat(child))==version(observed)==version(os.stat(name,dir_fd=directory_fd,follow_symlinks=False)),"directory changed")
                    finally:
                        os.close(child)
                else:
                    need(stat.S_ISREG(observed.st_mode),"plain site regular file")
                    fd=os.open(name,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=directory_fd)
                    try:
                        first=os.fstat(fd)
                        need(version(first)==version(observed) and stat.S_ISREG(first.st_mode) and 0<=first.st_size<=1073741824,"bounded stable regular file")
                        h=hashlib.sha256();count=0
                        while True:
                            block=os.read(fd,1048576)
                            if not block:break
                            count+=len(block);need(count<=1073741824,"site file grew beyond limit");h.update(block)
                        last=os.fstat(fd)
                        need(count==last.st_size and version(first)==version(last)==version(os.stat(name,dir_fd=directory_fd,follow_symlinks=False)),"complete physical file read")
                        need(key not in out,"duplicate site path")
                        out[key]={"bytes":count,"sha256":h.hexdigest(),"physical":version(last),"full_EOF":True}
                    finally:
                        os.close(fd)
            need(version(before)==version(os.fstat(directory_fd)),"directory changed during complete inventory")
        walk(root_fd,"")
        need(version(first_root)==version(os.fstat(root_fd))==version(root.lstat()),"root directory changed")
    finally:
        os.close(root_fd)
    return dict(sorted(out.items()))

def content_only(rows):
    return {p:{k:v[k] for k in ("bytes","sha256")} for p,v in sorted(rows.items())}

def check_same_physical(root, rows):
    current=inventory(root)
    need(current==rows,"complete site bytes or physical versions changed")
    return current

def record_rows(raw):
    text=raw.decode("utf-8")
    rows=list(csv.reader(io.StringIO(text,newline=""),strict=True))
    need(all(len(row)==3 for row in rows),"three RECORD columns")
    need(len(rows)==len({row[0] for row in rows}),"duplicate RECORD path")
    return rows

def record_bytes(rows):
    stream=io.StringIO(newline="")
    writer=csv.writer(stream,lineterminator="\r\n")
    writer.writerows(sorted(rows))
    return stream.getvalue().encode()
