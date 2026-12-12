#!/usr/bin/env python3
"""Freeze complete156 independent pure sources after actual native success."""
import argparse,ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
P=T/"rankn_i64_cumsum_pure_v1";Q=T/"rankn_i64_cumprod_pure_v1"
PROD=T/"rankn_i64_cumprod_qualification_v1"
O=B/"rankn-i64-cumprod1437-pure-preparation-v1"
PARENT="b069336078777ff8a17a169a90d9ae2a67ef0c98ad1be303218749d07db17ed1"
PRODUCER="e13c364409c8be62dfc7445bf02bc4419af805f16eb7dd0f370ded15bc428f4d"
REUSED={"evidence.py","replay.py","boundary.py","transport.py"}
CHANGED={"lineage.py","read_record.py","source_controls.py"}
def need(ok,m):
    if not ok:raise AssertionError(m)
def sha(v):return hashlib.sha256(v).hexdigest()
def read(p):
    p=Path(p).absolute();need(p.resolve(strict=True)==p,"ordinary source")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link source")
        parts=[]
        while True:
            raw=os.read(fd,1<<20)
            if not raw:break
            parts.append(raw)
        z=os.fstat(fd)
    finally:os.close(fd)
    key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    v=b"".join(parts);need(key(a)==key(z)and len(v)==a.st_size,"stable complete source")
    return v,stat.S_IMODE(a.st_mode)
def rec(p):
    raw,mode=read(p);return dict(bytes=len(raw),sha256=sha(raw),mode=mode)
def write(p,raw,mode=0o600):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(raw)
    p.chmod(mode);need(read(p)==(raw,mode),"write full bytes/mode")
def dump(p,v,mode=0o600):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode(),mode)
def load(p,name):
    raw,_=read(p);s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s)
    sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main(a):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated source preparation")
    own,_=read(Path(__file__));need(sha(own)==a.expected_controller_sha256,"complete pure preparation source pin")
    inverse_path=Path(__file__).with_name("prepare-runtime-cumprod156-pure-v1-derivation.json")
    inverse_raw,_=read(inverse_path);need(sha(inverse_raw)==a.expected_derivation_sha256,"complete pure preparer derivation pin")
    inverse=json.loads(inverse_raw);old,_=read(B/"continuation-inputs/prepare-scope-cumsum155-pure-v1.py")
    need(sha(old)=="21b3350a9513aa704bd8b6655a8c9deb0db4797fb448e364cf120660393df897"
      and sha(own)==inverse["derived_sha256"],"entire preceding preparer identity")
    restored=own.decode()
    for edit in reversed(inverse["edits"]):
        need(restored.count(edit["after"])==edit["count"],"entire pure preparer inverse occurrence")
        restored=restored.replace(edit["after"],edit["before"])
    need(restored.encode()==old,"entire original pure preparer restored")
    raw,_=read(a.payload);need(sha(raw)==a.expected_payload_sha256,"whole fixed preparation material")
    data=json.loads(raw);fixed=data["fixed"]
    need(fixed["producer_contract_sha256"]==PRODUCER and fixed["cases"]==21422
      and fixed["candidate"]["source_sha256"]=="8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9"
      and fixed["candidate"]["native_sha256"]=="7346e758ec26695ebe6f2f25a7b6da536398aa088bad4cef4a0b627067df9d49"
      and set(data["files"])==CHANGED,"exact156 source material")
    pc,pm=read(P/"source-contract.json");need(sha(pc)==PARENT,"whole parent20 source contract")
    parent=json.loads(pc);names=set(parent["local_inputs"])|{"source-contract.json"}
    need(len(names)==20 and {p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==names,"all20 actual parent sources")
    originals={};records={}
    for name in sorted(names):
        old,mode=read(P/name);originals[name]=(old,mode);records[name]=dict(bytes=len(old),sha256=sha(old),mode=mode)
        if name!="source-contract.json":need(records[name]==parent["local_inputs"][name],"whole parent source "+name)
    for name,row in data["files"].items():
        need(row["before"].encode()==originals[name][0],"complete original source for "+name)
        text=row["before"]
        for e in row["semantic_edits"]:
            need(set(e)=={"before","after","count"}and e["before"]!=e["after"]and text.count(e["before"])==e["count"],"every declared semantic edit")
            text=text.replace(e["before"],e["after"])
        need(text==row["text"],"all and only declared source changes")
        need(row["edits"]==[dict(before=row["before"],after=row["text"],count=1)],"complete literal source inverse")
        ast.parse(text,filename=name)
    E=load(P/"evidence.py","cumprod156_prepare_original_evidence")
    native_root=Path(fixed["native_record_directory"]);authority=Path(fixed["authority_directory"])/"actual-authority-raw-v1.json"
    report=E.jsonfile(native_root/"report.json",fixed["native_report_sha256"])
    native_authority=E.verify_finished_native_authority(authority,fixed["native_actual_authority_sha256"],fixed["native_job_id"],
      report,native_root,PROD,PRODUCER,fixed["candidate"]["native_sha256"])
    need(report["status"]=="PASS_ALL21422_FIXED_I64_CUMPROD_AND_SEPARATE_PROTOCOL_OWNER_CONTROLS"
      and report["counts"]["cases"]==21422 and report["counts"]["success"]==14758
      and report["counts"]["rejected"]==6664 and report["record_files"]==fixed["native_record_files"],"actual complete156 native report")
    need(not Q.exists()and not O.exists(),"independent create-only pure source and output")
    Q.mkdir();O.mkdir();write(O/"prepare.py",own);write(O/"prepare-derivation.json",inverse_raw)
    write(O/"preparation-material.json",raw)
    for name in REUSED:write(Q/name,*originals[name])
    for name,row in data["files"].items():
        write(Q/name,row["text"].encode(),originals[name][1]);write(Q/"before155"/name,*originals[name])
    write(Q/"parent-source-contract.json",pc,pm)
    for name,path,pin in (
      ("reviewed-native-intent.json",data["native_intent_path"],fixed["reviewed_native_intent_sha256"]),
      ("root-native-review.json",data["root_review_path"],fixed["root_native_review_sha256"])):
        value,mode=read(path);need(sha(value)==pin,"complete fixed "+name);write(Q/name,value,mode)
    praw,pmod=read(PROD/"source-contract.json");need(sha(praw)==PRODUCER,"current producer contract")
    producer=json.loads(praw);pnames=set(producer["local_inputs"])|{"source-contract.json"}
    need(len(pnames)==147 and {p.relative_to(PROD).as_posix()for p in PROD.rglob("*")if p.is_file()}==pnames,"whole147 source census")
    pmap={name:rec(PROD/name)for name in sorted(pnames)}
    for name in pnames-{"source-contract.json"}:
        pin=producer["local_inputs"][name];need(pin=={k:pmap[name][k]for k in pin},"all147 source pin/mode")
    write(Q/"producer-source-contract.json",praw,pmod);dump(Q/"producer-full-census.json",pmap)
    row=data["files"]["read_record.py"];b=row["before"].encode();z=row["text"].encode()
    d=dict(schema="heptatorch.cumprod156.pure-complete-parent20-inverse.v1",parent_contract_sha256=PARENT,
      parent_files=records,reused={n:records[n]for n in REUSED},qualification_transferred=False,
      changed={"read_record.py":dict(before_bytes=len(b),before_sha256=sha(b),after_bytes=len(z),after_sha256=sha(z),
        mode=originals["read_record.py"][1],edits=row["edits"])})
    dump(Q/"full-file-derivation.json",d)
    rows={}
    for name,row in data["files"].items():
        b=row["before"].encode();z=row["text"].encode()
        rows[name]=dict(before_text=row["before"],after_text=row["text"],before_bytes=len(b),after_bytes=len(z),
          before_sha256=sha(b),after_sha256=sha(z),mode=originals[name][1],semantic_edits=row["semantic_edits"])
    dump(Q/"successor-code-derivation.json",dict(schema="heptatorch.cumprod156.complete-three-code-inverse.v1",
      qualification_transferred=False,files=rows))
    write(Q/"README.md",data["readme"].encode(),0o644)
    L=load(Q/"lineage.py","cumprod156_complete_source_lineage")
    controls=load(Q/"source_controls.py","cumprod156_static_reference_plan")
    plan,profile,reference,ledger=controls.reference_plan(L)
    dump(Q/"fixed-reference-batch-census.json",plan)
    members={p.relative_to(Q).as_posix():rec(p)for p in sorted(Q.rglob("*"))if p.is_file()}
    contract=dict(fixed,local_inputs=members);dump(Q/"source-contract.json",contract)
    cp=rec(Q/"source-contract.json");need(L.verify_sources(cp["sha256"])==contract,"complete original20 plus16 plus80 and all147 source inverses")
    for name,pair in originals.items():need(read(P/name)==pair,"frozen parent source not changed")
    dump(O/"native-authority-verification.json",native_authority)
    dump(O/"source-manifest.json",{p.relative_to(Q).as_posix():rec(p)for p in sorted(Q.rglob("*"))if p.is_file()})
    dump(O/"fixed-reference-binding.json",reference);dump(O/"fresh-input-census.json",ledger)
    result=dict(status="PASS_CUMPROD156_COMPLETE_PURE_SOURCE_PREPARATION_ONLY",source_root=str(Q),
      source_contract=cp,files=len(members)+1,parent_complete_files=20,recursive_parent_complete_files=80,
      producer_complete_files=147,cases=21422,success=14758,rejected=6664,geometries=1666,processes=1667,
      successful_batches=1666,protocol_refusals=140,late_failure_transactions=8,
      four_decoder_modules_unchanged=True,three_complete_source_inverses=True,
      numerical_records_replayed=False,native_executed=False,Torch_executed=False,HIA_interpreter_used=False,
      native_qualification_transferred=False)
    dump(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--payload",type=Path,required=True)
    p.add_argument("--expected-payload-sha256",required=True);p.add_argument("--expected-controller-sha256",required=True)
    p.add_argument("--expected-derivation-sha256",required=True);main(p.parse_args())
