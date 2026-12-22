import hashlib,importlib.util,json,os,resource,signal,sys,time
from pathlib import Path
cfg=json.loads(Path(sys.argv[1]).read_text()); root=Path(cfg["case_root"])
raw=Path(cfg["module"]).read_bytes()
assert hashlib.sha256(raw).hexdigest()==cfg["module_sha256"]
spec=importlib.util.spec_from_file_location("frozen_supervisor",cfg["module"])
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
caller_pid=os.getpid(); fault=cfg.get("fault"); opened=[]; fault_count={"poll":0,"read_delays":0,"setup":0}
if fault=="high_fd":
    soft,hard=resource.getrlimit(resource.RLIMIT_NOFILE)
    if soft<2048:resource.setrlimit(resource.RLIMIT_NOFILE,(min(2048,hard),hard))
    while not opened or opened[-1]<1100:opened.append(os.open("/dev/null",os.O_RDONLY))
if fault in ("poll_once","poll_persistent"):
    original_poll=m.select.poll; original_read=m.os.read
    class FaultPoll:
        def __init__(self):self.real=original_poll()
        def register(self,*args):return self.real.register(*args)
        def poll(self,*args):
            if (root/"ready").exists() and (fault=="poll_persistent" or fault_count["poll"]==0):
                fault_count["poll"]+=1
                raise SystemExit("injected "+fault+" parent BaseException")
            return self.real.poll(*args)
    m.select.poll=FaultPoll
    if fault=="poll_persistent":
        def delayed_read(fd,size):
            if os.getpid()==caller_pid and (root/"ready").exists() and fault_count["read_delays"]<4:
                fault_count["read_delays"]+=1
                raise BlockingIOError(11,"explicit test-only receive delay")
            return original_read(fd,size)
        m.os.read=delayed_read
if fault=="setup_identity":
    original_identity=m._identity
    def failing_identity(pid):
        if os.getpid()==caller_pid and pid!=caller_pid and fault_count["setup"]==0:
            fault_count["setup"]+=1;raise SystemExit("injected parent setup BaseException")
        return original_identity(pid)
    m._identity=failing_identity
if fault=="fork_fd_cleanup":
    original_listdir=m.os.listdir
    def failing_listdir(path):
        if os.getpid()!=caller_pid and path=="/proc/self/fd":
            raise SystemExit("injected child early FD cleanup BaseException")
        return original_listdir(path)
    m.os.listdir=failing_listdir
if fault=="invalid_receipt_schema":
    original_child=m._child_supervisor
    def bad_receipt(*args):
        result=original_child(*args);result["schema"]="deliberately-invalid-test-schema";return result
    m._child_supervisor=bad_receipt
if fault=="unsupported_prctl":
    def unsupported():
        raise OSError(38,"injected missing prctl capability")
    m._prctl_library=unsupported
argv=[cfg["python"],"-I","-S","-B",cfg["program"],cfg["program_mode"],str(root)]
if fault=="launch_error":argv=[str(root/"does-not-exist-executable")]
with (root/"program.stdout").open("xb") as out,(root/"program.stderr").open("xb") as err:
    receipt=m.supervise(argv,out,err,cfg["timeout"])
    receipt["test_caller_handles_open"]=not out.closed and not err.closed
    out.flush();os.fsync(out.fileno());err.flush();os.fsync(err.fileno())
receipt["test_fault_counts"]=fault_count
receipt["test_highest_preopened_fd"]=max(opened) if opened else None
for fd in opened:os.close(fd)
with (root/("caller-return-"+str(os.getpid())+".json")).open("x") as out:
    json.dump({"pid":os.getpid(),"original_caller_pid":caller_pid},out,sort_keys=True);out.write("\n");out.flush();os.fsync(out.fileno())
with (root/"receipt.json").open("x") as out:
    json.dump(receipt,out,sort_keys=True,indent=2);out.write("\n");out.flush();os.fsync(out.fileno())
print(json.dumps({"status":receipt["status"],"started":receipt["started"],"cleanup_complete":receipt["cleanup_complete"],"supervisor_pid":receipt["supervisor_pid"]},sort_keys=True),flush=True)
