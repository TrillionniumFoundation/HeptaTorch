#!/usr/bin/env python3
"""Preserve the actual special4 failure and every partial Owner byte without changing its qualification."""
import gzip,hashlib,json,os,shutil,signal,subprocess,sys,time,traceback,zipfile
from pathlib import Path
ORIGIN=Path("/tmp/heptatorch-bf16-accum-layout2934-special4-c10d-v1")
REFERENCE_ORIGIN=Path("/tmp/heptatorch-readonly2929-special4-c10d-v1")
ROOT=Path("/tmp/heptatorch-bf16-layout2934-failure-preservation-c10d-v1")
PACKAGE=Path("/tmp/heptatorch-readonly2929-completed-preservation-c10d-v1/package_evidence_v1.py")
NAME="HeptaTorch_BF16Layout2934_Special4_DirectViewNaNFailure_CompleteOriginals_v1"
def need(value,message):
    if not value:raise AssertionError(message)
def pin(path):
    path=Path(path);a=path.lstat()
    need(path.is_file() and not path.is_symlink(),"ordinary input")
    with path.open("rb") as stream:digest=hashlib.file_digest(stream,"sha256").hexdigest()
    b=path.lstat()
    need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"full unchanged physical input")
    return {"bytes":a.st_size,"sha256":digest}
def save(path,value):
    with Path(path).open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def exact_streams(status,read,job,code):
    need(status["job_id"]==read["job_id"]==job,"unique actual job")
    need(status["exit_code"]==code and status["state"]==("succeeded" if code==0 else "failed"),"preserve actual terminal")
    need(not status["timed_out"] and not status["cancelled"] and status["output_complete"] and status["output_durable"] and status["terminal_publication_confirmed"],"whole durable authoritative terminal")
    for channel in ("stdout","stderr"):
        row=read[channel];raw=bytes.fromhex(row["bytes_hex"])
        need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw) and row["eof"] and raw.decode()==row["text"],"full exact process streams and both EOF")
        need(status["log_bytes"][channel]["seen"]==status["log_bytes"][channel]["stored"]==len(raw) and status["log_synced"][channel] and not status["log_truncated"][channel] and status["log_errors"][channel] is None,"authoritative complete stream lengths")
def main():
    req=json.load(sys.stdin)
    for key in ("reference_start_raw","reference_status_raw","reference_read_raw"):
        req[key]=(REFERENCE_ORIGIN/"failure-preservation-custody"/(key+".json")).read_text()
    need(set(req)=={"native_start_raw","native_status_raw","native_read_raw","reference_start_raw","reference_status_raw","reference_read_raw"},"exact raw custody records")
    ns=json.loads(req["native_status_raw"]);nr=json.loads(req["native_read_raw"])
    rs=json.loads(req["reference_status_raw"]);rr=json.loads(req["reference_read_raw"])
    exact_streams(ns,nr,"1a28696d607-774e-3b01",1)
    exact_streams(rs,rr,"1a28664f1ef-774e-37fe",0)
    need(json.loads(req["native_start_raw"])["job"]["id"]==ns["job_id"] and json.loads(req["reference_start_raw"])["job"]["id"]==rs["job_id"],"same original start identities")
    need(pin(PACKAGE)=={"bytes":6541,"sha256":"38954bdfae3dbb87c195c8f2cb775bee12dea96022ec6fd74ec97fcd3e6c3598"},"unchanged original full archive producer")
    native=ORIGIN/"actual-native-v1";actual=native/"actual"
    report_path=actual/"report.json";report_pin=pin(report_path)
    need(report_pin=={"bytes":4569,"sha256":"fb3975a3ba76bcf3b7231382c2c05c2cb0a233c3ecd02239fce384429e4c3028"},"exact observed failed original report")
    report=json.loads(report_path.read_bytes())
    need(report["status"]=="FAIL_GENERAL_RANK_SPECIAL_LEAF4_NATIVE_LIFECYCLE" and report["cases"]==3 and report["planned_cases"]==4 and len(report["failures"])==1 and report["failures"][0]["case"]["id"]=="d6-rank6-general-map-special-direct_view","unmodified failure population")
    need(report["frames"]==141 and report["owner_snapshots"]==515 and report["owner_logical_bytes"]==357201264,"actual partial original scope")
    reference=REFERENCE_ORIGIN/"actual-reference-v1/actual/report.json";ref_pin=pin(reference)
    need(ref_pin=={"bytes":119419,"sha256":"5f7e07c1bb9aeba9f47f224b43ad94eb7761aa1d5d603a5cb5476afb91489dfa"},"exact actual fresh fixed reference")
    need(pin(REFERENCE_ORIGIN/"actual-reference-v1/qualification.json")=={"bytes":4711,"sha256":"6d87c73ce37f3813204884c88698827a9886f850b3680ab1c4891fd96754c2dd"},"full observed fresh-reference qualification")
    before=json.loads((native/"build-binding-before.json").read_bytes());after=json.loads((native/"build-binding-after.json").read_bytes())
    need(before==after,"actual native full binding remained equal on failure")
    rows=json.loads((actual/"owner-snapshots.json").read_bytes());expected={}
    for row in rows:
        old=expected.setdefault(row["sha256"],row["bytes"]);need(old==row["bytes"],"one complete length per Owner hash")
    cas=actual/"owners";need({p.name for p in cas.glob("*.bin.gz")}=={key+".bin.gz" for key in expected},"all actual Owner CAS files, none missing or extra")
    total=0;compressed={}
    for sha,size in expected.items():
        path=cas/(sha+".bin.gz");p0=pin(path);h=hashlib.sha256();count=0
        with gzip.open(path,"rb") as f:
            while block:=f.read(1<<20):h.update(block);count+=len(block)
        need(count==size and h.hexdigest()==sha and pin(path)==p0,"entire Owner bytes and gzip CRC/EOF unchanged")
        compressed[path.name]=p0;total+=count
    need(len(rows)==515 and sum(row["bytes"] for row in rows)==357201264,"all observed Owner lengths retained")
    ROOT.mkdir(mode=0o700,exist_ok=False)
    need(shutil.disk_usage(ROOT).free>=2*(1<<30),"two GiB archive floor")
    custody=ORIGIN/"failure-preservation-custody";custody.mkdir(exist_ok=False)
    for key,text in req.items():(custody/(key+".json")).write_bytes(text.encode())
    (custody/"preserve.py").write_bytes(Path(__file__).read_bytes())
    (custody/"package_evidence_v1.py").write_bytes(PACKAGE.read_bytes())
    sources=custody/"reference-and-fixture-originals";sources.mkdir()
    copied=[]
    copyroots=[(REFERENCE_ORIGIN/"actual-reference-v1","fixed-reference"),(REFERENCE_ORIGIN/"repository/tests/typed_leaf_general_rank_special4_v1/fixture","fixed-fixture"),(Path("/tmp/heptatorch-bf16-accum-layout2934-cold-c10d-v1/repository/tests/bf16_accum_layout2934_v1"),"actual2934-tests")]
    for srcroot,label in copyroots:
        for source in sorted(srcroot.rglob("*")):
            if source.is_file():
                target=sources/label/source.relative_to(srcroot);target.parent.mkdir(parents=True,exist_ok=True)
                identity=pin(source);shutil.copy2(source,target)
                need(pin(source)==identity==pin(target),"complete source/reference independent copy")
                copied.append({"source":str(source),"copy":str(target),"identity":identity})
    save(custody/"copied-inputs.json",{"files":copied,"reference_reexecuted":False,"old_numeric_qualification_transferred":False})
    ownerproof={"schema":"heptatorch.bf16-layout2934.special4.failed-owner-readback.v1","status":"PASS_COMPLETE_PARTIAL_OWNER_ARCHIVE_READBACK_ONLY","native_result_status":report["status"],"numeric_cases_passed":3,"planned_cases":4,"frames":141,"owner_observations":len(rows),"owner_logical_bytes":357201264,"unique_owners":len(expected),"complete_unique_owner_bytes":total,"all_owner_gzip_crc_EOF_SHA_and_lengths":True,"compressed_files":compressed,"original_complete_build_binding_before_after_equal":True,"numerical_qualification_added":False,"Library_saved":False}
    save(custody/"partial-owner-readback.json",ownerproof)
    output=ROOT/(NAME+".tar.gz")
    argv=["/usr/bin/python3","-I","-S","-B",str(PACKAGE),"--root",str(ORIGIN),"--output",str(output)]
    logs=ROOT/"process";logs.mkdir();save(logs/"request.json",{"argv":argv,"timeout_seconds":900})
    begin=time.monotonic();process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);timed_out=False
    try:stdout,stderr=process.communicate(timeout=900)
    except subprocess.TimeoutExpired:
        timed_out=True;os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate(timeout=20)
    (logs/"stdout").write_bytes(stdout);(logs/"stderr").write_bytes(stderr)
    terminal={"argv":argv,"pid":process.pid,"exit_code":process.returncode,"timed_out":timed_out,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(logs/"stdout"),"stderr":pin(logs/"stderr"),"elapsed_seconds":time.monotonic()-begin}
    save(logs/"terminal.json",terminal)
    need(not timed_out and process.returncode==0 and not stderr,"complete archive subprocess exit0 and both EOF")
    manifest=output.with_name(output.name+".manifest.jsonl.gz");verification=output.with_name(output.name+".verification.json")
    verified=json.loads(verification.read_bytes())
    need(verified["status"]=="PASS_COMPLETE_EVIDENCE_TAR_READBACK" and verified["exclusions"]==[] and verified["all_original_paths_bytes_modes_and_links_retained"] and verified["full_gzip_crc_read"] and verified["original_inputs_unchanged"] and not verified["numerical_qualification_added_by_packaging"],"all original members complete")
    members=[output,manifest,verification];pins={p.name:pin(p) for p in members};archive=ROOT/(NAME+".zip")
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_STORED,allowZip64=True) as z:
        for p in members:z.write(p,arcname=p.name)
    with zipfile.ZipFile(archive) as z:
        need(len(z.infolist())==3 and set(z.namelist())==set(pins),"exact three archive members")
        for entry in z.infolist():
            with z.open(entry) as stream:sha=hashlib.file_digest(stream,"sha256").hexdigest()
            need({"bytes":entry.file_size,"sha256":sha}==pins[entry.filename],"full ZIP member SHA/length/CRC/EOF")
    need(pin(report_path)==report_pin and pin(reference)==ref_pin and {p.name:pin(p) for p in members}==pins,"original actual reference/failure and compressed components unchanged")
    result={"schema":"heptatorch.bf16-layout2934.special4.complete-failure-preservation.v1","status":"PASS_ACTUAL_FAILURE_AND_ALL_PARTIAL_OWNER_ORIGINALS_PRESERVED","native_result_status":report["status"],"native_job":ns["job_id"],"native_exit_code":1,"reference_job":rs["job_id"],"reference_exit_code":0,"failed_report":report_pin,"fresh_reference":ref_pin,"partial_owner_readback":ownerproof,"archive":{"path":str(archive),**pin(archive)},"members":pins,"complete_archive_verification":verified,"archive_process":terminal,"new_native_or_Torch_executed":False,"Library_saved":False}
    save(ROOT/"report.json",result);print(json.dumps({"status":result["status"],"archive":result["archive"],"owners":len(rows),"unique_owners":len(expected),"native_exit_code":1,"Library_saved":False},sort_keys=True),flush=True)
if __name__=="__main__":
    try:main()
    except BaseException:
        if ROOT.is_dir():save(ROOT/"failure.json",{"status":"FAIL_FAILURE_ARCHIVE_PRESERVATION_RETAINED","traceback":traceback.format_exc(),"Library_saved":False})
        raise

