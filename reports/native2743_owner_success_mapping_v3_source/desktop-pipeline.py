import hashlib,importlib.util,inspect,json,os,stat,sys
from pathlib import Path
payload=json.loads(sys.stdin.read())
ROOT=Path("/data/heptatorch-native2743-normal144-execution-v3")
OLD_DIAG=Path("/data/heptatorch-native2743-owner-mapping-diagnostic-v1")
DIAG=Path("/data/heptatorch-native2743-owner-mapping-diagnostic-successor-v2")
REPO=Path("/data/heptatorch-native2743-normal144-execution-v2/repository")
SOURCE=ROOT/"source/tests/typed_clone_view2743_native_v3"
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest())
need(not ROOT.exists() and not DIAG.exists(),"new explicit source/diagnostic/native successor roots")
SOURCE.mkdir(parents=True)
def save(path,value):
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
fence=payload["prior"]["official_fence"]
need(fence["future_original_launch_fenced"] and fence["historical_execution_outcome"]=="unknown"
    and fence["request_digest"]=="afa01c3dcb11b289b2d8b319e26e96cccac85327242d12320419006c6552596b",
    "exact original UNKNOWN identity is fenced; historical outcome remains UNKNOWN")
matches=[];unreadable=[];races=0;scanned=0
original=payload["prior"]["original_launcher"].encode()
for path in sorted(Path("/proc").iterdir()):
    if not path.name.isdigit() or int(path.name)==os.getpid():continue
    try:
        if path.stat().st_uid!=os.getuid():continue
        raw=(path/"cmdline").read_bytes();scanned+=1
        if original in raw.split(bytes([0])):matches.append(int(path.name))
    except FileNotFoundError:races+=1
    except PermissionError:unreadable.append(int(path.name))
current=dict(original_output_exists=OLD_DIAG.exists(),same_uid_cmdlines_read=scanned,
    matching_original_processes=matches,unreadable_same_uid=unreadable,vanished_processes=races,
    historical_original_outcome="unknown",original_request_restarted=False)
save(ROOT/"prior-unknown-and-current-quiescence.json",dict(prior=payload["prior"],current=current))
need(not current["original_output_exists"] and not matches and not unreadable,
    "original output absent and current exact original execution not observed")
for name,body in payload["files"].items():
    need(Path(name).name==name,"flat frozen source package")
    raw=body.encode();(SOURCE/name).write_bytes(raw)
    if name.endswith(".py"):compile(raw,str(SOURCE/name),"exec")
manifest_raw=(SOURCE/"source-manifest.json").read_bytes()
need(hashlib.sha256(manifest_raw).hexdigest()=="455c16f68ffd7c7e21b5dc236b0b38e20d6e2e54eb41e1e668ce08242fba0f7a",
    "whole new explicit source manifest")
manifest=json.loads(manifest_raw)
need(set(payload["files"])==set(manifest["files"])|{"source-manifest.json"},"whole source population")
for name,row in manifest["files"].items():need(pin((SOURCE/name).read_bytes())==row,"every complete frozen source")
ds=DIAG/"source";ds.mkdir(parents=True)
for name,body in payload["diagnostic"].items():
    raw=body.encode();(ds/name).write_bytes(raw);compile(raw,str(ds/name),"exec")
save(DIAG/"source-manifest.json",{n:pin(b.encode()) for n,b in payload["diagnostic"].items()})
path=REPO/"tests/fixed_torch_ci_v2/basis-process.py";raw=path.read_bytes()
need(len(raw)==9586 and hashlib.sha256(raw).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "entire original child supervisor")
spec=importlib.util.spec_from_file_location("mapping_v3_original_process",path)
process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
stages={}
def execute(label,command,timeout):
    directory=ROOT/"processes"/label;directory.mkdir(parents=True)
    kw=dict(cwd=ROOT,mirror_stderr=True)
    inspect.signature(process.execute).bind(command,directory,timeout,**kw)
    save(directory/"request-intent.json",dict(argv=command,cwd=str(ROOT),timeout_seconds=timeout,
        original_supervisor_signature_checked=True))
    receipt=process.execute(command,directory,timeout,**kw)
    stages[label]=receipt;save(ROOT/(label+"-terminal.json"),receipt)
    print(json.dumps(dict(event="EXPLICIT_SUCCESS_MAPPING_V3_STAGE_TERMINAL",stage=label,receipt=receipt),sort_keys=True),flush=True)
    need(receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
        and receipt["stderr_bytes"]==0 and not receipt["forced_cleanup"],"complete actual "+label+" terminal")
    return receipt
try:
    execute("source-check",["/usr/bin/python3","-I","-S","-B",str(SOURCE/"verify-source.py")],300)
    execute("original48-mapping-diagnostic",["/usr/bin/python3","-I","-S","-B",str(ds/"bootstrap.py")],900)
    diagnostic=json.loads((DIAG/"diagnostic-report.json").read_bytes())
    need(diagnostic["status"]=="PASS_ORIGINAL48_RAW_OWNER_TRANSACTION_MAPPING_DIAGNOSTIC_ONLY"
        and diagnostic["cases"]==48 and not diagnostic["original_native_outcomes_reclassified"]
        and not diagnostic["native_executed"] and not diagnostic["Torch_executed"]
        and diagnostic["children_started"]==0,"entire original failure-only mapping diagnostic")
    execute("native48-and-pure",["/usr/bin/python3","-I","-S","-B",str(SOURCE/"run.py"),
        "--repository",str(REPO),"--paired","/data/heptatorch-root26f138-r33-native2743/new2743/paired",
        "--basis-restored","/data/heptatorch-root26f138-r33-native2743/normal4-basis-restored",
        "--actual","/data/heptatorch-native2743-normal144-execution-v2/reference48",
        "--family","retained48","--output",str(ROOT/"native48-v3"),
        "--source-manifest-sha256","455c16f68ffd7c7e21b5dc236b0b38e20d6e2e54eb41e1e668ce08242fba0f7a"],8500)
    report=json.loads((ROOT/"native48-v3/report.json").read_bytes())
    need(report["status"]=="PASS_EXACT2743_RETAINED48_NATIVE_AND_COMPLETE_RAW_REPLAY",
        "whole new48 native and raw qualification")
    save(ROOT/"pipeline-report.json",dict(status="PASS_EXACT2743_TRANSACTION_MAPPING_SUCCESSOR48_NATIVE_AND_PURE",
        stages=stages,native_report=pin((ROOT/"native48-v3/report.json").read_bytes()),
        original48_failures_reclassified=False,original_UNKNOWN_restarted=False,HIA_changed=False,
        actual_Torch_reexecuted=False,numerical_qualification=True))
except BaseException as error:
    import traceback
    save(ROOT/"pipeline-failure.json",dict(error_type=type(error).__name__,error=str(error),
        traceback=traceback.format_exc(),stages=stages,original48_failures_reclassified=False))
    raise
