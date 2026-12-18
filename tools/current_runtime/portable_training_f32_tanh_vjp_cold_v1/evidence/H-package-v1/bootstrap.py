import ast,hashlib,json,os,stat,subprocess,sys
from pathlib import Path
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary complete input")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 return raw
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
os.umask(0o022);payload=json.load(sys.stdin)
root=Path("/tmp/HeptaTorch-portable-joint3395-checkout-H-v1/repository")
work=Path("/tmp/HeptaTorch-portable-fma-cold-package-H-v1");work.mkdir(exist_ok=False)
save(work/"request.json",payload)
for entry in payload["files"]:
 rel=Path(entry["path"]);need(not rel.is_absolute() and ".." not in rel.parts,"contained package path")
 raw=entry["content"].encode();need(pin(raw)==entry["identity"],"complete package input")
 path=root/rel;path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():need(read(path)==raw,"complete identical existing file")
 else:
  with path.open("xb") as f:f.write(raw)
  path.chmod(0o644)
 need(read(path)==raw,"complete installation reread")
 if path.suffix==".py":ast.parse(raw,filename=str(path))
package=root/"tools/current_runtime/portable_training_f32_tanh_vjp_cold_v1"
lock_raw=read(package/"inputs-lock.json");lock=json.loads(lock_raw)
for name,want in lock["files"].items():need(pin(read(package/name))==want,"whole cold package input")
inverse_results={}
for label,code_path,inverse_path,basis in (
 ("controller",package/"run.py",package/"controller-inverse.json",read(package/"basis-run-fma.py")),
 ("build",package/"build.py",package/"build-inverse.json",payload["original_build"].encode())):
 proof=json.loads(read(inverse_path));source=read(code_path)
 need(pin(source)==proof["derived"],"whole derived "+label)
 for change in reversed(proof["edits"]):
  at=change["offset"];before=change["before"].encode();after=change["after"].encode()
  need(source[at:at+len(after)]==after,"whole inverse position")
  source=source[:at]+before+source[at+len(after):]
 need(source==basis and pin(source)==proof["original"] and proof["whole_original_inverse"],"every original byte recovered "+label)
 inverse_results[label]=dict(whole_original_inverse=True,original=pin(source),derived=pin(read(code_path)),edits=len(proof["edits"]))
argv=[sys.executable,"-I","-S","-B",str(package/"build.py"),"--help"]
save(work/"help-request.json",dict(argv=argv,timeout_seconds=30,cwd=str(root)))
result=subprocess.run(argv,cwd=root,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
for name,raw in (("help.stdout",result.stdout),("help.stderr",result.stderr)):
 with (work/name).open("xb") as f:f.write(raw)
need(result.returncode==0 and result.stderr==b"" and all(x in result.stdout for x in (b"--source-work",b"--compiler",b"--linker",b"--output")),"actual complete native CLI help")
for name,want in lock["files"].items():need(pin(read(package/name))==want,"all package bytes unchanged")
report=dict(status="PASS_COMPLETE_NATIVE_PACKAGE_AST_INVERSES_AND_CLI",files=len(payload["files"]),input_lock=pin(lock_raw),inverse_results=inverse_results,help=dict(exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr)),native_built=False,native_application_executed=False,numerical_qualification_transferred=False)
save(work/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
