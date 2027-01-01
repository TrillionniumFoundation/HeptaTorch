#!/usr/bin/env python3
"""Freeze already completed where evidence; no VM/model/native invocation."""
import ast,concurrent.futures,hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
ROOT=Path("/tmp/heptatorch-where-bool-half-float-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b and not p.is_symlink()
def exact(p,w):
 assert not p.is_symlink()
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 assert pin(b)==w
 return b
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);signal.alarm(150)
raw=sys.stdin.buffer.read();spec=json.loads(raw);assert spec["labels"]==["%02d"%i for i in range(22)]+["controls"] and len(spec["files"])==3
report=dict(schema="heptatorch.where.complete-original22-custody-batch.v1",status="STARTED",stdin=pin(raw),maximum_parallel_children=2,child_models_or_native_executed=False,source_or_hard_resource_qualification=False,rows=[])
for item in spec["files"]:
 assert item["path"] in ("controls/SEAL_CASE.successor-v1.py","controls/SEAL_CONTROLS.successor-v1.py","controls/EXPORT_SEALED_PAGES.successor-v1.py")
 b=item["body"].encode();assert pin(b)=={k:item[k]for k in("bytes","sha256")};ast.parse(b,filename=item["path"]);write(ROOT/item["path"],b)
def one(label,kind):
 if kind=="seal":
  name="SEAL_CONTROLS.successor-v1.py"if label=="controls"else"SEAL_CASE.successor-v1.py";args=[]if label=="controls"else[str(int(label))]
 else:name="EXPORT_SEALED_PAGES.successor-v1.py";args=[label]
 script=ROOT/"controls"/name;wanted=next({k:x[k]for k in("bytes","sha256")}for x in spec["files"]if x["path"]=="controls/"+name);exact(script,wanted)
 command=[sys.executable,"-I","-S","-B",str(script),*args];out=ROOT/"custody"/(kind+"-"+label);out.mkdir(parents=True,exist_ok=False)
 request=dict(argv=command,program=wanted,stdin="DEVNULL",stdout="PIPE",stderr="PIPE",start_new_session=True,timeout_seconds=100 if kind=="seal"else 45)
 write(out/"REQUEST.json",enc(request));begin=time.monotonic();p=subprocess.Popen(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True);timed=False
 try:stdout,stderr=p.communicate(timeout=request["timeout_seconds"])
 except subprocess.TimeoutExpired:
  timed=True
  try:os.killpg(p.pid,signal.SIGKILL)
  except ProcessLookupError:pass
  stdout,stderr=p.communicate(timeout=10)
 try:os.killpg(p.pid,0);absent=False
 except ProcessLookupError:absent=True
 terminal=dict(argv=command,pid=p.pid,returncode=p.returncode,wait_returned=True,stdout_eof=True,stderr_eof=True,process_group_absent=absent,timed_out=timed,stdout=pin(stdout),stderr=pin(stderr),wall_seconds=time.monotonic()-begin)
 write(out/"stdout.original.log",stdout);write(out/"stderr.original.log",stderr);write(out/"TERMINAL.json",enc(terminal))
 assert p.returncode==0 and not timed and absent and stderr==b"",(label,kind,terminal)
 result=json.loads(stdout);assert result["status"]==("PASS_COMPLETE_CASE_AND_PROCESS_BODY_CUSTODY"if kind=="seal"else"PASS_EXACT_ASCII_PAGE_REASSEMBLY")
 return dict(label=label,kind=kind,request=pin((out/"REQUEST.json").read_bytes()),terminal=terminal,stdout=result,directory=str(out))
def label_work(label):return [one(label,"seal"),one(label,"export")]
try:
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
  futures={pool.submit(label_work,label):label for label in spec["labels"]}
  for f in concurrent.futures.as_completed(futures):
   rows=f.result();report["rows"]+=rows;write(ROOT/"custody"/("COMPLETED-"+rows[0]["label"]+".json"),enc(rows))
   print(json.dumps(dict(completed_label=rows[0]["label"],seal_files=rows[0]["stdout"]["files_count"],pages=rows[1]["stdout"]["pages"])),flush=True)
 assert len(report["rows"])==46 and set((x["label"],x["kind"])for x in report["rows"])==set((a,b)for a in spec["labels"]for b in("seal","export"))
 report["status"]="PASS_COMPLETE_ORIGINAL22_AND_CONTROLS_CUSTODY"
except Exception as e:report.update(status="FAIL_CUSTODY_PRESERVE_ALL_ORIGINALS",exception=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
finally:
 signal.alarm(0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,children_CPU_seconds=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime+resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime)
 body=enc(report);write(ROOT/"CUSTODY_BATCH_REPORT.json",body);print(json.dumps(dict(status=report["status"],report=pin(body),rows=len(report["rows"]))),flush=True)
raise SystemExit(0 if report["status"]=="PASS_COMPLETE_ORIGINAL22_AND_CONTROLS_CUSTODY"else 1)
