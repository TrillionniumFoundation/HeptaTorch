import hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
D=Path("/tmp/HeptaTorch-current-f64-retained3150-paired-H-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary whole source")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source");return b,a
def unique(items):
 out={}
 for k,v in items:need(k not in out,"unique JSON key");out[k]=v
 return out
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
def dump(p,v):save(p,(json.dumps(v,sort_keys=True,indent=2)+"\n").encode())
def rel(v):
 p=Path(v);need(not p.is_absolute() and ".." not in p.parts and str(p)==v,"bounded canonical relative source");return p
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real isolated bootstrap")
raw=sys.stdin.buffer.read((1<<20)+1)
need(pin(raw)=={"bytes":281112,"sha256":"31111710a8d96d38095e285606d77af381df9d2ef5b7aba80553c2442e9f3ba4"},"complete frozen build packet")
payload=json.loads(raw,object_pairs_hook=unique)
need(payload["schema"]=="heptatorch.current-f64-retained3150.frozen-complete-build-inputs.v1" and len(payload["original_files"])==220 and len(payload["new_files"])==23,"exact complete source populations")
source=Path(payload["source_repository"])
need(str(source)=="/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/repository","explicit actual original repository")
D.mkdir(exist_ok=False);R=D/"repository";save(D/"input-packet.json",raw)
expected={};original_modes={}
for row in payload["original_files"]:
 part=rel(row["path"]);need(str(part) not in expected,"unique original path")
 data,st=read(source/part);want={k:row[k] for k in ("bytes","sha256")}
 need(pin(data)==want,"whole original producer "+str(part))
 save(R/part,data);mode=stat.S_IMODE(st.st_mode);need(mode in (0o600,0o644),"original ordinary source mode")
 (R/part).chmod(mode);expected[str(part)]=want;original_modes[str(part)]=mode
for row in payload["new_files"]:
 part=rel(row["path"]);need(str(part) not in expected,"new bounded extension only")
 data=row["content"].encode();want={k:row[k] for k in ("bytes","sha256")};need(pin(data)==want,"whole new source")
 save(R/part,data);expected[str(part)]=want
entry=R/"tools/current_runtime/current_f64_retained_optimizer_v1"
proof_raw,_=read(entry/"build-wrapper-inverse.json");proof=json.loads(proof_raw,object_pairs_hook=unique)
basis,_=read(entry/proof["basis"]["path"]);derived,_=read(entry/proof["derived"]["path"])
need(pin(basis)=={k:proof["basis"][k] for k in ("bytes","sha256")} and pin(derived)=={k:proof["derived"][k] for k in ("bytes","sha256")},"whole original and derived launchers")
forward=basis.decode()
for e in proof["edits"]:
 need(forward.count(e["before"])==e["count"] and e["after"] not in forward,"exact complete wrapper edit")
 forward=forward.replace(e["before"],e["after"])
inverse=forward
for e in reversed(proof["edits"]):
 need(inverse.count(e["after"])==e["count"],"exact complete wrapper inverse")
 inverse=inverse.replace(e["after"],e["before"])
need(forward.encode()==derived and inverse.encode()==basis,"complete whole original3147 wrapper recovered")
modes={}
for index_relative in ("tools/current_runtime/f64_sgd3118_v1/source/source-index.json","tools/current_runtime/f64_sgd3118_nan_v2/source/source-index.json"):
 index_raw,_=read(R/index_relative);index=json.loads(index_raw,object_pairs_hook=unique)
 need(index["schema"]=="heptatorch.complete-small-source-index.v1" and len(index["files"])==4,"entire indexed original source mode contract")
 index_dir=Path(index_relative).parent;local=set()
 for row in index["files"]:
  p=index_dir/rel(row["path"]);need(str(p) not in modes,"unique indexed source")
  data,st=read(R/p);want={k:row[k] for k in ("bytes","sha256")}
  need(pin(data)==want==expected[str(p)] and stat.S_IMODE(st.st_mode)==row["physical_mode"]==0o644,"whole original source bytes and exact physical mode")
  modes[str(p)]=dict(mode=row["physical_mode"],**want);local.add(row["path"])
 need({str(p.relative_to(R/index_dir)) for p in (R/index_dir).rglob("*") if p.is_file()}==local|{"source-index.json"},"entire original mode-index directory")
controller=payload["controller"]["content"].encode()
need(pin(controller)=={k:payload["controller"][k] for k in ("bytes","sha256")}=={"bytes":6515,"sha256":"3c6ae09ba4939f2dca278c5f903bf710479cd373e98fdd0a17e87e89a4305160"},"whole frozen controller")
save(D/"controller.py",controller)
parents={
 "/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/paired-cold/build/composed/aggregate.hepta":dict(bytes=10297811,sha256="3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0"),
 "/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/composed/aggregate.hepta":dict(bytes=10296955,sha256="f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824"),
 "/tmp/HeptaTorch-current-f64-clone3143-paired-H-v1/paired-cold/build/composed/aggregate.hepta":dict(bytes=10291637,sha256="7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c"),
 "/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v2/paired-cold/build/composed/aggregate.hepta":dict(bytes=10248806,sha256="bb9456e4961112ca321fed5d5219b247c34116b58f87bdfcf44dac93eab82b9d"),
 "/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3125.hepta":dict(bytes=10237090,sha256="16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"),
 "/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3118.hepta":dict(bytes=10198862,sha256="2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d"),
 "/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3061.hepta":dict(bytes=10020515,sha256="c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393"),
 "/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/2812.hepta":dict(bytes=9219023,sha256="768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b"),
 "/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3112.hepta":dict(bytes=10173445,sha256="2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17")}
for path,want in parents.items():need(pin(read(path)[0])==want,"every whole source ancestor")
for p in entry.glob("*.py"):compile(read(p)[0],str(p),"exec")
compile(controller,str(D/"controller.py"),"exec")
argv=[sys.executable,"-I","-S","-B",str(entry/"build.py"),"--project",str(R),"--parent",next(iter(parents)),"--help"]
t=time.monotonic();run=subprocess.run(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
save(D/"build-help.stdout",run.stdout);save(D/"build-help.stderr",run.stderr)
help_record=dict(argv=argv,exit_code=run.returncode,stdout=pin(run.stdout),stderr=pin(run.stderr),stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-t)
dump(D/"build-help-process.json",help_record)
need(run.returncode==0 and not run.stderr and b"--parent3146" in run.stdout and b"--parent3143" in run.stdout and b"--parent3131" in run.stdout and b"--parent3125" in run.stdout and b"--chain-parent" in run.stdout,"actual original full builder inverse and complete new CLI")
for p,want in expected.items():need(pin(read(R/p)[0])==want,"all full installed source inputs unchanged")
for p,mode in original_modes.items():need(pin(read(source/p)[0])==expected[p] and stat.S_IMODE(read(source/p)[1].st_mode)==mode and stat.S_IMODE(read(R/p)[1].st_mode)==mode,"whole original inputs and modes unchanged")
for path,want in parents.items():need(pin(read(path)[0])==want,"all whole parents unchanged")
report=dict(schema="heptatorch.current-f64-retained3150.actual-input-admission.v1",status="PASS_COMPLETE_INPUTS_AND_ACTUAL_BUILD_HELP_ONLY",packet=pin(raw),files=expected,original_modes=original_modes,indexed_source_modes=modes,parents=parents,controller=pin(controller),actual_help=help_record,original_wrapper_whole_inverse=True,native_executed=False,Torch_executed=False,numerical_qualification_claimed=False)
dump(D/"input-admission.json",report)
print(json.dumps(dict(status=report["status"],files=len(expected),actual_help=help_record)),flush=True)
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(D/"controller.py")])
