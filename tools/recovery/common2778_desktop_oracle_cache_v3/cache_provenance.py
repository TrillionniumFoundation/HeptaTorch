"""Read every canonical/reused/attempt byte; do not reinterpret W3 as old W2."""
import hashlib,importlib.util,json,re
from pathlib import Path
SOURCE=Path("/tmp/HeptaTorch-common2778-desktop-range-source-v3")
OUTPUT=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v3")
PINS={
 "run.py":(4971,"1c56ff2a4be1da6de9e70449e02717bbbda6d94a923ac2188a90141d3bbc883b"),
 "recovery.py":(14442,"f09a32003b6a07787a3ab38727da50e164845335d3cd09837d6221721923a5d2"),
 "original-range.py":(13975,"510e73ce85bf55589c3f48df738630af59af54eef9d21538c3989f117f2bbf70"),
 "check.py":(7370,"56825855597121d8ccca6de31f3034e0a6559f96e774d5acbe7af02d8eabc9aa")}
REUSED=set(range(39))-{8}
MISSING={8,*range(39,200)}
def need(ok,message):
    if not ok:raise ValueError(message)
def source_paths():return [SOURCE/name for name in PINS]+[SOURCE/"source-check/report.json"]
def load_range():
    for name,(size,sha) in PINS.items():
        raw=(SOURCE/name).read_bytes()
        need(len(raw)==size and hashlib.sha256(raw).hexdigest()==sha,"complete actual frozen recovery source "+name)
    spec=importlib.util.spec_from_file_location("unchanged_actual_recovery_v3",SOURCE/"run.py")
    driver=importlib.util.module_from_spec(spec);spec.loader.exec_module(driver)
    return driver.load_base()
def attempt_shape(row,output):
    i=row["index"];p=row["provenance"];steps=p["new_attempts"]
    need(type(i) is int and 0<=i<200,"actual partition index")
    if i in REUSED:
        need(p["kind"]=="REUSED_COMPLETE_V2_SUCCESS" and steps==[]
             and p["origin_directory"]==str(Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v2")/"parts"/f"{i:04d}"),
             "only exact old38 complete ranges may be reused")
        return []
    need(i in MISSING and p["kind"]=="NEW_ACTUAL_ORIGINAL_URL_GET" and 1<=len(steps)<=2,
         "one or two actual attempts for every missing range")
    for n,step in enumerate(steps):
        need(type(step["attempt"]) is int and step["attempt"]==n and
             step["directory"]==str(output/"attempts"/f"{i:04d}"/f"{n:02d}"/"parts"/f"{i:04d}"),
             "complete ordered exact attempt directory")
        expected="PASS_EXACT_OFFICIAL_RANGE_BYTES" if n==len(steps)-1 else "FAIL_NEW_ATTEMPT_RETAINED"
        need(step["status"]==expected,"all previous attempts failed; only final attempt chosen")
    need(p["origin_directory"]==steps[-1]["directory"],"chosen bytes came from final recorded actual attempt")
    return steps
def allowed_failure(record):
    kind=record["retry_reason"];name=record["exception_type"];message=record["error"]
    if kind=="SHORT_BODY_EOF":
        return name=="ValueError" and message=="range reached EOF at exact requested length"
    if kind=="SHORT_BODY_INCOMPLETE_READ":return name=="IncompleteRead"
    if kind!="CONNECTION_FAILURE":return False
    if name in ("TimeoutError","ConnectionError","ConnectionAbortedError","ConnectionResetError",
                "ConnectionRefusedError","BrokenPipeError","RemoteDisconnected"):return True
    if name=="OSError":return re.match(r"^\[Errno (103|104|111|110|113|101)\]",message) is not None
    if name=="URLError":
        return any(word in message for word in ("timed out","Connection reset","Connection refused",
                    "Connection aborted","Network is unreachable","No route to host","Remote end closed"))
    return False
def validate_failure(directory,record,index,start,end,b,r):
    need(allowed_failure(record) and record["finite_next_attempt_allowed"] is True and record["attempt"]==0,
         "only the one permitted finite short-body/connection retry")
    fail,_=r.read(directory/"failure.json",b)
    need(fail["status"]=="FAIL_RANGE_PRESERVED" and (fail["index"],fail["start"],fail["end"])==(index,start,end)
         and isinstance(fail["traceback"],str) and fail["traceback"].startswith("Traceback ")
         and record["exception_type"] in fail["traceback"] and record["error"] in fail["traceback"],
         "whole actual original failure and complete exception traceback")
    request,_=r.read(directory/"request.json",b)
    need(request==r.expected_request(b,index,start,end),"every failed actual original GET")
    expected={"request.json","failure.json"}
    response=directory/"response.json"
    if response.exists():
        actual,_=r.read(response,b)
        b.validate_response(actual["status"],actual["final_url"],actual["exact_required_headers"],start,end)
        expected.add("response.json")
    partial=directory/"part.bin"
    if partial.exists():
        pin=b.identity(partial)
        need(pin==fail["partial_identity"] and pin["bytes"]<=end-start+1,"entire retained failed body and physical identity")
        if record["retry_reason"]=="SHORT_BODY_EOF":
            need(response.exists() and pin["bytes"]<end-start+1,"a retry cannot conceal an identity or oversized-body failure")
        expected.add("part.bin")
    else:need(fail["partial_identity"] is None,"absent actual partial is recorded as absent")
    need({p.name for p in directory.iterdir()}==expected,"complete failed attempt file census")
    return dict(record=record,complete_failure=fail,files=r.snap(directory,b))
def validate(output,base):
    need(output==OUTPUT,"explicit actual recovery output W3")
    b,r,inverse=load_range()
    before={str(p):b.identity(p) for p in source_paths()}
    report,_=r.read(output/"report.json",b);worker,_=r.read(output/"worker-report.json",b)
    summary,_=r.read(output/"range-summary.json",b)
    captured,_=r.read(output/"complete-v2-source-inverse.json",b)
    startup,_=r.read(output/"startup.json",b);final,_=r.read(output/"resource-final.json",b)
    need(captured==inverse and report["profile"]==startup["profile"]==final["profile"]==b.PROFILE,
         "actual full v3 original-source inverse and explicit finite transport resource profile")
    need(report["source_inputs"]==startup["source_inputs"],"actual before/after complete recovery producer census")
    for path,pin in before.items():
        need(report["source_inputs"].get(path)==pin,"every actual new recovery producer originally captured")
    need(summary["original_failed_v2_preserved"] is True and summary["reused_prior_successes"]==38
         and summary["expected_new_ranges"]==162 and summary["max_new_attempts_per_missing_part"]==2,
         "explicit v3 reuse and finite new-request dimensions")
    need(worker["original_failed_v2_preserved"] is True and worker["all_failed_attempts_retained"] is True
         and worker["reused_successful_ranges"]==38 and worker["new_range_indices"]==162
         and worker["finite_retry_requests"]==summary["retry_requests"],
         "whole actual worker agrees with every recovery count")
    prior,old=r.validate_prior(b)
    prior_census=r.verify_prior(output,b)
    need(prior==prior_census["files"],"full old failed v2 remains unchanged, never classified as successful")
    rows=summary["rows"];r.provenance_check(output,b,rows)
    need({p.name for p in (output/"parts").iterdir()}=={f"{i:04d}" for i in range(200)},
         "all and only200 canonical part directories")
    need({p.name for p in (output/"attempts").iterdir()}=={f"{i:04d}" for i in MISSING},
         "all and only162 newly requested range directories")
    failures={};audited=[];retries=0;attempts=0
    for row,(i,start,end) in zip(rows,r.specs(b),strict=True):
        need({p.name for p in (output/"parts"/f"{i:04d}").iterdir()}==
             {"part.bin","report.json","request.json","response.json"},"complete canonical part census")
        steps=attempt_shape(row,output)
        if not steps:continue
        root=output/"attempts"/f"{i:04d}"
        need({p.name for p in root.iterdir()}=={f"{n:02d}" for n in range(len(steps))},"no hidden third or unrecorded attempt")
        attempts+=len(steps);retries+=len(steps)-1
        for number,step in enumerate(steps):
            parent=root/f"{number:02d}";directory=Path(step["directory"])
            need({p.name for p in (parent/"parts").iterdir()}=={f"{i:04d}"},"one original per-request part directory")
            if number==len(steps)-1:
                need({p.name for p in parent.iterdir()}=={"parts"} and
                     {p.name for p in directory.iterdir()}=={"part.bin","report.json","request.json","response.json"},
                     "complete final actual successful attempt")
                actual=r.origin(directory,b,i,start,end)
                need(step["report"]==actual["report"],"complete actual selected success report")
            else:
                need({p.name for p in parent.iterdir()}=={"parts","classification.json"},"complete prior failed attempt retained")
                saved,_=r.read(parent/"classification.json",b)
                need(saved==step,"original exact finite-retry classification")
                audited.append(validate_failure(directory,step,i,start,end,b,r))
                failures[str((parent/"classification.json").relative_to(output))]=saved
    need(failures==summary["all_attempt_failures"] and retries==summary["retry_requests"]
         and attempts==162+retries,"all retained attempts and aggregate counts are exactly reproduced")
    need({str(p.relative_to(output)) for p in (output/"attempts").rglob("classification.json")}==set(failures),
         "no discarded or undisclosed failure classification")
    need(r.verify_prior(output,b)==prior_census,"complete prior failed tree still unchanged")
    need(all(b.identity(Path(path))==pin for path,pin in before.items()),"whole actual recovery source unchanged")
    need(r.snap(output,b)==base["files"],"entire successful v3 tree still matches the full cache lock after all provenance checks")
    return dict(status="PASS_FULL_V3_REUSE_AND_EVERY_ACTUAL_ATTEMPT_WITH_V2_FAILURE_PRESERVED",
        output=str(output),original_failed_v2=str(r.PRIOR),reused_ranges=38,new_ranges=162,
        total_new_attempts=attempts,finite_retry_requests=retries,original_v2_files=len(prior),
        complete_v2_source_inverse=inverse,failed_attempts=audited,complete_original_recovery_inputs=before,
        all_original_failure_bytes_retained=True,all_complete_existing_cache_predicates_preserved=True,
        installation_or_numerical_qualification=False)
