"""Exact observed W3 failure and every completed/failed original Range."""
import hashlib,json,stat
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v3")
FAILED={68,155,168,180,187}
COMPLETE=set(range(200))-FAILED
PINS={
 "failure.json":(267024,"a2d714f2bfcc507d7070aabf6b13078043c54bef989e3b35718b9976066eebc3"),
 "range-summary.json":(758464,"5f21f6f2f55f756cab3a9dd18cba6efbe2e413406d2b12114a20efb40f9f1570"),
 "process/runner.stderr":(800,"e7d568868debfc67ea5ea4e96e1513d4005a1ff26a4673c0e5bcf9ddc153d543")}
def need(ok,message):
    if not ok:raise ValueError(message)
def metadata(summary):
    need(summary["expected_parts"]==200 and summary["retry_requests"]==29 and summary["reused_prior_successes"]==38
         and summary["expected_new_ranges"]==162 and summary["max_new_attempts_per_missing_part"]==2
         and summary["original_failed_v2_preserved"] is True,"entire actual original W3 dimensions")
    rows={row["index"]:row for row in summary["rows"]}
    need(len(rows)==len(summary["rows"])==195 and set(rows)==COMPLETE,"all and only195 complete original W3 rows")
    failed={row["index"]:row for row in summary["failures"]}
    need(len(failed)==len(summary["failures"])==5 and set(failed)==FAILED,"only five actual terminal failures")
    for i,row in failed.items():
        expected=("ValueError","range reached EOF at exact requested length") if i in (155,168) else ("TimeoutError","The read operation timed out")
        need((row["type"],row["error"])==expected,"actual short-body or read-timeout diagnosis, no identity failure")
    need(len(summary["all_attempt_failures"])==34,"every original retained attempt")
    return rows
def check_failure(directory,classification,index,start,end,b,r):
    number=classification["attempt"]
    need(number in (0,1) and type(number) is int and classification["status"]=="FAIL_NEW_ATTEMPT_RETAINED"
         and classification["directory"]==str(directory)
         and classification["finite_next_attempt_allowed"]==(number==0),"complete original failed attempt identity")
    typ=classification["exception_type"];message=classification["error"];reason=classification["retry_reason"]
    need((typ,message,reason) in (
       ("ValueError","range reached EOF at exact requested length","SHORT_BODY_EOF"),
       ("TimeoutError","The read operation timed out","CONNECTION_FAILURE")),"only observed W3 network failures")
    failure,_=r.read(directory/"failure.json",b);request,_=r.read(directory/"request.json",b)
    need(failure["status"]=="FAIL_RANGE_PRESERVED" and (failure["index"],failure["start"],failure["end"])==(index,start,end)
         and request==r.expected_request(b,index,start,end),"complete original failed request")
    need(failure["traceback"].startswith("Traceback ") and typ in failure["traceback"] and message in failure["traceback"],
         "complete actual original failure traceback")
    names={"request.json","failure.json"}
    if (directory/"response.json").exists():
        response,_=r.read(directory/"response.json",b)
        b.validate_response(response["status"],response["final_url"],response["exact_required_headers"],start,end)
        names.add("response.json")
    if (directory/"part.bin").exists():
        partial=b.identity(directory/"part.bin")
        need(partial==failure["partial_identity"] and partial["bytes"]<=end-start+1,"every retained failed partial byte")
        if typ=="ValueError":need("response.json" in names and partial["bytes"]<end-start+1,"actual strict short body")
        names.add("part.bin")
    else:need(failure["partial_identity"] is None,"no invented partial bytes")
    need({p.name for p in directory.iterdir()}==names,"all original failed-attempt files remain")
def validate(b,r):
    before=r.snap(ROOT,b)
    for path,(size,sha) in PINS.items():
        need((before[path]["bytes"],before[path]["sha256"])==(size,sha),"complete fixed actual W3 failure "+path)
    summary,_=r.read(ROOT/"range-summary.json",b);rows=metadata(summary)
    failure,_=r.read(ROOT/"failure.json",b);process=failure["process"]
    need(failure["status"]=="FAIL_EXACT_RANGE_ATTEMPT_PRESERVED" and process["exit_code"]==1
         and process["stdout_EOF"] and process["stderr_EOF"] and not process.get("timed_out")
         and not process.get("resource_violation") and not process["forced_cleanup"]
         and not process["cleanup_errors"] and not process["running_descendants_after_cleanup"],
         "actual complete failed W3 process is never recast as PASS")
    for path,pin in failure["source_inputs"].items():
        need(b.identity(Path(path))==pin,"all original W3 source and earlier W2 bytes physically unchanged")
    r.validate_prior(b);r.verify_prior(ROOT,b)
    need({p.name for p in (ROOT/"parts").iterdir()}=={f"{i:04d}" for i in COMPLETE},"exact195 canonical directories")
    origins={}
    for i,row in rows.items():
        start=i*b.PART_BYTES;end=min(start+b.PART_BYTES,b.EXPECTED_BYTES)-1
        actual=r.origin(ROOT/"parts"/f"{i:04d}",b,i,start,end)
        need(actual["report"]==row,"entire canonical row and part bytes")
        p=row["provenance"];source=Path(p["origin_directory"])
        if i in set(range(39))-{8}:
            need(p["kind"]=="REUSED_COMPLETE_V2_SUCCESS" and p["new_attempts"]==[]
                 and source==r.PRIOR/"parts"/f"{i:04d}","all and only38 original W2 reused successes")
        else:
            need(p["kind"]=="NEW_ACTUAL_ORIGINAL_URL_GET" and 1<=len(p["new_attempts"])<=2
                 and source==ROOT/"attempts"/f"{i:04d}"/f"{len(p['new_attempts'])-1:02d}"/"parts"/f"{i:04d}",
                 "one exact bounded actual W3 original-URL success")
        origin=r.origin(source,b,i,start,end)
        need(p["original_complete_report"]==origin["report"] and p["original_files"]==origin["files"],"whole actual chosen origin")
        for name in ("request.json","response.json"):
            need((source/name).read_bytes()==(ROOT/"parts"/f"{i:04d}"/name).read_bytes(),"complete original HTTP evidence, no rewritten metadata")
        need((origin["files"]["part.bin"]["bytes"],origin["files"]["part.bin"]["sha256"])==
             (actual["files"]["part.bin"]["bytes"],actual["files"]["part.bin"]["sha256"]),"all complete original195 part bytes")
        origins[i]=actual
    missing={8,*range(39,200)}
    need({p.name for p in (ROOT/"attempts").iterdir()}=={f"{i:04d}" for i in missing},"all162 original new range directories")
    classifications={};attempts=0;retry=0
    for i in sorted(missing):
        parent=ROOT/"attempts"/f"{i:04d}";names={p.name for p in parent.iterdir()}
        need(names in ({"00"},{"00","01"}),"no hidden original third attempt")
        attempts+=len(names);retry+=len(names)-1
        start=i*b.PART_BYTES;end=min(start+b.PART_BYTES,b.EXPECTED_BYTES)-1
        recorded=rows[i]["provenance"]["new_attempts"] if i in rows else None
        if recorded is not None:need(len(recorded)==len(names),"all original selected attempts recorded")
        for n in range(len(names)):
            a=parent/f"{n:02d}";d=a/"parts"/f"{i:04d}"
            need({p.name for p in (a/"parts").iterdir()}=={f"{i:04d}"},"exact original request directory")
            if (a/"classification.json").exists():
                c,_=r.read(a/"classification.json",b)
                need(c["attempt"]==n,"original attempt number")
                check_failure(d,c,i,start,end,b,r)
                need({p.name for p in a.iterdir()}=={"parts","classification.json"},"all original failed classification files")
                if recorded is not None:need(recorded[n]==c,"selected row retains preceding original failure")
                classifications[str((a/"classification.json").relative_to(ROOT))]=c
            else:
                need(i in COMPLETE and n==len(names)-1 and {p.name for p in a.iterdir()}=={"parts"},"only recorded final success")
                actual=r.origin(d,b,i,start,end)
                need(recorded[n]==dict(attempt=n,status="PASS_EXACT_OFFICIAL_RANGE_BYTES",directory=str(d),report=actual["report"]),
                     "complete actual final success in retained row")
    need(attempts==191 and retry==29 and classifications==summary["all_attempt_failures"],"all191 actual old requests and34 failures")
    need(r.snap(ROOT,b)==before,"all W3 bytes/modes/physical identities unchanged")
    return before,origins
