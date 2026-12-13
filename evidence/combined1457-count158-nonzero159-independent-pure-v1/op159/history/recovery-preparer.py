#!/usr/bin/env python3
"""Isolated source-only recovery after formally fencing the original unknown preparation."""
import argparse,ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
P=T/"rankn_i64_nonzero_pure_v2";Q=T/"rankn_i64_nonzero_pure1457_recovery_v1"
PROD=T/"rankn_i64_nonzero_qualification1457_v1"
O=B/"rankn-i64-zero1457-op159-pure-preparation-recovery-v1"
PARENT="07afe3cf9c806b2956b9739faaf76ee7c3a534feb95f9a7c0cbb8a9113ac6566"
PRODUCER="2967305e4ce61ca619fd344f91183ee4cc1c09e72e906f3df69747a5e88c7714"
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
    recovery_own,_=read(Path(__file__));need(sha(recovery_own)==a.expected_controller_sha256,"complete isolated recovery preparation source pin")
    recovery_inverse_path=Path(__file__).with_name("prepare-runtime-zero1457-op159-pure-recovery-v1-derivation.json")
    recovery_inverse_raw,_=read(recovery_inverse_path)
    need(sha(recovery_inverse_raw)==a.expected_derivation_sha256,"complete recovery inverse pin")
    recovery_inverse=json.loads(recovery_inverse_raw)
    own,_=read(B/"continuation-inputs/prepare-runtime-zero1457-op159-pure-v1.py")
    need(sha(own)=="77cab8b4304100a9a078d289f44bc97957138a4f9ac9cb4cb1cf2ab6dc22ef2b" and recovery_inverse["derived_sha256"]==sha(recovery_own),
         "entire original and isolated recovery controller bytes")
    restored_recovery=recovery_own.decode()
    for recovery_edit in reversed(recovery_inverse["edits"]):
        need(restored_recovery.count(recovery_edit["after"])==recovery_edit["count"],"whole recovery inverse occurrence")
        restored_recovery=restored_recovery.replace(recovery_edit["after"],recovery_edit["before"])
    need(restored_recovery.encode()==own and recovery_inverse["original_text"].encode()==own,
         "entire original1067e controller restored without executing or modifying it")
    fence_raw,fence_mode=read(B/"continuation-inputs/runtime-zero1457-op159-pure-original1067e-fence-and-history-v1.json")
    need(sha(fence_raw)=="536511fa9861fe54258e7f66a98e44f7c12ea466b6d36532a616dba1b27f4312" and len(fence_raw)==43415 and fence_mode==0o600,
         "complete actual original launch history and formal fence")
    fence=json.loads(fence_raw)
    need(fence["original_request"]==recovery_inverse["original_unknown_request"]
         and fence["formal_retirement_request"]==dict(host="ai395",job_id="1a26cedfddd-10ced-1067e",
           expected_request_digest="e00e5c443fa619079c2ef90c486cd1747bc5ed4a39e45e27799ceec475ac3e09",
           acknowledge_historical_unknown=True),"exact original durable identity")
    fence_texts=[x["text"]for x in fence["formal_retirement_raw"]["content"]if x.get("type")=="text"]
    need(not fence["formal_retirement_raw"].get("isError") and len(fence_texts)==1
         and fence_texts[0]==fence["formal_retirement_raw_text"],"actual original formal fence MCP carrier")
    fenced=json.loads(fence_texts[0])
    need(fenced["state"]=="retired_unobserved" and fenced["job_id"]=="1a26cedfddd-10ced-1067e"
         and fenced["request_digest"]=="e00e5c443fa619079c2ef90c486cd1747bc5ed4a39e45e27799ceec475ac3e09"
         and fenced["future_original_launch_fenced"]is True and fenced["original_request_must_not_be_replayed"]is True
         and fenced["retirement_publication_confirmed"]is True
         and fenced["historical_execution_outcome"]=="unknown" and fenced["current_process_quiescence_verified"]is False
         and fenced["business_effects_reverted"]is False,"future-only fence does not resolve history or claim quiescence")
    need(fence["historical_execution_outcome"]=="unknown" and fence["historical_business_effects"]=="unknown"
         and fence["current_process_quiescence_verified"]is False and fence["old_business_effects_reverted"]is False,
         "all historical unknown boundaries remain explicit")
    old_Q=T/"rankn_i64_nonzero_pure1457_v1";old_O=B/"rankn-i64-zero1457-op159-pure-preparation-v1"
    need(Q!=old_Q and O!=old_O and Q.parent==old_Q.parent and O.parent==old_O.parent,
         "new independent namespace; no original request replay or original output overwrite")
    old_namespace_observation=dict(source_exists=old_Q.exists(),output_exists=old_O.exists(),
      historical_execution_unknown=True,current_process_quiescence_verified=False,
      path_absence_does_not_prove_nonexecution=True)
    inverse_path=B/"continuation-inputs/prepare-runtime-zero1457-op159-pure-v1-derivation.json"
    inverse_raw,_=read(inverse_path);need(sha(inverse_raw)=="e9147c5b515285ddbfc7069ed8ed89716939c719ba659b67fbc05c270b132930","complete original pure preparer derivation pin")
    inverse=json.loads(inverse_raw);old_v2,_=read(B/"continuation-inputs/prepare-runtime-nonzero159-pure-v2.py")
    need(sha(old_v2)=="c1974b7fad00be986da878efd972b69af075a70ae4a5bb0f554753238e61712e" and sha(own)==inverse["derived_sha256"],"entire1457 and preceding159v2 preparers")
    restored=own.decode()
    for edit in reversed(inverse["edits"]):
        need(restored.count(edit["after"])==edit["count"],"entire1457 preparer inverse occurrence")
        restored=restored.replace(edit["after"],edit["before"])
    need(restored.encode()==old_v2,"entire previous159v2 preparer restored")
    historical_inverse_raw,_=read(B/"continuation-inputs/prepare-runtime-nonzero159-pure-v2-derivation.json")
    need(sha(historical_inverse_raw)=="4e57fe30fa3d021105fdb3d91113101e742c2ab40626a4dc18c2b82c09e40a0c","whole historical159v2 to v1 inverse")
    historical_inverse=json.loads(historical_inverse_raw);old,_=read(B/"continuation-inputs/prepare-runtime-nonzero159-pure-v1.py")
    need(sha(old)=="124e063206fb61b97394cb4e87723cda0a68e1e5da59bc1ac00adf3186c54390","entire159v1 preparer")
    historical=old_v2.decode()
    for edit in reversed(historical_inverse["edits"]):
        need(historical.count(edit["after"])==edit["count"],"historical159v2 inverse occurrence")
        historical=historical.replace(edit["after"],edit["before"])
    need(historical.encode()==old,"entire159v1 predecessor restored without execution")
    previous_derivation_raw,_=read(B/"continuation-inputs/prepare-runtime-nonzero159-pure-v1-derivation.json")
    need(sha(previous_derivation_raw)=="3c792a6f04d186c5933aef59d9fb20ed410ae298cdcdef309940820cc476e09c","complete previous preparer inverse")
    original_preparer,_=read(B/"continuation-inputs/prepare-runtime-cumprod156-pure-v1.py")
    need(sha(original_preparer)=="c2f3e402082373e10b963bf698b04a1d70cc18a96045360bc5b007130d417750","original156 preparer identity")
    ancestor=old.decode()
    for edit in reversed(json.loads(previous_derivation_raw)["edits"]):
        need(ancestor.count(edit["after"])==edit["count"],"previous whole inverse occurrence")
        ancestor=ancestor.replace(edit["after"],edit["before"])
    need(ancestor.encode()==original_preparer,"entire original156 preparer independently restored")
    raw,_=read(a.payload);need(sha(raw)==a.expected_payload_sha256,"whole fixed preparation material")
    data=json.loads(raw);fixed=data["fixed"]
    original_v2_payload,_=read(B/"continuation-inputs/runtime-nonzero159-pure-fixed-inputs-v2.json")
    need(sha(original_v2_payload)=="aeb8043c97969e4e0678611635c0f55d1005210767efa77327bd20b7f181832b"
      and inverse["complete_payload_inverse"]["before_text"].encode()==original_v2_payload
      and inverse["complete_payload_inverse"]["after_text"].encode()==raw,"whole previous159v2 and1457 payload inverse")
    previous_payload,_=read(B/"continuation-inputs/runtime-nonzero159-pure-fixed-inputs-v1.json")
    need(sha(previous_payload)=="37f72edd416a17ab2497ec79c086399944dda39689a24619704c8589cc810235","complete previous payload")
    payload_inverse=historical_inverse["complete_payload_inverse"]
    need(payload_inverse["before_text"].encode()==previous_payload and payload_inverse["after_text"].encode()==original_v2_payload,
         "whole historical159v1 and159v2 payload bytes")
    previous_data=json.loads(previous_payload)
    expected_data=json.loads(previous_payload)
    control_row=expected_data["files"]["source_controls.py"]
    correction=payload_inverse["source_control_edit"]
    need(control_row["text"].count(correction["before"])==1 and correction["count"]==1,"single negative construction correction")
    control_row["text"]=control_row["text"].replace(correction["before"],correction["after"])
    control_row["semantic_edits"].append(correction)
    control_row["edits"]=[dict(before=control_row["before"],after=control_row["text"],count=1)]
    need(json.loads(original_v2_payload)==expected_data,"historical159v2 only corrected negative input construction")
    previous_root=T/"rankn_i64_nonzero_pure_v1"
    previous_contract_raw,previous_contract_mode=read(previous_root/"source-contract.json")
    need(sha(previous_contract_raw)=="50fc12f038d997015ed8ce50f9d92b51b9c810d1513f6f3e6a56b039c221831e"
      and previous_contract_mode==0o600,"actual fe48 frozen20 contract")
    previous_contract=json.loads(previous_contract_raw);previous_names=set(previous_contract["local_inputs"])|{"source-contract.json"}
    need(len(previous_names)==20 and {p.relative_to(previous_root).as_posix()for p in previous_root.rglob("*")if p.is_file()}==previous_names,
         "complete frozen previous159 census")
    previous_files={n:read(previous_root/n)for n in sorted(previous_names)}
    for name in previous_names-{"source-contract.json"}:
        rb,mode=previous_files[name]
        need(dict(bytes=len(rb),sha256=sha(rb),mode=mode)==previous_contract["local_inputs"][name],"previous159 complete bytes/mode")
    need(previous_files["source_controls.py"][0].decode()==previous_data["files"]["source_controls.py"]["text"],
         "actual frozen control equals complete before")
    need(fixed["producer_contract_sha256"]==PRODUCER and fixed["cases"]==6756
      and fixed["candidate"]["source_sha256"]=="b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5"
      and fixed["candidate"]["native_sha256"]=="d04effe8f59f6cb36a02b4a285751cf375ff5f267a5fedfb653a862a557b0837"
      and set(data["files"])==CHANGED,"exact159 source material")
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
    E=load(P/"evidence.py","nonzero159_prepare_original_evidence")
    native_root=Path(fixed["native_record_directory"]);authority=Path(fixed["native_authority_path"])
    report=E.jsonfile(native_root/"report.json",fixed["native_report_sha256"])
    native_authority=E.verify_finished_native_authority(authority,fixed["native_actual_authority_sha256"],fixed["native_job_id"],
      report,native_root,PROD,PRODUCER,fixed["candidate"]["native_sha256"])
    need(report["status"]=="PASS_ALL6756_FIXED_I64_NONZERO_AND_SEPARATE_PROTOCOL_OWNER_CONTROLS"
      and report["counts"]["cases"]==6756 and report["counts"]["success"]==6756
      and report["counts"]["rejected"]==0 and report["record_files"]==fixed["native_record_files"]
      and report["native_processes"]==6757 and report["counts"]["protocol_refusals"]==59
      and report["counts"]["late_failure_transactions"]==8
      and report["late_failures_included_in_protocol_refusals"]is True
      and report["postresult_mutation_qualified"]is False
      and report["measured_reference_census_sha256"]==fixed["measured_reference_census_sha256"],"actual complete159 native report")
    intent_raw,_=read(data["native_intent_path"])
    need(sha(intent_raw)==fixed["reviewed_native_intent_sha256"],"entire exact native intent before source installation")
    actual_authority=E.jsonfile(authority,fixed["native_actual_authority_sha256"])
    need(json.dumps(actual_authority["request"],sort_keys=True,separators=(",",":"),allow_nan=False)
      ==json.dumps(json.loads(intent_raw)["request"],sort_keys=True,separators=(",",":"),allow_nan=False),
      "actual complete native request exactly equals reviewed intent")
    need(not Q.exists()and not O.exists(),"independent create-only pure source and output")
    Q.mkdir();O.mkdir();write(O/"prepare.py",recovery_own);write(O/"prepare-derivation.json",recovery_inverse_raw)
    write(O/"original-prepare.py",own);write(O/"original-prepare-derivation.json",inverse_raw)
    write(O/"original1067e-fence-and-history.json",fence_raw)
    dump(O/"old-namespace-readonly-observation.json",old_namespace_observation)
    write(O/"preparation-material.json",raw)
    for name in REUSED:write(Q/name,*originals[name])
    for name,row in data["files"].items():
        write(Q/name,row["text"].encode(),originals[name][1]);write(Q/"before1451"/name,*originals[name])
    write(Q/"parent-source-contract.json",pc,pm)
    for name,path,pin in (
      ("reviewed-native-intent.json",data["native_intent_path"],fixed["reviewed_native_intent_sha256"]),
      ("root-native-review.json",data["root_review_path"],fixed["root_native_review_sha256"])):
        value,mode=read(path);need(sha(value)==pin,"complete fixed "+name);write(Q/name,value,mode)
    praw,pmod=read(PROD/"source-contract.json");need(sha(praw)==PRODUCER,"current producer contract")
    producer=json.loads(praw);pnames=set(producer["local_inputs"])|{"source-contract.json"}
    need(len(pnames)==171 and {p.relative_to(PROD).as_posix()for p in PROD.rglob("*")if p.is_file()}==pnames,"whole171 source census")
    pmap={name:rec(PROD/name)for name in sorted(pnames)}
    for name in pnames-{"source-contract.json"}:
        pin=producer["local_inputs"][name];need(pin=={k:pmap[name][k]for k in pin},"all171 source pin/mode")
    write(Q/"producer-source-contract.json",praw,pmod);dump(Q/"producer-full-census.json",pmap)
    row=data["files"]["read_record.py"];b=row["before"].encode();z=row["text"].encode()
    d=dict(schema="heptatorch.nonzero159.pure-complete-parent20-inverse.v1",parent_contract_sha256=PARENT,
      parent_files=records,reused={n:records[n]for n in REUSED},qualification_transferred=False,
      changed={"read_record.py":dict(before_bytes=len(b),before_sha256=sha(b),after_bytes=len(z),after_sha256=sha(z),
        mode=originals["read_record.py"][1],edits=row["edits"])})
    dump(Q/"full-file-derivation.json",d)
    rows={}
    for name,row in data["files"].items():
        b=row["before"].encode();z=row["text"].encode()
        rows[name]=dict(before_text=row["before"],after_text=row["text"],before_bytes=len(b),after_bytes=len(z),
          before_sha256=sha(b),after_sha256=sha(z),mode=originals[name][1],semantic_edits=row["semantic_edits"])
    dump(Q/"successor-code-derivation.json",dict(schema="heptatorch.nonzero159.complete-three-code-inverse.v1",
      qualification_transferred=False,files=rows))
    write(Q/"README.md",data["readme"].encode(),0o644)
    L=load(Q/"lineage.py","nonzero159_complete_source_lineage")
    controls=load(Q/"source_controls.py","nonzero159_static_reference_plan")
    plan,profile,reference,ledger=controls.reference_plan(L)
    dump(Q/"fixed-reference-batch-census.json",plan)
    members={p.relative_to(Q).as_posix():rec(p)for p in sorted(Q.rglob("*"))if p.is_file()}
    contract=dict(fixed,local_inputs=members);dump(Q/"source-contract.json",contract)
    cp=rec(Q/"source-contract.json");need(L.verify_sources(cp["sha256"])==contract,"complete new1457 reader, original1451 parent20 and all earlier source inverses plus171 current producer files")
    for name,pair in originals.items():need(read(P/name)==pair,"frozen parent source not changed")
    current_names={p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}
    need(current_names==previous_names,"historical159v2 retains all159v1 filenames")
    changed={}
    for name in sorted(previous_names):
        before_raw,before_mode=previous_files[name];after_raw,after_mode=read(P/name)
        need(before_mode==after_mode and read(previous_root/name)==previous_files[name],"previous159 unchanged physical bytes/mode")
        if before_raw!=after_raw:
            changed[name]=dict(before_text=before_raw.decode(),after_text=after_raw.decode(),
              before_sha256=sha(before_raw),after_sha256=sha(after_raw),mode=after_mode,
              edits=[dict(before=before_raw.decode(),after=after_raw.decode(),count=1)])
    need(set(changed)=={"source_controls.py","successor-code-derivation.json","source-contract.json"},
         "only one control module and its two exact metadata identities change")
    need(changed["source_controls.py"]["after_text"]==changed["source_controls.py"]["before_text"].replace(
      correction["before"],correction["after"]),"exact one-line control correction")
    dump(O/"historical-parent159v2-complete-v1-source-inverse.json",dict(
      schema="heptatorch.nonzero159.pure-v2-complete-v1-inverse.v1",before_contract_sha256=sha(previous_contract_raw),
      after_contract_sha256=PARENT,whole_before_manifest={n:dict(bytes=len(v[0]),mode=v[1],sha256=sha(v[0]))for n,v in previous_files.items()},
      unchanged_files=sorted(previous_names-set(changed)),changed=changed,qualification_transferred=False,
      numerical_reader_unchanged=True,four_decoders_unchanged=True))
    actual_recovery_sources={p.relative_to(Q).as_posix():rec(p)for p in sorted(Q.rglob("*"))if p.is_file()}
    need(actual_recovery_sources==recovery_inverse["unchanged_twenty_source_files"]
         and len(actual_recovery_sources)==20 and cp["sha256"]=="e0d4600dcf42d3ab606d6d0eab0c5c187ecb1d06e28fd34fafa847cf8c70da8a",
         "all20 recovery files, all physical modes and complete contract exactly equal originally reviewed bytes")
    need(read(B/"continuation-inputs/prepare-runtime-zero1457-op159-pure-v1.py")[0]==own,
         "original unknown preparation controller remains unchanged")
    dump(O/"native-authority-verification.json",native_authority)
    dump(O/"source-manifest.json",{p.relative_to(Q).as_posix():rec(p)for p in sorted(Q.rglob("*"))if p.is_file()})
    dump(O/"fixed-reference-binding.json",reference);dump(O/"fresh-input-census.json",ledger)
    result=dict(status="PASS_NONZERO159_COMPLETE_PURE_SOURCE_PREPARATION_ONLY",source_root=str(Q),
      source_contract=cp,files=len(members)+1,parent_complete_files=20,recursive_parent_complete_files=80,
      producer_complete_files=171,cases=6756,success=6756,rejected=0,geometries=6756,processes=6757,
      successful_batches=6756,protocol_refusals=59,late_failure_transactions=8,
      late_failures_included_in_protocol_refusals=True,postresult_mutation_qualified=False,
      four_decoder_modules_unchanged=True,three_complete_source_inverses=True,
      previous159v2_all20_unchanged=True,previous159v2_whole_inverse_verified=True,
      historical159v2_only_negative_construction_correction_verified=True,combined1457_actual_native_binding=True,
      source_only_isolated_preparation_recovery=True,original_unknown_job_id="1a26cedfddd-10ced-1067e",
      future_original_launch_fenced=True,historical_execution_outcome="unknown",historical_business_effects="unknown",
      current_process_quiescence_verified=False,old_business_effects_reverted=False,
      all20_source_bytes_and_modes_unchanged=True,recovery_source_controller_sha256=sha(recovery_own),
      original_unknown_controller_sha256=sha(own),formal_fence_history_sha256=sha(fence_raw),
      numerical_records_replayed=False,native_executed=False,Torch_executed=False,HIA_interpreter_used=False,
      native_qualification_transferred=False)
    dump(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--payload",type=Path,required=True)
    p.add_argument("--expected-payload-sha256",required=True);p.add_argument("--expected-controller-sha256",required=True)
    p.add_argument("--expected-derivation-sha256",required=True);main(p.parse_args())
