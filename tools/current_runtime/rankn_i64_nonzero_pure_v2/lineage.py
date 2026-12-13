#!/usr/bin/env python3
"""Whole parent80 lineage and exact reviewed159 actual-request binding; no execution."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=HERE.with_name("rankn_i64_cumprod_pure_v1")
PRODUCER=HERE.with_name("rankn_i64_nonzero_qualification_v1")
PARENT_SHA="bb890d0a0508ef42971db7fe991770fd6ef200d6102a8ac4d2498b88eed53e91"
PARENT_VERIFIER="5a6fc79cc5e6e67da5d93607a9432a600c7f141d3da6acc102451c9892cbd449"
PRODUCER_SHA="132f3ba491b868b7d1f5730dc299bd007127992eca98d52c15bd367ddc9e5929"
REUSED={"evidence.py","replay.py","boundary.py","transport.py"}
FIXED=json.loads(r'''{"actual_request_must_equal_whole_reviewed_intent":true,"authority_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs","candidate":{"source_sha256":"8043877cc15a6e3e9dfe47b2205370722f87e928f206fa658b3631120d2db04d","source_contract_sha256":"f2351adf1dbbc5ecbfa54555fa4b70ff7ab51eec006ff619b021fee146a7cd09","build_sha256":"1221e932a2f152c5b5073c7d211616b1e20d202e3e5c2793f3dbb4dd1dedf395","native_sha256":"5fe7348be109c0f8c54cf5ae6449ec5b1a430211730cdfde4705e642f2dd148e","functions":1451,"units":28},"cases":6756,"cpu_quota_percent":100,"exact_H_transport_entries":0,"geometries":6756,"historical_parent_negative_controls":302,"historical_source_controls":{"authority":{"bytes":155562,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/actual-authority-raw-v1.json","sha256":"6b5b92b885db63f28a8fa3d4f3ba655e145f05beac6880400fd544ecb87fa0cf"},"job_id":"1a2699f471e-10ced-dd8d","report":{"bytes":9907,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-argextrema1419-pure-source-controls-v2/report.json","sha256":"23c98f62c8960002698bef3700df4b2165b9eb4ec3deae851356ec3e554575f2"}},"late_failure_transactions":8,"memory_max_bytes":8589934592,"native_actual_authority_sha256":"6b7d8c6cf12553c4290ac04793bf82cd93aede87f8cfa776b68c15db9e09be50","native_executed_by_reader":false,"native_job_id":"1a26c3b3cef-10ced-fdd7","native_qualification_transferred":false,"native_record_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-nonzero159-native-qualification-v1","native_record_files":74350,"native_report_sha256":"f4ebfe8131ca1b1c202f48cb250552def137a846c44dc8c453edfa3b96460481","new_execution_of_parent_controls":0,"parent_complete_files":20,"parent_intermediate_complete_files":16,"parent_pure_contract_sha256":"bb890d0a0508ef42971db7fe991770fd6ef200d6102a8ac4d2498b88eed53e91","parent_recursive_complete_files":80,"parent_source_root":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumprod_pure_v1","predecessor_pure_results_transferred":false,"processes":6757,"producer_complete_files":162,"producer_contract_sha256":"132f3ba491b868b7d1f5730dc299bd007127992eca98d52c15bd367ddc9e5929","protocol_refusals":59,"pure_timeout_seconds":7200,"raw_H_authority_required_outside_native_record":true,"reference_exception_to_abi":{},"reference_observations_sha256":"9b5b6f1ed9a20b5de212eea02be0b460b1fdc08aeff87f708b9cd77981a755cc","rejected":0,"requires_actual_successful_native_job":true,"reviewed_native_intent_sha256":"4628184be5d0dc62306f6bcc738a08c34661ccd6398a7907dfdfceaffb759e9e","root_native_review_sha256":"8b3068060ca4d443353cac3a4a0e5c9f1ba93e62bb509391136672df2495b37d","schema":"heptatorch.rankn-i64-nonzero159.pure-contract.v1","snapshot_fields":17,"source_controls_are_format_only":true,"success":6756,"successful_batches":6756,"native_authority_path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/nonzero159-native-1a26c3b3cef-10ced-fdd7-original-H-authority-v1.json","previous_parent_complete_files":20,"late_failures_included_in_protocol_refusals":true,"unclassified_reference_exception_hardstop":true,"measured_reference_census_sha256":"c79a250bf7ee813cf26f184c57484b1be00ed8f93930aa3c183423fd86b03903","root_native_review_git_blob_sha1":"aa41e884667b98d54d19e9932d6ad8fd30258cc0","postresult_mutation_qualified":false,"OOM_qualified":false}''')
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
ROOT_REVIEW=json.loads(r'''{"schema":"heptatorch.nonzero159.root-native-source-and-exact-intent-review.v1","source_authority":{"job_id":"1a26c318fca-10ced-fd97","stdout_bytes":3588,"stderr_bytes":0,"authority_sha256":"799843814f2bcd85182af4b89dfe803c001c3e6a77d7b0d75f268ff96469ef64","original_request_launch_terminal_and_all_pages_verified":true},"source_report_sha256":"8def0215443880c7492e2132b5408d62ace9c24308c9fd683d59d00f6b494940","all18_whole_files_verified":true,"all13_process_report_stream_files_bound":true,"all4_reports_equal_original_stdout_lossless":true,"source_controls":[73,135,45,39,3],"full162_contract_sha256":"132f3ba491b868b7d1f5730dc299bd007127992eca98d52c15bd367ddc9e5929","actual_previous_native_authority_git":"eec20ffacece87dbb151037b915e20b401b70c44","actual_previous_native_intent_git":"b9538e4d63b7a21b2860091ace7a8a4eeb5a7e94","all5_request_edits_full_inverse":true,"all22_qualifier_changes_complete_inverse":true,"exact_native_intent_sha256":"4628184be5d0dc62306f6bcc738a08c34661ccd6398a7907dfdfceaffb759e9e","exact_native_intent_physical_receipt":{"mode":384,"sha256":"4628184be5d0dc62306f6bcc738a08c34661ccd6398a7907dfdfceaffb759e9e","size":7175,"version":"66306:91751357:7175:1797111830183185770:1797111830183404303","written":7175},"request":{"host":"ai395","executable":"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","args":["-I","-S","-B","/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_nonzero_qualification_v1/qualify.py","--expected-contract-sha256","132f3ba491b868b7d1f5730dc299bd007127992eca98d52c15bd367ddc9e5929","--expected-native-sha256","5fe7348be109c0f8c54cf5ae6449ec5b1a430211730cdfde4705e642f2dd148e","--output","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-nonzero159-native-qualification-v1"],"cwd":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch","env":{},"idempotency_key":"runtime-validation-nonzero159-full6756-native-v1","timeout_seconds":7200,"cpu_quota_percent":100,"memory_max_bytes":8589934592},"native_cases":6756,"geometry_children":6756,"total_children":6757,"protocol_refusals_including8late":59,"complete_snapshot_fields":17,"whole_reviewed_module_sha256":"7b8aec488aad9581df2272cf7a49b05414e090ec91063466d401cc736bc3644d","approval":"APPROVED_FIRST_EXACT_NATIVE_ONLY","full_pytorch_contract_qualification":false}''')
def verify_review(review,c,intent):
    need(type(review)is dict and canonical(review)==canonical(ROOT_REVIEW),"entire immutable root approval, every field")
    need(review["schema"]=="heptatorch.nonzero159.root-native-source-and-exact-intent-review.v1"
      and review["approval"]=="APPROVED_FIRST_EXACT_NATIVE_ONLY","actual explicit root approval schema")
    verify_request(review["request"],intent)
    need(review["exact_native_intent_sha256"]==c["reviewed_native_intent_sha256"]
      and review["full162_contract_sha256"]==PRODUCER_SHA
      and review["source_report_sha256"]==intent["source_gate"]["report"]["sha256"]
      and review["source_authority"]["job_id"]==intent["source_gate"]["job_id"]
      and review["source_authority"]["authority_sha256"]==intent["source_gate"]["actual_authority"]["sha256"],
      "whole original SOURCE and reviewed native intent identities")
    need(review["native_cases"]==c["cases"]==6756 and review["geometry_children"]==c["geometries"]==6756
      and review["total_children"]==c["processes"]==6757
      and review["protocol_refusals_including8late"]==c["protocol_refusals"]==59
      and c["late_failure_transactions"]==8 and c["late_failures_included_in_protocol_refusals"]is True
      and review["complete_snapshot_fields"]==c["snapshot_fields"]==17,
      "all fixed finite counts, including eight late failures within total59")
    need(review["all5_request_edits_full_inverse"]is True
      and review["all22_qualifier_changes_complete_inverse"]is True
      and review["all18_whole_files_verified"]is True and review["all13_process_report_stream_files_bound"]is True
      and review["all4_reports_equal_original_stdout_lossless"]is True
      and review["source_controls"]==[73,135,45,39,3]
      and review["full_pytorch_contract_qualification"]is False,
      "complete actual independent source review and finite qualification")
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
      and praw==read(HERE/"producer-source-contract.json")[0],"whole actual162 producer contract")
    producer_files=checked_map(PRODUCER,praw);need(len(producer_files)==162,"all162 actual producer source files")
    producer_census=json.loads(read(HERE/"producer-full-census.json")[0])
    need(producer_census=={name:dict(bytes=len(row["text"].encode()),sha256=sha(row["text"].encode()),mode=row["mode"])
      for name,row in producer_files.items()},"complete actual162 producer source bytes and modes")
    intent_raw,_=read(HERE/"reviewed-native-intent.json")
    need(sha(intent_raw)==FIXED["reviewed_native_intent_sha256"],"entire reviewed actual native intent")
    intent=json.loads(intent_raw)
    original_intent=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-nonzero159-full6756-native-intent-v1.json")
    need(read(original_intent)[0]==intent_raw,"actual immutable external intent whole bytes")
    review_raw,_=read(HERE/"root-native-review.json")
    need(sha(review_raw)==FIXED["root_native_review_sha256"],"entire actual root approval")
    review=json.loads(review_raw)
    need(FIXED["root_native_review_git_blob_sha1"]=="aa41e884667b98d54d19e9932d6ad8fd30258cc0"
      and sha(review_raw)=="8b3068060ca4d443353cac3a4a0e5c9f1ba93e62bb509391136672df2495b37d",
      "actual immutable Git root approval, complete original bytes retained locally")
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
