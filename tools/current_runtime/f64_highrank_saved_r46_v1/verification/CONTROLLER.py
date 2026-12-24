import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in (p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

Q=json.loads(sys.stdin.read());O=Path(Q["output"]);assert not O.exists();O.mkdir(parents=True);put(O/"CONTROLLER.py",Q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in Q.items()if k!="program"}))
R=json.loads(read(Q["prepared"]["path"],Q["prepared"]));assert R["status"]=="PASS_RELEASE_CONTENT_PREPARED"and R["all_bound_bytes_and_nine_fields_unchanged"]and R["source14_files_unchanged"]
P=Path(R["package"]);tree(P,R["files"]);assert len(R["files"])==161
index={"schema":"heptatorch.f64-highrank.complete-package-inputs.r46.v1","files":R["files"],"source_inputs_sha256":"b87e18dbfe674f78579ae74fce4e0ce25d59fe9d4ec894199d350e72076fb0a3","qualification":R["qualification"],"all_original_source14_files_unchanged":True,"full_pytorch_rewrite_complete":False}
ip=put(P/"INPUTS.json",enc(index));read(P/"INPUTS.json",ip);put(O/"INPUTS_BEFORE.json",enc(watch))
argv=["/usr/bin/python3","-I","-B","-S",str(P/"verify_evidence.py"),"--inputs-sha256",ip["sha256"],"--output",str(O/"actual")];start=time.monotonic();r=subprocess.run(argv,capture_output=True,timeout=330,env={"PATH":""})
process={"argv":argv,"exit_code":r.returncode,"stdout":put(O/"stdout.bin",r.stdout),"stderr":put(O/"stderr.bin",r.stderr),"stdout_EOF":True,"stderr_EOF":True,"seconds":time.monotonic()-start};put(O/"PROCESS.json",enc(process))
assert r.returncode==0 and not r.stderr,r.stderr.decode(errors="replace")
actual=json.loads(read(O/"actual/REPORT.json"));assert actual["status"]=="PASS_COMPLETE_PACKAGE_AND_ALL_ARCHIVED_BYTES"and actual["package_files"]==162 and actual["archive_files"]==17577 and actual["captured_terminal_jobs"]==26 and not actual["numerical_cases_reexecuted"]
expected=dict(R["files"]);expected["INPUTS.json"]=pin(read(P/"INPUTS.json"));tree(P,expected);finish_watch()
report={"schema":"heptatorch.f64-highrank.complete-package-verification.r46.v1","status":"PASS_ACTUAL_PUBLIC_COMPLETE_EVIDENCE_VERIFIER","package":str(P),"input_index":ip,"actual":{"path":str(O/"actual/REPORT.json"),**pin(read(O/"actual/REPORT.json"))},"process":process,"files":expected,"all_bytes_and_nine_fields_unchanged":True,"source14_files_unchanged":True,"no_original_numeric_case_reexecuted":True,"no_Git_ref_written":True}
rp=put(O/"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":rp,"input_index":ip,"actual":report["actual"],"files":len(expected),"bytes":sum(v["bytes"]for v in expected.values()),"archive_files":actual["archive_files"]}),flush=True)
