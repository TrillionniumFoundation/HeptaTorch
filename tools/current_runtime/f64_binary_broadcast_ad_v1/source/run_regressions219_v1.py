"""Copy the exact published 219 regression inputs, then run them on 07fa."""
import hashlib,json,os,pathlib,shutil,signal,stat,subprocess,sys,time
R=pathlib.Path("/var/tmp/HeptaTorch-numeric-f64-binary-v1")
F=pathlib.Path("/var/tmp/HeptaTorch-retained-gradient-layout-compat-v1/successor-v1")
OUT=R/"regression219-07fa-v1";assert not OUT.exists();OUT.mkdir()
IMAGE=R/"cold-candidate-v2-v1/native/heptatorch"
PIN="07fa83c5b60b717807390820a7675f86dd2047c1d66f1829648ca8ace8f06003"
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
 fields=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
 b=p.read_bytes();assert fields(a)==fields(p.lstat());return{"bytes":len(b),"sha256":sha(b),"physical":fields(a)}
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x")as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
def copy(p,q):
 before=pin(p);b=p.read_bytes();assert pin(p)==before
 q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),stat.S_IMODE(before["physical"][2]))
 after=pin(q);assert after["bytes"]==before["bytes"]and after["sha256"]==before["sha256"]
 copies.append({"original":str(p),"copy":str(q),"original_pin":before,"copy_pin":after})
copies=[];started=time.monotonic();assert pin(IMAGE)["sha256"]==PIN and pin(IMAGE)["bytes"]==13864960
python=pathlib.Path(sys.executable).resolve();assert pin(python)["sha256"]=="52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41"
inputs=OUT/"inputs";frozen=F/"inputs/frozen"
paths=sorted(p for p in frozen.rglob("*")if p.is_file());assert sum(p.stat().st_size for p in paths)<20000000
for p in paths:copy(p,inputs/"frozen"/p.relative_to(frozen))
for name in ["run_layout.py","check_tools.py","execute_command.py"]:copy(F/"source"/name,inputs/"source"/name)
for name in ["run_mean.py","run_regressions.py"]:copy(F/"inputs/tests"/name,inputs/"tests"/name)
for name in ["run_extra.py","check_tools.py"]:copy(F/"inputs/extra"/name,inputs/"extra"/name)
testroot=OUT/"regression-root";testroot.mkdir()
copy(F/"source/execute_command.py",testroot/"execute_command.py")
for p in sorted((inputs/"frozen/bindings").rglob("*")):
 if p.is_file():copy(p,testroot/"frozen/bindings"/p.relative_to(inputs/"frozen/bindings"))
specs=json.loads((inputs/"frozen/regression-inputs-original.json").read_bytes());assert sum(r["expected_total"]for r in specs)==168
mapping=[]
for row in specs:
 p=inputs/"frozen/regressions"/row["name"]/"run.py";assert pin(p)["sha256"]==row["sha256"]
 mapping.append({"before":row["path"],"after":str(p),"sha256":row["sha256"]});row["path"]=str(p)
save(testroot/"frozen/regression-inputs.json",specs);save(testroot/"path-rebinding.json",mapping);save(OUT/"input-copy-report.json",copies)
all_inputs=[python,pathlib.Path(__file__).resolve(),IMAGE,R/"cold-candidate-v2-v1/native/build.json",*[pathlib.Path(row["copy"])for row in copies],testroot/"frozen/regression-inputs.json",testroot/"path-rebinding.json"]
all_inputs=list(dict.fromkeys(all_inputs));before={str(p):pin(p)for p in all_inputs};save(OUT/"inputs-before.json",before)
stages=[("layout4",inputs/"source/run_layout.py",4),("mean41",inputs/"tests/run_mean.py",41),("extra6",inputs/"extra/run_extra.py",6),("regressions168",inputs/"tests/run_regressions.py",168)]
results=[]
for name,script,total in stages:
 output=OUT/"actual"/name
 args=[str(python),"-I","-S","-B",str(script),"--binary",str(IMAGE),"--sha256",PIN,"--output",str(output)]
 if name=="regressions168":args+=["--root",str(testroot)]
 else:args+=["--bindings",str(inputs/"frozen/bindings/python")]
 process_dir=OUT/"processes"/name;process_dir.mkdir(parents=True)
 save(process_dir/"request.json",{"argv":args,"timeout_seconds":1200})
 t=time.monotonic();error=None;timed_out=False
 with(process_dir/"stdout.bin").open("xb")as stdout,(process_dir/"stderr.bin").open("xb")as stderr:
  process=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,cwd=OUT,start_new_session=True)
  try:code=process.wait(timeout=1200)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(process.pid,signal.SIGTERM)
   try:code=process.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);code=process.wait()
  stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
 report_path=output/"report.json";report=json.loads(report_path.read_bytes())if report_path.exists()else None
 row={"stage":name,"exit_code":code,"timed_out":timed_out,"elapsed_seconds":time.monotonic()-t,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(process_dir/"stdout.bin"),"stderr":pin(process_dir/"stderr.bin"),"report":pin(report_path)if report_path.exists()else None,"expected_total":total,"passed":report.get("passed")if report else None,"total":report.get("total")if report else None,"status":report.get("status")if report else"NO_REPORT"}
 results.append(row);save(process_dir/"terminal.json",row);print(json.dumps(row),flush=True)
after={str(p):pin(p)for p in all_inputs};save(OUT/"inputs-after.json",after);assert before==after
for row in copies:assert pin(pathlib.Path(row["original"]))==row["original_pin"]and pin(pathlib.Path(row["copy"]))==row["copy_pin"]
success=all(r["exit_code"]==0 and not r["timed_out"]and r["status"]=="PASS"and r["passed"]==r["total"]==r["expected_total"]for r in results)
report={"status":"PASS"if success else"FAIL","passed":sum(r["passed"]or 0 for r in results),"total":219,"stages":results,"copies":len(copies),"inputs":len(before),"all_inputs_physically_unchanged":True,"all_originals_physically_unchanged":True,"image_sha256":PIN,"elapsed_seconds":time.monotonic()-started,"original_assertions_unchanged":True,"source33_qualified":False,"original35_qualified":False,"default_promoted":False}
save(OUT/"report.json",report);print(json.dumps({k:v for k,v in report.items()if k!="stages"}),flush=True)
raise SystemExit(0 if success else 1)
