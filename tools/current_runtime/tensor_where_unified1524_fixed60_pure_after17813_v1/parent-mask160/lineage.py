#!/usr/bin/env python3
"""Full parent20 ancestry and exact own1467 masked160 request binding; no product execution."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=HERE.with_name("rankn_i64_count_nonzero_pure1457_v1")
PRODUCER=HERE.with_name("tensor_masked_select_qualification_v1")
PARENT_SHA="ac661a1a6689eeac7c84c67b77364ead33874bb7c09733f03c72a97d4d03999d"
PARENT_VERIFIER="6ca02bb42b0188f2dc68438d81a895e0ae1b7a636f39dab01503196cea790256"
PRODUCER_SHA="05a9fc75af37be6dd06bd39e76058e63982240414e5bcb6c8f5c8f7032696415"
REUSED={"evidence.py","replay.py","boundary.py","transport.py"}
FIXED=json.loads(r'''{"actual_request_must_equal_whole_reviewed_intent":true,"authority_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select1467-native-authority-v1","candidate":{"build_sha256":"fccc94a80a808a34347c4f7f33d3ce20b7027932ec98efeabb687a65d8f592e0","functions":1467,"native_sha256":"a63349702708e5b0f8fb19ead103c80dc5cdfb20b917f0ce9d98757e6f010dd9","source_contract_sha256":"d6a8ca20df4d71aa2bae8da9c906ddce154d2d0df1ec92ab769fa3675d5c8efe","source_sha256":"3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b","units":28},"cases":20640,"cpu_quota_percent":100,"detached_mutation_aliases":15540,"empty_output_cases":7400,"exact_H_transport_entries":0,"historical_immediate_parent_negative_controls":188,"historical_immediate_source_controls":{"authority":{"bytes":104386,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumsum1431-pure-source-controls-v1/actual-authority-raw-v1.json","sha256":"8a8219bf852be88ade32cb875e8c511460f7bf6f3f62dd17844ffcd8abca8035"},"job_id":"1a269f5e55f-10ced-e5dc","report":{"bytes":36552,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumsum1431-pure-source-controls-v1/report.json","sha256":"8df7bfd588f627a2936f4ee8b85d12a3aec364cf81f854bc42f45062bae33e37"}},"historical_parent_negative_controls":302,"historical_source_controls":{"authority":{"bytes":155562,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/actual-authority-raw-v1.json","sha256":"6b5b92b885db63f28a8fa3d4f3ba655e145f05beac6880400fd544ecb87fa0cf"},"job_id":"1a2699f471e-10ced-dd8d","report":{"bytes":9907,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/report.json","sha256":"23c98f62c8960002698bef3700df4b2165b9eb4ec3deae851356ec3e554575f2"}},"late_failure_transactions":8,"memory_max_bytes":8589934592,"native_actual_authority_sha256":"8518afcdd1e8e2931d344e166397f1391d14189a55ddac9b85f7c0e8b9edc9e9","native_executed_by_reader":false,"native_job_id":"1a26d4b64c9-10ced-10bd3","native_qualification_transferred":false,"native_record_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select1467-native-qualification-v1","native_record_files":16273,"native_report_sha256":"968ebe1550c1a54594f417e1276642db91d40fb266d3f55e778094dac53da98c","new_execution_of_parent_controls":0,"output_elements":74563,"output_mutations":15540,"parent_complete_files":20,"parent_pure_contract_sha256":"ac661a1a6689eeac7c84c67b77364ead33874bb7c09733f03c72a97d4d03999d","parent_recursive_complete_files":80,"parent_source_root":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_pure1457_v1","predecessor_pure_results_transferred":false,"processes":861,"producer_complete_files":163,"producer_contract_sha256":"05a9fc75af37be6dd06bd39e76058e63982240414e5bcb6c8f5c8f7032696415","producer_source_gate":{"job_id":"1a26d358363-10ced-10a36","authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select1467-qualification-source-v1/actual-authority-raw-v1.json","bytes":14942,"sha256":"25fe85eb4f4b83d6bbc0dae7a00a14c9a0a10861779929fd64b676542dac9c18","git_blob_sha1":"25ac1cfdc2e7523aff7b1f76fd530a95b13fffcb","mode":384,"version":"66306:104125176:14942:1797129018759677265:1797129018771275556","actual_capsule_git":"ad62b8656ddfd108490cb189341d248ed179e2d8"},"report":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select1467-qualification-source-v1/report.json","bytes":3760,"sha256":"655a4876007808d125f93f748f6d90b592bd176ae11b7fc7fbd4638dea1e6321","git_blob_sha1":"dd24a4689c5558dc27af6058f435c65b062c8775"},"substage_reports":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select1467-qualification-source-v1/main/report.json","bytes":10562,"sha256":"f43b2557a906fd70aa5efc522c6d1c70b0f12d617c0ebc3099f2db705aa4253f","git_blob_sha1":"5ca1d77b66fc4d4e90eed2314026eb41ca45ec62"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select1467-qualification-source-v1/arena/report.json","bytes":1732,"sha256":"d732e88c82803c26db9fcde578a189da3e00f3e99fb7fd0444f2c440af04c9ae","git_blob_sha1":"c714c770824a4efce0f25d758219f6e050f24b2c"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select1467-qualification-source-v1/page-growth/report.json","bytes":1108,"sha256":"6fda962e72656fbcf751dcb86e839053385c87b5fc4105ff2bb1c3228db01821","git_blob_sha1":"cb6f87d98237a67e47faa6dcc92eb6f8bfed1776"}],"actual_source_rejections":218,"actual_generic_rejections":59,"actual_operator_specific_rejections":159,"actual_six_dtype_metadata_positives":6,"actual_recorded_owner_positive_observations":135,"actual_arena_rejections":45,"actual_growth_rejections":39,"actual_growth_positives":3,"actual_complete_capsule_git":"ad62b8656ddfd108490cb189341d248ed179e2d8"},"protocol_refusals":66,"pure_timeout_seconds":7200,"raw_H_authority_required_outside_native_record":true,"reference_exception_to_abi":{"incompatible_broadcast":{"cases":4980,"error_type":"RuntimeError","status":2},"non_Bool_mask":{"cases":120,"error_type":"RuntimeError","status":7}},"reference_observations_sha256":"b55ff9d2bea9081d4dc9337c9704a02de5170493b6f30d7f808d85cf79f43254","rejected":5100,"requires_actual_successful_native_job":true,"reviewed_native_intent_sha256":"78715571ca00a4d43071c8ec3b8de4c90614e05ce74e2e2405348a556bea78d8","root_native_review_sha256":"329c8af87e42f800a1556872d2a7a02e71da527308ef459ae579562a711424af","schema":"heptatorch.masked-select1467.pure-contract.v1","snapshot_fields":17,"source_controls_are_format_only":true,"success":15540,"successful_batches":773,"previous_parent_complete_files":20,"native_authority_path":"/home/qq/heptatorch-work/20261210-96be4b2d/masked-select1467-native-authority-v1/actual-authority-raw-v1.json","root_native_review_git_blob_sha1":"a76d252e40094ebe714df1dea09bd2edfd894ef4","root_native_review_path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-masked160-root-native-approval-original-v1.json","native_intent_path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-masked-select1467-full20640-native-intent-v1.json","reviewed_native_intent_bytes":10411,"reviewed_native_intent_git_blob_sha1":"ec83f7982471ce8040d817059b0f45c5d2dea3e8","groups":860,"input_public_references":41046,"input_empty_alias_version_witnesses":31080,"reference_snapshot_count":377820,"reference_snapshot_count_is_not_native_comparison_count":true,"raw_Bool_characterization_cases":54,"reference_relations":{"independent":20136,"same_tensor":234,"detached_alias":270},"reference_release_order":{"alias_then_output":7770,"output_then_alias":7770},"public_dtype_widths":{"0":4,"1":1,"2":8,"4":8,"5":2,"6":2},"historical_combined1457_parent_controls":283,"historical_combined1457_source_controls":{"job_id":"1a26d021542-10ced-10787","report":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-zero1457-op158-pure-source-controls-v1/report.json","bytes":54269,"sha256":"8faa2062159d6b4a858be388b99bd8d2a91d759b246e08b443522750f39c696f"},"authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-op158-pure-full-source-controls-actual-authority-v1.json","bytes":153406,"sha256":"f1ab7a8310ca2b72f17a1e96944d5c025039e30956d6f2dbc1d8b95f873a80d7"}},"qualification_own1467_source_required":true,"masked160_numerical_qualification_transferred":false}''')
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
    need(type(c)is dict and set(c)==set(FIXED)|{"local_inputs"},"exact158 pure contract field set")
    need(canonical({k:c[k]for k in FIXED})==canonical(FIXED),"all exact158 identities/counts/budgets/error classes")
    need(type(c["local_inputs"])is dict and bool(c["local_inputs"]),"whole160 local file census")
    need(type(c["native_record_files"])is int and c["native_record_files"]>0
      and all(type(c[k])is str and len(c[k])==64 and set(c[k])<=set("0123456789abcdef")
          for k in("native_report_sha256","native_actual_authority_sha256")),
      "actual complete native report, authority and record census must be bound")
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
    need(d["schema"]=="heptatorch.masked160.pure-complete-parent20-inverse.v1"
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
      and d["schema"]=="heptatorch.masked160.complete-three-code-inverse.v1"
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
    keys={"schema","reference_observations_sha256","case_count","group_count","success","rejected",
          "successful_batches","rejection_batches","by_error_type","by_refusal_status","groups"}
    need(type(value)is dict and set(value)==keys and value["schema"]=="heptatorch.masked160.fixed-reference-batch-census.v1"
      and value["reference_observations_sha256"]==FIXED["reference_observations_sha256"],"complete fixed masked reference batch census")
    need(value["case_count"]==20640 and value["group_count"]==860 and value["success"]==15540
      and value["rejected"]==5100 and value["successful_batches"]==773 and value["rejection_batches"]==5100
      and value["by_error_type"]=={"RuntimeError":5100}
      and value["by_refusal_status"]=={"2":4980,"7":120},"complete reference-only two-input denominator")
    rows=value["groups"];need(type(rows)is list and len(rows)==860,"every original24-case input group")
    sums={k:0 for k in("cases","success","rejected","successful_batches","rejection_batches")}
    errors={"RuntimeError":0};statuses={"2":0,"7":0}
    for index,row in enumerate(rows):
        need(type(row)is dict and set(row)==set(sums)|{"index","by_error_type","by_refusal_status"}
          and type(row["index"])is int and row["index"]==index,"exact ordered group batch plan")
        for key in sums:
            need(type(row[key])is int and row[key]>=0,"finite nonnegative batch counts");sums[key]+=row[key]
        need(row["cases"]==24 and row["cases"]==row["success"]+row["rejected"]
          and row["rejected"]==row["rejection_batches"]
          and 0<=row["successful_batches"]<=row["success"]
          and (row["successful_batches"]==0)==(row["success"]==0),"all cases and every original refusal retained")
        need(set(row["by_error_type"])==set(errors)and set(row["by_refusal_status"])==set(statuses),
             "original RuntimeError and distinct status2/status7 domains")
        for key in errors:
            need(type(row["by_error_type"][key])is int and row["by_error_type"][key]>=0,"exact error count")
            errors[key]+=row["by_error_type"][key]
        for key in statuses:
            need(type(row["by_refusal_status"][key])is int and row["by_refusal_status"][key]>=0,"exact ABI refusal count")
            statuses[key]+=row["by_refusal_status"][key]
        need(sum(row["by_error_type"].values())==row["rejected"]
          and sum(row["by_refusal_status"].values())==row["rejected"],"every refusal belongs to both exact domains")
    need(sums==dict(cases=20640,success=15540,rejected=5100,successful_batches=773,rejection_batches=5100)
      and errors==value["by_error_type"]and statuses==value["by_refusal_status"],"whole group-plan arithmetic")
    return value
ROOT_REVIEW=json.loads(r'''{"schema":"heptatorch.root.masked160-exact-first-native-approval.v1","status":"APPROVED_ONE_EXACT_NATIVE_REQUEST","static_review_git":"1fa5a90f7f229387c63eb320b1fe46c089be30be","positive_capsule_git":"f0703c1e5469dfe35050fe2009cb4e454669242c","source_actual_root_proof_git":"7e02b49f2e8f108b2b83f9b9be0ac675c087971d","intent":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-masked-select1467-full20640-native-intent-v1.json","bytes":10411,"sha256":"78715571ca00a4d43071c8ec3b8de4c90614e05ce74e2e2405348a556bea78d8","git_blob_sha1":"ec83f7982471ce8040d817059b0f45c5d2dea3e8","mode":384,"version":"66306:91751814:10411:1797129928579576464:1797129928579994761","all_original_request_bytes_and_positive_SDK_verified":true},"request":{"args":["-I","-S","-B","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_select_qualification_v1/qualify.py","--expected-contract-sha256","05a9fc75af37be6dd06bd39e76058e63982240414e5bcb6c8f5c8f7032696415","--expected-native-sha256","a63349702708e5b0f8fb19ead103c80dc5cdfb20b917f0ce9d98757e6f010dd9","--output","/home/qq/heptatorch-work/20261210-96be4b2d/masked-select1467-native-qualification-v1"],"cpu_quota_percent":100,"cwd":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch","env":{},"executable":"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","host":"ai395","idempotency_key":"scope-masked-select1467-full20640-native-v1","memory_max_bytes":8589934592,"timeout_seconds":7200},"original_session_timeout_seconds":120,"scope":{"cases":20640,"success":15540,"rejected":5100,"groups":860,"planned_children":861,"reference_snapshots":377820,"reference_snapshot_count_is_not_actual_native_comparison_count":true,"raw_Bool_characterization":54,"protocol_refusals":66,"late_subset":8},"one_native_request_approved":true,"automatic_retry":false,"record_tree_sealed_after_report":true,"authority_must_be_external":true,"no_new_reference_or_SOURCE_run":true,"qualification_not_transferred":true,"full_schema_qualified":false,"canonical_default_changed":false}''')
def verify_root_review(review,intent):
    need(type(review)is dict and canonical(review)==canonical(ROOT_REVIEW),
         "entire actual masked160 first-native root approval, every original field")
    need(review["schema"]=="heptatorch.root.masked160-exact-first-native-approval.v1"
      and review["status"]=="APPROVED_ONE_EXACT_NATIVE_REQUEST","one explicit first native approval")
    verify_request(review["request"],intent)
    row=review["intent"]
    need(row["path"]==FIXED["native_intent_path"]and row["sha256"]==FIXED["reviewed_native_intent_sha256"]
      and row["bytes"]==FIXED["reviewed_native_intent_bytes"]
      and row["git_blob_sha1"]==FIXED["reviewed_native_intent_git_blob_sha1"]
      and row["mode"]==0o600 and row["all_original_request_bytes_and_positive_SDK_verified"]is True,
      "complete exact physical native intent and positive original receipt")
    need(intent["source_contract"]["sha256"]==PRODUCER_SHA
      and review["request"]["args"][5]==PRODUCER_SHA
      and review["request"]["args"][7]==FIXED["candidate"]["native_sha256"],
      "own163 producer and own1467 image")
    scope=review["scope"]
    need(scope==dict(cases=20640,success=15540,rejected=5100,groups=860,planned_children=861,
      reference_snapshots=377820,reference_snapshot_count_is_not_actual_native_comparison_count=True,
      raw_Bool_characterization=54,protocol_refusals=66,late_subset=8)
      and review["original_session_timeout_seconds"]==120,"all fixed cases and original transaction/session limits")
    need(review["one_native_request_approved"]is True and review["automatic_retry"]is False
      and review["record_tree_sealed_after_report"]is True and review["authority_must_be_external"]is True
      and review["no_new_reference_or_SOURCE_run"]is True and review["qualification_not_transferred"]is True
      and review["full_schema_qualified"]is False and review["canonical_default_changed"]is False,
      "only one native approval; no inherited qualification or further execution")
    return True
def verify_source_gate(value,E):
    need(type(value)is dict and canonical(value)==canonical(FIXED["producer_source_gate"]),
         "whole exact masked160 SOURCE gate including all five raw file pins")
    rows=[value["report"],value["authority"]]+value["substage_reports"]
    need(len(rows)==5,"all SOURCE report, H authority and three substage reports")
    material=[]
    for index,row in enumerate(rows):
        keys={"path","bytes","sha256","git_blob_sha1"}
        if index==1:keys|={"mode","version","actual_capsule_git"}
        need(type(row)is dict and set(row)==keys,"exact SOURCE file record fields")
        raw,mode=read(row["path"])
        need(type(row["bytes"])is int and len(raw)==row["bytes"]and sha(raw)==row["sha256"]
          and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"],
          "all complete SOURCE file bytes/SHA256/GitSHA including nested substages")
        if index==1:need(mode==row["mode"]==0o600 and type(row["version"])is str and row["actual_capsule_git"]=="ad62b8656ddfd108490cb189341d248ed179e2d8",
                         "exact original SOURCE authority metadata and immutable capsule")
        material.append(json.loads(raw))
    report,authority=material[:2]
    need(authority["job_id"]==value["job_id"],"original source job id")
    state,streams=E.complete_h_authority(authority["terminal_raw"],authority["output_pages_raw"],value["job_id"])
    E.verify_actual_launch(authority["launch_raw"],value["job_id"],authority["request"])
    need(streams["stderr"]==b""and json.loads(streams["stdout"].splitlines()[-1])==report,
         "actual complete SOURCE report equals original clean final stdout/EOF")
    return dict(job_id=value["job_id"],complete_files=5,all_full_hashes_verified=True,
                original_actual_terminal_and_complete_streams_verified=True)

def verify_immediate_parent_history(c,E):
    h=c["historical_immediate_source_controls"];values={}
    for key in("report","authority"):
        row=h[key];raw,_=read(row["path"])
        need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"full historical188 "+key)
        values[key]=json.loads(raw)
    report=values["report"];authority=values["authority"]
    need(report["pure_contract_sha256"]=="b069336078777ff8a17a169a90d9ae2a67ef0c98ad1be303218749d07db17ed1" and report["new_negative_controls"]==188
      and report["historical_parent_negative_controls"]==302
      and report["native_executed"]is False and report["numerical_records_replayed"]is False
      and report["subprocess_executed"]is False and report["HIA_interpreter_used"]is False,
      "actual188 predecessor SOURCE controls remain historical only")
    state,streams=E.complete_h_authority(authority["terminal_raw"],authority["output_pages_raw"],h["job_id"])
    E.verify_actual_launch(authority["launch_raw"],h["job_id"],authority["request"])
    need(authority["job_id"]==h["job_id"]and streams["stderr"]==b""
      and json.loads(streams["stdout"].splitlines()[-1])==report,"whole historical188 original raw H/report equality")
    return True

def verify_combined_parent_history(c,E):
    h=c["historical_combined1457_source_controls"];values={}
    for key in("report","authority"):
        row=h[key];raw,_=read(row["path"])
        need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"full historical combined1457 "+key)
        values[key]=json.loads(raw)
    report=values["report"];authority=values["authority"]
    need(report["pure_contract_sha256"]==PARENT_SHA and report["new_negative_controls"]==283
      and report["case_count"]==82274 and report["geometry_count"]==1494
      and report["historical_parent_negative_controls"]==302
      and report["historical_immediate_parent_negative_controls"]==188
      and report["native_executed"]is False and report["numerical_records_replayed"]is False
      and report["subprocess_executed"]is False and report["HIA_interpreter_used"]is False,
      "actual283 parent SOURCE controls are preserved as history, never rerun or transferred")
    state,streams=E.complete_h_authority(authority["terminal_raw"],authority["output_pages_raw"],h["job_id"])
    E.verify_actual_launch(authority["launch_raw"],h["job_id"],authority["request"])
    need(authority["job_id"]==h["job_id"]and streams["stderr"]==b""
      and json.loads(streams["stdout"].splitlines()[-1])==report,
      "complete historical combined1457 original H/report equality")
    return True

def verify_sources(expected):
    raw,_=read(HERE/"source-contract.json");need(sha(raw)==expected,"explicit158 pure contract SHA")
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
    previous=module(PARENT/"lineage.py","count158_original80_full_source_verifier",PARENT_VERIFIER)
    need(previous.verify_sources(PARENT_SHA)==parent,"all original80/37/25 complete source inverses")
    praw,_=read(PRODUCER/"source-contract.json");need(sha(praw)==PRODUCER_SHA
      and praw==read(HERE/"producer-source-contract.json")[0],"whole actual163 producer contract")
    producer_files=checked_map(PRODUCER,praw);need(len(producer_files)==163,"all163 actual producer source files")
    producer_census=json.loads(read(HERE/"producer-full-census.json")[0])
    need(producer_census=={name:dict(bytes=len(row["text"].encode()),sha256=sha(row["text"].encode()),mode=row["mode"])
      for name,row in producer_files.items()},"complete actual163 producer source bytes and modes")
    intent_raw,_=read(HERE/"reviewed-native-intent.json")
    need(sha(intent_raw)==FIXED["reviewed_native_intent_sha256"],"entire reviewed actual native intent")
    intent=json.loads(intent_raw)
    original_intent=Path(c["native_intent_path"])
    need(read(original_intent)[0]==intent_raw,"actual immutable external intent whole bytes")
    review_raw,_=read(HERE/"root-native-review.json")
    need(sha(review_raw)==FIXED["root_native_review_sha256"],"entire actual root approval")
    review=json.loads(review_raw)
    original_review=Path(c["root_native_review_path"])
    need(read(original_review)[0]==review_raw,"actual whole fixed root approval bytes")
    verify_root_review(review,intent)
    source_E=module(HERE/"evidence.py","count158_actual_SOURCE_complete_H_decoder",c["local_inputs"]["evidence.py"]["sha256"])
    verify_source_gate(intent["source_gate"],source_E)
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
    E=module(HERE/"evidence.py","count158_history_complete_H_decoder",c["local_inputs"]["evidence.py"]["sha256"])
    state,streams=E.complete_h_authority(authority["terminal_raw"],authority["output_pages_raw"],h["job_id"])
    E.verify_actual_launch(authority["launch_raw"],h["job_id"],authority["request"])
    need(authority["job_id"]==h["job_id"]and streams["stderr"]==b""
      and json.loads(streams["stdout"].splitlines()[-1])==report,"whole historical actual report and EOF")
    verify_immediate_parent_history(c,E)
    verify_combined_parent_history(c,E)
    return c
def verify_request(actual,intent):
    need(type(intent)is dict and intent.get("schema")=="heptatorch.masked-select160.fixed-native-launch-intent.v1",
         "reviewed158 intent schema")
    need(type(actual)is dict and canonical(actual)==canonical(intent["request"]),
         "actual request equals whole reviewed intent including all keys, argv, environment, key and limits")
    return True
def validate_actual_identity(value,c,intent,E):
    need(type(value)is dict and set(value)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"},
         "exact six-field original H authority")
    need(value["schema"]=="heptatorch.original-H-authority.v1"and value["job_id"]==c["native_job_id"],
         "exact158 original H authority schema and job")
    verify_request(value["request"],intent)
    launch=E.unpack_raw_tool(value["launch_raw"]);job=launch["job"]
    need(job["id"]==c["native_job_id"]and job["idempotency_key"]==intent["request"]["idempotency_key"],
         "actual launch unique idempotency identity")
    E.verify_actual_launch(value["launch_raw"],c["native_job_id"],intent["request"])
    return dict(schema="heptatorch.masked160.exact-reviewed-native-request.v1",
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
