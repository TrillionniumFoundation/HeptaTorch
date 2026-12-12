#!/usr/bin/env python3
"""Whole parent80 lineage and exact reviewed156 actual-request binding; no execution."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=HERE.with_name("rankn_i64_cumsum_pure_v1")
PRODUCER=HERE.with_name("rankn_i64_cumprod_qualification_v1")
PARENT_SHA="b069336078777ff8a17a169a90d9ae2a67ef0c98ad1be303218749d07db17ed1"
PARENT_VERIFIER="dbc71573bc84081bcbe731990cd3ea3f70fd96bd482ef678499b494b4b81f0ac"
PRODUCER_SHA="e13c364409c8be62dfc7445bf02bc4419af805f16eb7dd0f370ded15bc428f4d"
REUSED={"evidence.py","replay.py","boundary.py","transport.py"}
FIXED=json.loads(r'''{"actual_request_must_equal_whole_reviewed_intent":true,"authority_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-native-authority-v1","candidate":{"source_sha256":"8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9","source_contract_sha256":"e132669b26a72a7ec49d1489cafd3ca114531b9e2894f3d125ee58c30778c468","build_sha256":"d88397db1ade55138e51674bd36032b3af69b247e0dd5d3a1f60be16f94cd70d","native_sha256":"7346e758ec26695ebe6f2f25a7b6da536398aa088bad4cef4a0b627067df9d49","functions":1437,"units":27},"cases":21422,"cpu_quota_percent":100,"exact_H_transport_entries":0,"geometries":1666,"historical_parent_negative_controls":302,"historical_source_controls":{"authority":{"bytes":155562,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/actual-authority-raw-v1.json","sha256":"6b5b92b885db63f28a8fa3d4f3ba655e145f05beac6880400fd544ecb87fa0cf"},"job_id":"1a2699f471e-10ced-dd8d","report":{"bytes":9907,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/report.json","sha256":"23c98f62c8960002698bef3700df4b2165b9eb4ec3deae851356ec3e554575f2"}},"late_failure_transactions":8,"memory_max_bytes":8589934592,"native_actual_authority_sha256":"b6325609fe90839043bbcba0e5b24286fa74f40ac3473bb32d038f78951adc18","native_executed_by_reader":false,"native_job_id":"1a26a449585-10ced-edcc","native_qualification_transferred":false,"native_record_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-native-qualification-v1","native_record_files":18360,"native_report_sha256":"f0369cc848bf11656a746afe0b1d9a1421c91a4e7c0ef9d52184713a91ad0571","new_execution_of_parent_controls":0,"parent_complete_files":20,"parent_pure_contract_sha256":"b069336078777ff8a17a169a90d9ae2a67ef0c98ad1be303218749d07db17ed1","parent_recursive_complete_files":80,"parent_source_root":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumsum_pure_v1","predecessor_pure_results_transferred":false,"processes":1667,"producer_complete_files":147,"producer_contract_sha256":"e13c364409c8be62dfc7445bf02bc4419af805f16eb7dd0f370ded15bc428f4d","protocol_refusals":140,"pure_timeout_seconds":7200,"raw_H_authority_required_outside_native_record":true,"reference_exception_to_abi":{"IndexError":{"count":6664,"status":2}},"reference_observations_sha256":"6d0732291b4cd7baebbeafe78196bbcefc1d4c039251f396a9f039b4a4617087","rejected":6664,"requires_actual_successful_native_job":true,"reviewed_native_intent_sha256":"3ed5f37cac63a265beeb8099b38567d8eb9a2b69a0d4ed2489b0e7122dcb57bd","root_native_review_sha256":"35860ed3b6b52605b576c9fa5167c6b0233b157997d4b781704e07be107e4316","schema":"heptatorch.rankn-i64-cumprod1437.pure-contract.v1","snapshot_fields":17,"source_controls_are_format_only":true,"success":14758,"successful_batches":1666,"parent_intermediate_complete_files":16}''')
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
    need(type(c)is dict and set(c)==set(FIXED)|{"local_inputs"},"exact156 pure contract field set")
    need(canonical({k:c[k]for k in FIXED})==canonical(FIXED),"all exact156 identities/counts/budgets/error classes")
    need(type(c["local_inputs"])is dict and bool(c["local_inputs"]),"whole156 local file census")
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
    need(d["schema"]=="heptatorch.cumprod156.pure-complete-parent20-inverse.v1"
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
      and d["schema"]=="heptatorch.cumprod156.complete-three-code-inverse.v1"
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
    need(type(value)is dict and set(value)==keys and value["schema"]=="heptatorch.cumprod156.fixed-reference-batch-census.v1"
      and value["reference_observations_sha256"]==FIXED["reference_observations_sha256"],"fixed reference batch census")
    need(value["case_count"]==21422 and value["geometry_count"]==1666 and value["success"]==14758
      and value["rejected"]==6664 and value["successful_batches"]==1666 and value["rejection_batches"]==6664
      and value["by_error_type"]=={"IndexError":6664},"complete reference-only denominator")
    rows=value["geometries"];need(type(rows)is list and len(rows)==1666,"every geometry in batch plan")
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
    need(sums==dict(cases=21422,success=14758,rejected=6664,successful_batches=1666,rejection_batches=6664)
      and errors==value["by_error_type"],"complete batch-plan arithmetic")
    return value
def verify_review(review,c,intent):
    need(type(review)is dict and set(review)==set(["schema","status","intent","request","review","original_actual_native_request_job","source_gate","candidate","finite_expected_counts","preserved_conditions","full_upstream_API_qualified","OOM_qualified"]),"exact current root review fields")
    need(review["schema"]=="heptatorch.root-reviewed-cumprod1437-full-native.v1"
      and review["status"]=="APPROVED_UNIQUE_FIXED_NATIVE_REQUEST","actual explicit root approval schema")
    verify_request(review["request"],intent)
    expected_intent=dict(path=str(Path(c["authority_directory"]).parent/"continuation-inputs/runtime-cumprod1437-full21422-native-intent-v1.json"),
      bytes=5620,sha256=c["reviewed_native_intent_sha256"])
    need(canonical(review["intent"])==canonical(expected_intent)
      and canonical(review["source_gate"])==canonical(intent["source_gate"])
      and intent["source_contract"]["sha256"]==PRODUCER_SHA,"root approved exact source gate and whole intent")
    expected=dict(source_sha256=c["candidate"]["source_sha256"],source_contract_sha256=c["candidate"]["source_contract_sha256"],
      native_sha256=c["candidate"]["native_sha256"],own_cold_job="1a26a2ad9dd-10ced-eb3d")
    need(canonical(review["candidate"])==canonical(expected),"whole own1437 SOURCE/cold review identity")
    expected=dict(cases=c["cases"],geometries=c["geometries"],children=c["processes"],successful_outputs=c["success"],
      reference_IndexError_status2=c["rejected"],protocol_refusals=c["protocol_refusals"],
      late_failure_transactions=c["late_failure_transactions"],full_snapshot_fields=c["snapshot_fields"])
    need(canonical(review["finite_expected_counts"])==canonical(expected),"all original finite native counts")
    conditions=json.loads(r'''{"source_and_reference_complete_pins":true,"native_py_and_arena_py_whole_unchanged":true,"original_Session_timeout_seconds":120,"all_complete_frames_and_Owner_bytes":true,"actual_H_authority_outside_native_record_directory":true,"no_Torch_or_HIA_interpreter":true,"no_old_native_qualification_transfer":true,"no_automatic_retry_new_key":true,"timeout_seconds":7200,"cpu_quota_percent":100,"memory_max_bytes":8589934592}''')
    need(canonical(review["preserved_conditions"])==canonical(conditions)and review["full_upstream_API_qualified"]is False
      and review["OOM_qualified"]is False,"whole original request budgets and finite qualification boundary")
    r=review["review"]
    need(r["producer_files"]==147 and r["parent_files"]==133 and r["whole_changed_sources"]==11 and r["full_controller_inverses"]==2
      and r["source_job"]==intent["source_gate"]["job_id"]and r["original_native_and_arena_modules_unchanged"]is True
      and r["whole_original_intent_inverse"]is True,"complete actual independent source review")
    return True
def verify_sources(expected):
    raw,_=read(HERE/"source-contract.json");need(sha(raw)==expected,"explicit156 pure contract SHA")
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
    previous=module(PARENT/"lineage.py","cumprod156_original80_full_source_verifier",PARENT_VERIFIER)
    need(previous.verify_sources(PARENT_SHA)==parent,"complete20 then16 and original80/37/25 source inverses")
    praw,_=read(PRODUCER/"source-contract.json");need(sha(praw)==PRODUCER_SHA
      and praw==read(HERE/"producer-source-contract.json")[0],"whole actual147 producer contract")
    producer_files=checked_map(PRODUCER,praw);need(len(producer_files)==147,"all147 actual producer source files")
    producer_census=json.loads(read(HERE/"producer-full-census.json")[0])
    need(producer_census=={name:dict(bytes=len(row["text"].encode()),sha256=sha(row["text"].encode()),mode=row["mode"])
      for name,row in producer_files.items()},"complete actual147 producer source bytes and modes")
    intent_raw,_=read(HERE/"reviewed-native-intent.json")
    need(sha(intent_raw)==FIXED["reviewed_native_intent_sha256"],"entire reviewed actual native intent")
    intent=json.loads(intent_raw)
    original_intent=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumprod1437-full21422-native-intent-v1.json")
    need(read(original_intent)[0]==intent_raw,"actual immutable external intent whole bytes")
    review_raw,_=read(HERE/"root-native-review.json")
    need(sha(review_raw)==FIXED["root_native_review_sha256"],"entire actual root approval")
    review=json.loads(review_raw)
    original_review=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-cumprod1437-full21422-native-v1.json")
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
    E=module(HERE/"evidence.py","cumprod156_history_complete_H_decoder",c["local_inputs"]["evidence.py"]["sha256"])
    state,streams=E.complete_h_authority(authority["terminal_raw"],authority["output_pages_raw"],h["job_id"])
    E.verify_actual_launch(authority["launch_raw"],h["job_id"],authority["request"])
    need(authority["job_id"]==h["job_id"]and streams["stderr"]==b""
      and json.loads(streams["stdout"].splitlines()[-1])==report,"whole historical actual report and EOF")
    return c
def verify_request(actual,intent):
    need(type(intent)is dict and intent.get("schema")=="heptatorch.cumprod156.fixed-native-launch-intent.v1",
         "reviewed156 intent schema")
    need(type(actual)is dict and canonical(actual)==canonical(intent["request"]),
         "actual request equals whole reviewed intent including all keys, argv, environment, key and limits")
    return True
def validate_actual_identity(value,c,intent,E):
    need(type(value)is dict and set(value)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"},
         "exact six-field original H authority")
    need(value["schema"]=="heptatorch.original-H-authority.v1"and value["job_id"]==c["native_job_id"],
         "exact156 original H authority schema and job")
    verify_request(value["request"],intent)
    launch=E.unpack_raw_tool(value["launch_raw"]);job=launch["job"]
    need(job["id"]==c["native_job_id"]and job["idempotency_key"]==intent["request"]["idempotency_key"],
         "actual launch unique idempotency identity")
    E.verify_actual_launch(value["launch_raw"],c["native_job_id"],intent["request"])
    return dict(schema="heptatorch.cumprod156.exact-reviewed-native-request.v1",
      job_id=c["native_job_id"],reviewed_intent_sha256=c["reviewed_native_intent_sha256"],
      entire_actual_request_equals_reviewed_intent=True,request= value["request"],
      launch_idempotency_key=job["idempotency_key"])
def verify_actual_identity(a,c,E):
    need(a.expected_native_job_id==c["native_job_id"]and a.expected_native_report_sha256==c["native_report_sha256"]
      and a.expected_authority_sha256==c["native_actual_authority_sha256"],"explicit exact native job/report/authority")
    need(str(a.record)==c["native_record_directory"]
      and str(a.authority)==str(Path(c["authority_directory"])/"actual-authority-raw-v1.json"),
      "fixed sealed record and exact external original authority")
    need(a.record not in a.authority.parents,"authority strictly outside all18360 record members")
    value=E.jsonfile(a.authority,c["native_actual_authority_sha256"])
    intent=json.loads(read(HERE/"reviewed-native-intent.json")[0])
    return validate_actual_identity(value,c,intent,E)
