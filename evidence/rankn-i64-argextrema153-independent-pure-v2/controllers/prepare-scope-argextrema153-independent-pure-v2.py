#!/usr/bin/env python3
"""Create-only exact153 schema successor; no numerical replay."""
import difflib,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
P=T/"rankn_i64_argextrema_pure_v1"
Q=T/"rankn_i64_argextrema_pure_v2"
O=B/"rankn-i64-argextrema1419-pure-source-installation-v2"
BUNDLE=B/"continuation-inputs/scope-argextrema153-pure-v2-source-bundle.json"
BUNDLE_SHA="495ed83d83e940079b8ab0e7e1e2d234895ed950f0afb800b935c7874f257ad1"
PARENT="3554f83b8e040db5c119aec509d8ab3e4bd1e8966d1399a5698b0e0462d82c5a"
CHANGED={"evidence.py","read_record.py","source_controls.py","README.md"}
ADDED={"schema_lineage.py","schema-source-derivation.json","fixtures/actual153-native-authority.json",
 "fixtures/actual153-native-report.json","history/pure-v1-actual-authority.json","history/pure-v1-failure.json"}
FIXTURES=[
("fixtures/actual153-native-authority.json",B/"rankn-i64-argextrema1419-native-authority-v1/actual-authority-raw-v1.json",40581,"a177e3b04ffd83de011e10573ce0bd21d3edabbd7ca99976d4ba33636199c3cd"),
("fixtures/actual153-native-report.json",B/"rankn-i64-argextrema1419-native-qualification-v1/report.json",2270,"7d36a8a888aeeae679c3a096a1076f449c56407a575997a3d8f14e84fd2dc86a"),
("history/pure-v1-actual-authority.json",B/"rankn-i64-argextrema1419-pure-qualification-v1/actual-authority-raw-v1.json",8483,"3d69fb46767afffaf91b00f40c503690ff43f8c4c3de5e4429133f6f74b94717"),
("history/pure-v1-failure.json",B/"rankn-i64-argextrema1419-pure-qualification-v1/failure.json",1171,"4a7b367c52a3e405ebe8a7529c31e4dee917fa882469f4b9abdcf9083310fdc9")]
def need(v,m):
    if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
    p=Path(p);need(p.resolve(strict=True)==p,"ordinary source path")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary single-link full source")
        parts=[]
        while True:
            b=os.read(fd,1<<20)
            if not b:break
            parts.append(b)
        z=os.fstat(fd)
    finally:os.close(fd)
    sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns)
    raw=b"".join(parts);need(sig(a)==sig(z)and len(raw)==a.st_size,"stable full source");return raw,stat.S_IMODE(a.st_mode)
def info(b,m):return dict(bytes=len(b),sha256=sha(b),mode=m)
def enc(j):return(json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def put(p,b,m=0o600):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as stream:stream.write(b)
    p.chmod(m);need(read(p)==(b,m),"complete new source bytes/mode readback")
def module(p,name):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(read(p)[0],str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated source preparation")
    need(not Q.exists()and not O.exists(),"independent create-only v2")
    raw,mode=read(BUNDLE);need(sha(raw)==BUNDLE_SHA,"complete prepared source bundle")
    bundle=json.loads(raw);need(bundle["parent_contract_sha256"]==PARENT and set(bundle["files"])==CHANGED|{"schema_lineage.py"},"explicit complete source bundle")
    praw,pmode=read(P/"source-contract.json");need(sha(praw)==PARENT,"fixed complete v1 contract")
    parent=json.loads(praw);originals={}
    names=set(parent["local_inputs"])|{"source-contract.json"}
    need(len(names)==37 and {p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==names,"all37 original sources")
    for name in names:
        b,m=read(P/name);expected=parent["local_inputs"].get(name,info(praw,pmode));need(info(b,m)==expected,"original whole pin/mode")
        originals[name]=(b,m)
    original=module(P/"read_record.py","argextrema153_original37_before_schema_successor")
    original.verify_sources(PARENT)
    data={name:value for name,value in originals.items()if name!="source-contract.json"}
    for name,row in bundle["files"].items():
        b=row["text"].encode();need(row["bytes"]==len(b)and row["sha256"]==sha(b),"whole new source module")
        data[name]=(b,originals[name][1]if name in originals else 0o600)
        if name.endswith(".py"):compile(b,str(Q/name),"exec",dont_inherit=True,optimize=0)
    for name,value in originals.items():data["parent-v1/"+name]=value
    for name,path,n,h in FIXTURES:
        b,m=read(path);need(len(b)==n and sha(b)==h,"actual original failure/native fixture")
        data[name]=(b,m)
    changes={}
    for name in sorted(CHANGED):
        before,m=originals[name];after,am=data[name];need(m==am,"same source mode")
        diff=list(difflib.ndiff(before.decode().splitlines(keepends=True),after.decode().splitlines(keepends=True)))
        need("".join(difflib.restore(diff,1)).encode()==before and "".join(difflib.restore(diff,2)).encode()==after,
             "complete bidirectional changed-source inverse")
        changes[name]=dict(before_bytes=len(before),before_sha256=sha(before),after_bytes=len(after),
                           after_sha256=sha(after),mode=m,ndiff=diff)
    derivation=dict(schema="heptatorch.argextrema153.pure-schema-complete-parent-inverse.v2",parent_contract_sha256=PARENT,
      original_files={name:info(*value)for name,value in sorted(originals.items())},changed=changes,
      unchanged={name:info(*originals[name])for name in sorted(names-CHANGED-{"source-contract.json"})},
      added=sorted(ADDED),qualification_transferred=False)
    data["schema-source-derivation.json"]=(enc(derivation),0o600)
    contract=dict(parent);contract.update(schema="heptatorch.rankn-i64-argextrema1419.pure-contract.v2",
      parent153_pure_contract_sha256=PARENT,original153_source_files=37,original153_source_negative_controls=250,
      authority_schema_compatibility=["heptatorch.original-H-authority.v1","heptatorch.argextrema153.native-actual.v1"],
      native_actual_authority_sha256=FIXTURES[0][3],native_report_sha256=FIXTURES[1][3],
      local_inputs={name:info(*value)for name,value in sorted(data.items())})
    data["source-contract.json"]=(enc(contract),pmode)
    need(len(data)==80,"all original37 and current complete successor80 files")
    Q.mkdir();O.mkdir()
    for name,(b,m)in sorted(data.items()):put(Q/name,b,m)
    reader=module(Q/"read_record.py","argextrema153_complete_schema_successor_source_only")
    newsha=sha(data["source-contract.json"][0]);need(reader.verify_sources(newsha)==contract,"new complete source inverse")
    for p in Q.rglob("*.py"):compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0)
    for name,value in originals.items():need(read(P/name)==value,"all original source bytes/modes remain unchanged")
    for name,path,n,h in FIXTURES:
        b,m=read(path);need(len(b)==n and sha(b)==h,"actual native and original failed replay unchanged")
    result=dict(schema="heptatorch.argextrema153.pure-schema-source-installation.v2",
      status="PASS_COMPLETE37_PARENT_INVERSE_AND_NARROW_SCHEMA_SOURCE_ONLY",production_directory=str(Q),
      pure_contract_sha256=newsha,production_files=len(data),parent_files=37,changed=sorted(CHANGED),
      added=sorted(ADDED),original_native_authority_sha256=FIXTURES[0][3],
      derivation=info(*data["schema-source-derivation.json"]),numerical_records_replayed=False,native_executed=False,
      Torch_executed=False,old_native_and_pure_failure_unchanged=True)
    put(O/"report.json",enc(result),0o644);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
