#!/usr/bin/env python3
"""Whole parent80 lineage and exact reviewed157 actual-request binding; no execution."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=HERE.with_name("rankn_i64_cumprod_pure_v1")
PRODUCER=HERE.with_name("rankn_i64_cumextrema_qualification_v2")
PARENT_SHA="bb890d0a0508ef42971db7fe991770fd6ef200d6102a8ac4d2498b88eed53e91"
PARENT_VERIFIER="5a6fc79cc5e6e67da5d93607a9432a600c7f141d3da6acc102451c9892cbd449"
PRODUCER_SHA="c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b"
REUSED={"evidence.py","replay.py","boundary.py","transport.py"}
FIXED=json.loads(r'''{"actual_request_must_equal_whole_reviewed_intent":true,"authority_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-native-authority-v1","candidate":{"source_sha256":"fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0","source_contract_sha256":"ba0ba59cf1d2afdadb3dbdbd372cc30a438987b90cff54033f741454adf7af5f","build_sha256":"d7d6385f224b960bc688590f0c4f29fb0cb3f7b5c4ee790bcf35a385f4a29476","native_sha256":"bd9a336ee1beb5903b500a1fdd34f2800e2ffee95dc381b1f62398398258e830","functions":1443,"units":28},"cases":43264,"cpu_quota_percent":100,"exact_H_transport_entries":0,"geometries":1691,"historical_parent_negative_controls":302,"historical_source_controls":{"authority":{"bytes":155562,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/actual-authority-raw-v1.json","sha256":"6b5b92b885db63f28a8fa3d4f3ba655e145f05beac6880400fd544ecb87fa0cf"},"job_id":"1a2699f471e-10ced-dd8d","report":{"bytes":9907,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/report.json","sha256":"23c98f62c8960002698bef3700df4b2165b9eb4ec3deae851356ec3e554575f2"}},"late_failure_transactions":8,"memory_max_bytes":8589934592,"native_actual_authority_sha256":"4b9db1701d2760758186860d185c5aa668c4d0ff2ccf540092b8a245cf7fd3a6","native_executed_by_reader":false,"native_job_id":"1a26abe60fb-10ced-f4b9","native_qualification_transferred":false,"native_record_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-native-qualification-v1","native_record_files":137290,"native_report_sha256":"7a27b74134b375b0f735a136b0ab52c4b9d3e8aeedb645b582f8898d6f90ab70","new_execution_of_parent_controls":0,"parent_complete_files":20,"parent_pure_contract_sha256":"bb890d0a0508ef42971db7fe991770fd6ef200d6102a8ac4d2498b88eed53e91","parent_recursive_complete_files":80,"parent_source_root":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumprod_pure_v1","predecessor_pure_results_transferred":false,"processes":1692,"producer_complete_files":161,"producer_contract_sha256":"c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b","protocol_refusals":139,"pure_timeout_seconds":7200,"raw_H_authority_required_outside_native_record":true,"reference_exception_to_abi":{"IndexError":{"count":13528,"status":2}},"reference_observations_sha256":"f977fa76d901fcee0ae171d1fd71fd0e2b7a90d24953501b947baa46b09ab883","rejected":13528,"requires_actual_successful_native_job":true,"reviewed_native_intent_sha256":"cdfc94ae077c9af0dc6c5e99aea1efd241334d397173436486d283842c89beb5","root_native_review_sha256":"acde09d25c0bf1af01af6b3c6ad23deda6daad804e14873b5bd356c68e67274c","schema":"heptatorch.rankn-i64-cumextrema1443.pure-contract.v1","snapshot_fields":17,"source_controls_are_format_only":true,"success":29736,"successful_batches":3093,"parent_intermediate_complete_files":16,"parent_previous_complete_files":20,"output_tensors_per_success":2,"successful_output_tensors":59472,"paired_version_witnesses":59472,"complete_fields_per_output":17,"both_release_orders_and_full_survivor_witness_required":true,"version_witness_uses_empty_alias_fill_not_Torch_add_implementation":true,"two_output_allocation_failure_points_individually_qualified":false}''')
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
    need(type(c)is dict and set(c)==set(FIXED)|{"local_inputs"},"exact157 pure contract field set")
    need(canonical({k:c[k]for k in FIXED})==canonical(FIXED),"all exact157 identities/counts/budgets/error classes")
    need(type(c["local_inputs"])is dict and bool(c["local_inputs"]),"whole157 local file census")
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
    need(d["schema"]=="heptatorch.cumextrema157.pure-complete-parent20-inverse.v1"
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
      and d["schema"]=="heptatorch.cumextrema157.complete-three-code-inverse.v1"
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
    need(type(value)is dict and set(value)==keys and value["schema"]=="heptatorch.cumextrema157.fixed-reference-batch-census.v1"
      and value["reference_observations_sha256"]==FIXED["reference_observations_sha256"],"fixed reference batch census")
    need(value["case_count"]==43264 and value["geometry_count"]==1691 and value["success"]==29736
      and value["rejected"]==13528 and value["successful_batches"]==3093 and value["rejection_batches"]==13528
      and value["by_error_type"]=={"IndexError":13528},"complete reference-only denominator")
    rows=value["geometries"];need(type(rows)is list and len(rows)==1691,"every geometry in batch plan")
    sums={k:0 for k in("cases","success","rejected","successful_batches","rejection_batches")}
    errors={"IndexError":0}
    for index,row in enumerate(rows):
        need(type(row)is dict and set(row)==set(sums)|{"index","by_error_type"}and row["index"]==index,
             "exact ordered geometry batch plan")
        for key in sums:
            need(type(row[key])is int and row[key]>=0,"finite nonnegative batch counts");sums[key]+=row[key]
        need(row["cases"]==row["success"]+row["rejected"]and row["rejected"]==row["rejection_batches"],
             "one full refusal per original rejected reference")
        need(set(row["by_error_type"])==set(errors),"both original error classes")
        for key in errors:
            need(type(row["by_error_type"][key])is int and row["by_error_type"][key]>=0,"exact error class count")
            errors[key]+=row["by_error_type"][key]
    need(sums==dict(cases=43264,success=29736,rejected=13528,successful_batches=3093,rejection_batches=13528)
      and errors==value["by_error_type"],"complete batch-plan arithmetic")
    return value
def verify_review(review,c,intent):
    expected=json.loads(r'''{"schema":"heptatorch.root-reviewed-cumextrema157-native-intent.v1","status":"REVIEWED_FOR_ONE_EXACT_NATIVE_LAUNCH","intent":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumextrema1443-full43264-native-intent-v1.json","bytes":6513,"sha256":"cdfc94ae077c9af0dc6c5e99aea1efd241334d397173436486d283842c89beb5"},"exact_request":{"host":"ai395","executable":"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","args":["-I","-S","-B","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_qualification_v2/qualify.py","--expected-contract-sha256","c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b","--expected-native-sha256","bd9a336ee1beb5903b500a1fdd34f2800e2ffee95dc381b1f62398398258e830","--output","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-native-qualification-v1"],"cwd":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch","env":{},"idempotency_key":"runtime-validation-cumextrema1443-full43264-native-v1","timeout_seconds":7200,"cpu_quota_percent":100,"memory_max_bytes":8589934592},"source_contract":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_qualification_v2/source-contract.json","bytes":44907,"sha256":"c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b"},"source_actual_job":"1a26a90731e-10ced-f245","source_actual_report":{"HIA_interpreted":false,"Torch_executed":false,"arena_rejections":45,"contract_sha256":"c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b","geometries":1691,"growth_positives":3,"growth_rejections":39,"native_executed":false,"native_qualification_transferred":false,"native_sha256":"bd9a336ee1beb5903b500a1fdd34f2800e2ffee95dc381b1f62398398258e830","paired_source_positives":5,"paired_source_rejections":40,"planned_late_failure_transactions":8,"planned_protocol_rejections":139,"processes":[{"argv":["/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","-I","-S","-B","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_qualification_v2/source_controls.py","--expected-contract-sha256","c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b","--output","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-source-v1/main"],"exit_code":0,"name":"main","seconds":72.24640719685704,"stderr_bytes":0,"stderr_sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","stdout_bytes":5482,"stdout_sha256":"df7dc903d9098da5efa6ff3658e3393ccf571f8e9db496fe7dbe0cfd7c22f045","timeout_seconds":7200},{"argv":["/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","-I","-S","-B","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_qualification_v2/arena_controls.py","--expected-contract-sha256","c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b","--output","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-source-v1/arena"],"exit_code":0,"name":"arena","seconds":0.5373196406289935,"stderr_bytes":0,"stderr_sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","stdout_bytes":1340,"stdout_sha256":"0cd85e3854cf0c9581c6f4c95c444d1c71ace4d025eb6507263af526248d1e72","timeout_seconds":7200},{"argv":["/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","-I","-S","-B","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_qualification_v2/page_growth_controls.py","--expected-contract-sha256","c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b","--output","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-qualification-source-v1/page-growth"],"exit_code":0,"name":"page-growth","seconds":0.5150462309829891,"stderr_bytes":0,"stderr_sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","stdout_bytes":1038,"stdout_sha256":"c7be488f19e5d46eb366894310454249108a1abcbcd5b29728bc9fd04f8b7df4","timeout_seconds":7200}],"recorded_owner_observations":135,"reference_cases":43264,"source_files":161,"source_rejections":73,"source_sha256":"fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0","status":"PASS_COMPLETE_CUMEXTREMA157_SOURCE_REFERENCE_AND_OBSERVER_CONTROLS_ONLY","successful_paired_batches":3093},"source_actual_whole_durable_streams_verified":true,"independent_peer_review":{"report":"/home/qq/heptatorch-work/20261210-96be4b2d/scope-cumextrema157-independent-producer-review-v3/report.json","report_sha256":"a0807f072c8e5170fefcc7d4234568ea7d5401a603bb4c57105d78b05276a697","authority":"/home/qq/heptatorch-work/20261210-96be4b2d/scope-cumextrema157-independent-producer-review-v3/actual-authority-raw-v1.json","authority_sha256":"7a31317aebe3792d83e55d718244d8972f596b200a004dcbd794897807bb761b","actual_job":"1a26ab43f79-10ced-f46f","actual_output_read_by_root":true,"terminal_from_original_peer_H_record":true,"complete233_files161_sources147_parent_files11_full_module_inverses":true},"whole_previous_native_actual_request_verified":true,"complete_request_inverse":[{"field":"args","index":3,"before":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumprod_qualification_v1/qualify.py","after":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_qualification_v2/qualify.py"},{"field":"args","index":5,"before":"e13c364409c8be62dfc7445bf02bc4419af805f16eb7dd0f370ded15bc428f4d","after":"c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b"},{"field":"args","index":7,"before":"7346e758ec26695ebe6f2f25a7b6da536398aa088bad4cef4a0b627067df9d49","after":"bd9a336ee1beb5903b500a1fdd34f2800e2ffee95dc381b1f62398398258e830"},{"field":"args","index":9,"before":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-native-qualification-v1","after":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumextrema1443-native-qualification-v1"},{"field":"idempotency_key","before":"runtime-validation-cumprod1437-full21422-native-v1","after":"runtime-validation-cumextrema1443-full43264-native-v1"}],"unchanged_budget_fields":["host","executable","cwd","env","timeout_seconds","cpu_quota_percent","memory_max_bytes"],"documentation_correction":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/docs/native-rankn-cumextrema157-record-scope-v2.md","bytes":5193,"sha256":"3cea9c519a495175ac1985cd643716629e12392623996d5d73fe60236999dcce","provenance_path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/cumextrema157-record-documentation-correction-v2.json","provenance_sha256":"babcb831797eaf25bb3bfc2e39d8ae54b24447adf8538e9f542d89734b35a069","total_protocol_refusals":139,"late_failure_subset":8,"frozen_sources_unchanged":true},"numerical_qualification_transferred":false,"two_output_allocation_failure_points_individually_qualified":false,"full_PyTorch_equivalence_claimed":false}''')
    need(type(review)is dict and canonical(review)==canonical(expected),"entire actual157 root review; no missing/extra/changed fields")
    need(review["schema"]=="heptatorch.root-reviewed-cumextrema157-native-intent.v1"
      and review["status"]=="REVIEWED_FOR_ONE_EXACT_NATIVE_LAUNCH","actual explicit root approval schema")
    verify_request(review["exact_request"],intent)
    expected_intent=dict(path=str(Path(c["authority_directory"]).parent/"continuation-inputs/runtime-cumextrema1443-full43264-native-intent-v1.json"),
      bytes=6513,sha256=c["reviewed_native_intent_sha256"])
    need(canonical(review["intent"])==canonical(expected_intent)
      and canonical(review["source_contract"])==canonical(intent["source_contract"])
      and intent["source_contract"]["sha256"]==PRODUCER_SHA,"root approved exact producer contract and whole intent")
    need(review["source_actual_job"]==intent["source_gate"]["job_id"]
      and review["source_actual_whole_durable_streams_verified"]is True,"actual complete SOURCE authority")
    source_report=json.loads(read(intent["source_gate"]["report"]["path"])[0])
    need(canonical(review["source_actual_report"])==canonical(source_report),"root whole SOURCE report equals actual pinned report")
    need(source_report["status"]=="PASS_COMPLETE_CUMEXTREMA157_SOURCE_REFERENCE_AND_OBSERVER_CONTROLS_ONLY"
      and source_report["contract_sha256"]==PRODUCER_SHA and source_report["source_files"]==161
      and source_report["source_sha256"]==c["candidate"]["source_sha256"]
      and source_report["native_sha256"]==c["candidate"]["native_sha256"]
      and source_report["reference_cases"]==c["cases"] and source_report["geometries"]==c["geometries"]
      and source_report["successful_paired_batches"]==c["successful_batches"]
      and source_report["planned_protocol_rejections"]==c["protocol_refusals"]
      and source_report["planned_late_failure_transactions"]==c["late_failure_transactions"],
      "all new exact source identities and finite paired counts")
    need(source_report["source_rejections"]==73 and source_report["paired_source_rejections"]==40
      and source_report["paired_source_positives"]==5 and source_report["arena_rejections"]==45
      and source_report["growth_rejections"]==39 and source_report["growth_positives"]==3
      and source_report["recorded_owner_observations"]==135,"all actual source and unchanged arena controls")
    for key in("native_executed","Torch_executed","HIA_interpreted","native_qualification_transferred"):
        need(source_report[key]is False,"SOURCE only: "+key)
    peer=review["independent_peer_review"]
    need(peer["actual_job"]=="1a26ab43f79-10ced-f46f"
      and peer["complete233_files161_sources147_parent_files11_full_module_inverses"]is True
      and peer["actual_output_read_by_root"]is True and peer["terminal_from_original_peer_H_record"]is True,
      "complete independent peer review of the actual producer")
    need(review["whole_previous_native_actual_request_verified"]is True
      and canonical(review["complete_request_inverse"])==canonical(intent["complete_request_inverse"])
      and review["unchanged_budget_fields"]==intent["previous_request_budget_fields_unchanged"],
      "whole original native request and original resource budgets")
    req=review["exact_request"]
    need(req["timeout_seconds"]==7200 and type(req["timeout_seconds"])is int
      and req["cpu_quota_percent"]==100 and type(req["cpu_quota_percent"])is int
      and req["memory_max_bytes"]==8589934592 and type(req["memory_max_bytes"])is int
      and req["env"]=={} and intent["original_session_timeout_seconds"]==120,
      "original outer and per-child resource limits unchanged")
    need(intent["native_cases"]==43264 and intent["geometry_children"]==1691 and intent["total_children"]==1692
      and intent["successful_pairs"]==29736 and intent["successful_outputs"]==59472
      and intent["reference_refusals"]==13528 and intent["complete_snapshot_fields_per_output"]==17
      and intent["output_tensors_per_success"]==2 and intent["paired_version_witnesses"]==59472
      and intent["values_indices_fresh_distinct_Tensor_Storage_Version_required"]is True
      and intent["both_release_orders_and_full_survivor_witness_required"]is True,
      "complete finite paired numerical and ownership domain")
    docs=review["documentation_correction"]
    need(docs["total_protocol_refusals"]==139 and docs["late_failure_subset"]==8
      and docs["frozen_sources_unchanged"]is True,"139 total protocol refusals include the eight late failures")
    need(review["numerical_qualification_transferred"]is False
      and review["two_output_allocation_failure_points_individually_qualified"]is False
      and review["full_PyTorch_equivalence_claimed"]is False
      and intent["version_witness_uses_empty_alias_fill_not_Torch_add_implementation"]is True,
      "exact qualification boundary; no borrowed numerical or OOM qualification")
    return True

def verify_paired_report(report):
    fields={"output_tensors_per_success":2,"paired_version_witnesses":59472,"complete_fields_per_output":17,
      "two_output_allocation_failure_points_individually_qualified":False,
      "version_witness_uses_empty_alias_fill_not_Torch_add_implementation":True}
    need(type(report)is dict,"whole actual native report")
    for key,value in fields.items():
        need(key in report and type(report[key])is type(value)and report[key]==value,"paired report boundary: "+key)
    expected={"geometries":1691,"cases":43264,"success":29736,"rejected":13528,
      "output_elements":1533664,"successful_batches":3093,"output_releases":59472,"input_releases":1691,
      "protocol_refusals":139,"late_failure_transactions":8,"values_releases":29736,"indices_releases":29736,
      "paired_version_witnesses":59472,"survivor_snapshot_comparisons":29736,"full_owner_refusals":13528}
    counts=report["counts"]
    need(type(counts)is dict,"whole actual paired counters")
    for key,value in expected.items():
        need(key in counts and type(counts[key])is int and counts[key]==value,"paired exact counter: "+key)
    need(counts["by_error_type"]=={"IndexError":13528}and counts["by_operation"]==
      {"cummax":{"success":14868,"rejected":6764},"cummin":{"success":14868,"rejected":6764}},
      "all original paired reference operation and exception counts")
    need(type(report["native_processes"])is int and report["native_processes"]==1692,"all geometry and protocol children")
    return True

def verify_sources(expected):
    raw,_=read(HERE/"source-contract.json");need(sha(raw)==expected,"explicit157 pure contract SHA")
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
    previous=module(PARENT/"lineage.py","cumextrema157_original80_full_source_verifier",PARENT_VERIFIER)
    need(previous.verify_sources(PARENT_SHA)==parent,"complete20 then previous20 then16 and original80/37/25 source inverses")
    praw,_=read(PRODUCER/"source-contract.json");need(sha(praw)==PRODUCER_SHA
      and praw==read(HERE/"producer-source-contract.json")[0],"whole actual161 producer contract")
    producer_files=checked_map(PRODUCER,praw);need(len(producer_files)==161,"all161 actual producer source files")
    producer_census=json.loads(read(HERE/"producer-full-census.json")[0])
    need(producer_census=={name:dict(bytes=len(row["text"].encode()),sha256=sha(row["text"].encode()),mode=row["mode"])
      for name,row in producer_files.items()},"complete actual161 producer source bytes and modes")
    intent_raw,_=read(HERE/"reviewed-native-intent.json")
    need(sha(intent_raw)==FIXED["reviewed_native_intent_sha256"],"entire reviewed actual native intent")
    intent=json.loads(intent_raw)
    original_intent=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumextrema1443-full43264-native-intent-v1.json")
    need(read(original_intent)[0]==intent_raw,"actual immutable external intent whole bytes")
    review_raw,_=read(HERE/"root-native-review.json")
    need(sha(review_raw)==FIXED["root_native_review_sha256"],"entire actual root approval")
    review=json.loads(review_raw)
    original_review=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-cumextrema157-native-v1.json")
    need(read(original_review)[0]==review_raw,"actual immutable external root review whole bytes")
    verify_review(review,c,intent)
    for row in intent["source_gate"].values():
        if type(row)is dict and set(row)=={"path","bytes","sha256"}:
            b,_=read(row["path"]);need(len(b)==row["bytes"]and sha(b)==row["sha256"],"actual producer SOURCE report/authority")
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
    E=module(HERE/"evidence.py","cumextrema157_history_complete_H_decoder",c["local_inputs"]["evidence.py"]["sha256"])
    state,streams=E.complete_h_authority(authority["terminal_raw"],authority["output_pages_raw"],h["job_id"])
    E.verify_actual_launch(authority["launch_raw"],h["job_id"],authority["request"])
    need(authority["job_id"]==h["job_id"]and streams["stderr"]==b""
      and json.loads(streams["stdout"].splitlines()[-1])==report,"whole historical actual report and EOF")
    return c
def verify_request(actual,intent):
    need(type(intent)is dict and intent.get("schema")=="heptatorch.cumextrema157.fixed-native-launch-intent.v1",
         "reviewed157 intent schema")
    need(type(actual)is dict and canonical(actual)==canonical(intent["request"]),
         "actual request equals whole reviewed intent including all keys, argv, environment, key and limits")
    return True
def validate_actual_identity(value,c,intent,E):
    need(type(value)is dict and set(value)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"},
         "exact six-field original H authority")
    need(value["schema"]=="heptatorch.original-H-authority.v1"and value["job_id"]==c["native_job_id"],
         "exact157 original H authority schema and job")
    verify_request(value["request"],intent)
    launch=E.unpack_raw_tool(value["launch_raw"]);job=launch["job"]
    need(job["id"]==c["native_job_id"]and job["idempotency_key"]==intent["request"]["idempotency_key"],
         "actual launch unique idempotency identity")
    E.verify_actual_launch(value["launch_raw"],c["native_job_id"],intent["request"])
    return dict(schema="heptatorch.cumextrema157.exact-reviewed-native-request.v1",
      job_id=c["native_job_id"],reviewed_intent_sha256=c["reviewed_native_intent_sha256"],
      entire_actual_request_equals_reviewed_intent=True,request= value["request"],
      launch_idempotency_key=job["idempotency_key"])
def verify_actual_identity(a,c,E):
    need(a.expected_native_job_id==c["native_job_id"]and a.expected_native_report_sha256==c["native_report_sha256"]
      and a.expected_authority_sha256==c["native_actual_authority_sha256"],"explicit exact native job/report/authority")
    need(str(a.record)==c["native_record_directory"]
      and str(a.authority)==str(Path(c["authority_directory"])/"actual-authority-raw-v1.json"),
      "fixed sealed record and exact external original authority")
    need(a.record not in a.authority.parents,"authority strictly outside all fixed native record members")
    value=E.jsonfile(a.authority,c["native_actual_authority_sha256"])
    intent=json.loads(read(HERE/"reviewed-native-intent.json")[0])
    return validate_actual_identity(value,c,intent,E)
