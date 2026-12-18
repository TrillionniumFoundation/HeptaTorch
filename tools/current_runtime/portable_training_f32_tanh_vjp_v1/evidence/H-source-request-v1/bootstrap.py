import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary input")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 return raw
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
os.umask(0o022)
payload=json.load(sys.stdin)
root=Path("/tmp/HeptaTorch-portable-joint3395-checkout-H-v1/repository")
work=Path("/tmp/HeptaTorch-portable-f32-tanh-vjp-H-v1")
work.mkdir(exist_ok=False)
save(work/"installation-request.json",payload)
for entry in payload["files"]:
 rel=Path(entry["path"]);need(not rel.is_absolute() and ".." not in rel.parts,"contained package input")
 raw=entry["content"].encode();need(pin(raw)==entry["identity"],"complete package input")
 path=root/rel;path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():need(read(path)==raw,"existing complete identical input")
 else:
  with path.open("xb") as f:f.write(raw)
  path.chmod(0o644)
 need(read(path)==raw,"complete installed input reread")
 if path.suffix==".py":ast.parse(raw,filename=str(path))
package=root/"tools/current_runtime/portable_training_f32_tanh_vjp_v1"
lock_raw=read(package/"inputs-lock.json");lock=json.loads(lock_raw)
for name,wanted in lock["files"].items():need(pin(read(root/name))==wanted,"entire installed frozen input "+name)
save(work/"installation-report.json",dict(status="PASS_COMPLETE841_INPUTS_INSTALLED_AND_AST",source_inputs=len(lock["files"]),input_lock=pin(lock_raw),files={entry["path"]:entry["identity"] for entry in payload["files"]}))
policy=json.loads(read(package/"policy.json"))
supervisor_path=root/"tools/current_runtime/unified_profiles_r126_v1/process.py"
need(pin(read(supervisor_path))==policy["supervisor"],"original supervisor")
spec=importlib.util.spec_from_file_location("portable_fma_h_outer_process",supervisor_path)
process=importlib.util.module_from_spec(spec);sys.modules[spec.name]=process;spec.loader.exec_module(process)
logs=work/"process";logs.mkdir()
argv=[sys.executable,"-I","-S","-B",str(package/"compose.py"),"--output",str(work/"source")]
save(work/"source-request.json",dict(argv=argv,cwd=str(root),timeout_seconds=5400))
result=process.execute(argv,logs,5400,cwd=root,mirror_stderr=True)
save(work/"source-terminal.json",result)
for channel in ("stdout","stderr"):need(pin(read(logs/("runner."+channel)))==dict(bytes=result[channel+"_bytes"],sha256=result[channel+"_sha256"]),"complete outer stream")
print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(result["exit_code"] if result["exit_code"] is not None else 1)
