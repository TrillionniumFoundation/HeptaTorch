#!/usr/bin/env python3
"""Exact153 envelope successor; reconstruct every original37 source file."""
import difflib,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT_SHA="3554f83b8e040db5c119aec509d8ab3e4bd1e8966d1399a5698b0e0462d82c5a"
SCHEMAS=["heptatorch.original-H-authority.v1","heptatorch.argextrema153.native-actual.v1"]
AUTHORITY_SHA="a177e3b04ffd83de011e10573ce0bd21d3edabbd7ca99976d4ba33636199c3cd"
REPORT_SHA="7d36a8a888aeeae679c3a096a1076f449c56407a575997a3d8f14e84fd2dc86a"
CHANGED={"evidence.py","read_record.py","source_controls.py","README.md"}
ADDED={"schema_lineage.py","schema-source-derivation.json","fixtures/actual153-native-authority.json",
 "fixtures/actual153-native-report.json","history/pure-v1-actual-authority.json","history/pure-v1-failure.json"}
EXTRA={"parent153_pure_contract_sha256","original153_source_files","original153_source_negative_controls",
 "authority_schema_compatibility","native_actual_authority_sha256","native_report_sha256"}
def need(v,m):
    if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path):
    path=Path(path).absolute();need(path.resolve(strict=True)==path,"ordinary source path")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link complete source")
        parts=[]
        while True:
            part=os.read(fd,1<<20)
            if not part:break
            parts.append(part)
        z=os.fstat(fd)
    finally:os.close(fd)
    identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    raw=b"".join(parts);need(identity(a)==identity(z)and len(raw)==a.st_size,"stable whole source")
    return raw,stat.S_IMODE(a.st_mode)
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(read(path)[0],str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def verify_contract(c,parent):
    need(type(c)is dict and set(c)==set(parent)|EXTRA,"exact new contract fields")
    need(c["schema"]=="heptatorch.rankn-i64-argextrema1419.pure-contract.v2"
      and c["parent153_pure_contract_sha256"]==PARENT_SHA
      and type(c["original153_source_files"])is int and c["original153_source_files"]==37
      and type(c["original153_source_negative_controls"])is int and c["original153_source_negative_controls"]==250
      and c["authority_schema_compatibility"]==SCHEMAS
      and c["native_actual_authority_sha256"]==AUTHORITY_SHA and c["native_report_sha256"]==REPORT_SHA,
      "only explicitly fixed153 schema compatibility")
    for name in set(parent)-{"schema","local_inputs"}:
        need(c[name]==parent[name]and type(c[name])is type(parent[name]),"unchanged original153 contract value: "+name)
    return c
def recover_complete_parent(originals,active,derivation):
    need(type(originals)is dict and "source-contract.json"in originals,"complete original source map")
    parent_raw=originals["source-contract.json"]["text"].encode()
    need(sha(parent_raw)==PARENT_SHA,"whole parent37 contract identity")
    parent=json.loads(parent_raw);names=set(parent["local_inputs"])|{"source-contract.json"}
    need(len(names)==37 and set(originals)==names and set(active)==names-{"source-contract.json"},
         "complete parent37 and all36 current counterpart files")
    need(type(derivation)is dict and set(derivation)=={"schema","parent_contract_sha256","original_files",
      "changed","unchanged","added","qualification_transferred"},"exact full inverse schema")
    need(derivation["schema"]=="heptatorch.argextrema153.pure-schema-complete-parent-inverse.v2"
      and derivation["parent_contract_sha256"]==PARENT_SHA and derivation["qualification_transferred"]is False
      and set(derivation["changed"])==CHANGED and set(derivation["unchanged"])==names-CHANGED-{"source-contract.json"}
      and set(derivation["added"])==ADDED and set(derivation["original_files"])==names,
      "declared complete change and unchanged scopes")
    for name,record in originals.items():
        need(type(record)is dict and set(record)=={"text","mode"}and type(record["text"])is str
          and type(record["mode"])is int,"whole original file/text/mode")
        raw=record["text"].encode();row=derivation["original_files"][name]
        need(set(row)=={"bytes","sha256","mode"}and row==dict(bytes=len(raw),sha256=sha(raw),mode=record["mode"]),
             "full original byte/mode binding")
        if name in parent["local_inputs"]:need(row==parent["local_inputs"][name],"original source-contract record")
        if name=="source-contract.json":continue
        after=active[name];need(type(after)is dict and set(after)=={"text","mode"}and after["mode"]==record["mode"],
                               "whole active corresponding file/mode")
        if name in CHANGED:
            diff=derivation["changed"][name]
            need(set(diff)=={"before_bytes","before_sha256","after_bytes","after_sha256","mode","ndiff"},
              "complete bidirectional file diff")
            need(diff["before_bytes"]==len(raw)and diff["before_sha256"]==sha(raw)
              and diff["after_bytes"]==len(after["text"].encode())and diff["after_sha256"]==sha(after["text"].encode())
              and diff["mode"]==record["mode"],"all old/new bytes/SHA/modes")
            need("".join(difflib.restore(diff["ndiff"],1))==record["text"]
              and "".join(difflib.restore(diff["ndiff"],2))==after["text"],"full old/new inverse")
        else:need(after==record and derivation["unchanged"][name]==row,"all other complete source files unchanged")
    old=originals["evidence.py"]["text"];new=active["evidence.py"]["text"]
    token='value.get("schema")=="heptatorch.original-H-authority.v1"'
    replacement='value.get("schema")in("heptatorch.original-H-authority.v1","heptatorch.argextrema153.native-actual.v1")'
    need(old.count(token)==1 and old.replace(token,replacement)==new,
         "one exact schema predicate, every other evidence assertion unchanged")
    return {name:row["text"]for name,row in originals.items()}
def verify_sources(expected):
    raw,_=read(HERE/"source-contract.json");need(sha(raw)==expected,"explicit v2 source contract")
    c=json.loads(raw);parent_root=HERE/"parent-v1";praw,_=read(parent_root/"source-contract.json")
    need(sha(praw)==PARENT_SHA,"fixed complete37 predecessor contract");parent=json.loads(praw)
    verify_contract(c,parent)
    files={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    expected_files=set(c["local_inputs"])|{"source-contract.json"}
    need(files==expected_files,"whole new source file census")
    for name,row in c["local_inputs"].items():
        b,mode=read(HERE/name);need(row==dict(bytes=len(b),sha256=sha(b),mode=mode),"complete v2 file: "+name)
    need(set(c["local_inputs"])==(set(parent["local_inputs"])|ADDED|{"parent-v1/"+name for name in set(parent["local_inputs"])|{"source-contract.json"}}),
         "all original37 snapshot files plus explicit local changes/additions")
    originals={};active={}
    for name in set(parent["local_inputs"])|{"source-contract.json"}:
        b,m=read(parent_root/name);originals[name]=dict(text=b.decode(),mode=m)
        if name!="source-contract.json":
            b,m=read(HERE/name);active[name]=dict(text=b.decode(),mode=m)
    derivation=json.loads(read(HERE/"schema-source-derivation.json")[0])
    recover_complete_parent(originals,active,derivation)
    previous=module(parent_root/"lineage.py","argextrema153_v1_whole37_source_inverse")
    need(previous.verify_sources(PARENT_SHA)==parent,"complete preceding37 and original25 inverse still passes")
    need(sha(read(HERE/"fixtures/actual153-native-authority.json")[0])==AUTHORITY_SHA
      and sha(read(HERE/"fixtures/actual153-native-report.json")[0])==REPORT_SHA,"actual full native receipt/report fixtures")
    return c
