import hashlib,json,os,pathlib,signal,stat,subprocess,sys,time
root=pathlib.Path("/var/tmp/HeptaTorch-numeric-f64-binary-v1")
name,image_arg,size_arg,sha_arg=sys.argv[1:]
assert name and "/"not in name and ".."not in name
runner=root/"tests/runner-v1/run_native_relocated_v1.py";image=pathlib.Path(image_arg)
out=root/"runs"/name;assert not out.exists();out.mkdir(parents=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(p):
 a=ph(p);b=p.read_bytes();assert ph(p)==a;return{"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":a}
def save(name,data):
 with(out/name).open("x")as f:json.dump(data,f,sort_keys=True,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
python=pathlib.Path(sys.executable).resolve()
paths=[python,pathlib.Path(__file__).resolve(),runner,runner.parent/"cases.json",image,*sorted((runner.parent/"work/bindings/python/heptatorch").glob("*.py"))]
before=[pin(p)for p in paths]
assert before[0]["sha256"]=="52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41"
assert pin(image)["bytes"]==int(size_arg)and pin(image)["sha256"]==sha_arg
save("inputs-before.json",before)
argv=[str(python),"-I","-S","-B",str(runner),str(image),size_arg,sha_arg,str(out/"actual")]
save("request.json",{"argv":argv,"timeout_seconds":120,"all_32_cases_and_12_original_controls_unchanged":True,"complex_controls_are_separate_api_gap":True})
started=time.monotonic();timed_out=False
with(out/"stdout.txt").open("xb")as stdout,(out/"stderr.txt").open("xb")as stderr:
 p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,cwd="/",start_new_session=True)
 try:code=p.wait(timeout=120)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(p.pid,signal.SIGTERM)
  try:code=p.wait(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);code=p.wait()
 stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
after=[pin(p)for p in paths];save("inputs-after.json",after);assert before==after
terminal={"exit_code":code,"timed_out":timed_out,"elapsed_seconds":time.monotonic()-started,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(out/"stdout.txt"),"stderr":pin(out/"stderr.txt"),"inputs_physically_unchanged":True,"source33_qualified":False,"original35_qualified":False}
save("terminal.json",terminal)
report_path=out/"actual/report.json";case_report=json.loads(report_path.read_bytes())if report_path.exists()else None
print(json.dumps({"controller":terminal,"result":{k:v for k,v in case_report.items()if k!="terminals"}if case_report else None},sort_keys=True))
raise SystemExit(code if code>=0 else 128-code)
