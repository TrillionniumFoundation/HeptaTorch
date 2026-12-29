#!/usr/bin/env python3
"""Read back the completed bf27 original257 pair without rerunning native code."""
import argparse,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
def require(ok,message):
    if not ok: raise AssertionError(message)
def pin(raw): return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(row):
    p=Path(row["path"])
    require(p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents)),"ordinary absolute source")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd);require(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link source")
        with os.fdopen(fd,"rb",closefd=False) as f: raw=f.read()
        b=os.fstat(fd);c=p.lstat()
        require(all(getattr(a,k)==getattr(b,k)==getattr(c,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"complete stable source")
        require(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"complete source pin")
        return raw
    finally: os.close(fd)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--request",required=True,type=Path);args=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CPU,(30,30));signal.alarm(60)
    started=time.monotonic();request_raw=args.request.read_bytes();q=json.loads(request_raw)
    require(read(q["controller"])==Path(__file__).read_bytes(),"executing controller")
    def audit(event,arguments):
        if event in ("subprocess.Popen","os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")): raise RuntimeError("readback only: no subprocess or network")
    sys.addaudithook(audit)
    native={"bytes":16769024,"sha256":"76a989b5337070f7aca02d527b4eddd25e3b6980626fc61973643e1898701b8a"}
    index={"bytes":39023,"sha256":"bf27cf9233f2ac0c62f106be8b46e1145d09faf87701cf7c7655e51fb064a452"}
    summaries=[];observations={};inputs=[];expected_ids=None
    for role in ("canonical","matching"):
        item=q[role];Rraw=read(item["report"]);R=json.loads(Rraw);Qraw=read(item["request"]);Q=json.loads(Qraw)
        require(R["status"]=="PASS_COMPLETE_ORIGINAL_COMPLEX32_POPULATION" and R["client_kind"]==role and Q["client_kind"]==role,"separate actual matching client")
        require(R["population"]=="source" and Q["population"]=="source","original source257 population")
        require(R["observed"]==R["matched"]==len(R["case_ids"])==257 and R["mismatched"]==0 and len(set(R["case_ids"]))==257 and R["case_ids"]==Q["case_ids"],"all257 original cases in original order")
        if expected_ids is None: expected_ids=R["case_ids"]
        require(R["case_ids"]==expected_ids,"same original257 population for both clients")
        require({k:R["native"][k] for k in native}==native and {k:Q["native"][k] for k in native}==native,"same native image")
        require({k:R["source_index"][k] for k in index}==index and {k:Q["source_index"][k] for k in index}==index,"same bf27 source")
        require(R["cold_report"]==Q["cold_report"] and R["native"]==Q["native"] and R["source_index"]==Q["source_index"],"actual request binding")
        budget=R["native_budget"];require(budget["wall_limit_seconds"]==1200 and budget["memory_max_bytes"]==4294967296 and budget["address_space_limit_bytes"]==4294967296,"original1200s4GiB")
        require(item["job_id"] in budget["cgroup_path"] and Q["resource"]=={"memory_max_bytes":4294967296,"timeout_seconds":1200},"actual original cgroup and launch budget")
        require(R["complete_SOURCE_admission"] is None and R["full3043_qualification"] is False,"qualification scope")
        require(len(R["batches"])==5 and len(R["actual_children"])==10,"original five batches and ten children")
        owner_reads=0;frames=0;child_checks=[]
        for i,b in enumerate(R["batches"]):
            require(b["index"]==i and b["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY" and b["audit_after_release"] is True,"complete original batch")
            for phase,t in (("capture",b["native_terminal"]),("replay",b["replay"]["terminal"])):
                require(t["exit_code"]==0 and t["process_stopped"] is True and t["clean_eof"] is True and t["error"] is None and t["cleanup_errors"]==[],"complete stopped child")
                require(t["attempted_frames"]==t["completed_frames"] and t["automatic_request_retry"] is False and t["stderr"]["bytes"]==0 and t["stdout_after_responses"]["bytes"]==0,"complete exact child IO")
                require(t["binary_before"]==native and t["binary_after"]==native,"child image unchanged")
                child_checks.append({"batch":i,"phase":phase,"pid":t["pid"],"frames":t["completed_frames"],"exit_code":0,"whole_IO_complete":True})
            o=b["owner_summary"];p=b["replay"];require(o["all_eight_tables_checked"] is True and o["only_descriptor_pages_remain"] is True,"full Owner table and release audit")
            require(p["all_wire_bytes_equal"] is True and p["owner"]["status"]=="PASS","full wire and Owner replay")
            require(p["owner"]["expected_reads"]==p["owner"]["reads"]==len(p["owner"]["records"])==o["full_owner_reads"] and all(x["equal"] is True for x in p["owner"]["records"]),"every complete Owner replay record")
            owner_reads+=o["full_owner_reads"];frames+=p["frames"]
        require(owner_reads==2580,"all original2580 Owner reads")
        raw={}
        for key,filename in (("observations","OBSERVATIONS.json"),("evidence","EVIDENCE.json"),("checkpoints","AUTOGRAD_OWNER_CHECKPOINTS.json"),("differences","DIFFERENCES.json")):
            raw[key]=read(R[key]);inputs.append({"role":role,"name":filename,**R[key]})
        require(json.loads(raw["differences"])==[],"whole original difference array")
        obs=json.loads(raw["observations"]);ev=json.loads(raw["evidence"]);cp=json.loads(raw["checkpoints"])
        require(len(obs)==257 and [x["case_id"] for x in obs]==expected_ids,"all original observations")
        require(len(ev)==257 and [x["case_id"] for x in ev]==expected_ids and all(x["matched"] is True for x in ev),"every original per-case evidence")
        require(len(cp)==1799 and all(x["case_id"] in set(expected_ids) for x in cp),"all original autograd checkpoints")
        custody=R["artifacts"]["ORIGINAL_FUNCTION_CUSTODY.json"];custody_row={"path":str(Path(item["report"]["path"]).parent/"ORIGINAL_FUNCTION_CUSTODY.json"),**custody}
        read(custody_row);inputs.append({"role":role,"name":"ORIGINAL_FUNCTION_CUSTODY.json",**custody_row})
        observations[role]=raw["observations"]
        inputs.append({"role":role,"name":"REPORT.json",**item["report"]})
        summaries.append({"client":role,"job_id":item["job_id"],"report":item["report"],"request":item["request"],"status":R["status"],"population":R["population"],"case_ids":expected_ids,"observed":257,"matched":257,"mismatched":0,"elapsed_seconds":R["elapsed_seconds"],"batches":5,"capture_replay_children":10,"full_owner_reads":owner_reads,"all_eight_tables_checked":True,"wire_frames":frames,"all_wire_bytes_equal":True,"checkpoint_rows":len(cp),"complete_original_function_custody_read":True,"observations":R["observations"],"evidence":R["evidence"],"checkpoints":R["checkpoints"],"differences":R["differences"],"children":child_checks,"native_budget":budget})
    require(observations["canonical"]==observations["matching"],"complete observation byte equality across clients")
    out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
    report={"schema":"r47.bf27.original257-pair-complete-readback.v1","status":"PASS_BOTH_COMPLETE_ORIGINAL257_CLIENTS","native":native,"source_index":index,"clients":summaries,"complete_observation_bytes_equal":True,"complete_original_JSON_files_read":inputs,"scope":"All twelve report/observation/evidence/checkpoint/difference/custody files were read in full. Captured binary Owner and wire artifact files remain pinned by the original reports; this reader does not claim to download them separately. No native execution or result rewriting occurred.","complete_SOURCE_admission":None,"full3043_qualification":False,"controller":q["controller"],"request":{"path":str(args.request),**pin(request_raw)},"elapsed_seconds":time.monotonic()-started}
    raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with (out/"REPORT.json").open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    require((out/"REPORT.json").read_bytes()==raw,"whole persisted report")
    print(json.dumps({"status":report["status"],"report":{"path":str(out/"REPORT.json"),**pin(raw)},"clients":[{"role":x["client"],"matched":x["matched"],"mismatched":x["mismatched"]}for x in summaries]}),flush=True)
    return 0
if __name__=="__main__":raise SystemExit(main())
