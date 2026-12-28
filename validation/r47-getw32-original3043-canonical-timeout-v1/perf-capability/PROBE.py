import hashlib,json,os,pathlib,resource,shutil,signal,subprocess,time
resource.setrlimit(resource.RLIMIT_CPU,(5,5));resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728));signal.alarm(20)
def info(p):
 p=pathlib.Path(p)
 try:
  b=p.read_bytes();return {"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"text":b.decode()}
 except BaseException as e:return {"path":str(p),"error":{"type":type(e).__name__,"text":str(e)}}
r={"schema":"r47.original3043.perf-capability-preflight.v1","native_executed":False,"SOURCE_executed":False,"permission_settings_changed":False,"time_ns":str(time.time_ns()),"uid":os.getuid(),"gid":os.getgid(),"kernel":list(os.uname()),"sysctl":{n:info("/proc/sys/kernel/"+n)for n in("perf_event_paranoid","kptr_restrict","perf_event_mlock_kb")},"process_status":info("/proc/self/status")}
x=shutil.which("perf");r["perf_path"]=x
if x:
 p=pathlib.Path(x).resolve();b=p.read_bytes();r["perf_identity"]={"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
 cmd=[str(p),"stat","-e","cpu-clock:u","--","/usr/bin/true"];start=time.monotonic()
 try:
  a=subprocess.run(cmd,cwd="/home/qq/HeptaTorch-work",env={"PATH":"/usr/bin:/bin","LC_ALL":"C"},stdin=subprocess.DEVNULL,capture_output=True,timeout=10)
  r["probe"]={"command":cmd,"exit_code":a.returncode,"elapsed_seconds":time.monotonic()-start,"stdout":a.stdout.decode(),"stderr":a.stderr.decode(),"scope":"one software-event capability probe using /usr/bin/true, not HeptaTorch"}
 except BaseException as e:r["probe"]={"command":cmd,"error":{"type":type(e).__name__,"text":str(e)}}
r["sampling_of_heptatorch_performed"]=False
p=pathlib.Path("/home/qq/HeptaTorch-work/r47-getw32-original3043-numeric-v1/perf-capability-v1");p.mkdir(exist_ok=False);b=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode()
with(p/"REPORT.json").open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
assert(p/"REPORT.json").read_bytes()==b
print(json.dumps({"path":str(p/"REPORT.json"),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"perf_path":x,"probe":r.get("probe")},sort_keys=True),flush=True)
