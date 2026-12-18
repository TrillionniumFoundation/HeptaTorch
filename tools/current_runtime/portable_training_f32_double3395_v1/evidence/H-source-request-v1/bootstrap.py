import ast,hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
R=Path("/tmp/HeptaTorch-portable-joint3395-checkout-H-v1/repository")
O=Path("/tmp/HeptaTorch-portable-double3395-H-v1")
P=R/"tools/current_runtime/portable_training_f32_double3395_v1"
PARENT=Path("/tmp/HeptaTorch-portable-f32-tanh-vjp-H-v1/source")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary entire input")
 raw=path.read_bytes();b=path.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable entire input");return raw
def save(path,value):
 with Path(path).open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source bootstrap")
os.umask(0o022);O.mkdir(parents=True,exist_ok=False);started=time.monotonic()
result=dict(schema="heptatorch.portable-double3395.actual-source-controller.v1",status="FAIL_SOURCE_RETAINED",native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
try:
 raw=sys.stdin.buffer.read();data=json.loads(raw)
 need(data["schema"]=="heptatorch.portable-double3395.source-install.v1","frozen complete source envelope")
 need(R.is_dir() and not R.is_symlink(),"existing complete checkout")
 installed={}
 for name,content in data["files"].items():
  rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"contained source path")
  expected=data["pins"][name];body=content.encode();need(pin(body)==expected,"full envelope file")
  target=R/rel
  current=R
  for part in rel.parts[:-1]:
   current=current/part
   if not current.exists():current.mkdir()
   need(stat.S_ISDIR(current.lstat().st_mode) and not current.is_symlink(),"ordinary existing/new source directory")
  if target.exists():need(read(target)==body,"existing source unchanged")
  else:
   with target.open("xb") as stream:stream.write(body)
   target.chmod(0o644)
  need(pin(read(target))==expected,"entire installed source")
  if name.endswith(".py"):ast.parse(body)
  installed[str(target)]=expected
 save(O/"installation.json",dict(status="PASS_COMPLETE_CREATE_ONLY_SOURCE_INSTALL",payload=pin(raw),files=installed))
 supervisor=R/"tools/current_runtime/unified_profiles_r126_v1/process.py"
 need(pin(read(supervisor))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original process supervisor")
 spec=importlib.util.spec_from_file_location("portable_double_original_process",supervisor)
 process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
 logs=O/"control";logs.mkdir();argv=[sys.executable,"-I","-S","-B",str(P/"compose.py"),"--parent-work",str(PARENT),"--output",str(O/"source")]
 save(logs/"request.json",dict(argv=argv,cwd=str(R),timeout_seconds=5400))
 terminal=process.execute(argv,logs,5400,cwd=R,mirror_stderr=True);save(logs/"terminal.json",terminal)
 for channel in ("stdout","stderr"):
  need(pin(read(logs/("runner."+channel)))==dict(bytes=terminal[channel+"_bytes"],sha256=terminal[channel+"_sha256"]),"whole original source process stream")
 need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"actual complete source phase")
 top_raw=read(O/"source/source-admission.json");top=json.loads(top_raw)
 need(top["status"]=="PASS_COMPLETE_CHECKOUT_SOURCE" and top["source"]==dict(bytes=11117974,sha256="efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890") and top["all_inputs_unchanged"],"complete actual portable double source")
 need(all(pin(read(path))==wanted for path,wanted in installed.items()),"all installed source bytes unchanged")
 result.update(status="PASS_COMPLETE_PORTABLE_DOUBLE3395_SOURCE",source=top["source"],source_inputs=top["source_inputs"],complete_top=pin(top_raw),complete_inner=pin(read(O/"source/source/source-admission.json")),actual_terminal=terminal,all_installed_inputs_unchanged=True)
except BaseException:
 result["error"]=traceback.format_exc();raise
finally:
 result["elapsed_seconds"]=time.monotonic()-started;save(O/"report.json",result)
print(json.dumps({k:result[k] for k in ("status","source","source_inputs","complete_top","complete_inner","elapsed_seconds")}),flush=True)
