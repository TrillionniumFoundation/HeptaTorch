#!/usr/bin/env python3
"""Complete original136 custody plus independent mixed-case producer identity."""
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE=Path(__file__).resolve().parent
LOCAL_FILES=("shared.py","mixed_gate.py","worker.py","run.py")
ORIGINAL_FILES={
    "build_binding.py": {
        "bytes": 4489,
        "git_blob_sha1": "8b047621bd66d4c11acd260d8c09446f1edd10ea"
    },
    "cases.py": {
        "bytes": 4545,
        "git_blob_sha1": "4ab7f1586c83677b82d6d924952514e7c60974b1"
    },
    "collect.py": {
        "bytes": 7170,
        "git_blob_sha1": "45b950258a51e8fa6a1cb471ac41092b1a454c16"
    },
    "execution_support.py": {
        "bytes": 3043,
        "git_blob_sha1": "fece60accd6869aa610929625ff9fe9dcdcf7cd2"
    },
    "gate.py": {
        "bytes": 20078,
        "git_blob_sha1": "899838f85295886b72e858ca4122b8be9eeef347"
    },
    "model.py": {
        "bytes": 10371,
        "git_blob_sha1": "756b6f046e61ee8b370dc69a9810c084812962b0"
    },
    "observer220.py": {
        "bytes": 6923,
        "git_blob_sha1": "e8d140ead052bb3874ec9e15f94d8e265b1fd281"
    },
    "qualify.py": {
        "bytes": 5193,
        "git_blob_sha1": "bf08e8230c629ef11eef7949676fd2982b9e64b9"
    },
    "read_record.py": {
        "bytes": 5107,
        "git_blob_sha1": "531bd53f5cb3da4006d431d7040d9378fca9f8e2"
    },
    "recipes.jsonl": {
        "bytes": 122262,
        "git_blob_sha1": "1d299e56f3181942ba3da6bb98dd8cea4b15d1f6"
    },
    "reference.py": {
        "bytes": 8174,
        "git_blob_sha1": "19d8ef57cb0855c65cf0b1408b80a02959249754"
    },
    "reference_binding.py": {
        "bytes": 8424,
        "git_blob_sha1": "423d9a5bbba6a29181d6a15edee28aa867432149"
    },
    "run.py": {
        "bytes": 4934,
        "git_blob_sha1": "76a914c2fa960de74531099e602894487f49d51d"
    },
    "snapshot.py": {
        "bytes": 1656,
        "git_blob_sha1": "61f2f337c76da73e07733acf4075748980815cb9"
    },
    "support.py": {
        "bytes": 1270,
        "git_blob_sha1": "7819cb36166f646b5b1223e0bd0fa7aa16efaee4"
    }
}
READER_SHA="e1a415409fe79cf39254e6e8ec4d66ff7933136d7487ebc94603be98f75cfe18"
SOURCE_SHA="d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"
NATIVE_SHA="0fb77e7ed6e2f275782da4ccffc0aa83522c798171a8069f72bc188527e0b6fd"

def need(ok,message):
    if not ok:
        raise AssertionError(message)

def read(path):
    path=Path(path)
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary whole source or evidence")
    raw=path.read_bytes()
    key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(key(before)==key(path.lstat()) and len(raw)==before.st_size,"stable complete source or evidence")
    return raw

def identity(path):
    raw=read(path)
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def load(path,name):
    path=Path(path)
    module=types.ModuleType(name)
    module.__file__=str(path)
    sys.modules[name]=module
    exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def originals(directory):
    directory=Path(directory).resolve(strict=True)
    result={}
    for name,pin in ORIGINAL_FILES.items():
        raw=read(directory/name)
        blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()
        need(len(raw)==pin["bytes"] and blob==pin["git_blob_sha1"],
             "entire immutable original136 file: "+name)
        result[name]=identity(directory/name)
    return result

def inventory(directory,reader):
    result={"mixed/"+n:identity(HERE/n) for n in LOCAL_FILES}
    result.update({"original/"+n:v for n,v in originals(directory).items()})
    result["build_binding.py"]=identity(reader)
    need(result["build_binding.py"]["sha256"]==READER_SHA and len(READER_SHA)==64,
         "one entire fixed complete2043 reader")
    return result

def initialize(directory,original_package,reader):
    directory=Path(directory).resolve(strict=True)
    originals(directory)
    for name in ("support","cases","model","reference_binding","execution_support","gate"):
        load(directory/(name+".py"),name)
    import support,model,gate,reference_binding,execution_support
    framework=gate.framework(original_package)
    bound_reader=load(reader,"mixed2043_complete_build_reader")
    need(bound_reader.SOURCE_SHA==SOURCE_SHA and bound_reader.NATIVE_SHA==NATIVE_SHA,
         "one exact actual mixed image identity")
    return types.SimpleNamespace(support=support,model=model,gate=gate,framework=framework,
        reference=reference_binding,execution=execution_support,build=bound_reader)

def dump(path,value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")

def file_record(path):
    before=Path(path).lstat()
    value=identity(path)
    after=Path(path).lstat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(key(before)==key(after),"whole physical evidence record")
    return dict(**value,mode=stat.S_IMODE(after.st_mode),physical_metadata=list(key(after)))
