import ast,hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(90)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
def read(p):
 p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary path")
 a=p.stat();need(a.st_nlink==1 and p.is_file(),"regular singleton");b=p.read_bytes();z=p.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable read");return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"full write readback");return dict(path=str(p),**pin(b))
def main():
 qr=sys.argv[1].encode();Q=json.loads(qr);code=sys.orig_argv[-2].encode();need(pin(code)==Q["controller"],"fixed reader launcher")
 out=Path(Q["output"]);out.mkdir();put(out/"SOURCE.py",code);put(out/"INPUTS.json",qr)
 buf=[]
 for row in Q["transport_parts"]:
  b=read(row["path"]);need(pin(b)=={k:row[k]for k in("bytes","sha256")},"transport part");buf.append(b)
 data=b"".join(buf);need(pin(data)==Q["transport"],"whole transport");package=json.loads(data)
 dest=Path(Q["archive"]);dest.mkdir();files=package["files"];need(len(files)==64 and set(files)==set(Q["members"]),"complete archive")
 rows={}
 for n,t in files.items():
  p=Path(n);need(not p.is_absolute()and ".."not in p.parts,"safe member");rows[n]=put(dest/p,t.encode())
 need(pin(read(dest/"VERIFY.py"))==Q["reader"],"fixed verifier")
 ast.parse(read(dest/"VERIFY.py"));compile(read(dest/"VERIFY.py"),str(dest/"VERIFY.py"),"exec")
 command=["/usr/bin/python3","-I","-S","-B",str(dest/"VERIFY.py")]
 req=dict(schema="r47.scoped-source-small-archive-default-reader-request.v1",command=command,cwd=str(dest),env={},stdin=None,reader=Q["reader"],budget=dict(cpu_seconds=10,address_space_bytes=536870912,alarm_seconds=60),source_executed=False,models_replayed=False)
 request=put(out/"REQUEST.json",enc(req));started=time.time_ns();p=None
 with(out/"stdout.log").open("xb")as so,(out/"stderr.log").open("xb")as se:
  try:
   p=subprocess.Popen(command,cwd=dest,env={},stdin=subprocess.DEVNULL,stdout=so,stderr=se,start_new_session=True)
   pid,status,usage=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(status)
  except BaseException:
   if p is not None:
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    try:os.waitpid(p.pid,0)
    except ChildProcessError:pass
   raise
  finally:
   so.flush();os.fsync(so.fileno());se.flush();os.fsync(se.fileno())
 finished=time.time_ns();stdout=read(out/"stdout.log");stderr=read(out/"stderr.log")
 R=dict(schema="r47.scoped-source-small-archive-default-reader-actual.v1",status="PASS"if p.returncode==0 else"FAIL",controller=pin(code),inputs=pin(qr),request=request,archive=str(dest),archive_files=rows,exit_code=p.returncode,pid=pid,wait_status=status,started_ns=started,finished_ns=finished,elapsed_ns=finished-started,cpu_user_seconds=usage.ru_utime,cpu_system_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,stdout=dict(path=str(out/"stdout.log"),**pin(stdout)),stderr=dict(path=str(out/"stderr.log"),**pin(stderr)),stdout_EOF=True,stderr_EOF=True,SOURCE_reexecuted=False,HIA_executed=False,models_replayed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
 report=put(out/"REPORT.json",enc(R));print(json.dumps(dict(status=R["status"],report=report,exit_code=p.returncode,stdout=pin(stdout),stderr=pin(stderr)),sort_keys=True))
 return 0 if p.returncode==0 else 1
if __name__=="__main__":raise SystemExit(main())
