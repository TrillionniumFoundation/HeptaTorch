import hashlib, json, os, platform, shutil, stat, sys, traceback, urllib.request
from pathlib import Path
ROOT=Path("/tmp/heptatorch-e891-ai395-cold-mode-consumer-c10d-v2")
REPO="TrillionniumFoundation/HeptaTorch"
REF="5b82f3476d0122706eaf929c5176f8edc3c3518e"
PREFIX="reports/portable_training3478_int64_cold_v1/creation-mode-v2/"
SOURCE=Path("/tmp/heptatorch-e891-ai395-source-mode-consumer-copy-c10d-v2/consumer")
FILES={
"common.py":(12164,"03a9648848f924eab56c189dbd779c0981e92e4ffb5a9a3c83b08ef8041099e4"),
"source.py":(28519,"b445f3e6fc38c324fa9b3c87be55dc1ff26846edba00c02aaa307e87eeb08a2b"),
"inputs.json":(1025,"2d340982d5728954448d6bcba73c882a38ed605c60d112e52b4669e0d377f828"),
"support.py":(8558,"284734feb42bb50742a2666ba5cc9572b964f2347e0765e1a01a1631225d7f62"),
"producer-inputs.json":(4156,"2410e21ad9f8051104052cb6ed35bb7b96378abbf1980d2b3a59b4faa8690a44")}
REPORTS=[
("/tmp/heptatorch-e891-ai395-parent-source-c10d-v1/report.json",134669,"a5b7ec0b9b4b9407f55944539063ef78a14aaab03048e366ca271de19b79517b"),
("/tmp/heptatorch-e891-ai395-successor-source-mode-c10d-v2/report.json",2089809,"0e4a7fc9e9f8bcf462c749f1ac6d78b6d3d98e76e1417119a873a57b213298bf"),
("/tmp/heptatorch-e891-ai395-source-mode-verify-c10d-v2.json",2282886,"5c6b72529ec372ab0d502e1aa174777cba0a222c2aff0d16e6b7e99f5b3929f6")]
def need(x,m):
    if not x: raise AssertionError(m)
def digest(raw): return hashlib.sha256(raw).hexdigest()
def strict_pairs(pairs):
    result={}
    for name,value in pairs:
        need(name not in result,"duplicate JSON key")
        result[name]=value
    return result
def parse(raw): return json.loads(raw,object_pairs_hook=strict_pairs)
def identity(st):
    return {"dev":st.st_dev,"ino":st.st_ino,"mode":stat.S_IMODE(st.st_mode),"nlink":st.st_nlink,"size":st.st_size,"mtime_ns":st.st_mtime_ns,"ctime_ns":st.st_ctime_ns}
def read(path,size=None,sha=None,mode=0o644):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path,"canonical input")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as stream:
        before=os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==mode,"regular single-link exact-mode input")
        raw=stream.read()
        after=os.fstat(stream.fileno())
    need(identity(before)==identity(after)==identity(path.stat()),"stable complete physical read")
    need(size is None or len(raw)==size,"complete byte count")
    need(sha is None or digest(raw)==sha,"complete SHA256")
    return raw,dict(path=str(path),bytes=len(raw),sha256=digest(raw),physical=identity(before))
def save(path,raw):
    raw=raw if type(raw) is bytes else (json.dumps(raw,sort_keys=True,indent=2)+"\n").encode()
    need(not path.exists() and not path.is_symlink(),"create-only evidence")
    with path.open("xb") as stream: stream.write(raw)
    path.chmod(0o644)
    check,row=read(path,len(raw),digest(raw))
    need(check==raw,"whole output readback")
    return row
def fetch(name,size,sha):
    url="https://raw.githubusercontent.com/"+REPO+"/"+REF+"/"+PREFIX+name
    with urllib.request.urlopen(url,timeout=60) as response:
        need(response.status==200 and response.url==url,"fixed HTTPS input URL")
        raw=response.read(size+1)
    need(len(raw)==size and digest(raw)==sha,"entire immutable deployment input")
    return raw
def resources():
    result={"disk":shutil.disk_usage("/tmp")._asdict(),"memory":{}}
    for line in Path("/proc/meminfo").read_text().splitlines():
        name,value=line.split(":",1)
        if name in ("MemTotal","MemAvailable","SwapTotal","SwapFree"):
            result["memory"][name]=int(value.split()[0])*1024
    for filename in ("memory.events","memory.current","memory.max"):
        path=Path("/sys/fs/cgroup")/filename
        if path.is_file(): result[filename]=path.read_text()
    return result
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated Python with active assertions")
need(not ROOT.exists() and not ROOT.is_symlink(),"fresh dedicated deployment root")
need(ROOT.parent.resolve(strict=True)==ROOT.parent,"canonical existing deployment parent")
before_inputs=[]
for name,(size,sha) in FILES.items():
    _,row=read(SOURCE/name,size,sha)
    before_inputs.append(row)
need(sorted(p.name for p in SOURCE.iterdir())==sorted(FILES),"exact existing five-file source consumer")
for path,size,sha in REPORTS:
    raw,row=read(path,size,sha)
    value=parse(raw)
    need(type(value) is dict,"whole caller report object")
    row["reported_status"]=value.get("status")
    before_inputs.append(row)
manifest_raw=fetch("deployment-six.json",4992,"b5ecf40e18ef50624287279f5ef1c449a87acac389e6dcb429833c9582da7a7a")
entry_raw=fetch("ai395-entry-arguments.json",4717,"d7ffce80edd0bb41f41274fb99ebbd16f2eed17a3b55e831a435608fc190b743")
manifest,entry=parse(manifest_raw),parse(entry_raw)
need(manifest["ref"]=="3b60a1e252d2b9f07d3b5d2622a41c02b21fbd8a" and manifest["destination"]==str(ROOT/"consumer"),"exact reviewed six-file destination/ref")
need(len(manifest["files"])==6 and entry["paths"]["consumer"]==str(ROOT/"consumer"),"complete six-file population")
need(manifest["locks"]==entry["pins"],"same exact caller/source locks")
need(entry["pins"]["source_report"]==REPORTS[0][2] and entry["pins"]["successor_report"]==REPORTS[1][2] and entry["pins"]["independent_successor_verify"]==REPORTS[2][2],"all three actual source reports")
for name in ("cold_output","binding_output"):
    need(not Path(entry["paths"][name]).exists() and not Path(entry["paths"][name]).is_symlink(),"fresh future execution outputs")
resource_before=resources()
need(resource_before["disk"]["free"]>=21*(1<<30),"original 21GiB initial disk admission")
ROOT.mkdir()
try:
    save(ROOT/"executed.py",sys.argv[-1].encode())
    save(ROOT/"deployment-six.json",manifest_raw)
    save(ROOT/"ai395-entry-arguments.json",entry_raw)
    target=ROOT/"consumer"
    target.mkdir()
    deployed=[]
    for item in manifest["files"]:
        name=item["relative"]
        need(name in {"build.py","binding.py","custody.py","derivation.py","custody-inverse.json","inputs.json"} and "/" not in name and item["mode"]==0o644,"exact input basename/mode")
        path="tools/current_runtime/portable_training3478_int64_cold_v1/"+name
        url="https://raw.githubusercontent.com/"+REPO+"/"+manifest["ref"]+"/"+path
        need(item["path"]==path and item["url"]==url,"entire fixed production URL")
        with urllib.request.urlopen(url,timeout=60) as response:
            need(response.status==200 and response.url==url,"no transport redirect")
            raw=response.read(item["bytes"]+1)
        need(len(raw)==item["bytes"] and digest(raw)==item["sha256"],"whole fixed production bytes")
        need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==item["git_blob"],"independent full Git object hash")
        row=save(target/name,raw)
        row["git_blob"]=item["git_blob"]
        deployed.append(row)
    need(len(list(target.iterdir()))==6,"exact complete deployed population")
    after_inputs=[]
    for row in before_inputs:
        _,after=read(row["path"],row["bytes"],row["sha256"],row["physical"]["mode"])
        need(after=={k:v for k,v in row.items() if k!="reported_status"},"original reports/source consumer unchanged")
        after_inputs.append(after)
    _,python_record=read(Path(sys.executable).resolve(),mode=0o755)
    report={"schema":"heptatorch.e891.cold-mode-v2.ai395-deployment.v1","status":"PASS_COMPLETE_SIX_FILE_DEPLOYMENT_AND_EXISTING_SOURCE_ADMISSIONS_ONLY","consumer":str(target),"immutable_production_ref":manifest["ref"],"inputs_before":before_inputs,"inputs_after":after_inputs,"all_original_inputs_unchanged":True,"deployed":deployed,"resources_before":resource_before,"resources_after":resources(),"python":dict(python_record,version=sys.version,platform=platform.platform()),"compiler_executed":False,"linker_executed":False,"native_application_executed":False,"Torch_executed":False,"full_source_reexecuted":False,"cold_started":False}
    row=save(ROOT/"report.json",report)
    print(json.dumps({"status":report["status"],"report":row},sort_keys=True),flush=True)
except BaseException:
    failure=ROOT/"failure.json"
    if not failure.exists(): save(failure,{"status":"FAIL_DEPLOYMENT_ONLY","traceback":traceback.format_exc(),"existing_inputs_before":before_inputs,"resources":resources()})
    raise
