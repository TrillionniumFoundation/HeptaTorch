import hashlib,json,os,resource,signal,sys,time,traceback,types
from pathlib import Path
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def mod(raw,name,path):
    x=types.ModuleType(name);x.__file__=str(path);sys.modules[name]=x
    exec(compile(raw,str(path),"exec"),x.__dict__);return x
def deadline(*args):raise TimeoutError("actual complete source-construction90-second diagnostic bound")
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
AS_REQUEST={"requested":[2147483648,2147483648],"before":list(resource.getrlimit(resource.RLIMIT_AS)),"applied":False}
try:
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    AS_REQUEST["applied"]=True
except (ValueError,OSError) as error:
    AS_REQUEST["error"]={"type":type(error).__name__,"message":str(error)}
AS_REQUEST["observed_after_request"]=list(resource.getrlimit(resource.RLIMIT_AS))
signal.signal(signal.SIGALRM,deadline);signal.alarm(90)
START=time.monotonic()
ROOT=Path("/private/tmp/heptatorch-source-current4483-core-integration-v1")
OUT=ROOT/"source-construction-diagnostic-v2"
CONTROLS=[
  {
    "name": "DERIVE_CURRENT4483_SEMANTIC_OWNER_UNION.v1.py",
    "bytes": 43311,
    "sha256": "081a33f60e15d8538822848264c9c8eb1ffbc524671911aa597f6ea7a1648911",
    "git_blob_sha": "3ceaf1b069de035b068e5a41e70013c2381f9c50"
  },
  {
    "name": "RESTORE_ORIGINAL_CORE35_QUERY163_ROOT12.v2.py",
    "bytes": 13722,
    "sha256": "1571701f83c1a38666119caa885883e2453f94371fe4618ab69ff270f6e2d1c3",
    "git_blob_sha": "392cdbe5acd03abc27e188ee67f492aec268fb2d"
  },
  {
    "name": "COMPLETE_SEMANTIC147_READER.py",
    "bytes": 5359,
    "sha256": "41a58fbf02a2e15587e96e639df770c2aafe1503aaf48c7864be1c62f1efa991",
    "git_blob_sha": "1eb5f489e4f5178a9fb43a9e0f3503f7ae596a00"
  },
  {
    "name": "ORIGINAL147_SEMANTIC_FACTORY.py",
    "bytes": 69653,
    "sha256": "b0435ea43d237913bb40d362b8d52d95b8428607455788c3f077dcb365bfc1e8",
    "git_blob_sha": "b6bbdbc75486b406bfb1f74b8566b075a2aa6138"
  },
  {
    "name": "ACTIVE_SOURCE_BUILDER.py",
    "bytes": 18797,
    "sha256": "e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c",
    "git_blob_sha": "bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"
  }
]
def bootstrap(path, want):
    import stat
    path = Path(path)
    need(path.is_absolute() and str(path)==os.path.normpath(str(path)),
         "absolute fixed restorer source path")
    parents = []
    fd = None
    def st(s):
        return {"device":s.st_dev,"inode":s.st_ino,"mode":s.st_mode,"nlink":s.st_nlink,
                "uid":s.st_uid,"gid":s.st_gid,"bytes":s.st_size,
                "mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
    try:
        current = os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        parents.append(current)
        for name in path.parts[1:-1]:
            current = os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=current)
            parents.append(current)
        fd = os.open(path.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=current)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary fixed restorer source")
        with os.fdopen(fd,"rb",closefd=False) as stream:
            raw = stream.read(want["bytes"]+1)
        after = os.fstat(fd)
        named = os.stat(path.name,dir_fd=current,follow_symlinks=False)
        need(st(before)==st(after)==st(named) and pin(raw)=={k:want[k] for k in ("bytes","sha256")},
             "complete restorer bytes and unchanged nine fields")
        git = hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        need(git==want["git_blob_sha"],"whole fixed restorer Git identity")
    finally:
        if fd is not None:
            os.close(fd)
        for current in reversed(parents):
            os.close(current)
    return raw,{"path":str(path),**pin(raw),"git_blob_sha":git,"entity":st(after),"whole_EOF":True}


restorer=next(r for r in CONTROLS if r["name"]=="RESTORE_ORIGINAL_CORE35_QUERY163_ROOT12.v2.py")
restorer_path=ROOT/"inputs"/restorer["name"]
raw,first_restorer=bootstrap(restorer_path,restorer)
R=mod(raw,"fixed_whole_original_copy_reader",restorer_path)
need(not OUT.exists()and not OUT.is_symlink(),"new independent source diagnostic")
OUT.mkdir(mode=0o700)
report={"schema":"heptatorch.current4483.source-construction.actual-mac-diagnostic.v1",
        "status":"FAIL_COMPLETE_SOURCE_CONSTRUCTION_MAC_DIAGNOSTIC",
        "budget":{"CPU_seconds":60,"wall_seconds":90,"requested_address_space_bytes":2147483648},
        "address_space_request":AS_REQUEST,"address_space_enforced":AS_REQUEST["applied"],
        "prior_actual_failure_job":"1a2cecfe363-13a23-6067",
        "Linux_aggregate_admission":False,"source_constructor_executed":False,
        "full_SOURCE_admission":None,"original32_admission":None,"Core_grant":False,
        "native_executed":False,"model_executed":False,"original210_bind_populations_executed":False,
        "physical_current64_gate_executed":False,"outputs":{}}
phase="complete-input-physical-binding"
status=1
try:
    prep_raw,prep_row=R.whole(ROOT/"PREPARATION_REPORT.json",
        {"bytes":5351,"sha256":"14a3983b266d7e3ccc634415b01df6eef3736ce9d38d3eeb4619640bc2006c64"},single_link=True)
    prep=R.parse(prep_raw)
    need(prep["status"]=="PASS_COMPLETE_FIXED_SOURCE_CONTROL_AND_RUNTIME_COPY_ONLY"
         and prep["native_executed"]is False and prep["model_executed"]is False
         and prep["full_SOURCE_admission"]is None,"actual previous complete controlled copy")
    rows={"preparation_report":prep_row};bodies={}
    need(set(prep["controls"])=={x["name"]for x in CONTROLS},"all fixed control role copies")
    for entry in CONTROLS:
        raw,row=R.whole(ROOT/"inputs"/entry["name"],entry,single_link=True)
        need(row==prep["controls"][entry["name"]],"same actual copied control nine fields")
        rows[entry["name"]]=row;bodies[entry["name"]]=raw
    runtime,runtime_row=R.whole(ROOT/"inputs/runtime.hepta",
        {"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"},single_link=True)
    need(runtime_row==prep["new_runtime"],"entire newly copied runtime and nine fields")
    rows["runtime"]=runtime_row
    envelope,envelope_row=R.whole(ROOT/"inputs/ORIGINAL_SEMANTIC147_OUTPUTS.envelope.json",
        {"bytes":5902105,"sha256":"7c0b175bff1bd3193c2aa43640c05f835904afe92f79ba7acdcb6effb8b152f4",
         "git_blob_sha":"10a2b96f9b81fbffc2c823d3988b1d5f60009ee6"},single_link=True)
    need(envelope_row["entity"]["device"]==16777232 and
         envelope_row["entity"]["inode"]==911198923 and
         envelope_row["entity"]["mtime_ns"]==1798765925040578732 and
         envelope_row["entity"]["ctime_ns"]==1798765927241523222,
         "actual complete uploaded envelope entity")
    rows["envelope"]=envelope_row
    report["complete_inputs"]=rows
    E=mod(bodies["COMPLETE_SEMANTIC147_READER.py"],"fixed_semantic147_reader",ROOT/"inputs/COMPLETE_SEMANTIC147_READER.py")
    F=mod(bodies["ORIGINAL147_SEMANTIC_FACTORY.py"],"fixed_semantic147_factory",ROOT/"inputs/ORIGINAL147_SEMANTIC_FACTORY.py")
    M=mod(bodies["ACTIVE_SOURCE_BUILDER.py"],"fixed_active_builder_source_parser",ROOT/"inputs/ACTIVE_SOURCE_BUILDER.py")
    D=mod(bodies["DERIVE_CURRENT4483_SEMANTIC_OWNER_UNION.v1.py"],"fixed_current4483_source_constructor",ROOT/"inputs/DERIVE_CURRENT4483_SEMANTIC_OWNER_UNION.v1.py")
    phase="complete-seven-original-semantic147-member-verification"
    originals=E.verify(envelope)
    report["all7_original_members"]={n:pin(v)for n,v in originals.items()}
    phase="actual-complete-current4483-source-construction"
    report["source_constructor_executed"]=True
    construction=D.derive(M,F,R.parse,runtime,originals)
    phase="whole-create-only-source-proof-output"
    for name,key in (("CURRENT4483_SEMANTIC_VIEW.hepta","semantic"),
                     ("CURRENT4483_OWNER_UNION_SPEC.json","union"),
                     ("ORIGINAL4456_BASELINE.hepta","baseline")):
        report["outputs"][name]=R.emit(OUT/name,construction[key])
    report["outputs"]["COMPLETE_SOURCE_RELATION.json.zlib"]=D.packed(
        R,OUT/"COMPLETE_SOURCE_RELATION.json.zlib",construction["proof"])
    report["outputs"]["ALL_ORIGINAL8_AND_ADDITIONAL24_REFUSALS.json"]=R.emit(
        OUT/"ALL_ORIGINAL8_AND_ADDITIONAL24_REFUSALS.json",
        D.enc({"original8":construction["original8"],"additional24":construction["additional24"]}))
    report["owner_union_counts"]=construction["proof"]["owner_union_counts"]
    report["current_physical"]=construction["proof"]["current_physical"]
    report["current_semantic"]=construction["proof"]["current_semantic"]
    report["current_union"]=construction["proof"]["current_union"]
    report["physical_counts"]=construction["proof"]["complete_physical_counts"]
    report["semantic_counts"]=construction["proof"]["complete_semantic_counts"]
    report["original33_projections"]=len(construction["proof"]["complete33_projections"])
    report["original8_refusals"]=construction["original8"]["count"]
    report["additional24_refusals"]=len(construction["additional24"])
    del construction,originals,E,F,M,D
    phase="whole-final-physical-readback"
    final=[]
    for name,old in rows.items():
        raw,observed=R.whole(old["path"],old,single_link=True)
        need(observed==old,"every complete source and all nine fields unchanged")
        final.append({"role":name,"actual":observed})
    report["final_complete_input_readbacks"]=final
    wanted=sorted(report["outputs"])
    need(R.closed_files(OUT)==wanted,"complete exact diagnostic output population")
    outputs=[]
    for name,entry in report["outputs"].items():
        want=entry["compressed"]if name.endswith(".zlib")else entry
        raw,actual=R.whole(OUT/name,want,single_link=True)
        need(actual==want,"complete original output bytes and nine fields")
        outputs.append({"name":name,"actual":actual})
    report["final_complete_output_readbacks"]=outputs
    used=resource.getrusage(resource.RUSAGE_SELF)
    elapsed=time.monotonic()-START
    need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and
         list(resource.getrlimit(resource.RLIMIT_AS))==AS_REQUEST["observed_after_request"],
         "unchanged actual process CPU and observed platform address-space state")
    need(used.ru_maxrss<=2147483648,"actual single-process peak at most2GiB; no aggregate enforcement claim")
    need(used.ru_utime+used.ru_stime<=60 and elapsed<=90,"actual entire diagnostic CPU and elapsed")
    report.update(status="PASS_COMPLETE_SOURCE_CONSTRUCTION_MAC_DIAGNOSTIC_ONLY",
                  elapsed_seconds=elapsed,CPU_seconds=used.ru_utime+used.ru_stime,
                  max_RSS_raw=used.ru_maxrss,max_RSS_unit="bytes_on_macOS",
                  process_CPU_limits=list(resource.getrlimit(resource.RLIMIT_CPU)),
                  process_AS_limits=list(resource.getrlimit(resource.RLIMIT_AS)))
    status=0
except BaseException as error:
    report["error"]={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()}
    report["phase"]=phase;report["elapsed_seconds"]=time.monotonic()-START
row=R.emit(OUT/"REPORT.json",R.encode(report))
signal.alarm(0)
print(json.dumps({"status":report["status"],"report":row,
                  "owner_union_counts":report.get("owner_union_counts"),
                  "elapsed_seconds":report["elapsed_seconds"],
                  "Linux_aggregate_admission":False,"full_SOURCE_admission":None},sort_keys=True),flush=True)
raise SystemExit(status)
