import ast,hashlib,json,os,signal,stat,subprocess,sys,time
from pathlib import Path
q=json.load(sys.stdin);R=Path(q["root"]);assert R.is_absolute()and not R.exists()and not any(p.is_symlink()for p in R.parents);R.mkdir(mode=0o700)
fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;ph={k:str(getattr(a,k))for k in fields};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in fields}
 assert ph=={k:str(getattr(p.stat(),k))for k in fields};return b,{**pin(b),"physical":ph}
def write(name,value):
 b=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()if not isinstance(value,bytes)else value;p=R/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)[0]==b;return dict(path=str(p),**pin(b))
def population():
 paths=set(q["inputs"])
 for directory in q["input_directories"]:
  for p in Path(directory).rglob("*"):
   assert not p.is_symlink()
   if p.is_file():paths.add(str(p))
 return sorted(paths)
write("request.json",q);write("controller.py",q["controller"].encode());paths=population();inputs={p:read(p)[1]for p in paths}
for p,expected in q["pins"].items():assert {k:inputs[p][k]for k in("bytes","sha256")}==expected
for p in q["compile_only"]:compile(read(p)[0],p,"exec",dont_inherit=True,optimize=0)
write("INPUTS.json",inputs);write("SOURCE_MEMBERSHIP.json",paths);started=time.monotonic();timed_out=False
with(R/"stdout").open("xb")as so,(R/"stderr").open("xb")as se:
 proc=subprocess.Popen(q["argv"],stdin=subprocess.DEVNULL,stdout=so,stderr=se,cwd=q["repository"],start_new_session=True)
 write("process-start.json",{"argv":q["argv"],"pid":proc.pid,"timeout_seconds":q["timeout"]})
 try:rc=proc.wait(timeout=q["timeout"])
 except subprocess.TimeoutExpired:timed_out=True;os.killpg(proc.pid,signal.SIGKILL);rc=proc.wait()
 so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
after_paths=population();after={p:read(p)[1]for p in paths};stable=inputs==after and paths==after_paths;write("INPUTS_AFTER.json",after)
report_path=R/"actual"/"report.json";actual=json.loads(read(report_path)[0])if report_path.exists()else None
result={"schema":"heptatorch.asstrided16.root-native.r43.v1","status":"PASS_ACTUAL_ASSTRIDED16_SAME_F846"if stable and rc==0 and actual and actual["status"]=="PASS_CURRENT_ASSTRIDED16"else "FAIL_PRESERVED","native_executed":actual.get("native_executed",False)if actual else False,"all_original_input_bytes_and_nine_fields_unchanged":stable,"input_files":len(paths),"input_bytes":sum(x["bytes"]for x in inputs.values()),"added_input_paths":sorted(set(after_paths)-set(paths)),"removed_input_paths":sorted(set(paths)-set(after_paths)),"process_exit_code":rc,"timed_out":timed_out,"seconds":time.monotonic()-started,"actual_report":dict(path=str(report_path),**read(report_path)[1])if actual else None,"actual_status":actual.get("status")if actual else None,"actual_error":actual.get("error")if actual else None,"actual_traceback":actual.get("traceback")if actual else None,"actual_cases":actual.get("cases")if actual else None,"actual_suites":[{k:v for k,v in row.items()if k in("suite","status","native_executed","cases","error","traceback")}for row in actual.get("suites",[])]if actual else [],"full35_qualified":False,"full_pytorch_rewrite_complete":False}
final=write("REPORT.json",result);print(json.dumps({"status":result["status"],"report":final,"actual_status":result["actual_status"],"actual_error":result["actual_error"],"native_executed":result["native_executed"],"cases":result["actual_cases"],"inputs_unchanged":stable},sort_keys=True),flush=True)
