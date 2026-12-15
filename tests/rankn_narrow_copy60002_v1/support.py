"""Exact-source admission and retained-byte inventory for the narrow_copy gates."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat

HERE=Path(__file__).resolve().parent
NATIVE={"bytes":8691712,"sha256":"f9e30ae680006faf89d022bb5bc7284002a1f00fd6ad8eb1d1c845c88c426583"}
PROFILE_SHA="1555e87900facd2ce08964f93b8669d532e3162a3aa91c1fcbcf2172c3c2a21a"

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

def sources(repository,source_package,lock_sha):
    inputs=Inputs();raw=inputs.read(HERE/'source-lock.json');need(sha(raw)==lock_sha,"explicit frozen whole gate lock")
    lock=json.loads(raw)
    need(lock['schema']=='heptatorch.narrow-copy60002.qualification-sources.v1',"versioned complete gate contract")
    for group,root in [('qualification',HERE),('repository',repository),('source_package',source_package)]:
        for rel,fact in lock[group].items():inputs.read(root/rel,fact)
    return inputs,lock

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

def admit(repository,source_package,build_report,binary):
    binder=module(source_package/'artifacts41.py','narrow_own41_cold_admission')
    binder.activate(repository,NATIVE,PROFILE_SHA)
    bound,report,fixed,inputs=binder._bind_build(build_report,binary)
    binder._original_inputs(Path(build_report).parent,report,fixed,inputs)
    inputs.recheck()
    return binder,bound
