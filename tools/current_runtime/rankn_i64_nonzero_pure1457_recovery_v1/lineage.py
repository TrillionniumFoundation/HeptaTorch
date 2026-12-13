#!/usr/bin/env python3
"""Whole parent80 lineage and exact reviewed159 actual-request binding; no execution."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=HERE.with_name("rankn_i64_nonzero_pure_v2")
PRODUCER=HERE.with_name("rankn_i64_nonzero_qualification1457_v1")
PARENT_SHA="07afe3cf9c806b2956b9739faaf76ee7c3a534feb95f9a7c0cbb8a9113ac6566"
PARENT_VERIFIER="5b4e37d7af764c2e4ba2afe4c125068daf6f49b56b7af3b2ea455b66208028b5"
PRODUCER_SHA="2967305e4ce61ca619fd344f91183ee4cc1c09e72e906f3df69747a5e88c7714"
REUSED={"evidence.py","replay.py","boundary.py","transport.py"}
FIXED=json.loads(r'''{"OOM_qualified":false,"actual_request_must_equal_whole_reviewed_intent":true,"authority_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs","candidate":{"build_sha256":"f1045d5380068f985fa8229a47e841608a68aa3d75e0e297da523e7d86d59486","functions":1457,"native_sha256":"d04effe8f59f6cb36a02b4a285751cf375ff5f267a5fedfb653a862a557b0837","source_contract_sha256":"9c1198b77467f24695904fd4d6d301838148d5e9f3730501c2d9fb58eaf458e7","source_sha256":"b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5","units":28},"cases":6756,"cpu_quota_percent":100,"exact_H_transport_entries":0,"geometries":6756,"historical_parent_negative_controls":302,"historical_source_controls":{"authority":{"bytes":155562,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/actual-authority-raw-v1.json","sha256":"6b5b92b885db63f28a8fa3d4f3ba655e145f05beac6880400fd544ecb87fa0cf"},"job_id":"1a2699f471e-10ced-dd8d","report":{"bytes":9907,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/report.json","sha256":"23c98f62c8960002698bef3700df4b2165b9eb4ec3deae851356ec3e554575f2"}},"late_failure_transactions":8,"late_failures_included_in_protocol_refusals":true,"measured_reference_census_sha256":"c79a250bf7ee813cf26f184c57484b1be00ed8f93930aa3c183423fd86b03903","memory_max_bytes":8589934592,"native_actual_authority_sha256":"fa69e520e205f174180d88368f5ddc47d2301358088330056916d7236b0cc286","native_authority_path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-op159-native-actual-authority-v1.json","native_executed_by_reader":false,"native_job_id":"1a26ccfbdbf-10ced-104ed","native_qualification_transferred":false,"native_record_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-zero1457-op159-native-qualification-v1","native_record_files":74350,"native_report_sha256":"9947654f7f169e5b1ce5bb5ba3006bc4bd8451010a2d37949c1c048ef25dec22","new_execution_of_parent_controls":0,"parent_complete_files":20,"parent_intermediate_complete_files":16,"parent_pure_contract_sha256":"07afe3cf9c806b2956b9739faaf76ee7c3a534feb95f9a7c0cbb8a9113ac6566","parent_recursive_complete_files":80,"parent_source_root":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_nonzero_pure_v2","postresult_mutation_qualified":false,"predecessor_pure_results_transferred":false,"previous_parent_complete_files":20,"processes":6757,"producer_complete_files":171,"producer_contract_sha256":"2967305e4ce61ca619fd344f91183ee4cc1c09e72e906f3df69747a5e88c7714","protocol_refusals":59,"pure_timeout_seconds":7200,"raw_H_authority_required_outside_native_record":true,"reference_exception_to_abi":{},"reference_observations_sha256":"9b5b6f1ed9a20b5de212eea02be0b460b1fdc08aeff87f708b9cd77981a755cc","rejected":0,"requires_actual_successful_native_job":true,"reviewed_native_intent_sha256":"fb07fd0196031c2f99006e6e92ae36df381c7e179aa640d42d563a519f09508c","root_native_review_git_blob_sha1":"6f6922aa7e9f6d5610c67ba49265603e6399d843","root_native_review_sha256":"9b248f89aa20072df4a7b9982b1960a56809f71f3f23c801ac205acda6026f79","schema":"heptatorch.rankn-i64-nonzero159-on1457.pure-contract.v1","snapshot_fields":17,"source_controls_are_format_only":true,"success":6756,"successful_batches":6756,"unclassified_reference_exception_hardstop":true,"root_native_review_path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-two-native-root-approval-original-v1.json","qualification_same_combined_runtime_source":true,"old1451_native_or_pure_qualification_transferred":false,"native_intent_path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-op159-full6756-native-intent-v1.json","reviewed_native_intent_bytes":8023,"reviewed_native_intent_git_blob_sha1":"3ffc6e3ea96712414d15a86c2f765f2272eb1d02"}''')
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)
def read(path):
    path=Path(path).absolute();need(path.resolve(strict=True)==path,"ordinary complete source path")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link complete source")
        pieces=[]
        while True:
            p=os.read(fd,1<<20)
            if not p:break
            pieces.append(p)
        z=os.fstat(fd)
    finally:os.close(fd)
    identity=lambda v:(v.st_dev,v.st_ino,v.st_size,v.st_mode,v.st_mtime_ns,v.st_ctime_ns,v.st_nlink)
    raw=b"".join(pieces);need(identity(a)==identity(z)and len(raw)==a.st_size,"stable complete source bytes")
    return raw,stat.S_IMODE(a.st_mode)
def module(path,name,pin):
    raw,_=read(path);need(sha(raw)==pin,"full module identity: "+str(path))
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def verify_contract(c):
    need(type(c)is dict and set(c)==set(FIXED)|{"local_inputs"},"exact159 pure contract field set")
    need(canonical({k:c[k]for k in FIXED})==canonical(FIXED),"all exact159 identities/counts/budgets/error classes")
    need(type(c["local_inputs"])is dict and bool(c["local_inputs"]),"whole159 local file census")
    return c
def checked_map(root,contract_raw):
    root=Path(root);c=json.loads(contract_raw)
    names=set(c["local_inputs"])|{"source-contract.json"}
    actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
    need(names==actual,"complete external source directory census: "+str(root))
    answer={}
    for name in sorted(names):
        raw,mode=read(root/name);answer[name]=dict(text=raw.decode(),mode=mode)
        if name!="source-contract.json":
            row=c["local_inputs"][name];record=dict(bytes=len(raw),sha256=sha(raw),mode=mode)
            need(set(row)in({"bytes","sha256"},{"bytes","sha256","mode"})and row=={k:record[k]for k in row},"external whole file: "+name)
    return answer
def parent_map():
    raw,_=read(PARENT/"source-contract.json");need(sha(raw)==PARENT_SHA,"complete20 parent contract pin")
    result=checked_map(PARENT,raw);need(len(result)==20,"all20 predecessor files");return result
def recover_parent(originals,active,d):
    need(type(originals)is dict and "source-contract.json"in originals,"whole parent20 map")
    p=originals["source-contract.json"];need(type(p)is dict and set(p)=={"text","mode"},"parent contract bytes/mode")
    need(sha(p["text"].encode())==PARENT_SHA,"original20 contract identity")
    parent=json.loads(p["text"]);names=set(parent["local_inputs"])|{"source-contract.json"}
    need(len(names)==20 and set(originals)==names and set(active)==REUSED|{"read_record.py"},"complete20 and exactfive reused/derived")
    need(type(d)is dict and set(d)=={"schema","parent_contract_sha256","parent_files","changed","reused","qualification_transferred"},
         "exact whole inverse record")
    need(d["schema"]=="heptatorch.nonzero159.pure-complete-parent20-inverse.v1"
      and d["parent_contract_sha256"]==PARENT_SHA and d["qualification_transferred"]is False
      and set(d["parent_files"])==names and set(d["changed"])=={"read_record.py"} and set(d["reused"])==REUSED,
      "full prior80 source ancestry; no qualification transferred")
    for name,row in originals.items():
        need(type(row)is dict and set(row)=={"text","mode"}and type(row["text"])is str and type(row["mode"])is int,
             "whole original text/mode")
        raw=row["text"].encode();record=dict(bytes=len(raw),sha256=sha(raw),mode=row["mode"])
        need(d["parent_files"][name]==record,"all20 whole source bytes and mode: "+name)
        if name!="source-contract.json":need(parent["local_inputs"][name]==record,"original parent contract record")
    for name in REUSED:
        need(active[name]==originals[name]and d["reused"][name]==d["parent_files"][name],"entire unchanged physical replay/decoder: "+name)
    old=originals["read_record.py"];new=active["read_record.py"];row=d["changed"]["read_record.py"]
    need(type(row)is dict and set(row)=={"before_bytes","before_sha256","after_bytes","after_sha256","mode","edits"},"whole reader inverse schema")
    need(new["mode"]==old["mode"]==row["mode"]and row["before_bytes"]==len(old["text"].encode())
      and row["after_bytes"]==len(new["text"].encode())and row["before_sha256"]==sha(old["text"].encode())
      and row["after_sha256"]==sha(new["text"].encode()),"whole old/new reader bytes and mode")
    value=old["text"]
    for edit in row["edits"]:
        need(set(edit)=={"before","after","count"}and type(edit["count"])is int and edit["count"]>0
             and edit["before"]!=edit["after"]and value.count(edit["before"])==edit["count"],"exact forward reader edit")
        value=value.replace(edit["before"],edit["after"])
    need(value==new["text"],"complete forward reader derivation")
    for edit in reversed(row["edits"]):
        need(value.count(edit["after"])==edit["count"],"exact inverse reader occurrence")
        value=value.replace(edit["after"],edit["before"])
    need(value==old["text"],"entire original reader restored")
    return parent

def verify_code_derivation(originals,d):
    need(type(d)is dict and set(d)=={"schema","files","qualification_transferred"}
      and d["schema"]=="heptatorch.nonzero159.complete-three-code-inverse.v1"
      and d["qualification_transferred"]is False and type(d["files"])is dict
      and set(d["files"])=={"lineage.py","read_record.py","source_controls.py"},"exact complete new code inverse")
    for name,row in d["files"].items():
        need(type(row)is dict and set(row)=={"before_text","after_text","before_bytes","after_bytes",
          "before_sha256","after_sha256","mode","semantic_edits"},"complete source inverse row")
        old=originals[name];raw,mode=read(HERE/name)
        need(row["before_text"]==old["text"]and row["after_text"].encode()==raw
          and row["mode"]==old["mode"]==mode
          and row["before_bytes"]==len(old["text"].encode())and row["after_bytes"]==len(raw)
          and row["before_sha256"]==sha(old["text"].encode())and row["after_sha256"]==sha(raw),
          "every complete old/new source byte and mode: "+name)
        value=old["text"]
        need(type(row["semantic_edits"])is list and row["semantic_edits"],"all explicit source edits")
        for edit in row["semantic_edits"]:
            need(type(edit)is dict and set(edit)=={"before","after","count"}
              and type(edit["before"])is type(edit["after"])is str and edit["before"]
              and edit["before"]!=edit["after"]and type(edit["count"])is int and edit["count"]>0
              and value.count(edit["before"])==edit["count"],"exact explicit edit occurrence")
            value=value.replace(edit["before"],edit["after"])
        need(value==row["after_text"],"full forward semantic edits")
        need(value.count(row["after_text"])==1
          and value.replace(row["after_text"],row["before_text"],1)==old["text"],
          "full whole-file inverse restores original source")
    return True

def verify_batch_census(value):
    keys={"schema","reference_observations_sha256","case_count","geometry_count","success","rejected",
          "successful_batches","rejection_batches","by_error_type","geometries"}
    need(type(value)is dict and set(value)==keys and value["schema"]=="heptatorch.nonzero159.fixed-reference-batch-census.v1"
      and value["reference_observations_sha256"]==FIXED["reference_observations_sha256"],"fixed reference batch census")
    need(value["case_count"]==6756 and value["geometry_count"]==6756 and value["success"]==6756
      and value["rejected"]==0 and value["successful_batches"]==6756 and value["rejection_batches"]==0
      and value["by_error_type"]=={},"complete reference-only denominator without unclassified exceptions")
    rows=value["geometries"];need(type(rows)is list and len(rows)==6756,"every geometry in batch plan")
    sums={k:0 for k in("cases","success","rejected","successful_batches","rejection_batches")}
    errors={}
    for index,row in enumerate(rows):
        need(type(row)is dict and set(row)==set(sums)|{"index","by_error_type"}and row["index"]==index,
             "exact ordered geometry batch plan")
        for key in sums:
            need(type(row[key])is int and row[key]>=0,"finite nonnegative batch counts");sums[key]+=row[key]
        need(row["cases"]==row["success"]==row["successful_batches"]==1
          and row["rejected"]==row["rejection_batches"]==0,"one complete success for every frozen input geometry")
        need(type(row["by_error_type"])is dict and not row["by_error_type"],"no unclassified fixed reference exception")
    need(sums==dict(cases=6756,success=6756,rejected=0,successful_batches=6756,rejection_batches=0)
      and errors==value["by_error_type"],"complete batch-plan arithmetic")
    return value
ROOT_REVIEW=json.loads(r'''{"schema":"heptatorch.root.combined1457.complete-two-native-exact-approval.v1","status":"APPROVED_EXACT_FINITE_NATIVE_REQUESTS_ONLY","source_actual_root":{"git":"59ce3d3402341a1b53e1bd78953081e96c077a17","bytes":2599,"sha256":"9434f4bbe1b2bc8255862a6262648d6a757ac3e7da3a33c7842458a8190b3089"},"complete_review_git":"0a8a1a79e3f122ea6729e5143f61286478701bce","complete_positive_git":"4362a5d7c08989f0b5cfac08a24162d9f587aab2","variants":[{"opcode":158,"request":{"args":["-I","-S","-B","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_qualification1457_v1/qualify.py","--expected-contract-sha256","a6acd8a10478166950aa07484e69ee3fb8c4b5cbccc67fe75dfeb47ac3802e1f","--expected-native-sha256","d04effe8f59f6cb36a02b4a285751cf375ff5f267a5fedfb653a862a557b0837","--output","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-zero1457-op158-native-qualification-v1"],"cpu_quota_percent":100,"cwd":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch","env":{},"executable":"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","host":"ai395","idempotency_key":"runtime-validation-zero1457-op158-full82274-native-v1","memory_max_bytes":8589934592,"timeout_seconds":7200},"intent":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-op158-full82274-native-intent-v1.json","bytes":9225,"sha256":"2316024018e5848fa5ede34ac37d429f3ca41518245a4925cff002f8ef73b399","git_blob_sha1":"0f678175f726740a1249b08a3073f6bbedd8b674"},"whole_original_intent_inverse_edits":19,"exact_request_changes":["args.3","args.5","args.7","args.9","idempotency_key"],"original_native_authority":{"job_id":"1a26c11aa96-10ced-fd02","stdout_bytes":11195,"stderr_bytes":0,"authority_sha256":"b9d57d6c935fcba1cd36ed682f66571d9c849fbc550826e567bef8de06858148","original_request_launch_terminal_and_all_pages_verified":true},"source_authority_positive":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/zero1457-op158-full-source-1a26cc23a0e-10ced-1042b-original-H-authority-v1.json","bytes":14694,"sha256":"cf716cc5d3aa1a6356f166733b78a19510cf5a0d1d78e935ecea55974d188c95","mode":384,"version":"66306:91751599:14694:1797121292343540731:1797121292354630579"},"positive_inputs":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-op158-full82274-native-intent-v1.json","bytes":9225,"sha256":"2316024018e5848fa5ede34ac37d429f3ca41518245a4925cff002f8ef73b399","mode":384,"version":"66306:91751619:9225:1797121435728049469:1797121435739282267"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-op158-native-intent-complete-derivation-v1.json","bytes":40988,"sha256":"6f30750770d53bbdc6e6749f4392f6c9a277e9fc860e683f574bacc50f5d3fe9","mode":384,"version":"66306:91751621:40988:1797121438229521967:1797121438240942700"}],"full_cases":82274,"geometries":1494,"protocol_refusals":151,"late_failure_transactions":8,"original_session_timeout_seconds":120,"all_original_numeric_gate_and_native_bytes_unchanged":true},{"opcode":159,"request":{"host":"ai395","executable":"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","args":["-I","-S","-B","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_nonzero_qualification1457_v1/qualify.py","--expected-contract-sha256","2967305e4ce61ca619fd344f91183ee4cc1c09e72e906f3df69747a5e88c7714","--expected-native-sha256","d04effe8f59f6cb36a02b4a285751cf375ff5f267a5fedfb653a862a557b0837","--output","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-zero1457-op159-native-qualification-v1"],"cwd":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch","env":{},"idempotency_key":"runtime-validation-zero1457-op159-full6756-native-v1","timeout_seconds":7200,"cpu_quota_percent":100,"memory_max_bytes":8589934592},"intent":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-op159-full6756-native-intent-v1.json","bytes":8023,"sha256":"fb07fd0196031c2f99006e6e92ae36df381c7e179aa640d42d563a519f09508c","git_blob_sha1":"3ffc6e3ea96712414d15a86c2f765f2272eb1d02"},"whole_original_intent_inverse_edits":14,"exact_request_changes":["args.3","args.5","args.7","args.9","idempotency_key"],"original_native_authority":{"job_id":"1a26c3b3cef-10ced-fdd7","stdout_bytes":40398,"stderr_bytes":0,"authority_sha256":"6b7d8c6cf12553c4290ac04793bf82cd93aede87f8cfa776b68c15db9e09be50","original_request_launch_terminal_and_all_pages_verified":true},"source_authority_positive":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/zero1457-op159-full-source-1a26cc26e69-10ced-10431-original-H-authority-v1.json","bytes":14870,"sha256":"da242dc046070fb30eb2d91d159f09f0898054faa1bbbea9d2908fcdfa4bb79c","mode":384,"version":"66306:91751602:14870:1797121304139401759:1797121304139539171"},"positive_inputs":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-op159-full6756-native-intent-v1.json","bytes":8023,"sha256":"fb07fd0196031c2f99006e6e92ae36df381c7e179aa640d42d563a519f09508c","mode":384,"version":"66306:91751623:8023:1797121440332328393:1797121440343658381"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-op159-native-intent-complete-derivation-v1.json","bytes":34912,"sha256":"a1bcb372798d8f86e75c38dec0ee1dee23d3b7846ce18b9ff83e6afb5db477bb","mode":384,"version":"66306:91751625:34912:1797121442559814637:1797121442589355815"}],"full_cases":6756,"geometries":6756,"protocol_refusals":59,"late_failure_transactions":8,"original_session_timeout_seconds":120,"all_original_numeric_gate_and_native_bytes_unchanged":true}],"session_timeout_seconds":120,"pure_replay_approved":false,"Torch_rerun_approved":false,"native_result_claimed":false,"canonical_default_changed":false,"full_schema_qualified":false}''')
def verify_review(review,c,intent):
    need(type(review)is dict and canonical(review)==canonical(ROOT_REVIEW),
         "entire actual combined1457 root approval, every original field")
    need(review["schema"]=="heptatorch.root.combined1457.complete-two-native-exact-approval.v1"
      and review["status"]=="APPROVED_EXACT_FINITE_NATIVE_REQUESTS_ONLY",
      "actual explicit first finite native approval")
    rows=review["variants"]
    need(type(rows)is list and len(rows)==2 and [x["opcode"]for x in rows]==[158,159],
         "both original complete request entries, no reordered or missing variant")
    row=rows[1]
    verify_request(row["request"],intent)
    need(row["intent"]["path"]==FIXED["native_intent_path"]
      and row["intent"]["sha256"]==FIXED["reviewed_native_intent_sha256"]
      and row["intent"]["bytes"]==FIXED["reviewed_native_intent_bytes"]
      and row["intent"]["git_blob_sha1"]==FIXED["reviewed_native_intent_git_blob_sha1"]
      and intent["source_contract"]["sha256"]==PRODUCER_SHA
      and row["request"]["args"][5]==PRODUCER_SHA
      and row["request"]["args"][7]==FIXED["candidate"]["native_sha256"],
      "whole exact new intent, new producer and same combined1457 image")
    source=intent["source_gate"]
    source_authority=source["actual_authority"]
    need(row["source_authority_positive"]["path"]==source_authority["path"]
      and row["source_authority_positive"]["bytes"]==source_authority["bytes"]
      and row["source_authority_positive"]["sha256"]==source_authority["sha256"]
      and row["source_authority_positive"]["mode"]==0o600,
      "complete original actual SOURCE authority positive physical identity")
    need(row["full_cases"]==FIXED["cases"]==6756
      and row["geometries"]==FIXED["geometries"]==6756
      and row["protocol_refusals"]==FIXED["protocol_refusals"]==59
      and row["late_failure_transactions"]==FIXED["late_failure_transactions"]==8
      and row["original_session_timeout_seconds"]==review["session_timeout_seconds"]==120
      and row["all_original_numeric_gate_and_native_bytes_unchanged"]is True,
      "all original finite cases, Owner transactions and Session budget")
    need(row["exact_request_changes"]==["args.3","args.5","args.7","args.9","idempotency_key"]
      and row["whole_original_intent_inverse_edits"]==14
      and review["pure_replay_approved"]is False and review["Torch_rerun_approved"]is False
      and review["native_result_claimed"]is False and review["canonical_default_changed"]is False
      and review["full_schema_qualified"]is False,
      "only exact new native request approval, without inherited result or further execution")
    return True

def verify_sources(expected):
    raw,_=read(HERE/"source-contract.json");need(sha(raw)==expected,"explicit159 pure contract SHA")
    c=verify_contract(json.loads(raw))
    actual={p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}
    need(actual==set(c["local_inputs"])|{"source-contract.json"},"entire new pure source census")
    for name,row in c["local_inputs"].items():
        need(type(name)is str and Path(name).as_posix()==name and not Path(name).is_absolute()
          and ".."not in Path(name).parts,"ordinary relative source member")
        b,m=read(HERE/name);need(row==dict(bytes=len(b),sha256=sha(b),mode=m),"full local source: "+name)
    originals=parent_map();active={}
    for name in REUSED|{"read_record.py"}:
        b,m=read(HERE/name);active[name]=dict(text=b.decode(),mode=m)
    d=json.loads(read(HERE/"full-file-derivation.json")[0]);parent=recover_parent(originals,active,d)
    verify_code_derivation(originals,json.loads(read(HERE/"successor-code-derivation.json")[0]))
    need(read(HERE/"parent-source-contract.json")[0]==originals["source-contract.json"]["text"].encode(),
         "entire parent contract retained locally")
    previous=module(PARENT/"lineage.py","nonzero159_original80_full_source_verifier",PARENT_VERIFIER)
    need(previous.verify_sources(PARENT_SHA)==parent,"complete20 then previous20 then16 and original80/37/25 source inverses")
    praw,_=read(PRODUCER/"source-contract.json");need(sha(praw)==PRODUCER_SHA
      and praw==read(HERE/"producer-source-contract.json")[0],"whole actual171 producer contract")
    producer_files=checked_map(PRODUCER,praw);need(len(producer_files)==171,"all171 actual producer source files")
    producer_census=json.loads(read(HERE/"producer-full-census.json")[0])
    need(producer_census=={name:dict(bytes=len(row["text"].encode()),sha256=sha(row["text"].encode()),mode=row["mode"])
      for name,row in producer_files.items()},"complete actual171 producer source bytes and modes")
    intent_raw,_=read(HERE/"reviewed-native-intent.json")
    need(sha(intent_raw)==FIXED["reviewed_native_intent_sha256"],"entire reviewed actual native intent")
    intent=json.loads(intent_raw)
    original_intent=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-op159-full6756-native-intent-v1.json")
    need(read(original_intent)[0]==intent_raw,"actual immutable external intent whole bytes")
    review_raw,_=read(HERE/"root-native-review.json")
    need(sha(review_raw)==FIXED["root_native_review_sha256"],"entire actual root approval")
    review=json.loads(review_raw)
    need(FIXED["root_native_review_git_blob_sha1"]=="6f6922aa7e9f6d5610c67ba49265603e6399d843"
      and sha(review_raw)=="9b248f89aa20072df4a7b9982b1960a56809f71f3f23c801ac205acda6026f79"
      and read(FIXED["root_native_review_path"])[0]==review_raw,
      "actual immutable combined1457 root approval, complete original bytes retained locally")
    verify_review(review,c,intent)
    for row in intent["source_gate"].values():
        if type(row)is dict and {"path","bytes","sha256"}<=set(row):
            need(set(row)in({"path","bytes","sha256"},{"path","bytes","sha256","git_blob_sha1"}),"exact SOURCE evidence locator")
            b,_=read(row["path"]);need(len(b)==row["bytes"]and sha(b)==row["sha256"],"actual producer SOURCE report/authority")
            if "git_blob_sha1"in row:
                need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"],
                     "complete SOURCE authority equals its actual immutable Git blob")
    batch=verify_batch_census(json.loads(read(HERE/"fixed-reference-batch-census.json")[0]))
    h=c["historical_source_controls"];values={}
    for key in("report","authority"):
        row=h[key];b,_=read(row["path"])
        need(len(b)==row["bytes"]and sha(b)==row["sha256"],"full historical302 "+key)
        values[key]=json.loads(b)
    report=values["report"];authority=values["authority"]
    need(report["pure_contract_sha256"]=="cc92f9b93d81ee0c683b0f1939bbeb6943b02e99ee9ada6cacc203b2f50cef28" and report["total_negative_controls"]==302
      and report["native_executed"]is False and report["numerical_records_replayed"]is False,
      "302 original controls remain historical only")
    E=module(HERE/"evidence.py","nonzero159_history_complete_H_decoder",c["local_inputs"]["evidence.py"]["sha256"])
    state,streams=E.complete_h_authority(authority["terminal_raw"],authority["output_pages_raw"],h["job_id"])
    E.verify_actual_launch(authority["launch_raw"],h["job_id"],authority["request"])
    need(authority["job_id"]==h["job_id"]and streams["stderr"]==b""
      and json.loads(streams["stdout"].splitlines()[-1])==report,"whole historical actual report and EOF")
    return c
def verify_request(actual,intent):
    need(type(intent)is dict and intent.get("schema")=="heptatorch.nonzero159.full6756-native-intent.v1",
         "reviewed159 intent schema")
    need(type(actual)is dict and canonical(actual)==canonical(intent["request"]),
         "actual request equals whole reviewed intent including all keys, argv, environment, key and limits")
    return True
def validate_actual_identity(value,c,intent,E):
    need(type(value)is dict and set(value)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"},
         "exact six-field original H authority")
    need(value["schema"]=="heptatorch.original-H-authority.v1"and value["job_id"]==c["native_job_id"],
         "exact159 original H authority schema and job")
    verify_request(value["request"],intent)
    launch=E.unpack_raw_tool(value["launch_raw"]);job=launch["job"]
    need(job["id"]==c["native_job_id"]and job["idempotency_key"]==intent["request"]["idempotency_key"],
         "actual launch unique idempotency identity")
    E.verify_actual_launch(value["launch_raw"],c["native_job_id"],intent["request"])
    return dict(schema="heptatorch.nonzero159.exact-reviewed-native-request.v1",
      job_id=c["native_job_id"],reviewed_intent_sha256=c["reviewed_native_intent_sha256"],
      entire_actual_request_equals_reviewed_intent=True,request= value["request"],
      launch_idempotency_key=job["idempotency_key"])
def verify_actual_identity(a,c,E):
    need(a.expected_native_job_id==c["native_job_id"]and a.expected_native_report_sha256==c["native_report_sha256"]
      and a.expected_authority_sha256==c["native_actual_authority_sha256"],"explicit exact native job/report/authority")
    need(str(a.record)==c["native_record_directory"]
      and str(a.authority)==c["native_authority_path"],
      "fixed sealed record and exact external original authority")
    need(a.record not in a.authority.parents,"authority strictly outside every sealed native record member")
    value=E.jsonfile(a.authority,c["native_actual_authority_sha256"])
    intent=json.loads(read(HERE/"reviewed-native-intent.json")[0])
    return validate_actual_identity(value,c,intent,E)
