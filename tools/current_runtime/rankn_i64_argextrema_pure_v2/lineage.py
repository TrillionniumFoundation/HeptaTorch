#!/usr/bin/env python3
"""Complete original25-file inverse and exact153 pure source binding."""
import difflib,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT_SHA="d2b37fd48762a5f05d3af592a6b7c6b77eeb282188e955b2440475c731e975d4"
PRODUCER_SHA="87649f69a4e2e58b57722a88d6a2cb431d0a48b128b3bb715815b1513e5b1d4e"
PARENT_PRODUCER_SHA="a66fc0439ca9fbb26eaf0fe9f8ee2c39c2e4ff64d3409c475b2931f1ec486fef"
NATIVE_JOB="1a269807d58-10ced-da4a"
CHANGED={"read_record.py","source_controls.py","README.md","producer-source-contract.json"}
REUSED={"evidence.py","replay.py","transport.py"}
CANDIDATE=dict(source_sha256="7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910",
 functions=1419,units=27,build_sha256="b41c6b42a76c0a0846445b0e7f569aa32fbe3118fa7b7485ad0c7c186c6cd5d9",
 native_sha256="0ef1f1459f766336205a768b64249b33ec9f0933f9d29eab74fed956272d013e",
 source_contract_sha256="56729644ae598253e8fe5ea7b438c88a91c03e395fc0316d396c13a1ddac184a")
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def ordinary(path):
    path=Path(path).absolute();need(path.resolve(strict=True)==path,"no linked source path")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"single-link complete source")
        chunks=[]
        while True:
            raw=os.read(fd,1<<20)
            if not raw:break
            chunks.append(raw)
        after=os.fstat(fd)
    finally:os.close(fd)
    identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    raw=b"".join(chunks)
    need(identity(before)==identity(after)and len(raw)==before.st_size,"stable whole source")
    return raw,stat.S_IMODE(before.st_mode)
def recover_full_parent(parent_raw,parent_files,active,derivation):
    need(type(parent_raw)is bytes and sha(parent_raw)==PARENT_SHA,"whole immutable parent25 contract")
    previous=json.loads(parent_raw)
    need(type(parent_files)is dict and set(parent_files)==set(previous["local_inputs"])|{"source-contract.json"}
         and len(parent_files)==25,"all original25 complete source files, no extras")
    need(type(active)is dict and set(active)==CHANGED|REUSED,"every declared derived/reused whole module")
    need(type(derivation)is dict and set(derivation)=={"schema","parent_contract_sha256","producer_before_sha256",
         "producer_after_sha256","parent_contract_mode","changed","reused","qualification_transferred"},"exact inverse schema")
    need(derivation["schema"]=="heptatorch.argextrema153.pure-complete-parent-inverse.v1"
         and derivation["parent_contract_sha256"]==PARENT_SHA
         and derivation["producer_before_sha256"]==PARENT_PRODUCER_SHA
         and derivation["producer_after_sha256"]==PRODUCER_SHA
         and derivation["qualification_transferred"]is False
         and set(derivation["changed"])==CHANGED and set(derivation["reused"])==REUSED,"explicit successor domain only")
    for name,value in parent_files.items():
        need(type(value)is dict and set(value)=={"text","mode"}and type(value["text"])is str and type(value["mode"])is int,"whole parent text/mode")
        raw=value["text"].encode()
        row=previous["local_inputs"].get(name,dict(bytes=len(parent_raw),sha256=PARENT_SHA,mode=derivation["parent_contract_mode"]))
        need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and value["mode"]==row["mode"],"original parent bytes/mode: "+name)
    need(parent_files["source-contract.json"]["text"].encode()==parent_raw,"same complete parent contract")
    for name in CHANGED:
        row=derivation["changed"][name];new=active[name]
        need(type(row)is dict and set(row)=={"before_bytes","before_sha256","after_bytes","after_sha256","mode","ndiff"},"whole changed-file inverse")
        need(type(new)is dict and set(new)=={"text","mode"}and type(new["text"])is str and type(new["mode"])is int,"whole derived source/mode")
        before=parent_files[name]["text"];after=new["text"]
        need(len(before.encode())==row["before_bytes"]and sha(before.encode())==row["before_sha256"]
             and len(after.encode())==row["after_bytes"]and sha(after.encode())==row["after_sha256"]
             and new["mode"]==parent_files[name]["mode"]==row["mode"],"complete original/derived pin/mode")
        need("".join(difflib.restore(row["ndiff"],1))==before
             and "".join(difflib.restore(row["ndiff"],2))==after,"full bidirectional inverse: "+name)
    for name in REUSED:
        need(active[name]==parent_files[name]and derivation["reused"][name]==previous["local_inputs"][name],"unchanged complete format body: "+name)
    return {name:value["text"]for name,value in parent_files.items()}
def verify_contract(c):
    need(type(c)is dict and c["schema"]=="heptatorch.rankn-i64-argextrema1419.pure-contract.v1"
         and c["producer_contract_sha256"]==PRODUCER_SHA and c["parent_pure_contract_sha256"]==PARENT_SHA
         and c["candidate"]==CANDIDATE,"exact independent153/parent25 identities")
    expected=dict(cases=85072,geometries=1462,processes=1463,success=56076,rejected=28996,
      protocol_refusals=150,late_failure_transactions=8,snapshot_fields=17,
      original_parent_files=25,original_format_negative_controls=191,exact_H_transport_entries=0)
    for key,value in expected.items():
        need(type(c[key])is int and c[key]==value,"fixed exact denominator: "+key)
    need(type(c["successful_batches"])is int and 0<c["successful_batches"]<=56076,"complete fixed batch population")
    need(c["native_job_id"]==NATIVE_JOB and c["native_executed_by_reader"]is False
         and c["native_qualification_transferred"]is False and c["requires_actual_successful_native_job"]is True
         and c["raw_H_authority_required_outside_native_record"]is True,"no execution transfer or implicit authority")
    return c
def verify_sources(expected):
    raw,_=ordinary(HERE/"source-contract.json");need(sha(raw)==expected,"explicit immutable pure contract")
    c=verify_contract(json.loads(raw))
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"exact complete source census")
    for name,row in c["local_inputs"].items():
        raw,mode=ordinary(HERE/name)
        need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and mode==row["mode"],"complete local source: "+name)
    parent_root=HERE/"parent-v5";parent_raw,_=ordinary(parent_root/"source-contract.json");previous=json.loads(parent_raw)
    parent_files={}
    for name in set(previous["local_inputs"])|{"source-contract.json"}:
        raw,mode=ordinary(parent_root/name);parent_files[name]=dict(text=raw.decode(),mode=mode)
    active={}
    for name in CHANGED|REUSED:
        raw,mode=ordinary(HERE/name);active[name]=dict(text=raw.decode(),mode=mode)
    derivation=json.loads(ordinary(HERE/"full-file-derivation.json")[0])
    recover_full_parent(parent_raw,parent_files,active,derivation)
    path=parent_root/"read_record.py"
    spec=importlib.util.spec_from_file_location("argextrema153_complete_parent_source_only",path)
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
    exec(compile(parent_files["read_record.py"]["text"],str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    module.verify_sources(PARENT_SHA)
    need(sha(ordinary(HERE/"producer-source-contract.json")[0])==PRODUCER_SHA,"whole new101 producer contract")
    batch=json.loads(ordinary(HERE/"fixed-reference-batch-census.json")[0])
    need(batch["counts"]==dict(cases=85072,geometries=1462,success=56076,rejected=28996,
          successful_batches=c["successful_batches"])and batch["observations_sha256"]==
          "499ceeb2db8647f3c0995b028d076e866f2ae17782fd7e96dd74603551a8da1a"
         and len(batch["geometries"])==1462,"complete independently enumerated reference batches")
    return c
