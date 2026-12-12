#!/usr/bin/env python3
"""Freeze complete157 independent pure sources after actual native success."""
import argparse,ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
P=T/"rankn_i64_cumprod_pure_v1";Q=T/"rankn_i64_cumextrema_pure_recovery_v1"
PROD=T/"rankn_i64_cumextrema_qualification_v2"
O=B/"rankn-i64-cumextrema1443-pure-preparation-recovery-v1"
PARENT="bb890d0a0508ef42971db7fe991770fd6ef200d6102a8ac4d2498b88eed53e91"
PRODUCER="c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b"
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
    retirement_path=B/"continuation-inputs/runtime-cumextrema157-pure-source-preparation-retirement-v1.json"
    retirement_raw,_=read(retirement_path)
    need(sha(retirement_raw)=="ef58f549a45b0419eaf699db4ca5efe8ceda06f277abb2cc95f0fd38451ea74d","whole original actual formal retirement")
    retirement=json.loads(retirement_raw);fence=json.loads(retirement["actual_raw"])
    need(retirement["request"]==dict(host="ai395",job_id="1a26ad28dca-10ced-f555",
      expected_request_digest="4edc0c13106e86f0940511e4d22853c7c9210ad4eb2ffeb77b43091476af7b8b",
      acknowledge_historical_unknown=True),"exact original owned retirement request")
    need(fence["schema"]=="hepta.process-retire-unobserved-result.v1"and fence["state"]=="retired_unobserved"
      and fence["job_id"]=="1a26ad28dca-10ced-f555"
      and fence["request_digest"]=="4edc0c13106e86f0940511e4d22853c7c9210ad4eb2ffeb77b43091476af7b8b"
      and fence["fence_sha256"]=="80bd992c6eef7cebe8d3c9b3fb95fefa510e56e0818d9eedafcff20243172c5c"
      and fence["future_original_launch_fenced"]is True and fence["retirement_publication_confirmed"]is True
      and fence["original_request_must_not_be_replayed"]is True
      and fence["historical_execution_outcome"]=="unknown"and fence["business_effects_reverted"]is False
      and fence["current_process_quiescence_verified"]is False,"actual future fence; historical execution and effects remain unknown")
    unknown_launch_raw,_=read(B/"continuation-inputs/runtime-cumextrema157-pure-source-preparation-actual-launch-v1.json")
    need(sha(unknown_launch_raw)=="3887bfe61ef9ca3e2a7c3369a97471f4d46a955a22b9266f74ec45ee84d0a771","whole original unknown launch retained")
    unknown_launch=json.loads(unknown_launch_raw);unknown_job=json.loads(unknown_launch["launch_raw"])["job"]
    need(unknown_job["id"]==fence["job_id"]and unknown_job["request_digest"]==fence["request_digest"]
      and unknown_job["launch_state"]=="launch_unknown","original unknown identity matches formal fence")
    need(not os.path.lexists(T/"rankn_i64_cumextrema_pure_v1")
      and not os.path.lexists(B/"rankn-i64-cumextrema1443-pure-preparation-v1"),
      "original business source/output remain absent at explicit recovery; presence requires separate review")
    own,_=read(Path(__file__));need(sha(own)==a.expected_controller_sha256,"complete pure preparation source pin")
    inverse_path=Path(__file__).with_name("prepare-runtime-cumextrema157-pure-recovery-v1-derivation.json")
    inverse_raw,_=read(inverse_path);need(sha(inverse_raw)==a.expected_derivation_sha256,"complete pure preparer derivation pin")
    inverse=json.loads(inverse_raw);original157,_=read(B/"continuation-inputs/prepare-runtime-cumextrema157-pure-v1.py")
    need(sha(original157)=="3f1c99b05bb73d6002d2bfbef0d38925c23561d5e39a5cbcec0a81aa14d06582"
      and inverse["original_sha256"]==sha(original157)and sha(own)==inverse["derived_sha256"],
      "entire original157 and recovery preparer identities")
    restored=own.decode()
    for edit in reversed(inverse["edits"]):
        need(restored.count(edit["after"])==edit["count"],"entire recovery preparer inverse occurrence")
        restored=restored.replace(edit["after"],edit["before"])
    need(restored.encode()==original157,"entire frozen157 preparer restored")
    forward=original157.decode()
    for edit in inverse["edits"]:
        need(forward.count(edit["before"])==edit["count"],"entire recovery forward occurrence")
        forward=forward.replace(edit["before"],edit["after"])
    need(forward.encode()==own,"all and only complete recovery edits")
    previous_inverse_raw,_=read(B/"continuation-inputs/prepare-runtime-cumextrema157-pure-v1-derivation.json")
    need(sha(previous_inverse_raw)=="46210e7445ee9b3bac0a6628f86b4e941b5988f00954e2ef0e82cb098a5c207a","complete original157 to156 derivation")
    previous_inverse=json.loads(previous_inverse_raw);old,_=read(B/"continuation-inputs/prepare-runtime-cumprod156-pure-v1.py")
    need(sha(old)=="c2f3e402082373e10b963bf698b04a1d70cc18a96045360bc5b007130d417750"
      and sha(original157)==previous_inverse["derived_sha256"],"entire original156 ancestor")
    restored=original157.decode()
    for edit in reversed(previous_inverse["edits"]):
        need(restored.count(edit["after"])==edit["count"],"entire original157 to156 inverse occurrence")
        restored=restored.replace(edit["after"],edit["before"])
    need(restored.encode()==old,"entire original156 pure preparer restored")
    raw,_=read(a.payload);need(sha(raw)==a.expected_payload_sha256,"whole fixed preparation material")
    data=json.loads(raw);fixed=data["fixed"]
    need(fixed["producer_contract_sha256"]==PRODUCER and fixed["cases"]==43264
      and fixed["candidate"]["source_sha256"]=="fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0"
      and fixed["candidate"]["native_sha256"]=="bd9a336ee1beb5903b500a1fdd34f2800e2ffee95dc381b1f62398398258e830"
      and fixed["candidate"]["functions"]==1443 and fixed["candidate"]["units"]==28
      and fixed["output_tensors_per_success"]==2 and fixed["paired_version_witnesses"]==59472
      and set(data["files"])==CHANGED,"exact157 source material")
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
    E=load(P/"evidence.py","cumextrema157_prepare_original_evidence")
    native_root=Path(fixed["native_record_directory"]);authority=Path(fixed["authority_directory"])/"actual-authority-raw-v1.json"
    report=E.jsonfile(native_root/"report.json",fixed["native_report_sha256"])
    native_authority=E.verify_finished_native_authority(authority,fixed["native_actual_authority_sha256"],fixed["native_job_id"],
      report,native_root,PROD,PRODUCER,fixed["candidate"]["native_sha256"])
    need(report["status"]=="PASS_ALL43264_FIXED_I64_CUMEXTREMA_AND_SEPARATE_PROTOCOL_OWNER_CONTROLS"
      and report["counts"]["cases"]==43264 and report["counts"]["success"]==29736
      and report["counts"]["rejected"]==13528 and report["counts"]["values_releases"]==29736 and report["counts"]["indices_releases"]==29736
      and report["counts"]["paired_version_witnesses"]==59472 and report["counts"]["output_releases"]==59472
      and report["record_files"]==fixed["native_record_files"],"actual complete157 native report")
    need(not Q.exists()and not O.exists(),"independent create-only pure source and output")
    Q.mkdir();O.mkdir();write(O/"prepare.py",own);write(O/"prepare-derivation.json",inverse_raw)
    write(O/"preparation-material.json",raw)
    write(O/"formal-retirement.json",retirement_raw)
    write(O/"predecessor-unknown-launch.json",unknown_launch_raw)
    for name in REUSED:write(Q/name,*originals[name])
    for name,row in data["files"].items():
        write(Q/name,row["text"].encode(),originals[name][1]);write(Q/"before156"/name,*originals[name])
    write(Q/"parent-source-contract.json",pc,pm)
    for name,path,pin in (
      ("reviewed-native-intent.json",data["native_intent_path"],fixed["reviewed_native_intent_sha256"]),
      ("root-native-review.json",data["root_review_path"],fixed["root_native_review_sha256"])):
        value,mode=read(path);need(sha(value)==pin,"complete fixed "+name);write(Q/name,value,mode)
    praw,pmod=read(PROD/"source-contract.json");need(sha(praw)==PRODUCER,"current producer contract")
    producer=json.loads(praw);pnames=set(producer["local_inputs"])|{"source-contract.json"}
    need(len(pnames)==161 and {p.relative_to(PROD).as_posix()for p in PROD.rglob("*")if p.is_file()}==pnames,"whole161 source census")
    pmap={name:rec(PROD/name)for name in sorted(pnames)}
    for name in pnames-{"source-contract.json"}:
        pin=producer["local_inputs"][name];need(pin=={k:pmap[name][k]for k in pin},"all161 source pin/mode")
    write(Q/"producer-source-contract.json",praw,pmod);dump(Q/"producer-full-census.json",pmap)
    row=data["files"]["read_record.py"];b=row["before"].encode();z=row["text"].encode()
    d=dict(schema="heptatorch.cumextrema157.pure-complete-parent20-inverse.v1",parent_contract_sha256=PARENT,
      parent_files=records,reused={n:records[n]for n in REUSED},qualification_transferred=False,
      changed={"read_record.py":dict(before_bytes=len(b),before_sha256=sha(b),after_bytes=len(z),after_sha256=sha(z),
        mode=originals["read_record.py"][1],edits=row["edits"])})
    dump(Q/"full-file-derivation.json",d)
    rows={}
    for name,row in data["files"].items():
        b=row["before"].encode();z=row["text"].encode()
        rows[name]=dict(before_text=row["before"],after_text=row["text"],before_bytes=len(b),after_bytes=len(z),
          before_sha256=sha(b),after_sha256=sha(z),mode=originals[name][1],semantic_edits=row["semantic_edits"])
    dump(Q/"successor-code-derivation.json",dict(schema="heptatorch.cumextrema157.complete-three-code-inverse.v1",
      qualification_transferred=False,files=rows))
    write(Q/"README.md",data["readme"].encode(),0o644)
    L=load(Q/"lineage.py","cumextrema157_complete_source_lineage")
    controls=load(Q/"source_controls.py","cumextrema157_static_reference_plan")
    plan,profile,reference,ledger=controls.reference_plan(L)
    dump(Q/"fixed-reference-batch-census.json",plan)
    members={p.relative_to(Q).as_posix():rec(p)for p in sorted(Q.rglob("*"))if p.is_file()}
    contract=dict(fixed,local_inputs=members);dump(Q/"source-contract.json",contract)
    cp=rec(Q/"source-contract.json");need(L.verify_sources(cp["sha256"])==contract,"complete original20 plus previous20 plus16 plus80 and all161 source inverses")
    for name,pair in originals.items():need(read(P/name)==pair,"frozen parent source not changed")
    dump(O/"native-authority-verification.json",native_authority)
    dump(O/"source-manifest.json",{p.relative_to(Q).as_posix():rec(p)for p in sorted(Q.rglob("*"))if p.is_file()})
    dump(O/"fixed-reference-binding.json",reference);dump(O/"fresh-input-census.json",ledger)
    result=dict(status="PASS_CUMEXTREMA157_COMPLETE_PURE_SOURCE_PREPARATION_ONLY",source_root=str(Q),
      source_contract=cp,files=len(members)+1,parent_complete_files=20,recursive_parent_complete_files=80,
      producer_complete_files=161,cases=43264,success=29736,rejected=13528,geometries=1691,processes=1692,
      successful_batches=3093,protocol_refusals=139,late_failure_transactions=8,
      four_decoder_modules_unchanged=True,three_complete_source_inverses=True,
      numerical_records_replayed=False,native_executed=False,Torch_executed=False,HIA_interpreter_used=False,
      formal_recovery_of="1a26ad28dca-10ced-f555",historical_execution_outcome="unknown",original_request_replayed=False,
      native_qualification_transferred=False)
    dump(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--payload",type=Path,required=True)
    p.add_argument("--expected-payload-sha256",required=True);p.add_argument("--expected-controller-sha256",required=True)
    p.add_argument("--expected-derivation-sha256",required=True);main(p.parse_args())
