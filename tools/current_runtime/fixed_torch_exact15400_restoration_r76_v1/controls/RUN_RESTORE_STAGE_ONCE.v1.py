"""One bounded file-restoration stage with real pipes and an original terminal."""
import hashlib, json, os, resource, selectors, signal, stat, subprocess, sys, time, traceback
from pathlib import Path

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def save(path, value):
    with Path(path).open("x") as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())

def identity(path):
    p = Path(path)
    a = p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink(), "regular stage input")
    h = hashlib.sha256()
    with p.open("rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    z = p.lstat()
    keys = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
    need([getattr(a,k) for k in keys] == [getattr(z,k) for k in keys], "stable full stage input")
    return {"bytes": z.st_size, "sha256": h.hexdigest(),
            "physical_decimal_strings": [str(getattr(z,k)) for k in keys]}

def main():
    request_path = Path(sys.argv[1]).resolve(strict=True)
    req = json.loads(request_path.read_bytes())
    process = Path(req["process"])
    process.mkdir(parents=True, exist_ok=False)
    inputs = [str(request_path), str(Path(__file__).resolve()), req["python"], req["worker"], *req["inputs"]]
    before = {p:identity(p) for p in inputs}
    need(before[req["python"]]["sha256"] == req["python_sha256"], "exact Python binary")
    need(before[req["worker"]]["sha256"] == req["worker_sha256"], "exact worker")
    for p, pin in req["input_pins"].items():
        need(before[p]["bytes"] == pin["bytes"] and before[p]["sha256"] == pin["sha256"], "exact fixed input " + p)
    (process/"REQUEST.original.json").write_bytes(request_path.read_bytes())
    limits = req["limits"]
    def constrain():
        os.nice(19)
        resource.setrlimit(resource.RLIMIT_CPU, (limits["cpu_seconds"],limits["cpu_seconds"]))
        resource.setrlimit(resource.RLIMIT_AS, (limits["memory_bytes"],limits["memory_bytes"]))
        resource.setrlimit(resource.RLIMIT_CORE, (0,0))
    start = time.monotonic()
    child = subprocess.Popen([req["python"],"-I","-S","-B",req["worker"],str(request_path)],
                             cwd="/",stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                             start_new_session=True,preexec_fn=constrain)
    save(process/"START.json", {"pid":child.pid, "argv":[req["python"],"-I","-S","-B",req["worker"],str(request_path)],
          "input_bindings_before":before, "limits":limits, "torch_reference_executed":False})
    sel=selectors.DefaultSelector()
    streams={}
    for name,pipe in (("stdout",child.stdout),("stderr",child.stderr)):
        os.set_blocking(pipe.fileno(),False)
        streams[pipe.fileno()]={"name":name,"file":(process/(name+".bin")).open("xb"),"bytes":0,"eof":False}
        sel.register(pipe,selectors.EVENT_READ)
    wait_status=None
    usage=None
    timed_out=False
    while sel.get_map() or wait_status is None:
        if time.monotonic()-start>limits["outer_wall_seconds"] and wait_status is None:
            timed_out=True
            os.killpg(child.pid,signal.SIGKILL)
        for key,_ in sel.select(0.05):
            b=os.read(key.fileobj.fileno(),1<<16)
            row=streams[key.fileobj.fileno()]
            if b:
                row["file"].write(b);row["bytes"]+=len(b)
            else:
                row["eof"]=True;sel.unregister(key.fileobj);key.fileobj.close()
        if wait_status is None:
            pid,status,ru=os.wait4(child.pid,os.WNOHANG)
            if pid:
                wait_status=status;usage=ru;child.returncode=os.waitstatus_to_exitcode(status)
    wall=time.monotonic()-start
    for row in streams.values():
        row["file"].flush();os.fsync(row["file"].fileno());row["file"].close()
    after={p:identity(p) for p in inputs}
    worker_report=Path(req["output"])/"REPORT.json"
    result=json.loads(worker_report.read_bytes()) if worker_report.is_file() else None
    cpu=usage.ru_utime+usage.ru_stime
    success=(child.returncode==0 and not timed_out and cpu<=limits["cpu_seconds"] and
             wall<=limits["worker_wall_seconds"] and before==after and
             all(row["eof"] for row in streams.values()) and result is not None and
             result.get("status")==req["expected_worker_status"])
    terminal={"schema":"heptatorch.exact-reference-restoration.terminal.v1",
              "status":"PASS" if success else "FAIL","pid":child.pid,"exit_code":child.returncode,
              "CPU_seconds":cpu,"wall_seconds":wall,"maxrss_KiB":usage.ru_maxrss,
              "timed_out":timed_out,"stdout_EOF":True,"stderr_EOF":True,"reaped":True,
              "stream_bytes":{r["name"]:r["bytes"] for r in streams.values()},
              "limits":limits,"input_bindings_before":before,"input_bindings_after":after,
              "input_bindings_equal":before==after,"worker_report":identity(worker_report) if worker_report.is_file() else None,
              "worker_status":result.get("status") if result else None,
              "Torch_reference_executed":False,"HIA_or_native_executed":False}
    save(process/"TERMINAL.json",terminal)
    print(json.dumps({k:terminal[k] for k in ("status","exit_code","CPU_seconds","wall_seconds","maxrss_KiB","worker_status")}),flush=True)
    return 0 if success else 1

if __name__=="__main__":
    raise SystemExit(main())
