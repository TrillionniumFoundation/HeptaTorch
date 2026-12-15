"""Stable source IO and retained byte inventory; no native or Torch launch entry."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat

HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def identity(st):
    return (st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns)

class Inputs:
    def __init__(self):self.rows={}
    def read(self,path,expected=None):
        path=Path(path).absolute();before=path.lstat()
        need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary canonical single-link input")
        with path.open('rb') as f:
            need(identity(os.fstat(f.fileno()))==identity(before),"fd matches input")
            raw=f.read();need(identity(os.fstat(f.fileno()))==identity(before),"stable input fd")
        need(identity(path.lstat())==identity(before) and len(raw)==before.st_size,"complete stable input")
        row=dict(bytes=len(raw),sha256=sha(raw),physical=list(identity(before)))
        if expected is not None:need({k:row[k] for k in ('bytes','sha256')}=={k:expected[k] for k in ('bytes','sha256')},"exact whole source")
        need(self.rows.setdefault(str(path),row)==row,"same physical input throughout")
        return raw
    def recheck(self):
        for path,row in list(self.rows.items()):self.read(path,row)

def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def save(path,value):
    with Path(path).open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')

def census(root):
    root=Path(root).resolve(strict=True);result={};seen=set()
    for p in sorted(root.rglob('*')):
        info=p.lstat()
        if stat.S_ISDIR(info.st_mode):continue
        need(stat.S_ISREG(info.st_mode) and info.st_nlink==1,"no alias/special/unshared output")
        key=(info.st_dev,info.st_ino);need(key not in seen,"distinct retained output inode");seen.add(key)
        raw=p.read_bytes();need(identity(p.lstat())==identity(info) and len(raw)==info.st_size,"stable whole retained output")
        result[str(p.relative_to(root))]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(info.st_mode))
    return result
