#!/usr/bin/env python3
"""Preserve the completed original876 task, including its exact authoritative H records."""
import hashlib,json,os,shutil,signal,subprocess,sys,time,traceback,zipfile
from pathlib import Path
ORIGIN=Path("/tmp/heptatorch-readonly2929-original876-c10d-v2")
ROOT=Path("/tmp/heptatorch-readonly2929-original876-preservation-c10d-v1")
PACKAGE=Path("/tmp/heptatorch-readonly2929-completed-preservation-c10d-v1/package_evidence_v1.py")
NAME="HeptaTorch_Readonly2929_Original876_CompleteSourcesAndRaw_v1"
EXPECTED_SOURCE="b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5"
EXPECTED_NATIVE="0d39b98bde04c78ac156ab3a6e8d3a759eb45639618261b8ce1775911187029d"
def need(value,message):
    if not value:raise AssertionError(message)
def pin(path):
    before=path.lstat()
    need(path.is_file() and not path.is_symlink(),"ordinary original")
    with path.open("rb") as stream:sha=hashlib.file_digest(stream,"sha256").hexdigest()
    after=path.lstat()
    need((before.st_dev,before.st_ino,before.st_mode,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==
         (after.st_dev,after.st_ino,after.st_mode,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"complete original unchanged while read")
    return {"bytes":before.st_size,"sha256":sha}
def save(path,value):
    with path.open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
def main():
    request=json.load(sys.stdin)
    need(set(request)=={"native_start_raw","native_status_raw","native_read_raw","qualification"},"exact custody request")
    need(pin(PACKAGE)=={"bytes":6541,"sha256":"38954bdfae3dbb87c195c8f2cb775bee12dea96022ec6fd74ec97fcd3e6c3598"},"original complete archive producer")
    qualification=ORIGIN/"actual-v1/qualification.json"
    need(pin(qualification)==request["qualification"],"exact observed complete original876 report")
    result=json.loads(qualification.read_bytes())
    need(result["status"]=="PASS_ACTUAL2929_COMPLETE_ORIGINAL4_32_24_816" and result["total_native_cases"]==876 and result["frames"]==35892 and result["owner_observations"]==130764,"complete original876 actual scope")
    need(result["source_sha256"]==EXPECTED_SOURCE and result["native_sha256"]==EXPECTED_NATIVE and result["objects"]==55 and result["native_build_processes"]==56 and result["outer_inputs"]==17 and result["outer_build_processes"]==3,"complete actual candidate identity")
    need(result["all_original_numerical_Version_physical_storage_held_Owner_release_assertions_preserved"] and result["every_unique_Owner_length_SHA256_gzip_CRC_EOF_verified"] and result["complete_source_inverses_and_all55_object_binding_before_after"],"all existing original predicates and whole artifacts")
    need(result["original_inner900_and_original816_inner14400_deadlines_unchanged"] and not result["prior_numeric_qualification_transferred"] and not result["full_PyTorch_rewrite_complete"],"exact deadlines and finite qualification")
    start=json.loads(request["native_start_raw"]);status=json.loads(request["native_status_raw"]);read=json.loads(request["native_read_raw"])
    need(start["job"]["id"]==status["job_id"]==read["job_id"]=="1a2863c08b6-774e-3565","same unique actual process")
    need(status["state"]=="succeeded" and status["exit_code"]==0 and not status["timed_out"] and not status["cancelled"] and status["output_complete"] and status["output_durable"] and status["terminal_publication_confirmed"],"actual authoritative clean terminal")
    for channel in ("stdout","stderr"):
        row=read[channel];raw=bytes.fromhex(row["bytes_hex"])
        need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw) and row["eof"] and raw.decode()==row["text"],"complete exact native job streams")
        need(status["log_bytes"][channel]["seen"]==status["log_bytes"][channel]["stored"]==len(raw) and status["log_synced"][channel] and not status["log_truncated"][channel] and status["log_errors"][channel] is None,"full authoritative bytes and durable EOF")
    need(read["stderr"]["size"]==0,"clean native job stderr")
    printed=json.loads(read["stdout"]["text"])
    need(printed=={key:result[key] for key in ("status","source_sha256","native_sha256","total_native_cases","frames","owner_observations")},"entire actual native job stdout agrees with complete qualification")
    ROOT.mkdir(mode=0o700,exist_ok=False)
    need(shutil.disk_usage(ROOT).free>=6*(1<<30),"six GiB preservation floor")
    custody=ORIGIN/"final-process-custody";custody.mkdir(exist_ok=False)
    for name,key in (("start.raw.json","native_start_raw"),("status.raw.json","native_status_raw"),("read.raw.json","native_read_raw")):
        (custody/name).write_bytes(request[key].encode())
    (custody/"preserve.py").write_bytes(Path(__file__).read_bytes())
    (custody/"package_evidence_v1.py").write_bytes(PACKAGE.read_bytes())
    save(custody/"scope.json",{"schema":"heptatorch.readonly2929.original876.archive-custody.v1","actual_job":"1a2863c08b6-774e-3565","qualification":request["qualification"],"added_only_after_actual_job_clean_terminal":True,"existing_numeric_or_source_inputs_modified":False,"native_cold_archive":{"path":"/tmp/heptatorch-readonly2929-completed-preservation-c10d-v1/HeptaTorch_Readonly2929_AndFrozen2925_TwoCold_CompleteOriginals_v1.zip","bytes":50291788,"sha256":"aa9fbacb2852d0abba59cb85293f4ea42352e4975fd1ef8a9c35a72845382ef8"},"fixed_reference_archive":{"path":"/tmp/heptatorch-readonly2929-completed-preservation-c10d-v1/HeptaTorch_FixedPython312_SystemBase_FreshInstall_CompleteOriginals_v1.zip","bytes":694231737,"sha256":"6a006682d6b13152b40685a6dd3035038e785610985d9ada6bc035e097b98934"},"reference_and_cold_archives_are_separate_exact_completed_original_packages":True,"Library_saved":False})
    output=ROOT/(NAME+".tar.gz")
    argv=["/usr/bin/python3","-I","-S","-B",str(PACKAGE),"--root",str(ORIGIN),"--output",str(output)]
    log=ROOT/"process";log.mkdir();save(log/"request.json",{"argv":argv,"timeout_seconds":1800})
    begin=time.monotonic()
    process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    timed_out=False
    try:stdout,stderr=process.communicate(timeout=1800)
    except subprocess.TimeoutExpired:
        timed_out=True;os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate(timeout=20)
    (log/"stdout").write_bytes(stdout);(log/"stderr").write_bytes(stderr)
    terminal={"argv":argv,"pid":process.pid,"exit_code":process.returncode,"timed_out":timed_out,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(log/"stdout"),"stderr":pin(log/"stderr"),"elapsed_seconds":time.monotonic()-begin}
    save(log/"terminal.json",terminal)
    need(not timed_out and process.returncode==0 and not stderr,"complete original packer exit0 with both EOF")
    manifest=output.with_name(output.name+".manifest.jsonl.gz");verifier=output.with_name(output.name+".verification.json")
    verified=json.loads(verifier.read_bytes())
    need(verified["status"]=="PASS_COMPLETE_EVIDENCE_TAR_READBACK" and verified["exclusions"]==[] and verified["all_original_paths_bytes_modes_and_links_retained"] and verified["full_gzip_crc_read"] and verified["original_inputs_unchanged"] and not verified["numerical_qualification_added_by_packaging"],"every original file, mode, link, compressed CRC and EOF")
    members=[output,manifest,verifier];before={path.name:pin(path) for path in members};archive=ROOT/(NAME+".zip")
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_STORED,allowZip64=True) as zipped:
        for path in members:zipped.write(path,arcname=path.name)
    with zipfile.ZipFile(archive) as zipped:
        need(len(zipped.infolist())==3 and set(zipped.namelist())==set(before),"all three complete archive members")
        for entry in zipped.infolist():
            with zipped.open(entry) as stream:actual={"bytes":entry.file_size,"sha256":hashlib.file_digest(stream,"sha256").hexdigest()}
            need(actual==before[entry.filename],"full original ZIP member length, SHA, CRC and EOF")
    need({path.name:pin(path) for path in members}==before and pin(qualification)==request["qualification"],"all archive components and actual qualification unchanged")
    report={"schema":"heptatorch.readonly2929.original876.complete-preservation.v1","status":"PASS_ORIGINAL876_COMPLETE_SOURCES_AND_RAW_ARCHIVED","actual_job_id":"1a2863c08b6-774e-3565","qualification":request["qualification"],"original_root":str(ORIGIN),"archive":{"path":str(archive),**pin(archive)},"members":before,"complete_archive_verification":verified,"archive_terminal":terminal,"prior_native_unknown_jobs_restarted":False,"new_native_or_Torch_executed_by_packaging":False,"Library_saved":False}
    save(ROOT/"report.json",report)
    print(json.dumps({"status":report["status"],"archive":report["archive"],"entries":verified["entries"],"files":verified["files"],"original_bytes":verified["original_bytes"],"Library_saved":False},sort_keys=True),flush=True)
if __name__=="__main__":
    try:main()
    except BaseException:
        if ROOT.is_dir():save(ROOT/"failure.json",{"status":"FAIL_ORIGINAL876_PRESERVATION_RETAINED","traceback":traceback.format_exc(),"Library_saved":False})
        raise
