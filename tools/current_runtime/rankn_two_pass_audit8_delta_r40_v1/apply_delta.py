import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path,PurePosixPath
if not __debug__ or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:raise RuntimeError("use python3 -I -S -B")
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def rel(x):
 p=PurePosixPath(x);need(x and not p.is_absolute()and str(p)==x and all(a not in("",".","..")for a in p.parts),"canonical path");return p
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"no symlink")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single link");b=f.read();z=os.fstat(f.fileno())
 st={k:str(getattr(z,k))for k in F};need(all(getattr(a,k)==getattr(z,k)for k in F)and len(b)==z.st_size,"stable")
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"exact bytes")
 need(str(p)not in watch or watch[str(p)]==(b,st),"stable identity");watch[str(p)]=(b,st);return b
a=argparse.ArgumentParser();a.add_argument("--base",required=True);a.add_argument("--output",required=True);a.add_argument("--contract-sha256",required=True);v=a.parse_args()
P=Path(__file__).absolute().parent;raw=read(P/"contract.json");need(pin(raw)["sha256"]==v.contract_sha256,"explicit contract pin");c=json.loads(raw);need(c["schema"]=="heptatorch.two-pass-view-audit.delta.r40.v1","schema");read(Path(__file__).absolute(),c["applier"])
base=Path(v.base);out=Path(v.output);need(base.is_absolute()and out.is_absolute()and not out.exists()and out.parent.is_dir()and not any(p.is_symlink()for p in(out,*out.parents)),"absolute absent output")
bp={x["path"]:x for x in c["base_files"]};tp={x["path"]:x for x in c["target_files"]};need(len(bp)==len(tp)==59 and set(bp)==set(tp),"same full membership")
need(sorted(str(p.relative_to(base))for p in base.rglob("*")if p.is_file())==sorted(bp),"exact base membership")
data={r:read(base/rel(r),e)for r,e in bp.items()};before=read(P/"patches/old/to_view_audit.hepta",c["body"]["before"]);after=read(P/"patches/new/to_view_audit.hepta",c["body"]["after"])
for r in c["body_paths"]:
 need(data[r].count(before)==1,"complete old function unique");data[r]=data[r].replace(before,after)
data["tools/current_runtime/source/manifest.json"]=read(P/"target-manifest.json",c["manifest"])
for r,b in data.items():need(pin(b)=={k:tp[r][k]for k in("bytes","sha256")},"exact target file "+r)
out.mkdir(mode=0o700)
for r,b in data.items():
 p=out/rel(r);p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);need(read(p)==b,"whole readback")
spec=importlib.util.spec_from_file_location("fixed_delta_builder",out/"tools/current_runtime/build.py");B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B);need(B.LIMITS==c["limits"],"same14limits")
m=json.loads(data["tools/current_runtime/source/manifest.json"]);S=out/"tools/current_runtime/source"
def bind(p,h):
 b=read(p);need(pin(b)["sha256"]==h,"manifest binding");return b
runtime,units,check=B.check_sources(m,S,bind);need(pin(js(check))==c["target_source_check"],"full target source DAG check")
for p,(b,st)in list(watch.items()):need(read(Path(p))==b,"all original inputs and outputs stable")
print(json.dumps({"status":"PASS_EXACT_59_FILE_DELTA_RECONSTRUCTION","files":len(data),"changed_functions":1,"runtime":pin(runtime),"units":len(units),"all_input_bytes_and_nine_fields_unchanged":True,"output":str(out)},sort_keys=True))
