"""Bounded exact-URL Range transport; original installation and numerical gates unchanged."""
import argparse,concurrent.futures,http.client,urllib.error,hashlib,importlib.util,json,os,shutil,stat,sys,threading,time,traceback,types,urllib.request,zipfile
from pathlib import Path
URL="https://files.pythonhosted.org/packages/b6/23/2a1b231b8ff672b4c450dac27164a8b2ca7d9b7144f9c02d2396518352eb/numpy-2.3.5-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl"
ETAG='"de782dd125ea5f41fca0290526dcac03"'
EXPECTED_BYTES=16606086
EXPECTED_SHA="0d8163f43acde9a73c2a33605353a4f1bc4798745a8b1d73183b28e5b435ae28"
PART_BYTES=1<<18
WORKERS=8
INSTALL=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v1")
INSTALL_SHA="0c5396fb66ccdbfaff003311a7118028511cf40d089abcd761989168ac662c5f"
PROFILE=dict(schema="heptatorch.common2778.fixed-numpy-range.resources.v1",
    startup_disk_bytes=3*(1<<30),startup_memory_bytes=3*(1<<30),
    running_disk_reserve_bytes=2*(1<<30),running_memory_reserve_bytes=2*(1<<30),
    output_cap_bytes=512*(1<<20),stop_before_output_bytes=480*(1<<20),sampling_seconds=2,
    max_concurrent_requests=WORKERS,part_bytes=PART_BYTES,one_request_per_part=False,max_attempts_per_part=3,successful_prior_Torch_cache_unchanged=True,
    parent_deadline_seconds=900,per_socket_timeout_seconds=45,
    no_native_or_Torch=True,original_installation_predicates_unchanged=True)

def need(ok,message):
    if not ok:raise ValueError(message)
def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as out:json.dump(value,out,sort_keys=True,indent=2);out.write("\n")
def identity(path):
    p=Path(path);s=p.stat()
    with p.open("rb") as stream:h=hashlib.file_digest(stream,"sha256").hexdigest()
    t=p.stat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==
                   (t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode),"file changed while completely hashing")
    return dict(bytes=t.st_size,sha256=h,mode=stat.S_IMODE(t.st_mode),device=t.st_dev,inode=t.st_ino,
                mtime_ns=t.st_mtime_ns,ctime_ns=t.st_ctime_ns)
def validate_response(status,url,headers,start,end):
    need(status==206,"exact official Range response status206")
    need(url==URL,"response remains the exact fixed official URL")
    need(headers.get("Content-Range")==f"bytes {start}-{end}/{EXPECTED_BYTES}","exact requested Content-Range and whole length")
    need(headers.get("Content-Length")==str(end-start+1),"exact range Content-Length")
    need(headers.get("ETag")==ETAG,"same previously observed strong official ETag")
    need(headers.get("Content-Encoding","identity").lower()=="identity","unencoded exact wheel bytes")

def download_part(output,index,start,end,stop):
    directory=output/"parts"/f"{index:04d}";directory.mkdir()
    request=dict(url=URL,headers={"Range":f"bytes={start}-{end}","If-Range":ETAG,
        "Accept-Encoding":"identity","User-Agent":"HeptaTorch-fixed-wheel-custody/2"},
        start=start,end=end,index=index,expected_whole_bytes=EXPECTED_BYTES)
    save(directory/"request.json",request)
    if stop.is_set():
        save(directory/"skipped.json",dict(status="NOT_STARTED_AFTER_ANOTHER_REQUEST_FAILED"))
        raise RuntimeError("not started after another request failed")
    began=time.time_ns();path=directory/"part.bin"
    try:
        req=urllib.request.Request(URL,headers=request["headers"])
        with urllib.request.urlopen(req,timeout=PROFILE["per_socket_timeout_seconds"]) as response:
            headers={name:response.headers.get(name) for name in
                ("Content-Range","Content-Length","ETag","Content-Encoding","Last-Modified","Server")}
            headers={k:v for k,v in headers.items() if v is not None}
            save(directory/"response.json",dict(status=response.status,final_url=response.geturl(),
                exact_required_headers=headers,started_ns=began))
            validate_response(response.status,response.geturl(),response.headers,start,end)
            count=0;h=hashlib.sha256()
            with path.open("xb") as dest:
                while True:
                    raw=response.read(min(65536,end-start+2-count))
                    if not raw:break
                    count+=len(raw);need(count<=end-start+1,"range body exceeds its exact request")
                    h.update(raw);dest.write(raw)
            need(count==end-start+1,"range reached EOF at exact requested length")
        pin=identity(path);need(pin["bytes"]==count and pin["sha256"]==h.hexdigest(),"full saved range re-read")
        row=dict(status="PASS_EXACT_OFFICIAL_RANGE_BYTES",index=index,start=start,end=end,
            path=str(path),identity=pin,started_ns=began,ended_ns=time.time_ns())
        save(directory/"report.json",row);return row
    except BaseException:
        stop.set()
        save(directory/"failure.json",dict(status="FAIL_RANGE_PRESERVED",index=index,start=start,end=end,
            traceback=traceback.format_exc(),partial_identity=identity(path) if path.exists() else None))
        raise


def retry_part(output,index,start,end,stop):
    root=output/"attempts"/f"{index:04d}";root.mkdir(parents=True)
    attempts=[]
    for attempt in range(3):
        if stop.is_set():
            save(root/"not-started.json",dict(status="NOT_STARTED_AFTER_TERMINAL_FAILURE",attempts=attempts))
            raise RuntimeError("not started after another terminal range failure")
        current=root/f"{attempt:02d}";current.mkdir();(current/"parts").mkdir()
        try:
            row=download_part(current,index,start,end,threading.Event())
            attempts.append(dict(index=attempt,status="PASS",path=str(current)))
            save(root/"attempt-index.json",dict(attempts=attempts,max_attempts=3,original_45_second_socket_timeout=True))
            return dict(row,attempt_count=len(attempts),attempt_index=str(root/"attempt-index.json"))
        except BaseException as error:
            eligible=((isinstance(error,(OSError,EOFError,urllib.error.URLError,http.client.IncompleteRead))
                      and not isinstance(error,urllib.error.HTTPError))
                      or (type(error) is ValueError and str(error)=="range reached EOF at exact requested length"))
            attempts.append(dict(index=attempt,status="FAIL_RETAINED",path=str(current),
                error_type=type(error).__name__,error=str(error),retryable_transport_failure=eligible))
            if not eligible or attempt==2:
                stop.set()
                save(root/"attempt-index.json",dict(attempts=attempts,max_attempts=3,terminal_failure=True))
                raise
    raise AssertionError("finite range attempts exhausted")

def worker(output):
    need(output.is_dir() and not (output/"parts").exists(),"fresh ranged-download output")
    (output/"parts").mkdir()
    specifications=[(i,start,min(start+PART_BYTES,EXPECTED_BYTES)-1)
        for i,start in enumerate(range(0,EXPECTED_BYTES,PART_BYTES))]
    stop=threading.Event();rows=[];failures=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        jobs={pool.submit(retry_part,output,i,s,e,stop):(i,s,e) for i,s,e in specifications}
        for future in concurrent.futures.as_completed(jobs):
            try:rows.append(future.result())
            except BaseException as error:
                failures.append(dict(index=jobs[future][0],type=type(error).__name__,error=str(error)))
    save(output/"range-summary.json",dict(rows=sorted(rows,key=lambda r:r["index"]),failures=failures,
        expected_parts=len(specifications),retry_requests=sum(r.get("attempt_count",1)-1 for r in rows)))
    need(not failures and len(rows)==len(specifications),"every original requested range completed")
    rows.sort(key=lambda r:r["index"])
    wheel=output/"numpy-2.3.5-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl"
    total=0;h=hashlib.sha256()
    with wheel.open("xb") as dest:
        for row,expected in zip(rows,specifications,strict=True):
            need((row["index"],row["start"],row["end"])==expected and row["start"]==total,"complete ordered disjoint partition")
            path=Path(row["path"]);need(identity(path)==row["identity"],"every complete part unchanged before assembly")
            own=hashlib.sha256();count=0
            with path.open("rb") as stream:
                for raw in iter(lambda:stream.read(1<<20),b""):
                    own.update(raw);h.update(raw);dest.write(raw);count+=len(raw);total+=len(raw)
            need(count==row["identity"]["bytes"] and own.hexdigest()==row["identity"]["sha256"],
                 "every original part fully re-read during assembly")
            need(identity(path)==row["identity"],"every original part unchanged after assembly")
    need(total==EXPECTED_BYTES and h.hexdigest()==EXPECTED_SHA,"entire original fixed official wheel identity")
    before=identity(wheel)
    with zipfile.ZipFile(wheel) as archive:
        infos=archive.infolist()
        need(len(infos)>0 and len({x.filename for x in infos})==len(infos),"complete SHA-pinned NumPy unique ZIP census")
        need(archive.testzip() is None,"all original ZIP members CRC verified")
    need(identity(wheel)==before,"whole official wheel unchanged after all-member CRC")
    save(output/"worker-report.json",dict(status="PASS_ALL_EXACT_RANGES_WHOLE_FIXED_WHEEL_AND_ALL_ZIP_CRC",
        url=URL,etag=ETAG,parts=len(rows),whole_wheel=before,whole_wheel_path=str(wheel),
        complete_ZIP_members=len(infos),original_part_bytes_retained=True,no_recompression=True,
        no_native_or_Torch=True,installation_qualification_granted=False))

def observe(output):
    total=allocated=0
    for p in output.rglob("*"):
        need(not p.is_symlink(),"no unexpected range-output symlink")
        if p.is_file():
            s=p.stat();total+=s.st_size;allocated+=s.st_blocks*512
    memory=int(next(l.split()[1] for l in Path("/proc/meminfo").read_text().splitlines()
        if l.startswith("MemAvailable:")))*1024
    return dict(disk_free_bytes=shutil.disk_usage(output).free,memory_available_bytes=memory,
                output_logical_bytes=total,output_allocated_bytes=allocated)
def violation(row,startup=False):
    for ok,label in (
        (row["disk_free_bytes"]>=PROFILE["startup_disk_bytes" if startup else "running_disk_reserve_bytes"],"RANGE_DISK_RESERVE"),
        (row["memory_available_bytes"]>=PROFILE["startup_memory_bytes" if startup else "running_memory_reserve_bytes"],"RANGE_MEMORY_RESERVE"),
        (max(row["output_logical_bytes"],row["output_allocated_bytes"])<PROFILE["stop_before_output_bytes"],"RANGE_OUTPUT_BOUND")):
        if not ok:return label
    return None

def execute(output):
    output.mkdir(exist_ok=False)
    source=INSTALL/"install.py";pin=identity(source);need(pin["sha256"]==INSTALL_SHA,"whole already-proved original installation supervisor adapter")
    spec=importlib.util.spec_from_file_location("whole_original_install_supervisor",source)
    installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer)
    body,inverse=installer.derived_process()
    (output/"complete-process-derived.py").write_bytes(body);save(output/"complete-process-inverse.json",inverse)
    source_inputs={str(source):pin,str(Path(__file__).absolute()):identity(Path(__file__)),
        str(INSTALL/"source/tests/current_runtime_process.py"):identity(INSTALL/"source/tests/current_runtime_process.py")}
    source_inputs.update({str(Path(__file__).parent/name):identity(Path(__file__).parent/name) for name in ("original-range.py","range-changes.json","source-check.py","actual-numpy-HEAD-request.json","actual-numpy-HEAD-response.json")})
    initial=observe(output);save(output/"startup.json",dict(profile=PROFILE,observation=initial,source_inputs=source_inputs))
    need(violation(initial,True) is None,"range acquisition original three/two GiB resource floors")
    module=types.ModuleType("original_complete_bounded_range_supervisor")
    module.__file__=str(INSTALL/"source/tests/current_runtime_process.py")
    module.REFERENCE_INSTALL_ENV={"PATH":os.defpath,"LANG":"C.UTF-8","LC_ALL":"C.UTF-8","TMPDIR":str(output)}
    samples=[];last=[0.]
    def sample(tree):
        if time.monotonic()-last[0]<PROFILE["sampling_seconds"]:return None
        last[0]=time.monotonic();row=observe(output);samples.append(row);return violation(row)
    module.RESOURCE_OBSERVER=sample
    exec(compile(body,str(output/"complete-process-derived.py"),"exec",dont_inherit=True),module.__dict__)
    directory=output/"process";directory.mkdir()
    argv=[sys.executable,"-I","-S","-B",str(Path(__file__).absolute()),"--worker","--output",str(output)]
    save(directory/"request.json",dict(argv=argv,cwd=str(output),timeout_seconds=900))
    receipt=None
    try:
        receipt=module.execute(argv,directory,900,cwd=output)
        need(receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and receipt["stderr_bytes"]==0 and not receipt.get("timed_out") and not receipt.get("resource_violation")
             and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
             and not receipt["running_descendants_after_cleanup"],"whole original process and exact cleanup predicates")
        result=json.loads((output/"worker-report.json").read_text())
        need(result["status"]=="PASS_ALL_EXACT_RANGES_WHOLE_FIXED_WHEEL_AND_ALL_ZIP_CRC","all range and wheel predicates")
        need(all(identity(Path(p))==old for p,old in source_inputs.items()),"all complete producer sources physically unchanged")
        final=observe(output);need(violation(final) is None,"final full range resource reserves")
        save(output/"report.json",dict(status="PASS_BOUNDED_EXACT_URL_RANGE_TRANSPORT",profile=PROFILE,
            initial=initial,final=final,process=receipt,result=result,source_inputs=source_inputs,
            resource_samples=samples,original_single_request_failed_attempt_not_modified=True,
            original_eleven_installation_predicates_unchanged=True,numerical_qualification=False))
        print(json.dumps(dict(status="PASS_BOUNDED_EXACT_URL_RANGE_TRANSPORT",bytes=EXPECTED_BYTES,
            sha256=EXPECTED_SHA,parts=result["parts"],elapsed=receipt["elapsed_seconds"])),flush=True)
    except BaseException:
        save(output/"failure.json",dict(status="FAIL_EXACT_RANGE_ATTEMPT_PRESERVED",traceback=traceback.format_exc(),
            process=receipt,resource_samples=samples,source_inputs=source_inputs))
        raise
    finally:save(output/"resource-final.json",dict(profile=PROFILE,observation=observe(output),resource_samples=samples))

def check():
    good={"Content-Range":f"bytes 0-9/{EXPECTED_BYTES}","Content-Length":"10","ETag":ETAG}
    validate_response(206,URL,good,0,9)
    rows=[]
    bad=[(200,URL,good),(206,URL+"?changed",good),
         (206,URL,dict(good,**{"Content-Range":f"bytes 1-10/{EXPECTED_BYTES}"})),
         (206,URL,dict(good,**{"Content-Length":"9"})),
         (206,URL,dict(good,**{"ETag":'"changed"'})),
         (206,URL,dict(good,**{"Content-Encoding":"gzip"}))]
    for i,args in enumerate(bad):
        try:validate_response(*args,0,9)
        except ValueError as error:rows.append(dict(index=i,rejected=str(error)))
        else:raise AssertionError("corrupt range admitted")
    print(json.dumps(dict(status="PASS_SOURCE_AND_SIX_RANGE_HEADER_REFUSALS",controls=rows,
        HTTP_requests_executed=0,native_or_Torch=False)),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();m=p.add_mutually_exclusive_group(required=True)
    m.add_argument("--check",action="store_true");m.add_argument("--execute",action="store_true");m.add_argument("--worker",action="store_true")
    p.add_argument("--output",type=Path);a=p.parse_args()
    if a.check:check()
    else:
        need(a.output is not None and a.output.is_absolute(),"explicit absolute fresh output")
        if a.worker:worker(a.output)
        else:execute(a.output)
