#!/usr/bin/env python3
"""Freeze own1467 masked160 independent pure sources; preserve all complete parent ancestry and actual request."""
import argparse,ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
P=T/"rankn_i64_count_nonzero_pure1457_v1";Q=T/"tensor_masked_select_pure_v1"
PROD=T/"tensor_masked_select_qualification_v1"
O=B/"masked-select1467-pure-preparation-v1"
PARENT="ac661a1a6689eeac7c84c67b77364ead33874bb7c09733f03c72a97d4d03999d"
PRODUCER="05a9fc75af37be6dd06bd39e76058e63982240414e5bcb6c8f5c8f7032696415"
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
    own,_=read(Path(__file__));need(sha(own)==a.expected_controller_sha256,"complete160 pure preparer pin")
    inverse_raw,_=read(Path(__file__).with_name("prepare-runtime-masked160-pure-v1-derivation.json"))
    need(sha(inverse_raw)==a.expected_derivation_sha256,"whole new preparer inverse pin")
    inverse=json.loads(inverse_raw)
    previous,_=read(B/"continuation-inputs/prepare-runtime-zero1457-op158-pure-v1.py")
    need(sha(previous)=="e97559413eb415c19bc0d4bd4ac8ea4c01f9fc8042084af077331dc67c2927d1"
      and sha(own)==inverse["derived_sha256"] and inverse["whole_before_text"].encode()==previous
      and inverse["whole_after_text"].encode()==own,"entire old1457 and new160 preparer bytes")
    restored=own.decode()
    for e in reversed(inverse["edits"]):
        need(restored.count(e["after"])==e["count"],"complete160 preparer inverse occurrence")
        restored=restored.replace(e["after"],e["before"])
    need(restored.encode()==previous,"whole original1457 preparer restored")
    previous_inverse_raw,_=read(B/"continuation-inputs/prepare-runtime-zero1457-op158-pure-v1-derivation.json")
    need(sha(previous_inverse_raw)=="ba02a55628ee16a228187b6458806198fe7acdec334e1800984ec08ff362bd45",
         "entire original1457 preparer inverse")
    previous_inverse=json.loads(previous_inverse_raw)
    old,_=read(B/"continuation-inputs/prepare-scope-count-nonzero158-pure-v1.py")
    need(sha(old)=="d35bd5ebe61e81421d162552628d4ee5d9572f96c45891d585c4e7bb8730544b"
      and previous_inverse["whole_before_text"].encode()==old
      and previous_inverse["whole_after_text"].encode()==previous
      and previous_inverse["derived_sha256"]==sha(previous),"complete historical1457 and original158 preparers")
    restored=previous.decode()
    for e in reversed(previous_inverse["edits"]):
        need(restored.count(e["after"])==e["count"],"complete1457 preparer inverse occurrence")
        restored=restored.replace(e["after"],e["before"])
    need(restored.encode()==old,"whole original158 preparer restored")
    ancestor_raw,_=read(B/"continuation-inputs/prepare-scope-count-nonzero158-pure-v1-derivation.json")
    need(sha(ancestor_raw)=="11cde356e29fafee93a951609008e4502d0b10ffe1f146a8adaea9da7e679ffd","whole original158 to155 inverse")
    ancestor=json.loads(ancestor_raw);original155,_=read(B/"continuation-inputs/prepare-scope-cumsum155-pure-v1.py")
    need(sha(original155)=="21b3350a9513aa704bd8b6655a8c9deb0db4797fb448e364cf120660393df897"
      and ancestor["text"].encode()==old and ancestor["before"].encode()==original155,"all complete historical preparer bytes")
    historical=old.decode()
    for e in reversed(ancestor["edits"]):
        need(historical.count(e["after"])==e["count"],"historical full preparer inverse occurrence")
        historical=historical.replace(e["after"],e["before"])
    need(historical.encode()==original155,"original155 whole preparer restored without execution")
    raw,_=read(a.payload);need(sha(raw)==a.expected_payload_sha256,"whole fixed preparation material")
    data=json.loads(raw);fixed=data["fixed"]
    previous_payload,_=read(B/"continuation-inputs/runtime-zero1457-op158-pure-fixed-inputs-v1.json")
    need(sha(previous_payload)=="5d05df222b0c2c31604a6492d019c3382d14117aa64244f9c80b3bdaae58562b"
      and inverse["complete_payload_inverse"]["before_text"].encode()==previous_payload
      and inverse["complete_payload_inverse"]["after_text"].encode()==raw,"whole original and new preparation payload inverse")
    need(fixed["producer_contract_sha256"]==PRODUCER and fixed["cases"]==20640
      and fixed["candidate"]["source_sha256"]=="3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b"
      and fixed["candidate"]["native_sha256"]=="a63349702708e5b0f8fb19ead103c80dc5cdfb20b917f0ce9d98757e6f010dd9"
      and set(data["files"])==CHANGED,"exact160 source material")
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
    boundary_reader=load(P/"read_record.py","masked160_source_preparation_execution_guard")
    sys.addaudithook(boundary_reader.execution_guard)
    E=load(P/"evidence.py","count158_prepare_original_evidence")
    native_root=Path(fixed["native_record_directory"]);authority=Path(fixed["native_authority_path"])
    report=E.jsonfile(native_root/"report.json",fixed["native_report_sha256"])
    native_authority=E.verify_finished_native_authority(authority,fixed["native_actual_authority_sha256"],fixed["native_job_id"],
      report,native_root,PROD,PRODUCER,fixed["candidate"]["native_sha256"])
    need(report["status"]=="PASS_ALL20640_FIXED_MASKED_SELECT_AND_SEPARATE_PROTOCOL_OWNER_CONTROLS"
      and report["counts"]["cases"]==20640 and report["counts"]["success"]==15540
      and report["counts"]["rejected"]==5100 and report["counts"]["groups"]==860
      and report["counts"]["complete_snapshot_comparisons"]==434640
      and report["native_processes"]==861 and report["record_files"]==fixed["native_record_files"],
      "actual complete160 native report; capture count differs from fixed reference snapshots")
    intent_raw,_=read(data["native_intent_path"])
    need(sha(intent_raw)==fixed["reviewed_native_intent_sha256"],"whole exact reviewed native intent before installation")
    actual_authority=E.jsonfile(authority,fixed["native_actual_authority_sha256"])
    need(json.dumps(actual_authority["request"],sort_keys=True,separators=(",",":"),allow_nan=False)
      ==json.dumps(json.loads(intent_raw)["request"],sort_keys=True,separators=(",",":"),allow_nan=False),
      "actual complete native request exactly equals reviewed intent")
    need(native_root not in authority.parents,"external authority never enters sealed native record")
    need(not Q.exists()and not O.exists(),"independent create-only pure source and output")
    Q.mkdir();O.mkdir();write(O/"prepare.py",own);write(O/"prepare-derivation.json",inverse_raw)
    write(O/"preparation-material.json",raw)
    for name in REUSED:write(Q/name,*originals[name])
    for name,row in data["files"].items():
        write(Q/name,row["text"].encode(),originals[name][1]);write(Q/"before1457"/name,*originals[name])
    write(Q/"parent-source-contract.json",pc,pm)
    for name,path,pin in (
      ("reviewed-native-intent.json",data["native_intent_path"],fixed["reviewed_native_intent_sha256"]),
      ("root-native-review.json",data["root_review_path"],fixed["root_native_review_sha256"])):
        value,mode=read(path);need(sha(value)==pin,"complete fixed "+name);write(Q/name,value,mode)
    praw,pmod=read(PROD/"source-contract.json");need(sha(praw)==PRODUCER,"current producer contract")
    producer=json.loads(praw);pnames=set(producer["local_inputs"])|{"source-contract.json"}
    need(len(pnames)==163 and {p.relative_to(PROD).as_posix()for p in PROD.rglob("*")if p.is_file()}==pnames,"whole163 source census")
    pmap={name:rec(PROD/name)for name in sorted(pnames)}
    for name in pnames-{"source-contract.json"}:
        pin=producer["local_inputs"][name];need(pin=={k:pmap[name][k]for k in pin},"all163 source pin/mode")
    write(Q/"producer-source-contract.json",praw,pmod);dump(Q/"producer-full-census.json",pmap)
    row=data["files"]["read_record.py"];b=row["before"].encode();z=row["text"].encode()
    d=dict(schema="heptatorch.masked160.pure-complete-parent20-inverse.v1",parent_contract_sha256=PARENT,
      parent_files=records,reused={n:records[n]for n in REUSED},qualification_transferred=False,
      changed={"read_record.py":dict(before_bytes=len(b),before_sha256=sha(b),after_bytes=len(z),after_sha256=sha(z),
        mode=originals["read_record.py"][1],edits=row["edits"])})
    dump(Q/"full-file-derivation.json",d)
    rows={}
    for name,row in data["files"].items():
        b=row["before"].encode();z=row["text"].encode()
        rows[name]=dict(before_text=row["before"],after_text=row["text"],before_bytes=len(b),after_bytes=len(z),
          before_sha256=sha(b),after_sha256=sha(z),mode=originals[name][1],semantic_edits=row["semantic_edits"])
    dump(Q/"successor-code-derivation.json",dict(schema="heptatorch.masked160.complete-three-code-inverse.v1",
      qualification_transferred=False,files=rows))
    write(Q/"README.md",data["readme"].encode(),0o644)
    L=load(Q/"lineage.py","count158_complete_source_lineage")
    controls=load(Q/"source_controls.py","count158_static_reference_plan")
    plan,profile,reference,ledger=controls.reference_plan(L)
    dump(Q/"fixed-reference-batch-census.json",plan)
    members={p.relative_to(Q).as_posix():rec(p)for p in sorted(Q.rglob("*"))if p.is_file()}
    contract=dict(fixed,local_inputs=members);dump(Q/"source-contract.json",contract)
    cp=rec(Q/"source-contract.json");need(L.verify_sources(cp["sha256"])==contract,"complete new160 reader, original1457 parent20 and all earlier source inverses plus163 current producer files")
    for name,pair in originals.items():need(read(P/name)==pair,"frozen parent source not changed")
    dump(O/"native-authority-verification.json",native_authority)
    dump(O/"source-manifest.json",{p.relative_to(Q).as_posix():rec(p)for p in sorted(Q.rglob("*"))if p.is_file()})
    dump(O/"fixed-reference-binding.json",reference);dump(O/"fresh-input-census.json",ledger)
    result=dict(status="PASS_MASKED160_COMPLETE_PURE_SOURCE_PREPARATION_ONLY",source_root=str(Q),
      source_contract=cp,files=len(members)+1,parent_complete_files=20,recursive_parent_complete_files=80,
      producer_complete_files=163,cases=20640,success=15540,rejected=5100,groups=860,processes=861,
      successful_batches=773,protocol_refusals=66,late_failure_transactions=8,
      reference_snapshots=377820,actual_native_complete_snapshot_comparisons=434640,
      reference_snapshot_count_is_not_native_comparison_count=True,
      four_decoder_modules_unchanged=True,three_complete_source_inverses=True,
      numerical_records_replayed=False,native_executed=False,Torch_executed=False,HIA_interpreter_used=False,
      native_qualification_transferred=False)
    dump(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--payload",type=Path,required=True)
    p.add_argument("--expected-payload-sha256",required=True);p.add_argument("--expected-controller-sha256",required=True)
    p.add_argument("--expected-derivation-sha256",required=True);main(p.parse_args())
