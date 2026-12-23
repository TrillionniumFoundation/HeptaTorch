import argparse,hashlib,io,json,os,stat,subprocess,sys,types
from pathlib import Path
q={};F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"path stable")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if expected is not None:need(v["sha256"]==expected if isinstance(expected,str)else pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"bound identity stable")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for n in ds:need(not(Path(d)/n).is_symlink(),"direct directory")
  out.extend(str((Path(d)/n).relative_to(p))for n in fs)
 return sorted(out)
ap=argparse.ArgumentParser(description="Restore the published cumulative parents, apply four complete HIA functions, and cold-build all 42 units.")
for name in("repository","output"):ap.add_argument("--"+name,type=Path,required=True)
for name in("compiler","linker"):ap.add_argument("--"+name,type=Path)
ap.add_argument("--restore-only",action="store_true")
ap.add_argument("--inputs-sha256",required=True);args=ap.parse_args();S=Path(__file__).absolute().parent;O=args.output.absolute()
need(not O.exists()and not any(x.is_symlink()for x in(O,*O.parents)),"fresh direct output")
index=json.loads(bind(S/"SOURCE_INPUTS.json",args.inputs_sha256))
for name,p in index["files"].items():
 need(not Path(name).is_absolute()and ".."not in Path(name).parts,"source relative member");bind(S/name,p)
E=json.loads(bind(S/"EXPECTED.json"));O.mkdir(parents=True,mode=0o700,exist_ok=False);os.umask(0o077)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole readback");return pin(b)
def run(argv,label,timeout):
 p=subprocess.run(argv,capture_output=True,timeout=timeout,cwd=O,env={"PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1"})
 put(label+".stdout",p.stdout);put(label+".stderr",p.stderr)
 put(label+".process.json",enc({"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(p.stdout),"stderr":pin(p.stderr)}))
 need(p.returncode==0 and not p.stderr,"real process succeeded: "+label);return p
BASE=json.loads(bind(S/"BASE.json"));repository=args.repository.absolute()
need(repository.is_dir(),"existing repository")
dependencies={}
for name,spec in BASE["public_dependencies"].items():
 root=repository/spec["component"];ip=root/spec["index"]
 index_raw=bind(ip,spec["inputs"]);locked=json.loads(index_raw)
 for rel,p in locked["files"].items():
  need(not Path(rel).is_absolute()and".."not in Path(rel).parts,"relative dependency");bind(root/rel,p)
 dependencies[name]=root
saved=BASE["public_dependencies"]["saved"];capacity=BASE["public_dependencies"]["capacity"]
run([sys.executable,"-I","-B","-S",str(dependencies["saved"]/"build.py"),"--repository",str(repository),"--output",str(O/"parent_saved"),"--variant","tracked_saved","--restore-only","--inputs-sha256",saved["inputs"]["sha256"]],"restore-parent-saved",180)
run([sys.executable,"-I","-B","-S",str(dependencies["capacity"]/"apply.py"),"--parent",str(O/"parent_saved/candidate"),"--output",str(O/"parent_capacity"),"--inputs-sha256",capacity["inputs"]["sha256"]],"restore-parent-capacity",180)
run([sys.executable,"-I","-B","-S",str(S/"apply.py"),"--parent",str(O/"parent_capacity/candidate"),"--client14",str(O/"parent_capacity/client14"),
 "--output",str(O/"source"),"--inputs-sha256",args.inputs_sha256],"apply",180)
C=O/"source/candidate";R=C/"tools/current_runtime/source";client=O/"source/client14"
need(members(C)==sorted(E["source60"]),"exact output60")
for name,p in E["source60"].items():bind(C/name,p)
for name,p in E["client14"].items():bind(client/name,p)
proof=json.loads(bind(O/"source/SOURCE_PROOF.json"));need(proof["status"]=="PASS_FOUR_WHOLE_FUNCTION_SOURCE"and proof["complete60_inverse"]and proof["whole_function_inverse"]and proof["external_calls_after"]==E["external_calls"],"complete four-function derivation")
if args.restore_only:
 for p,s in watch.items():need(read(p)[1]==s,"all bound bytes and nine fields unchanged")
 result={"schema":"heptatorch.complex-plain-query.portable-source.r44.v1","status":"PASS_PORTABLE_SOURCE_RESTORE","candidate":str(C),"client14":str(client),"functions":4048,"units":42,"native_executed":False,"full_pytorch_rewrite_complete":False}
 put("REPORT.json",enc(result));print(json.dumps(result),flush=True);raise SystemExit(0)
for name in("compiler","linker"):
 need(getattr(args,name)is not None,"provide exact compiler and linker for a cold build");bind(getattr(args,name).absolute(),E["toolchain"][name])
run([sys.executable,"-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(R/"manifest.json"),
 "--source-root",str(R),"--compiler",str(args.compiler.absolute()),"--linker",str(args.linker.absolute()),"--output",str(O/"native")],"cold",240)
raw=bind(O/"native/build.json");report=json.loads(raw)
need(report["status"]=="PASS_NATIVE_BUILD_ONLY"and report["objects_reused"]is False and report["all_inputs_unchanged"]is True,"cold build status")
need(report["functions"]==4048 and report["units_planned"]==42 and report["limits"]==E["limits"],"same population and all14 limits")
need(len(report["processes"])==43 and all(p.get("started")and p.get("exit_code")==0 and p.get("stdout_EOF")and p.get("stderr_EOF")and p.get("stderr_bytes")==0 for p in report["processes"]),"all43 actual native processes")
need({p["name"]:{"bytes":p["object_bytes"],"sha256":p["object_sha256"]}for p in report["units"]}==E["objects42"],"all42 exact native objects")
for name,p in E["objects42"].items():bind(O/("native/"+name+".o"),p)
bind(O/"native/heptatorch",E["native"])
need(members(C)==sorted(E["source60"])and members(client)==sorted(E["client14"]),"exact unchanged source memberships")
for p,s in watch.items():need(read(p)[1]==s,"all bound bytes and nine fields unchanged")
result={"schema":"heptatorch.complex-plain-query.portable-cold.r44.v1","status":"PASS_PORTABLE_COLD",
 "native":E["native"],"functions":4048,"units":42,"native_processes":43,"objects_reused":False,
 "all42_objects_match_original_qualified_cold":True,"all14_limits_unchanged":True,
 "all_bound_inputs_bytes_and_nine_fields_unchanged":True,"inputs":watch,"full_pytorch_rewrite_complete":False,"default_promoted":False}
put("REPORT.json",enc(result));print(json.dumps({k:v for k,v in result.items()if k!="inputs"}),flush=True)
