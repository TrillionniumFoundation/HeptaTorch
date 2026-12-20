import fcntl,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path
os.umask(0o077)
raw=sys.stdin.buffer.read()
data=json.loads(raw)
root=Path(data["root"])
assert str(root)=="/var/tmp/HeptaTorch-functional-nine-torch215-v2"
root.mkdir(parents=True,exist_ok=False)
(root/"launch-input.json").write_bytes(raw)
for name,text in data["files"].items():
 assert name in ("oracle.py","matrix.json","bootstrap.py")
 (root/name).write_bytes(text.encode())
python="/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12"
h=hashlib.sha256();size=0
with Path(python).open("rb") as stream:
 for b in iter(lambda:stream.read(65536),b""):h.update(b);size+=len(b)
assert size==32185208 and h.hexdigest()=="56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574"
lock=Path("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock")
lock_previously_existed=lock.exists()
argv=[python,"-I","-B",str(root/"oracle.py"),"--matrix",str(root/"matrix.json"),"--output",str(root/"actual")]
(root/"request.json").write_text(json.dumps(dict(argv=argv,child_timeout_seconds=300,finite_oracle_lock=str(lock),original35_strict_lock_reused=False,complete_installed_distribution_qualification=False),sort_keys=True,indent=2)+"\n")
timed_out=False;start=time.monotonic()
with lock.open("a+") as locked:
 fcntl.flock(locked.fileno(),fcntl.LOCK_EX)
 ls=os.fstat(locked.fileno());lp=lock.stat();assert (ls.st_dev,ls.st_ino)==(lp.st_dev,lp.st_ino)
 (root/"finite-lock.json").write_text(json.dumps(dict(path=str(lock),previously_existed=lock_previously_existed,physical=[ls.st_dev,ls.st_ino,ls.st_mode,ls.st_nlink,ls.st_size,ls.st_mtime_ns,ls.st_ctime_ns],original35_strict_lock=False),sort_keys=True,indent=2)+"\n")
 with (root/"stdout.bin").open("xb") as stdout,(root/"stderr.bin").open("xb") as stderr:
  child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True,env={**os.environ,"OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"})
  try:rc=child.wait(timeout=300)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(child.pid,signal.SIGTERM)
   try:rc=child.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);rc=child.wait()
def pin(p):
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
terminal=dict(exit_code=rc,timed_out=timed_out,elapsed_seconds=time.monotonic()-start,stdout_eof=True,stderr_eof=True,pid=child.pid,argv=argv,stdout=pin(root/"stdout.bin"),stderr=pin(root/"stderr.bin"))
(root/"terminal.json").write_text(json.dumps(terminal,sort_keys=True,indent=2)+"\n")
result=dict(root=str(root),terminal=terminal,terminal_file=pin(root/"terminal.json"))
if (root/"actual/report.json").is_file():
 report=json.loads((root/"actual/report.json").read_bytes());result.update(report=pin(root/"actual/report.json"),summary={k:report[k] for k in ["status","passed","total","total_checks","torch_version"]})
print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(rc if 0<=rc<=255 else 1)
