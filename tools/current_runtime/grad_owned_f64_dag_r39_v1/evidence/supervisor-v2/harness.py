import ctypes,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
cfg=json.loads(Path(sys.argv[1]).read_text()); root=Path(cfg["root"]); python=cfg["python"]
def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
    with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    return {"path":str(path),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def identity(pid):
    raw=Path("/proc/%d/stat"%pid).read_bytes(); f=raw[raw.rfind(b")")+2:].split()
    return {"pid":pid,"ppid":int(f[1]),"process_group":int(f[2]),"session":int(f[3]),"start_time_ticks":f[19].decode(),"state":f[0].decode()}
def vanished(old):
    try:
        now=identity(old["pid"])
    except FileNotFoundError:
        return {"identity":old,"absent":True,"reason":"PROC_ABSENT"}
    return {"identity":old,"absent":now["start_time_ticks"]!=old["start_time_ticks"],"observed":now,"reason":"PID_REUSED" if now["start_time_ticks"]!=old["start_time_ticks"] else "SAME_PROCESS_REMAINS"}
def watch(path):
    p=Path(path);s=p.stat();raw=p.read_bytes()
    return {"path":str(p),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"device":str(s.st_dev),"inode":str(s.st_ino),"mode":str(s.st_mode),"uid":str(s.st_uid),"gid":str(s.st_gid),"mtime_ns":str(s.st_mtime_ns),"ctime_ns":str(s.st_ctime_ns)}
library=ctypes.CDLL(None,use_errno=True)
assert library.prctl(36,1,0,0,0)==0
before={p:watch(p) for p in cfg["inputs"]}
assert before[cfg["module"]]["sha256"]==cfg["module_sha256"]
sentinel=subprocess.Popen([python,"-I","-S","-B","-c","import time;time.sleep(1200)"],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env={"PATH":""},start_new_session=True)
sentinel_identity=identity(sentinel.pid); sentinel_fd=os.pidfd_open(sentinel.pid,0)
cases=[
 {"name":"success","program_mode":"success","expected":"PASS"},
 {"name":"success_nested","program_mode":"success_nested","expected":"PASS"},
 {"name":"nonzero","program_mode":"nonzero","expected":"FAIL"},
 {"name":"launch_error","program_mode":"success","fault":"launch_error","expected":"FAIL"},
 {"name":"timeout_nested","program_mode":"nested","timeout":1.2,"expected":"FAIL"},
 {"name":"running_sigint","program_mode":"nested","signal":int(signal.SIGINT),"expected":"FAIL"},
 {"name":"running_sigterm","program_mode":"nested","signal":int(signal.SIGTERM),"expected":"FAIL"},
 {"name":"orphan_exit","program_mode":"orphan_exit","expected":"FAIL"},
 {"name":"high_fd","program_mode":"success","fault":"high_fd","expected":"PASS"},
 {"name":"baseexception_once","program_mode":"nested","fault":"poll_once","expected":"FAIL"},
 {"name":"baseexception_persistent","program_mode":"nested","fault":"poll_persistent","expected":"FAIL"},
 {"name":"setup_failure_receipt","program_mode":"success","fault":"setup_identity","expected":"FAIL"},
 {"name":"fork_early_failure","program_mode":"success","fault":"fork_fd_cleanup","expected":"FAIL"},
 {"name":"rejected_receipt_payload","program_mode":"success","fault":"invalid_receipt_schema","expected":"FAIL"},
 {"name":"unsupported_prctl","program_mode":"success","fault":"unsupported_prctl","expected":"REJECTED"},
]
save(root/"frozen-cases.json",cases)
rows=[]; emergency=[]
try:
    for case in cases:
        cr=root/case["name"];cr.mkdir();(cr/"pids").mkdir()
        request={**case,"case_root":str(cr),"module":cfg["module"],"module_sha256":cfg["module_sha256"],"python":python,"program":str(root/"program.py"),"timeout":case.get("timeout",10.0)}
        save(cr/"request.json",request)
        argv=[python,"-I","-S","-B",str(root/"caller.py"),str(cr/"request.json")]
        start=time.monotonic(); child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},start_new_session=True)
        child_identity=identity(child.pid); child_fd=os.pidfd_open(child.pid,0)
        sent=None; error=None
        try:
            if "signal" in case:
                ready_deadline=time.monotonic()+5.0
                while not (cr/"ready").exists():
                    if child.poll() is not None:raise RuntimeError("caller exited before running-tree signal")
                    if time.monotonic()>=ready_deadline:raise RuntimeError("fixture readiness deadline")
                    time.sleep(0.01)
                assert identity(child.pid)["start_time_ticks"]==child_identity["start_time_ticks"]
                signal.pidfd_send_signal(child_fd,case["signal"],None,0)
                sent={"number":case["signal"],"via":"pidfd","target":child_identity,"after_tree_ready":True}
            stdout,stderr=child.communicate(timeout=25)
        except BaseException as caught:
            error={"type":type(caught).__name__,"message":str(caught)}
            try:signal.pidfd_send_signal(child_fd,signal.SIGTERM,None,0)
            except ProcessLookupError:pass
            try:stdout,stderr=child.communicate(timeout=15)
            except subprocess.TimeoutExpired:
                signal.pidfd_send_signal(child_fd,signal.SIGKILL,None,0)
                stdout,stderr=child.communicate(timeout=5)
        finally:os.close(child_fd)
        (cr/"caller.stdout").write_bytes(stdout);(cr/"caller.stderr").write_bytes(stderr)
        control={"argv":argv,"caller_identity":child_identity,"exit_code":child.returncode,"stdout_bytes":len(stdout),"stderr_bytes":len(stderr),"seconds":time.monotonic()-start,"signal_sent":sent,"error":error}
        save(cr/"control.json",control)
        failures=[]
        if error:failures.append("harness control error")
        if child.returncode!=0:failures.append("caller exit differs")
        receipt=json.loads((cr/"receipt.json").read_text()) if (cr/"receipt.json").exists() else {}
        if receipt.get("status")!=case["expected"]:failures.append("receipt status differs")
        if receipt.get("test_caller_handles_open") is not True:failures.append("caller handles unexpectedly closed")
        returns=list(cr.glob("caller-return-*.json"))
        if len(returns)!=1 or returns[0].name!="caller-return-"+str(child.pid)+".json":failures.append("fork child returned to caller")
        unsupported=case.get("fault")=="unsupported_prctl"
        rejected_payload=case.get("fault")=="invalid_receipt_schema"
        if not unsupported:
            for key in ("supervisor_reaped","receipt_pipe_eof"):
                if receipt.get(key) is not True:failures.append("missing "+key)
            if receipt.get("supervisor_exit_code")!=0:failures.append("supervisor exit differs")
        if not unsupported and not rejected_payload:
            for key in ("cleanup_complete","all_owned_children_reaped","all_child_stream_descriptors_closed","receipt_payload_identity_validated"):
                if receipt.get(key) is not True:failures.append("missing "+key)
            if receipt.get("remaining"):failures.append("reported remaining children")
            if not all(p["reaped"] and p["pidfd_identity_verified"] for p in receipt.get("processes",[])):failures.append("unreaped or unverified owned process")
        if case["name"]=="nonzero" and receipt.get("exit_code")!=7:failures.append("nonzero exit not preserved")
        if case["name"]=="timeout_nested" and not receipt.get("timed_out"):failures.append("timeout not preserved")
        if "signal" in case:
            if not receipt.get("interrupted") or not any(s["number"]==case["signal"] for s in receipt.get("parent_signals",[])):failures.append("parent signal not preserved")
        if case["name"]=="orphan_exit" and not receipt.get("residual_descendants_at_program_exit"):failures.append("residual not reported")
        if case["name"]=="high_fd" and receipt.get("test_highest_preopened_fd",0)<1100:failures.append("high FD boundary unexercised")
        if case.get("fault") in ("poll_once","poll_persistent"):
            counts=receipt.get("test_fault_counts",{})
            if counts.get("poll",0)<(3 if case["fault"]=="poll_persistent" else 1):failures.append("BaseException injection count insufficient")
            if not receipt.get("parent_exceptions"):failures.append("BaseException evidence missing")
        if case.get("fault")=="setup_identity" and not receipt.get("supervisor_receipt_utf8"):failures.append("setup failure lost child receipt")
        if rejected_payload:
            if receipt.get("receipt_payload_identity_validated") is not False or not receipt.get("unvalidated_supervisor_receipt") or not receipt.get("supervisor_receipt_pin",{}).get("complete_declared_payload"):failures.append("rejected payload not retained")
            if receipt.get("cleanup_complete"):failures.append("unvalidated cleanup was trusted")
        identities=[json.loads(p.read_text()) for p in sorted((cr/"pids").glob("*.json"))]
        if receipt.get("supervisor_identity_seen_by_parent"):identities.append(receipt["supervisor_identity_seen_by_parent"])
        identities.append(child_identity)
        gone=[vanished(row) for row in identities]
        if not all(row["absent"] for row in gone):failures.append("fixture process remains")
        if any(p["identity"]["pid"]==sentinel.pid for p in receipt.get("processes",[])):failures.append("unrelated sentinel claimed")
        signal.pidfd_send_signal(sentinel_fd,0,None,0)
        sentinel_now=identity(sentinel.pid)
        if sentinel_now["start_time_ticks"]!=sentinel_identity["start_time_ticks"]:failures.append("sentinel identity differs")
        summary={"name":case["name"],"status":"PASS" if not failures else "FAIL","expected_receipt_status":case["expected"],"actual_receipt_status":receipt.get("status"),"failures":failures,"control":control,"receipt":watch(cr/"receipt.json") if receipt else None,"independent_pid_checks":gone,"sentinel":sentinel_now,"fault_counts":receipt.get("test_fault_counts"),"owned_processes":len(receipt.get("processes",[]))}
        save(cr/"assessment.json",summary); rows.append(summary)
        print(json.dumps({"case":case["name"],"status":summary["status"],"failures":failures},sort_keys=True),flush=True)
finally:
    signal.pidfd_send_signal(sentinel_fd,signal.SIGTERM,None,0)
    sentinel.wait(timeout=5);os.close(sentinel_fd)
after={p:watch(p) for p in cfg["inputs"]}
report={"schema":"heptatorch.process-supervisor-actual-tests.r39.v1","status":"PASS" if len(rows)==len(cases) and all(x["status"]=="PASS" for x in rows) and before==after else "FAIL","cases":rows,"case_count":len(rows),"expected_case_count":len(cases),"inputs_before":before,"inputs_after":after,"inputs_unchanged":before==after,"sentinel_identity":sentinel_identity,"sentinel_final_exit":sentinel.returncode,"sentinel_final_absence":vanished(sentinel_identity),"emergency_cleanup":emergency,"scope":"stdlib real Linux supervision; no native numeric qualification; failures are preserved","no_global_pid_or_process_group_kill":True}
pin=save(root/"report.json",report)
print(json.dumps({"status":report["status"],"case_count":len(rows),"report":pin},sort_keys=True),flush=True)
sys.exit(0 if report["status"]=="PASS" else 1)
