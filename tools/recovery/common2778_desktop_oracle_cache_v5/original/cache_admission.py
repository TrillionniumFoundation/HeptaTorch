"""Admit only complete immutable official Range transport; no report rewriting."""
import hashlib,json,os,stat
from pathlib import Path
URL="https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl"
ETAG='"b3a59cd72013c3a1c6fcc112976cf8c4-4"'
WHEEL_BYTES=209530490
WHEEL_SHA="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
FILENAME="torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl"
ROOT=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v2")
PART_BYTES=1<<20

def need(ok,message):
    if not ok:raise ValueError(message)
def identity(path):
    p=Path(path)
    need(p.is_file() and not p.is_symlink() and p.absolute()==p.resolve(strict=True),"complete regular physical cache file")
    s=p.stat()
    with p.open("rb") as stream:h=hashlib.file_digest(stream,"sha256").hexdigest()
    t=p.stat()
    need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==
         (t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode),"cache file changed while hashing")
    return dict(bytes=t.st_size,sha256=h,mode=stat.S_IMODE(t.st_mode),device=t.st_dev,inode=t.st_ino,
                mtime_ns=t.st_mtime_ns,ctime_ns=t.st_ctime_ns)
def validate_file(path,expected):
    actual=identity(path)
    need(actual==expected,"complete cache file physical identity is stale or altered")
    return actual
def validate_anchor(row):
    need(row["bytes"]==WHEEL_BYTES and row["sha256"]==WHEEL_SHA,"exact independent whole-wheel anchor")
def exact_url(url):
    need(url==URL,"verified Range cache accepts only the one exact official URL")
def exact_range(row,index,start,end):
    need(row["index"]==index and row["start"]==start and row["end"]==end,"complete ordered Range identity")
def read_json(path):
    before=identity(path);raw=Path(path).read_bytes()
    need(identity(path)==before and hashlib.sha256(raw).hexdigest()==before["sha256"],"entire cache JSON unchanged")
    return json.loads(raw),before
def source_map(root):
    result={}
    for p in root.rglob("*"):
        need(not p.is_symlink(),"no symlink in transport cache")
        if p.is_file():result[p.relative_to(root).as_posix()]=p
    return result

def validate_cache(lock_path,url):
    exact_url(url)
    lock,lock_identity=read_json(lock_path)
    need(lock["schema"]=="heptatorch.common2778.verified-range-cache.lock.v1"
         and lock["root"]==str(ROOT) and lock["official_url"]==URL and lock["etag"]==ETAG,
         "explicit original Range cache identity")
    need(not (ROOT/"failure.json").exists() and (ROOT/"report.json").is_file(),
         "partial or failed Range acquisition is never an installation cache")
    validate_anchor(lock["whole_wheel"])
    paths=source_map(ROOT)
    need(set(paths)==set(lock["files"]),"entire transport cache file census unchanged")
    actual={name:validate_file(p,lock["files"][name]) for name,p in sorted(paths.items())}
    for path,expected in lock["external_source_inputs"].items():
        validate_file(Path(path),expected)
    report,unused=read_json(ROOT/"report.json")
    worker,unused=read_json(ROOT/"worker-report.json")
    summary,unused=read_json(ROOT/"range-summary.json")
    need(report["status"]=="PASS_BOUNDED_EXACT_URL_RANGE_TRANSPORT"
         and report["numerical_qualification"] is False
         and report["original_eleven_installation_predicates_unchanged"] is True,
         "actual complete transport result, no borrowed numerical qualification")
    p=report["process"]
    need(p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"]
         and p["stderr_bytes"]==0 and not p.get("timed_out") and not p.get("resource_violation")
         and not p["forced_cleanup"] and not p["cleanup_errors"]
         and not p["running_descendants_after_cleanup"],"actual complete original transport process")
    need(worker==report["result"] and worker["status"]=="PASS_ALL_EXACT_RANGES_WHOLE_FIXED_WHEEL_AND_ALL_ZIP_CRC"
         and worker["url"]==URL and worker["etag"]==ETAG and worker["complete_ZIP_members"]==13337,
         "whole worker identity, every ZIP member and CRC")
    validate_anchor(worker["whole_wheel"])
    need(worker["whole_wheel_path"]==str(ROOT/FILENAME)
         and actual[FILENAME]==worker["whole_wheel"]==lock["whole_wheel"],"whole original wheel remains exact")
    specs=[(i,s,min(s+PART_BYTES,WHEEL_BYTES)-1) for i,s in enumerate(range(0,WHEEL_BYTES,PART_BYTES))]
    need(summary["retry_requests"]==0 and summary["failures"]==[] and summary["expected_parts"]==len(specs)
         and len(summary["rows"])==len(specs)==worker["parts"],"every requested official range is present")
    for row,(index,start,end) in zip(summary["rows"],specs,strict=True):
        exact_range(row,index,start,end)
        prefix=ROOT/"parts"/f"{index:04d}"
        part,unused=read_json(prefix/"report.json")
        request,unused=read_json(prefix/"request.json")
        response,unused=read_json(prefix/"response.json")
        need(part==row and row["status"]=="PASS_EXACT_OFFICIAL_RANGE_BYTES"
             and row["path"]==str(prefix/"part.bin")
             and row["identity"]==actual[(prefix/"part.bin").relative_to(ROOT).as_posix()],
             "entire original per-range report and every original part byte")
        need(request==dict(url=URL,headers={"Range":f"bytes={start}-{end}","If-Range":ETAG,
                  "Accept-Encoding":"identity","User-Agent":"HeptaTorch-fixed-wheel-custody/2"},
             start=start,end=end,index=index,expected_whole_bytes=WHEEL_BYTES),
             "actual exact original GET and If-Range request")
        headers=response["exact_required_headers"]
        need(response["status"]==206 and response["final_url"]==URL
             and headers["Content-Range"]==f"bytes {start}-{end}/{WHEEL_BYTES}"
             and headers["Content-Length"]==str(end-start+1) and headers["ETag"]==ETAG
             and headers.get("Content-Encoding","identity").lower()=="identity",
             "actual successful exact ETag/Content-Range/length/encoding")
    need(identity(lock_path)==lock_identity,"complete range-cache lock unchanged")
    return dict(status="PASS_COMPLETE_IMMUTABLE_OFFICIAL_RANGE_CACHE",lock_identity=lock_identity,
                files=actual,external_source_inputs=lock["external_source_inputs"],whole_wheel=actual[FILENAME],
                whole_wheel_path=str(ROOT/FILENAME),ranges=len(specs),actual_original_process=p,
                no_manual_pip_metadata=True)
