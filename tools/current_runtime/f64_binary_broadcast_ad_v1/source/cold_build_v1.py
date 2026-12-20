"""Cold build the isolated candidate through the unchanged 14-limit builder."""
import hashlib,json,os,pathlib,signal,stat,subprocess,sys,time
R=pathlib.Path("/var/tmp/HeptaTorch-numeric-f64-binary-v1")
C=R/"candidate-v2";B=R/"basis-f65-inputs/basis";OUT=R/"cold-candidate-v2-v1"
assert not OUT.exists();OUT.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(p):
 a=physical(p);b=p.read_bytes();assert physical(p)==a
 return{"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":a}
def save(name,data):
 with(OUT/name).open("x")as f:json.dump(data,f,sort_keys=True,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
python=pathlib.Path(sys.executable).resolve()
assert pin(python)["sha256"]=="52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41"
src=C/"tools/current_runtime/source";manifest=src/"manifest.json";m=json.loads(manifest.read_bytes())
assert pin(manifest)["sha256"]=="1ebf06667138b66d7bdb66af983f90e1e999b4e3f1deddcb66aeb33431e87b37"
assert m["runtime"]["sha256"]=="108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e"and len(m["units"])==31
builder=C/"tools/current_runtime/build.py";inspector=C/"tools/stack_budget/inspect_stack.py"
compiler=B/"toolchain/stack-module-compiler";linker=B/"toolchain/stack-linker-session"
expected={builder:"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46",inspector:"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",compiler:"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",linker:"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}
for p,want in expected.items():assert pin(p)["sha256"]==want
producer=[builder,inspector,compiler,linker,manifest,src/"runtime.hepta",*[src/e["path"]for e in m["units"]]]
assert len(producer)==37 and len(set(producer))==37
paths=[python,pathlib.Path(__file__).resolve(),C/"source-materialization.json",R/"candidate-v1-request.json",*producer]
before=[pin(p)for p in paths];save("inputs-before.json",before)
argv=[str(python),"-I","-S","-B",str(builder),"--manifest",str(manifest),"--source-root",str(src),"--compiler",str(compiler),"--linker",str(linker),"--output",str(OUT/"native")]
save("request.json",{"argv":argv,"timeout_seconds":600,"producer_inputs":37,"original_limits_unchanged":True})
started=time.monotonic();timed_out=False
with(OUT/"stdout.txt").open("xb")as stdout,(OUT/"stderr.txt").open("xb")as stderr:
 p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,cwd="/",start_new_session=True)
 try:code=p.wait(timeout=600)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(p.pid,signal.SIGTERM)
  try:code=p.wait(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);code=p.wait()
 stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
after=[pin(p)for p in paths];save("inputs-after.json",after)
unchanged=before==after
report_path=OUT/"native/build.json";build=json.loads(report_path.read_bytes())if report_path.exists()else None
terminal={"elapsed_seconds":time.monotonic()-started,"exit_code":code,"timed_out":timed_out,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(OUT/"stdout.txt"),"stderr":pin(OUT/"stderr.txt"),"inputs_physically_unchanged":unchanged,"producer_inputs":37,"build_receipt":pin(report_path)if report_path.exists()else None,"source33_qualified":False,"original35_qualified":False,"default_promoted":False}
if build:
 terminal["build_status"]=build["status"];terminal["native_sha256"]=build.get("native_sha256");terminal["native_bytes"]=build.get("native_bytes");terminal["tool_processes"]=len(build["processes"])
save("terminal.json",terminal);print(json.dumps(terminal,sort_keys=True),flush=True)
assert unchanged
if code==0:
 assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["all_inputs_unchanged"]and not build["objects_reused"]
 assert len(build["processes"])==32 and len(build["units"])==31 and len(build["inputs"])==37 and len(build["limits"])==14
 assert all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in build["processes"])
 image=OUT/"native/heptatorch";assert pin(image)["sha256"]==build["native_sha256"]and pin(image)["bytes"]==build["native_bytes"]
raise SystemExit(code if code>=0 else 128-code)
