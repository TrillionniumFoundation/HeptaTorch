from pathlib import Path
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 return b
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
C=json.loads(read(sys.argv[1]));R=Path(C["root"]);os.umask(0o022);R.mkdir(exist_ok=False)
assert pin(read(C["parent"]))==C["parent_pin"]
sup=Path(C["supervisor"]);assert pin(read(sup))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
sp=importlib.util.spec_from_file_location("original_fixed_process",sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
inputs={str(Path(C["parent"])):C["parent_pin"],str(sup):pin(read(sup))};phases=[]
for label,rows in C["packages"].items():
 S=R/("source-"+label);S.mkdir()
 for row in rows:
  assert "/" not in row["name"] and row["name"] not in ("","..")
  b=row["text"].encode();assert pin(b)==row["pin"] and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["blob"]
  f=S/row["name"];f.write_bytes(b);f.chmod(0o644);inputs[str(f)]=row["pin"]
  if row["name"].endswith(".py"):ast.parse(b)
def run(label,argv,timeout):
 logs=R/"processes"/label;logs.mkdir(parents=True,exist_ok=False);save(logs/"request.json",dict(argv=argv,cwd=str(R),timeout_seconds=timeout))
 t=P.execute(argv,logs,timeout,cwd=R,mirror_stderr=True);save(logs/"terminal.json",t);phases.append(dict(phase=label,terminal=t))
 for ch in ("stdout","stderr"):assert pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"])
 assert t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0
 assert not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
result=dict(schema="heptatorch.independent-local-source-chain-and-cold.r144.v1",status="FAIL",error=None,remote_scope=C["remote_scope"],full_pytorch_rewrite_complete=False)
try:
 parent=Path(C["parent"])
 for label in ("r140","r141","r142"):
  run(label,[sys.executable,"-I","-S","-B",str(R/("source-"+label)/"compose.py"),"--parent",str(parent),"--output",str(R/label)],2400)
  parent=R/label/"aggregate.hepta";assert pin(read(parent))==C["expected"][label]
 conf=C["cold_config"];code=conf["controller_code"];assert pin(code.encode())==conf["controller_inverse"]["derived"]
 (R/"cold-controller.py").write_text(code);ast.parse(code);save(R/"cold-config.json",conf)
 run("combined3340",[sys.executable,"-I","-S","-B",str(R/"cold-controller.py"),str(R/"cold-config.json")],2400)
 raw=read(R/"cold/report.json");cold=json.loads(raw);assert cold["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY" and cold["complete_products_identical"] and cold["all_inputs_unchanged"]
 assert all(pin(read(p))==v for p,v in inputs.items())
 result.update(status="PASS_COMPLETE_LOCAL_CHAIN_AND_PAIRED_COLD_ONLY",source=cold["source"],native=cold["native"],functions=cold["functions"],paired_report=pin(raw),all_inputs_unchanged=True,inputs=inputs)
except BaseException:result["error"]=traceback.format_exc()
result["phases"]=phases;save(R/"report.json",result);print(json.dumps({k:result.get(k) for k in ("status","source","native","functions","error")}),flush=True)
raise SystemExit(int(result["status"]!="PASS_COMPLETE_LOCAL_CHAIN_AND_PAIRED_COLD_ONLY"))
