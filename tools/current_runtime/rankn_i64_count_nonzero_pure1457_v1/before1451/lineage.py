#!/usr/bin/env python3
"""Whole parent80 lineage and exact reviewed158 actual-request binding; no execution."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=HERE.with_name("rankn_i64_cumsum_pure_v1")
PRODUCER=HERE.with_name("rankn_i64_count_nonzero_qualification_v1")
PARENT_SHA="b069336078777ff8a17a169a90d9ae2a67ef0c98ad1be303218749d07db17ed1"
PARENT_VERIFIER="dbc71573bc84081bcbe731990cd3ea3f70fd96bd482ef678499b494b4b81f0ac"
PRODUCER_SHA="75d1eda82ae38a8e224660090ca3c6b739957acde0864eea3429da968922bd87"
REUSED={"evidence.py","replay.py","boundary.py","transport.py"}
FIXED=json.loads(r'''{"actual_request_must_equal_whole_reviewed_intent":true,"authority_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-count-nonzero1451-native-authority-v1","candidate":{"source_sha256":"fdc418d0e7954a421cbc15e4d47623148ad25affcfa93d91ec68bdb2ac962621","source_contract_sha256":"f93c59b248d85169c1276f22492fcf70c9574bbf18f628be9a858a815d77d874","build_sha256":"63ebf6ff536a5c0acf9de88e8e8583315b4adb03f65bdcda74eb370119e75a9f","native_sha256":"7700638365d4a89783869c20d3028abb237d8bfc8026788841e8940b9035255b","functions":1451,"units":28},"cases":82274,"cpu_quota_percent":100,"exact_H_transport_entries":0,"geometries":1494,"historical_parent_negative_controls":302,"historical_source_controls":{"authority":{"bytes":155562,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/actual-authority-raw-v1.json","sha256":"6b5b92b885db63f28a8fa3d4f3ba655e145f05beac6880400fd544ecb87fa0cf"},"job_id":"1a2699f471e-10ced-dd8d","report":{"bytes":9907,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/report.json","sha256":"23c98f62c8960002698bef3700df4b2165b9eb4ec3deae851356ec3e554575f2"}},"late_failure_transactions":8,"memory_max_bytes":8589934592,"native_actual_authority_sha256":"b9d57d6c935fcba1cd36ed682f66571d9c849fbc550826e567bef8de06858148","native_executed_by_reader":false,"native_job_id":"1a26c11aa96-10ced-fd02","native_qualification_transferred":false,"native_record_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-count-nonzero1451-native-qualification-v1","native_record_files":29985,"native_report_sha256":"4b5d90e4ae0c196ada7ff2505eca924e608bc3f2d173a3c86fdb877be0676aed","new_execution_of_parent_controls":0,"parent_complete_files":20,"parent_pure_contract_sha256":"b069336078777ff8a17a169a90d9ae2a67ef0c98ad1be303218749d07db17ed1","parent_recursive_complete_files":80,"parent_source_root":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumsum_pure_v1","predecessor_pure_results_transferred":false,"processes":1495,"producer_complete_files":148,"producer_contract_sha256":"75d1eda82ae38a8e224660090ca3c6b739957acde0864eea3429da968922bd87","protocol_refusals":151,"pure_timeout_seconds":7200,"raw_H_authority_required_outside_native_record":true,"reference_exception_to_abi":{"IndexError":{"count":20898,"status":2},"RuntimeError":{"count":5994,"status":2}},"reference_observations_sha256":"11639e15fb2ba9245a789fc067dea15b5ca153668f8dcf0cb6d68c79e2e3dc00","rejected":26892,"requires_actual_successful_native_job":true,"reviewed_native_intent_sha256":"14b321757e7e2a88f36e2e2cfdc42e425995f4823fa574f9874e878fe3bd4ec6","root_native_review_sha256":"7ca4b1aeef784dfa72a79030942a12f2114e4aaa1a1edcae0f497620eb01f195","schema":"heptatorch.rankn-i64-count-nonzero1451.pure-contract.v1","snapshot_fields":17,"source_controls_are_format_only":true,"success":55382,"successful_batches":3301,"empty_output_cases":8596,"output_elements":149754,"output_mutations":55382,"detached_mutation_aliases":55382,"producer_source_gate":{"actual_arena_rejections":45,"actual_growth_positives":3,"actual_growth_rejections":39,"actual_recorded_owner_positive_observations":135,"actual_source_rejections":95,"authority":{"actual_immutable_git_blob":"3bc9f23597181819656aa54379d0f29541d2de1b","bytes":14670,"git_blob_sha1":"3bc9f23597181819656aa54379d0f29541d2de1b","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-count-nonzero1451-qualification-source-v1/actual-authority-raw-v1.json","sha256":"7830896c625b0871af7098d61512e74ef15ad947b286c1dcea5f78a3b426a06c"},"job_id":"1a26c022410-10ced-fccf","report":{"bytes":3672,"git_blob_sha1":"d4a46ae646109855eed22b650e1b306eee82bb98","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-count-nonzero1451-qualification-source-v1/report.json","sha256":"311590828fe6fde961c070cf9827e794a8facfd09a1f7e0199987ba3add99e12"},"substage_reports":[{"bytes":5046,"git_blob_sha1":"ba13a1854d27d4afd47b5bb797c4ac046e81fe41","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-count-nonzero1451-qualification-source-v1/main/report.json","sha256":"4eb922cbb7b3d963fb1e0dfe1aa1c1f66541b35c9996f471d235b9bb34249381"},{"bytes":1732,"git_blob_sha1":"66973e87dfc31c15a4e6ba242a1e5d02eb05a3b5","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-count-nonzero1451-qualification-source-v1/arena/report.json","sha256":"2285f68d4c58e9e76788c701a01c19089c262b51c161ab2f8ca62217dd97922f"},{"bytes":979,"git_blob_sha1":"5f2b61ac346cc8803dac3eef150600cfcb298150","path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-count-nonzero1451-qualification-source-v1/page-growth/report.json","sha256":"3261084741da7712b543d0b158177877eef564e6fbc44d187601b75dda57724b"}]},"historical_immediate_parent_negative_controls":188,"historical_immediate_source_controls":{"job_id":"1a269f5e55f-10ced-e5dc","report":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumsum1431-pure-source-controls-v1/report.json","bytes":36552,"sha256":"8df7bfd588f627a2936f4ee8b85d12a3aec364cf81f854bc42f45062bae33e37"},"authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumsum1431-pure-source-controls-v1/actual-authority-raw-v1.json","bytes":104386,"sha256":"8a8219bf852be88ade32cb875e8c511460f7bf6f3f62dd17844ffcd8abca8035"}}}''')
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
    need(type(c["local_inputs"])is dict and bool(c["local_inputs"]),"whole158 local file census")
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
    need(d["schema"]=="heptatorch.count158.pure-complete-parent20-inverse.v1"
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
      and d["schema"]=="heptatorch.count158.complete-three-code-inverse.v1"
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
    need(type(value)is dict and set(value)==keys and value["schema"]=="heptatorch.count158.fixed-reference-batch-census.v1"
      and value["reference_observations_sha256"]==FIXED["reference_observations_sha256"],"fixed reference batch census")
    need(value["case_count"]==82274 and value["geometry_count"]==1494 and value["success"]==55382
      and value["rejected"]==26892 and value["successful_batches"]==3301 and value["rejection_batches"]==26892
      and value["by_error_type"]=={"IndexError":20898,"RuntimeError":5994},"complete reference-only denominator")
    rows=value["geometries"];need(type(rows)is list and len(rows)==1494,"every geometry in batch plan")
    sums={k:0 for k in("cases","success","rejected","successful_batches","rejection_batches")}
    errors={"IndexError":0,"RuntimeError":0}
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
    need(sums==dict(cases=82274,success=55382,rejected=26892,successful_batches=3301,rejection_batches=26892)
      and errors==value["by_error_type"],"complete batch-plan arithmetic")
    return value
def verify_root_review(review,intent):
    need(type(review)is dict and review.get("schema")=="heptatorch.root.count158.full82274-native.exact-approval.v1",
         "exact count158 root approval envelope")
    need(canonical(review["request"])==canonical(intent["request"])
      and canonical(review["actual_source_and_exact_request_review"]["request"])==canonical(intent["request"])
      and type(review["intent"])is dict and set(review["intent"])=={"path","bytes","sha256"}
      and review["intent"]["path"]==str(Path(FIXED["authority_directory"]).parent/"continuation-inputs/scope-count-nonzero1451-full82274-native-intent-v1.json")
      and review["intent"]["bytes"]==8642 and review["intent"]["sha256"]==FIXED["reviewed_native_intent_sha256"]
      and review["source_contract"]["sha256"]==PRODUCER_SHA
      and review["expected_source_sha256"]==FIXED["candidate"]["source_sha256"]
      and review["expected_native_sha256"]==FIXED["candidate"]["native_sha256"]
      and type(review["session_timeout_seconds"])is int and review["session_timeout_seconds"]==120
      and review["OOM_or_full_upstream_schema_qualified"]is False
      and review["canonical_default_changed"]is False and review["no_Torch_or_HIA_interpreter"]is True,
      "root approved this exact whole count158 request/source/image without qualification transfer")
    return True

def verify_source_gate(value,E):
    need(type(value)is dict and canonical(value)==canonical(FIXED["producer_source_gate"]),
         "whole exact count158 SOURCE gate including all five raw file pins")
    rows=[value["report"],value["authority"]]+value["substage_reports"]
    need(len(rows)==5,"all SOURCE report, H authority and three substage reports")
    material=[]
    for index,row in enumerate(rows):
        keys={"path","bytes","sha256","git_blob_sha1"}
        if index==1:keys.add("actual_immutable_git_blob")
        need(type(row)is dict and set(row)==keys,"exact SOURCE file record fields")
        raw,_=read(row["path"])
        need(type(row["bytes"])is int and len(raw)==row["bytes"]and sha(raw)==row["sha256"]
          and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"],
          "all complete SOURCE file bytes/SHA256/GitSHA including nested substages")
        if index==1:need(row["actual_immutable_git_blob"]==row["git_blob_sha1"],"same actual immutable SOURCE authority")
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
    need(report["pure_contract_sha256"]==PARENT_SHA and report["new_negative_controls"]==188
      and report["historical_parent_negative_controls"]==302
      and report["native_executed"]is False and report["numerical_records_replayed"]is False
      and report["subprocess_executed"]is False and report["HIA_interpreter_used"]is False,
      "actual188 predecessor SOURCE controls remain historical only")
    state,streams=E.complete_h_authority(authority["terminal_raw"],authority["output_pages_raw"],h["job_id"])
    E.verify_actual_launch(authority["launch_raw"],h["job_id"],authority["request"])
    need(authority["job_id"]==h["job_id"]and streams["stderr"]==b""
      and json.loads(streams["stdout"].splitlines()[-1])==report,"whole historical188 original raw H/report equality")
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
      and praw==read(HERE/"producer-source-contract.json")[0],"whole actual148 producer contract")
    producer_files=checked_map(PRODUCER,praw);need(len(producer_files)==148,"all148 actual producer source files")
    producer_census=json.loads(read(HERE/"producer-full-census.json")[0])
    need(producer_census=={name:dict(bytes=len(row["text"].encode()),sha256=sha(row["text"].encode()),mode=row["mode"])
      for name,row in producer_files.items()},"complete actual148 producer source bytes and modes")
    intent_raw,_=read(HERE/"reviewed-native-intent.json")
    need(sha(intent_raw)==FIXED["reviewed_native_intent_sha256"],"entire reviewed actual native intent")
    intent=json.loads(intent_raw)
    original_intent=Path(c["authority_directory"]).parent/"continuation-inputs/scope-count-nonzero1451-full82274-native-intent-v1.json"
    need(read(original_intent)[0]==intent_raw,"actual immutable external intent whole bytes")
    review_raw,_=read(HERE/"root-native-review.json")
    need(sha(review_raw)==FIXED["root_native_review_sha256"],"entire actual root approval")
    review=json.loads(review_raw)
    original_review=Path(c["authority_directory"]).parent/"continuation-inputs/scope-count158-original-root-native-approval-v1.json"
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
    return c
def verify_request(actual,intent):
    need(type(intent)is dict and intent.get("schema")=="heptatorch.count-nonzero158.fixed-native-launch-intent.v1",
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
    return dict(schema="heptatorch.count158.exact-reviewed-native-request.v1",
      job_id=c["native_job_id"],reviewed_intent_sha256=c["reviewed_native_intent_sha256"],
      entire_actual_request_equals_reviewed_intent=True,request= value["request"],
      launch_idempotency_key=job["idempotency_key"])
def verify_actual_identity(a,c,E):
    need(a.expected_native_job_id==c["native_job_id"]and a.expected_native_report_sha256==c["native_report_sha256"]
      and a.expected_authority_sha256==c["native_actual_authority_sha256"],"explicit exact native job/report/authority")
    need(str(a.record)==c["native_record_directory"]
      and str(a.authority)==str(Path(c["authority_directory"])/"actual-authority-raw-v1.json"),
      "fixed sealed record and exact external original authority")
    need(a.record not in a.authority.parents,"authority strictly outside all29985 record members")
    value=E.jsonfile(a.authority,c["native_actual_authority_sha256"])
    intent=json.loads(read(HERE/"reviewed-native-intent.json")[0])
    return validate_actual_identity(value,c,intent,E)
