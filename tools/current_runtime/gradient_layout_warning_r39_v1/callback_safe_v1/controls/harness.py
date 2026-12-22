"""Six bounded controls on a fixed native image; keeps the expected old deadlock."""
import hashlib,json,os,stat,sys,time,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from process_supervisor import supervise

FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def physical(st):return {k:str(getattr(st,k)) for k in FIELDS}
def bind(path,expected=None):
    p=Path(path);s=p.lstat()
    if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:raise ValueError("requires one regular file: "+str(p))
    raw=p.read_bytes();after=p.lstat()
    if physical(s)!=physical(after):raise ValueError("input changed during read")
    value={"path":str(p),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"physical":physical(s)}
    if expected is not None and any(value[k]!=expected[k] for k in ("bytes","sha256")):
        raise ValueError("input pin mismatch: "+str(p))
    return value
def write(path,value):
    with Path(path).open("x",encoding="utf-8") as f:
        json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def alive_original(pid,start_ticks):
    try:
        text=Path("/proc",str(pid),"stat").read_text()
        return text[text.rfind(")")+2:].split()[19]==str(start_ticks)
    except FileNotFoundError:return False

def main():
    qpath=Path(sys.argv[1]);q=json.loads(qpath.read_text());root=Path(q["root"])
    watched=[]
    for name,pin in q["products"].items():watched.append(bind(pin["path"],pin))
    for label,profile in q["frontends"].items():
        for name,pin in profile["modules"].items():watched.append(bind(Path(profile["bindings"])/name,pin))
    for name in ("worker.py","process_supervisor.py","harness.py","request.json","cases.json"):
        watched.append(bind(root/name))
    watched.append(bind(q["source_contract"]["path"],q["source_contract"]))
    write(root/"inputs-before.json",watched)
    results=[];failures=[]
    for case in q["cases"]:
        dest=root/case["id"];config=root/(case["id"]+".json")
        write(config,{"frontend":case["frontend"],"kind":case["kind"],"bindings":q["frontends"][case["frontend"]]["bindings"],
                      "output":str(dest),"image":q["products"]["image"]})
        with (root/(case["id"]+".stdout")).open("xb") as out,(root/(case["id"]+".stderr")).open("xb") as err:
            receipt=supervise([sys.executable,"-I","-S","-B",str(root/"worker.py"),str(config)],out,err,case["timeout"])
        write(root/(case["id"]+".receipt.json"),receipt)
        good_cleanup=bool(receipt.get("cleanup_complete") and receipt.get("all_owned_children_reaped")
                          and receipt.get("supervisor_reaped") and receipt.get("receipt_pipe_eof")
                          and receipt.get("all_child_stream_descriptors_closed") and not receipt.get("remaining"))
        process_checks=[]
        for proc in receipt.get("processes",[]):
            identity=proc.get("identity",proc)
            pid=identity.get("pid",proc.get("pid"))
            start=identity.get("start_ticks",identity.get("start_time_ticks",identity.get("starttime")))
            if pid is not None and start is not None:
                gone=not alive_original(pid,start);process_checks.append({"pid":pid,"start_ticks":str(start),"gone":gone})
                good_cleanup=good_cleanup and gone
        progress=[json.loads(x) for x in (dest/"progress.jsonl").read_text().splitlines()] if (dest/"progress.jsonl").exists() else []
        value={"id":case["id"],"kind":case["kind"],"frontend":case["frontend"],"expected":case["expected"],
               "receipt":bind(root/(case["id"]+".receipt.json")),"cleanup_verified":good_cleanup,
               "independent_pid_identity_checks":process_checks,"progress":progress,
               "stdout":bind(root/(case["id"]+".stdout")),"stderr":bind(root/(case["id"]+".stderr"))}
        if case["expected"]=="bounded_old_deadlock":
            entered=[e for e in progress if e["stage"]=="callback_entered"]
            ok=(receipt.get("status")=="FAIL" and receipt.get("timed_out") is True and good_cleanup
                and len(entered)==1 and entered[0]["once_lock_held"] and entered[0]["session_gate_owned"]
                and not any(e["stage"]=="same_thread_backward_completed" for e in progress)
                and not (dest/"result.json").exists())
            value["observed"]="PRESERVED_OLD_CALLBACK_DEADLOCK" if ok else "UNEXPECTED"
        else:
            observation=json.loads((dest/"result.json").read_text()) if (dest/"result.json").exists() else None
            ok=(receipt.get("status")=="PASS" and receipt.get("exit_code")==0 and good_cleanup
                and observation is not None and observation.get("status")=="PASS"
                and observation.get("native_closed") and not observation.get("native_cleanup_errors"))
            value["result"]=None if observation is None else bind(dest/"result.json")
            value["semantic"]=None if observation is None else observation.get("semantic")
            value["observed"]="COMPLETED" if ok else "FAILED"
            if not ok:value["worker_observation"]=observation
        value["accepted"]=bool(ok);results.append(value)
        if not ok:failures.append(case["id"])
        print(json.dumps({"case":case["id"],"accepted":bool(ok),"supervision":receipt.get("status")}),flush=True)
    comparisons=[]
    for kind in ("error_filter","native_error_filter"):
        left=next(x for x in results if x["kind"]==kind and x["frontend"]=="historical")
        right=next(x for x in results if x["kind"]==kind and x["frontend"]=="candidate")
        same=left.get("semantic") is not None and left.get("semantic")==right.get("semantic")
        comparisons.append({"kind":kind,"complete_recursive_semantic_equality":same})
        if not same:failures.append("semantic:"+kind)
    after=[bind(x["path"]) for x in watched]
    unchanged=after==watched
    write(root/"inputs-after.json",after)
    if not unchanged:failures.append("input_identity_changed")
    artifacts=[]
    for p in sorted(root.rglob("*")):
        if p.is_file():artifacts.append(bind(p))
    report={"schema":"heptatorch.warning-callback-bounded-controls.r39.v1",
            "status":"PASS" if not failures else "FAIL","cases":len(results),
            "expected_old_deadlock_controls":1,"expected_completed_controls":5,
            "accepted":sum(x["accepted"] for x in results),"failures":failures,
            "products":q["products"],"source_contract":q["source_contract"],"results":results,
            "old_new_error_semantic_comparisons":comparisons,
            "all_inputs_whole_bytes_nine_fields_unchanged":unchanged,
            "artifacts":artifacts,"Torch_executed":False,"new_Torch_oracle_parity_claimed":False,
            "historical_2130_qualification_transferred":False,"all17_global_gates":"HOLD",
            "scope":"Only callback reentry, once state, caller location, and actual native error warning-filter regression."}
    write(root/"report.json",report)
    print(json.dumps({"status":report["status"],"report":bind(root/"report.json")},sort_keys=True))
    return 0 if not failures else 1

if __name__=="__main__":
    if not __debug__:raise SystemExit("optimized Python is unsupported")
    try:raise SystemExit(main())
    except Exception as error:
        print(traceback.format_exc(),file=sys.stderr);raise
