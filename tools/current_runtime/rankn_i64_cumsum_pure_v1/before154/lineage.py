#!/usr/bin/env python3
"""Whole parent80 lineage and exact reviewed154 actual-request binding; no execution."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=HERE.with_name("rankn_i64_argextrema_pure_v2")
PRODUCER=HERE.with_name("rankn_i64_prod_qualification_v2")
PARENT_SHA="cc92f9b93d81ee0c683b0f1939bbeb6943b02e99ee9ada6cacc203b2f50cef28"
PARENT_VERIFIER="78b120daa576b2dbbb55b30a95911f11a11beaafc40b15ee976a7531f1c469fe"
PRODUCER_SHA="2841b8e5968f4997e4c18b6b39a11c7180093a1ca6f8538062ec6d095e391244"
REUSED={"evidence.py","replay.py","boundary.py","transport.py"}
FIXED=json.loads(r'''{"schema":"heptatorch.rankn-i64-prod1425.pure-contract.v1","producer_contract_sha256":"2841b8e5968f4997e4c18b6b39a11c7180093a1ca6f8538062ec6d095e391244","parent_pure_contract_sha256":"cc92f9b93d81ee0c683b0f1939bbeb6943b02e99ee9ada6cacc203b2f50cef28","parent_source_root":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_argextrema_pure_v2","candidate":{"source_sha256":"16ac9c87bd63ff7e464b0b56a10d455fa241e8cb5c49cc2ee012d935cf490661","source_contract_sha256":"4313bce6f34eb83bf908de433273c97c559c165ad682b506168509892bdb1974","build_sha256":"e62718f7404fe172915d9968c353a91f2a6456c8af373f8c2440f84a95540f9a","native_sha256":"adf92450f63eb816dcc9122870a5429190fb860e71aa4e9480e81d1532d5c4ce","functions":1425,"units":27},"cases":43100,"geometries":1492,"processes":1493,"success":29672,"rejected":13428,"successful_batches":3044,"protocol_refusals":154,"late_failure_transactions":8,"snapshot_fields":17,"parent_complete_files":80,"producer_complete_files":120,"historical_parent_negative_controls":302,"new_execution_of_parent_controls":0,"native_record_files":19550,"exact_H_transport_entries":0,"pure_timeout_seconds":7200,"cpu_quota_percent":100,"memory_max_bytes":8589934592,"reference_exception_to_abi":{"IndexError":{"count":11936,"status":2},"TypeError":{"count":1492,"status":7}},"native_job_id":"1a269bf5cb8-10ced-e172","native_report_sha256":"f36af58df98ad30dd0e1c2ff09e0d18f9a03985f64a856c118b0741dae3f76fb","native_actual_authority_sha256":"489e7b309f3f34559ffab95297817df2151f5c7f6e4f654186a069a3a3dbc327","reviewed_native_intent_sha256":"b6e6d927d014dcf67c7f3072fef6db9fb69598ec0d3228046643d64329bf720a","root_native_review_sha256":"9eef9871d1a4a22f3166bd63859f3ce6f784f942d104217a9f7f87b744d8e4ae","reference_observations_sha256":"9f019fa965b30395975e883a53c9831f8e7f5ec3faf0e80c41b93d528a168e80","native_record_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-prod1425-native-qualification-v1","authority_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-prod1425-native-authority-v1","native_executed_by_reader":false,"native_qualification_transferred":false,"raw_H_authority_required_outside_native_record":true,"actual_request_must_equal_whole_reviewed_intent":true,"requires_actual_successful_native_job":true,"source_controls_are_format_only":true,"historical_source_controls":{"job_id":"1a2699f471e-10ced-dd8d","report":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/report.json","bytes":9907,"sha256":"23c98f62c8960002698bef3700df4b2165b9eb4ec3deae851356ec3e554575f2"},"authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/actual-authority-raw-v1.json","bytes":155562,"sha256":"6b5b92b885db63f28a8fa3d4f3ba655e145f05beac6880400fd544ecb87fa0cf"}}}''')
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
    need(type(c)is dict and set(c)==set(FIXED)|{"local_inputs"},"exact154 pure contract field set")
    need(canonical({k:c[k]for k in FIXED})==canonical(FIXED),"all exact154 identities/counts/budgets/error classes")
    need(type(c["local_inputs"])is dict and bool(c["local_inputs"]),"whole154 local file census")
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
    raw,_=read(PARENT/"source-contract.json");need(sha(raw)==PARENT_SHA,"complete80 parent contract pin")
    result=checked_map(PARENT,raw);need(len(result)==80,"all80 predecessor files");return result
def recover_parent(originals,active,d):
    need(type(originals)is dict and "source-contract.json"in originals,"whole parent80 map")
    p=originals["source-contract.json"];need(type(p)is dict and set(p)=={"text","mode"},"parent contract bytes/mode")
    need(sha(p["text"].encode())==PARENT_SHA,"original80 contract identity")
    parent=json.loads(p["text"]);names=set(parent["local_inputs"])|{"source-contract.json"}
    need(len(names)==80 and set(originals)==names and set(active)==REUSED|{"read_record.py"},"complete80 and exactfive reused/derived")
    need(type(d)is dict and set(d)=={"schema","parent_contract_sha256","parent_files","changed","reused","qualification_transferred"},
         "exact whole inverse record")
    need(d["schema"]=="heptatorch.prod154.pure-complete-parent80-inverse.v1"
      and d["parent_contract_sha256"]==PARENT_SHA and d["qualification_transferred"]is False
      and set(d["parent_files"])==names and set(d["changed"])=={"read_record.py"} and set(d["reused"])==REUSED,
      "full prior80 source ancestry; no qualification transferred")
    for name,row in originals.items():
        need(type(row)is dict and set(row)=={"text","mode"}and type(row["text"])is str and type(row["mode"])is int,
             "whole original text/mode")
        raw=row["text"].encode();record=dict(bytes=len(raw),sha256=sha(raw),mode=row["mode"])
        need(d["parent_files"][name]==record,"all80 whole source bytes and mode: "+name)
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

def verify_batch_census(value):
    keys={"schema","reference_observations_sha256","case_count","geometry_count","success","rejected",
          "successful_batches","rejection_batches","by_error_type","geometries"}
    need(type(value)is dict and set(value)==keys and value["schema"]=="heptatorch.prod154.fixed-reference-batch-census.v1"
      and value["reference_observations_sha256"]==FIXED["reference_observations_sha256"],"fixed reference batch census")
    need(value["case_count"]==43100 and value["geometry_count"]==1492 and value["success"]==29672
      and value["rejected"]==13428 and value["successful_batches"]==3044 and value["rejection_batches"]==13428
      and value["by_error_type"]=={"IndexError":11936,"TypeError":1492},"complete reference-only denominator")
    rows=value["geometries"];need(type(rows)is list and len(rows)==1492,"every geometry in batch plan")
    sums={k:0 for k in("cases","success","rejected","successful_batches","rejection_batches")}
    errors={"IndexError":0,"TypeError":0}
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
    need(sums==dict(cases=43100,success=29672,rejected=13428,successful_batches=3044,rejection_batches=13428)
      and errors==value["by_error_type"],"complete batch-plan arithmetic")
    return value
def verify_sources(expected):
    raw,_=read(HERE/"source-contract.json");need(sha(raw)==expected,"explicit154 pure contract SHA")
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
    need(read(HERE/"parent-source-contract.json")[0]==originals["source-contract.json"]["text"].encode(),
         "entire parent contract retained locally")
    previous=module(PARENT/"schema_lineage.py","prod154_original80_full_source_verifier",PARENT_VERIFIER)
    need(previous.verify_sources(PARENT_SHA)==parent,"all original80/37/25 complete source inverses")
    praw,_=read(PRODUCER/"source-contract.json");need(sha(praw)==PRODUCER_SHA
      and praw==read(HERE/"producer-source-contract.json")[0],"whole actual120 producer contract")
    producer_files=checked_map(PRODUCER,praw);need(len(producer_files)==120,"all120 actual producer source files")
    producer_census=json.loads(read(HERE/"producer-full-census.json")[0])
    need(producer_census=={name:dict(bytes=len(row["text"].encode()),sha256=sha(row["text"].encode()),mode=row["mode"])
      for name,row in producer_files.items()},"complete actual120 producer source bytes and modes")
    intent_raw,_=read(HERE/"reviewed-native-intent.json")
    need(sha(intent_raw)==FIXED["reviewed_native_intent_sha256"],"entire reviewed actual native intent")
    intent=json.loads(intent_raw)
    original_intent=Path(c["authority_directory"]).parent/"continuation-inputs/launch-rankn-i64-prod1425-full43100-native-v1-intent.json"
    need(read(original_intent)[0]==intent_raw,"actual immutable external intent whole bytes")
    review_raw,_=read(HERE/"root-native-review.json")
    need(sha(review_raw)==FIXED["root_native_review_sha256"],"entire actual root approval")
    review=json.loads(review_raw)
    original_review=Path(c["authority_directory"]).parent/"continuation-inputs/root-reviewed-prod154-native-v1.json"
    need(read(original_review)[0]==review_raw and canonical(review["authorized_unique_request"])==canonical(intent["request"])
      and review["intent_sha256"]==c["reviewed_native_intent_sha256"]
      and review["source_contract_sha256"]==PRODUCER_SHA,"root approved this exact whole native request")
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
    need(report["pure_contract_sha256"]==PARENT_SHA and report["total_negative_controls"]==302
      and report["native_executed"]is False and report["numerical_records_replayed"]is False,
      "302 original controls remain historical only")
    E=module(HERE/"evidence.py","prod154_history_complete_H_decoder",c["local_inputs"]["evidence.py"]["sha256"])
    state,streams=E.complete_h_authority(authority["terminal_raw"],authority["output_pages_raw"],h["job_id"])
    E.verify_actual_launch(authority["launch_raw"],h["job_id"],authority["request"])
    need(authority["job_id"]==h["job_id"]and streams["stderr"]==b""
      and json.loads(streams["stdout"].splitlines()[-1])==report,"whole historical actual report and EOF")
    return c
def verify_request(actual,intent):
    need(type(intent)is dict and intent.get("schema")=="heptatorch.prod154.fixed-native-launch-intent.v1",
         "reviewed154 intent schema")
    need(type(actual)is dict and canonical(actual)==canonical(intent["request"]),
         "actual request equals whole reviewed intent including all keys, argv, environment, key and limits")
    return True
def validate_actual_identity(value,c,intent,E):
    need(type(value)is dict and set(value)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"},
         "exact six-field original H authority")
    need(value["schema"]=="heptatorch.original-H-authority.v1"and value["job_id"]==c["native_job_id"],
         "exact154 original H authority schema and job")
    verify_request(value["request"],intent)
    launch=E.unpack_raw_tool(value["launch_raw"]);job=launch["job"]
    need(job["id"]==c["native_job_id"]and job["idempotency_key"]==intent["request"]["idempotency_key"],
         "actual launch unique idempotency identity")
    E.verify_actual_launch(value["launch_raw"],c["native_job_id"],intent["request"])
    return dict(schema="heptatorch.prod154.exact-reviewed-native-request.v1",
      job_id=c["native_job_id"],reviewed_intent_sha256=c["reviewed_native_intent_sha256"],
      entire_actual_request_equals_reviewed_intent=True,request= value["request"],
      launch_idempotency_key=job["idempotency_key"])
def verify_actual_identity(a,c,E):
    need(a.expected_native_job_id==c["native_job_id"]and a.expected_native_report_sha256==c["native_report_sha256"]
      and a.expected_authority_sha256==c["native_actual_authority_sha256"],"explicit exact native job/report/authority")
    need(str(a.record)==c["native_record_directory"]
      and str(a.authority)==str(Path(c["authority_directory"])/"actual-authority-raw-v1.json"),
      "fixed sealed record and exact external original authority")
    need(a.record not in a.authority.parents,"authority strictly outside all19550 record members")
    value=E.jsonfile(a.authority,c["native_actual_authority_sha256"])
    intent=json.loads(read(HERE/"reviewed-native-intent.json")[0])
    return validate_actual_identity(value,c,intent,E)
