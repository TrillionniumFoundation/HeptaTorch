"""Run an unchanged finite test with a new full installed-Torch observation."""
import argparse,contextlib,fcntl,hashlib,importlib.metadata,io,json,os,stat,sys,traceback
from pathlib import Path
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def js(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def phys(st):return{k:str(getattr(st,k))for k in P}
def read(path,expected=None):
 path=Path(path);need(path.is_absolute()and not any(p.is_symlink()for p in(path,*path.parents)),"absolute input without symlinks")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as stream:
  st=os.fstat(stream.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"regular single-link input");before=phys(st);raw=stream.read();need(phys(os.fstat(stream.fileno()))==before,"open input identity changed")
 need(phys(path.lstat())==before,"input path changed")
 row={"path":str(path),**pin(raw),"physical":before}
 if expected is not None:
  need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"exact whole input "+str(path))
  if"physical"in expected:need(before==expected["physical"],"exact input physical identity "+str(path))
 return raw,row
def put(path,raw):
 path=Path(path);need(path.is_absolute()and not any(p.is_symlink()for p in(path,*path.parents)),"new output without symlinks");path.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb")as stream:need(stream.write(raw)==len(raw),"full write");stream.flush();os.fsync(stream.fileno())
 actual,row=read(path);need(actual==raw,"complete output readback");return row
def main():
 need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and not sys.flags.no_site,"use fixed Python -I -B with site")
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--request",type=Path,required=True);parser.add_argument("--request-sha256",required=True);a=parser.parse_args()
 raw,request_pin=read(a.request);need(request_pin["sha256"]==a.request_sha256,"external request pin")
 q=json.loads(raw);O=Path(q["guard_output"]);need(not O.exists(),"fresh guard output");O.mkdir(mode=0o700,parents=True)
 watch={request_pin["path"]:request_pin}
 for row in q["inputs"]:
  _,now=read(row["path"],row);watch[now["path"]]=now
 lock_path=Path("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock")
 need(not lock_path.is_symlink(),"finite oracle lock not symlink")
 lock_fd=os.open(lock_path,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600);need(stat.S_ISREG(os.fstat(lock_fd).st_mode),"finite oracle lock regular")
 fcntl.flock(lock_fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 installed={};outcome={"status":"NOT_STARTED"};report=None
 try:
  prefix=Path("/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1")
  manifest_row={"bytes":3162732,"sha256":"e4bc12aebab86923dc4226cce46e22101e52fbb86133271e17f6312ab6ac2fd9"}
  raw,manifest_pin=read(prefix/"complete-official-installed-members.json",manifest_row);watch[manifest_pin["path"]]=manifest_pin
  original=json.loads(raw);members=original["installed_members"];need(len(members)==original["installed_count"]==12567 and original["installed_bytes"]==751277549,"complete fixed installed census")
  site=prefix/"oracle/lib/python3.12/site-packages"
  for name,expected in sorted(members.items()):
   rel=Path(name);need(not rel.is_absolute()and ".."not in rel.parts and rel.as_posix()==name,"canonical installed member")
   _,now=read(site/name,expected);need(stat.S_IMODE(int(now["physical"]["st_mode"]))==expected["mode"],"fixed installed mode");installed[name]=now
  need(sum(row["bytes"]for row in installed.values())==751277549,"full installed byte extent")
  before=put(O/"installed-before.json",js(installed))
  _,exe=read(Path(sys.executable).resolve());watch[exe["path"]]=exe
  for key in("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):os.environ[key]="1"
  os.environ["ATEN_CPU_CAPABILITY"]="avx2"
  captured_out,captured_err=io.StringIO(),io.StringIO()
  with contextlib.redirect_stdout(captured_out),contextlib.redirect_stderr(captured_err):
   import torch
  put(O/"torch-import.stdout",captured_out.getvalue().encode());put(O/"torch-import.stderr",captured_err.getvalue().encode())
  need(captured_out.getvalue()==captured_err.getvalue()=="","clean actual fixed Torch import")
  need(torch.__version__=="2.15.0+cpu"and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","actual fixed Torch version/git")
  need(Path(torch.__file__).resolve()==site/"torch/__init__.py"and torch.backends.cpu.get_cpu_capability()=="AVX2","actual fixed installation and AVX2")
  torch.manual_seed(1729);torch.backends.mkldnn.enabled=False;torch.use_deterministic_algorithms(True);need(torch.set_flush_denormal(False)is True,"explicit denormal-preserving mode")
  dist=Path(importlib.metadata.distribution("torch")._path).resolve();need(dist==site/"torch-2.15.0+cpu.dist-info","actual fixed distribution")
  for name in("METADATA","WHEEL","RECORD","direct_url.json","INSTALLER","REQUESTED"):
   raw,row=read(dist/name);watch[row["path"]]=row;put(O/"distribution"/name,raw)
  direct=json.loads(read(dist/"direct_url.json")[0])
  need(direct["url"]=="https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl"and direct["archive_info"]["hashes"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3","actual distribution wheel origin")
  process={"pid":str(os.getpid()),"cwd":str(Path.cwd()),"argv":list(sys.orig_argv),"sys_executable":sys.executable,"sys_prefix":sys.prefix,"sys_base_prefix":sys.base_prefix,"python_version":sys.version,"environment":{key:os.environ.get(key)for key in("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","ATEN_CPU_CAPABILITY")},"mkldnn_enabled":False,"flush_denormal":False,"deterministic_algorithms":True,"seed":1729,"thread_setter":"unchanged original script sets intra/inter-op to one","population_processes":1}
  put(O/"actual-process-before.json",js(process));put(O/"before.maps",Path("/proc/self/maps").read_bytes());put(O/"inputs-before.json",js(watch))
  entry_raw,entry_pin=read(q["entry"]["path"],q["entry"]);need(entry_pin["path"]in watch,"test included in fixed input closure")
  sys.argv=[q["entry"]["path"],*q["argv"]]
  try:
   exec(compile(entry_raw,q["entry"]["path"],"exec"),{"__name__":"__main__","__file__":q["entry"]["path"]})
   outcome={"status":"RETURNED","exit_code":0}
  except SystemExit as error:
   code=0 if error.code is None else error.code
   outcome={"status":"SYSTEM_EXIT","exit_code":code if type(code)is int else 1,"message":str(error.code)}
  except BaseException as error:
   outcome={"status":"EXCEPTION","exit_code":1,"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()}
  put(O/"original-entry-outcome.json",js(outcome))
  need(torch.get_num_threads()==torch.get_num_interop_threads()==1,"original script set actual single-thread execution")
  process.update(threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),cpu_capability=torch.backends.cpu.get_cpu_capability())
  put(O/"actual-process-after.json",js(process));put(O/"after.maps",Path("/proc/self/maps").read_bytes())
  installed_after={}
  for name,old in installed.items():
   _,now=read(site/name,old);need(now==old,"all installed bytes/nine fields unchanged");installed_after[name]=now
  after=put(O/"installed-after.json",js(installed_after));need(before["bytes"]==after["bytes"]and before["sha256"]==after["sha256"],"complete install snapshots equal")
  for path,old in watch.items():
   _,now=read(path,old);need(now==old,"all fixed inputs unchanged")
  put(O/"inputs-after.json",js(watch))
  report={"schema":"heptatorch.alpha-view-finite-original-test-Torch-guard.r40.v1","status":"PASS_COMPLETE_INSTALL_AND_ORIGINAL_TEST"if outcome["exit_code"]==0 else"FAIL_ORIGINAL_TEST_WITH_COMPLETE_INSTALL_GUARD","original_entry":q["entry"],"original_entry_outcome":outcome,"original_case_and_comparison_source_unchanged":True,"installed_members":12567,"installed_bytes":751277549,"installed_before":before,"installed_after":after,"actual_installed_full_bytes_modes_and_nine_fields_unchanged":True,"all_fixed_inputs_full_bytes_nine_fields_unchanged":True,"torch_version":torch.__version__,"torch_git":torch.version.git_version,"cpu_capability":torch.backends.cpu.get_cpu_capability(),"process":process,"installation_observation_is_new":True,"original_eleven_check_gate_executed":False,"original_pip_install_receipt_admitted":False,"official_wheel_archive_read_this_run":False,"production_oracle_qualified":False,"no_old_qualification_transferred":True,"all17_full_rewrite_gates":"HOLD"}
  rp=put(O/"report.json",js(report));print(json.dumps({"guard_status":report["status"],"guard_report":rp,"original_exit_code":outcome["exit_code"]},sort_keys=True),flush=True)
 except BaseException:
  put(O/"failure.json",js({"status":"FAIL","original_entry_outcome":outcome,"traceback":traceback.format_exc()}));raise
 finally:
  fcntl.flock(lock_fd,fcntl.LOCK_UN);os.close(lock_fd)
 return outcome["exit_code"]
if __name__=="__main__":raise SystemExit(main())
