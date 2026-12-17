"""Bounded original-URL recovery; no altered ETag, Range, or whole-wheel predicate."""
import concurrent.futures, errno, hashlib, http.client, json, os, shutil, socket, ssl, stat, threading, time, traceback, urllib.error, zipfile
from pathlib import Path
PRIOR=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v2")
EXPECTED_PRIOR={
 "failure.json":(46405,"d16ae01de98245c540997d3ea1bd862741a0fe4f3796ab513e6824c9cb114d08"),
 "range-summary.json":(42129,"11a75e61ce6985a949978c6c8f204930ca459398781ad88532394975182a8d47"),
 "process/runner.stderr":(633,"ffca394cc44b7f76de1e9ec7b5cddb7ed68a130e104e0a2823678ca03dd9abff"),
 "parts/0008/failure.json":(838,"65644da341f1aaba075b2b6c66f249f844950d211c27f4208cc00a0dbee5bf3a"),
 "parts/0008/request.json":(405,"caf44f402bb0f40aae78097d503d9a436ccb77d2944c9b24d6cb60d60a24a5e7"),
 "parts/0008/response.json":(431,"7c92b030f82f0d49f74727b54513ea8192faf26eb47c6bedfdb8c2171b2ae8f0")}
MAX_ATTEMPTS=2
def need(ok,message):
    if not ok:raise ValueError(message)
def save(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as out:json.dump(data,out,sort_keys=True,indent=2);out.write("\n")
def snap(root,b):
    need(root.is_dir() and root.absolute()==root.resolve(strict=True),"exact physical prior directory")
    result={}
    for p in sorted(root.rglob("*")):
        need(not p.is_symlink(),"no redirected prior evidence")
        if p.is_file():
            need(stat.S_ISREG(p.lstat().st_mode),"regular evidence member")
            result[p.relative_to(root).as_posix()]=b.identity(p)
        else:need(p.is_dir(),"no special prior evidence")
    return result
def read(path,b):
    before=b.identity(path);raw=Path(path).read_bytes()
    need(hashlib.sha256(raw).hexdigest()==before["sha256"] and b.identity(path)==before,"complete JSON before/after")
    return json.loads(raw),before
def specs(b):
    return [(i,s,min(s+b.PART_BYTES,b.EXPECTED_BYTES)-1) for i,s in enumerate(range(0,b.EXPECTED_BYTES,b.PART_BYTES))]
def expected_request(b,index,start,end):
    return dict(url=b.URL,headers={"Range":f"bytes={start}-{end}","If-Range":b.ETAG,
        "Accept-Encoding":"identity","User-Agent":"HeptaTorch-fixed-wheel-custody/2"},
        start=start,end=end,index=index,expected_whole_bytes=b.EXPECTED_BYTES)
def origin(directory,b,index,start,end):
    report,rpin=read(directory/"report.json",b);request,qpin=read(directory/"request.json",b);response,hpin=read(directory/"response.json",b)
    need(report["status"]=="PASS_EXACT_OFFICIAL_RANGE_BYTES" and (report["index"],report["start"],report["end"])==(index,start,end),
         "one complete original successful Range")
    p=directory/"part.bin";pin=b.identity(p)
    need(report["path"]==str(p) and pin==report["identity"] and pin["bytes"]==end-start+1,"every original part byte and full physical identity")
    need(request==expected_request(b,index,start,end),"entire actual original request")
    b.validate_response(response["status"],response["final_url"],response["exact_required_headers"],start,end)
    return dict(directory=str(directory),report=report,request=request,response=response,
        files={"report.json":rpin,"request.json":qpin,"response.json":hpin,"part.bin":pin})
def validate_prior(b):
    all_files=snap(PRIOR,b)
    for name,(size,digest) in EXPECTED_PRIOR.items():
        need((all_files[name]["bytes"],all_files[name]["sha256"])==(size,digest),"entire observed failed v2 evidence")
    summary,_=read(PRIOR/"range-summary.json",b)
    need(summary["expected_parts"]==200 and summary["retry_requests"]==0 and len(summary["rows"])==38,"actual complete prior census")
    successes={x["index"]:x for x in summary["rows"]}
    need(set(successes)==set(range(39))-{8},"all and only the 38 actually completed old ranges")
    failures=summary["failures"]
    need(len(failures)==162 and {x["index"] for x in failures}=={8,*range(39,200)},"all original failed/unstarted indices")
    need(sum(x["type"]=="ValueError" and x["index"]==8 and x["error"]=="range reached EOF at exact requested length" for x in failures)==1,
         "the one actual short body remains a failure")
    need(all(x["index"]==8 or (x["type"]=="RuntimeError" and x["error"]=="not started after another request failed") for x in failures),
         "no hidden changed-identity failure accepted")
    old,_=read(PRIOR/"failure.json",b);proc=old["process"]
    need(old["status"]=="FAIL_EXACT_RANGE_ATTEMPT_PRESERVED" and proc["exit_code"]==1
         and proc["stdout_EOF"] and proc["stderr_EOF"] and not proc.get("timed_out") and not proc.get("resource_violation")
         and not proc["forced_cleanup"] and not proc["cleanup_errors"] and not proc["running_descendants_after_cleanup"],
         "actual original complete failed process, never reclassified PASS")
    short,_=read(PRIOR/"parts/0008/failure.json",b)
    need(short["partial_identity"]["bytes"]==1032192 and short["partial_identity"]==all_files["parts/0008/part.bin"],
         "full actual truncated body unchanged")
    rows={}
    for i,s,e in specs(b):
        if i in successes:
            row=origin(PRIOR/"parts"/f"{i:04d}",b,i,s,e)
            need(row["report"]==successes[i],"prior summary and complete per-range report agree")
            rows[i]=row
    need(snap(PRIOR,b)==all_files,"entire failed prior tree and successful ranges unchanged")
    return all_files,rows
def prepare_inputs(here,output,b,proof):
    prior,rows=validate_prior(b)
    save(output/"original-v2-census.json",dict(root=str(PRIOR),files=prior,successful_indices=sorted(rows),
         original_status="FAIL_EXACT_RANGE_ATTEMPT_PRESERVED",all_original_files_retained=True))
    save(output/"complete-v2-source-inverse.json",proof)
    inputs={str(PRIOR/name):pin for name,pin in prior.items()}
    for name in ("run.py","recovery.py","original-range.py","check.py","source-check/report.json"):
        inputs[str(here/name)]=b.identity(here/name)
    return inputs
def verify_prior(output,b):
    value,_=read(output/"original-v2-census.json",b)
    need(value["root"]==str(PRIOR) and snap(PRIOR,b)==value["files"],"whole failed v2 bytes/modes/physical census unchanged")
    return value
def copy_exact(source,destination,pin,b):
    need(b.identity(source)==pin and not destination.exists(),"whole immutable origin and new destination")
    destination.parent.mkdir(parents=True,exist_ok=True)
    with Path(source).open("rb") as stream,destination.open("xb") as target:
        for chunk in iter(lambda:stream.read(1<<20),b""):target.write(chunk)
    os.chmod(destination,pin["mode"])
    actual=b.identity(destination)
    need((actual["bytes"],actual["sha256"],actual["mode"])==(pin["bytes"],pin["sha256"],pin["mode"])
         and b.identity(source)==pin,"complete copied bytes/mode plus immutable original")
    return actual
def select(output,b,index,start,end,source,kind,attempts):
    data=origin(source,b,index,start,end)
    dest=output/"parts"/f"{index:04d}";dest.mkdir()
    copies={}
    for name in ("request.json","response.json","part.bin"):
        copies[name]=copy_exact(source/name,dest/name,data["files"][name],b)
    row=dict(data["report"],path=str(dest/"part.bin"),identity=copies["part.bin"],
        provenance=dict(kind=kind,origin_directory=str(source),original_complete_report=data["report"],
            original_files=data["files"],new_attempts=attempts,original_request_and_response_bytes_copied=True))
    save(dest/"report.json",row)
    return row
def retry_reason(error):
    if isinstance(error,ValueError) and str(error)=="range reached EOF at exact requested length":return "SHORT_BODY_EOF"
    if isinstance(error,http.client.IncompleteRead):return "SHORT_BODY_INCOMPLETE_READ"
    if isinstance(error,(urllib.error.HTTPError,ssl.SSLCertVerificationError)):return None
    if isinstance(error,urllib.error.URLError):return retry_reason(error.reason) if isinstance(error.reason,BaseException) else None
    if isinstance(error,(TimeoutError,ConnectionError,http.client.RemoteDisconnected)):return "CONNECTION_FAILURE"
    if isinstance(error,OSError) and error.errno in (errno.ECONNABORTED,errno.ECONNRESET,errno.ECONNREFUSED,errno.ETIMEDOUT,errno.EHOSTUNREACH,errno.ENETUNREACH):
        return "CONNECTION_FAILURE"
    return None
def fetch_missing(output,b,index,start,end,fatal):
    attempts=[]
    for number in range(MAX_ATTEMPTS):
        if fatal.is_set():raise RuntimeError("not started after a non-retryable failure")
        root=output/"attempts"/f"{index:04d}"/f"{number:02d}";(root/"parts").mkdir(parents=True)
        try:
            row=b.download_part(root,index,start,end,threading.Event())
            attempts.append(dict(attempt=number,status="PASS_EXACT_OFFICIAL_RANGE_BYTES",
                 directory=str(root/"parts"/f"{index:04d}"),report=row))
            return select(output,b,index,start,end,root/"parts"/f"{index:04d}","NEW_ACTUAL_ORIGINAL_URL_GET",attempts)
        except BaseException as error:
            reason=retry_reason(error)
            record=dict(attempt=number,status="FAIL_NEW_ATTEMPT_RETAINED",directory=str(root/"parts"/f"{index:04d}"),
                exception_type=type(error).__name__,error=str(error),retry_reason=reason,
                finite_next_attempt_allowed=reason is not None and number+1<MAX_ATTEMPTS)
            attempts.append(record);save(root/"classification.json",record)
            if reason is None:fatal.set();raise
            if number+1==MAX_ATTEMPTS:raise
    raise AssertionError("bounded attempt loop exhausted")
def provenance_check(output,b,rows):
    for row,(i,s,e) in zip(rows,specs(b),strict=True):
        need((row["index"],row["start"],row["end"])==(i,s,e),"whole ordered canonical range")
        current=origin(output/"parts"/f"{i:04d}",b,i,s,e)
        need(current["report"]==row,"complete chosen row")
        p=row["provenance"];source=Path(p["origin_directory"])
        if p["kind"]=="REUSED_COMPLETE_V2_SUCCESS":
            need(source==PRIOR/"parts"/f"{i:04d}" and i in set(range(39))-{8} and p["new_attempts"]==[],"only the 38 actual old successes")
        else:
            need(p["kind"]=="NEW_ACTUAL_ORIGINAL_URL_GET" and source.is_relative_to(output/"attempts"/f"{i:04d}")
                 and 1<=len(p["new_attempts"])<=MAX_ATTEMPTS,"bounded actual new attempt provenance")
        old=origin(source,b,i,s,e)
        need(p["original_complete_report"]==old["report"] and p["original_files"]==old["files"],"all actual origin fields unchanged")
        for name in ("request.json","response.json"):
            need((source/name).read_bytes()==(output/"parts"/f"{i:04d}"/name).read_bytes(),"whole original HTTP evidence copied without rewriting")
        need(old["files"]["part.bin"]["sha256"]==current["files"]["part.bin"]["sha256"]
             and old["files"]["part.bin"]["bytes"]==current["files"]["part.bin"]["bytes"],"every original/canonical part byte identity")
def worker(output,b):
    verify_prior(output,b);prior,old=validate_prior(b)
    (output/"parts").mkdir();(output/"attempts").mkdir()
    rows=[];missing=[]
    for i,s,e in specs(b):
        if i in old:rows.append(select(output,b,i,s,e,PRIOR/"parts"/f"{i:04d}","REUSED_COMPLETE_V2_SUCCESS",[]))
        else:missing.append((i,s,e))
    failures=[];fatal=threading.Event()
    with concurrent.futures.ThreadPoolExecutor(max_workers=b.WORKERS) as pool:
        jobs={pool.submit(fetch_missing,output,b,i,s,e,fatal):(i,s,e) for i,s,e in missing}
        for future in concurrent.futures.as_completed(jobs):
            i,s,e=jobs[future]
            try:rows.append(future.result())
            except BaseException as error:
                failures.append(dict(index=i,type=type(error).__name__,error=str(error),traceback=traceback.format_exc()))
    classifications={}
    for path in sorted((output/"attempts").rglob("classification.json")):
        classifications[str(path.relative_to(output))]=read(path,b)[0]
    rows.sort(key=lambda r:r["index"])
    retry_requests=sum(len(list((output/"attempts"/f"{i:04d}").glob("*/parts/*/request.json")))-1
        for i,s,e in missing if (output/"attempts"/f"{i:04d}").exists())
    save(output/"range-summary.json",dict(rows=rows,failures=failures,expected_parts=200,
        retry_requests=retry_requests,reused_prior_successes=38,expected_new_ranges=162,
        max_new_attempts_per_missing_part=MAX_ATTEMPTS,all_attempt_failures=classifications,
        original_failed_v2_preserved=True))
    need(not failures and len(rows)==200,"every requested original range has one complete verified choice")
    provenance_check(output,b,rows)
    wheel=output/"torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl";h=hashlib.sha256();total=0
    with wheel.open("xb") as dest:
        for row,(i,s,e) in zip(rows,specs(b),strict=True):
            need(row["start"]==total,"complete disjoint ordered wheel partition")
            path=Path(row["path"]);need(b.identity(path)==row["identity"],"complete chosen range before assembly")
            own=hashlib.sha256();count=0
            with path.open("rb") as stream:
                for chunk in iter(lambda:stream.read(1<<20),b""):dest.write(chunk);h.update(chunk);own.update(chunk);count+=len(chunk);total+=len(chunk)
            need(count==e-s+1 and own.hexdigest()==row["identity"]["sha256"] and b.identity(path)==row["identity"],"every range fully read again")
    need(total==b.EXPECTED_BYTES and h.hexdigest()==b.EXPECTED_SHA,"entire original fixed wheel length and SHA")
    whole=b.identity(wheel)
    with zipfile.ZipFile(wheel) as archive:
        infos=archive.infolist()
        need(len(infos)==13337 and len({r.filename for r in infos})==13337 and archive.testzip() is None,"all complete original ZIP members and CRC")
    need(b.identity(wheel)==whole,"whole wheel stable after complete ZIP read")
    provenance_check(output,b,rows);verify_prior(output,b)
    save(output/"worker-report.json",dict(status="PASS_ALL_EXACT_RANGES_WHOLE_FIXED_WHEEL_AND_ALL_ZIP_CRC",
        url=b.URL,etag=b.ETAG,parts=200,whole_wheel=whole,whole_wheel_path=str(wheel),
        complete_ZIP_members=13337,original_part_bytes_retained=True,no_recompression=True,
        no_native_or_Torch=True,installation_qualification_granted=False,
        original_failed_v2_preserved=True,reused_successful_ranges=38,new_range_indices=162,
        finite_retry_requests=retry_requests,all_failed_attempts_retained=True))
