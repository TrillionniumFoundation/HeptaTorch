import hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
D=Path("/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v2")
PACKET=Path("/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v1.inputs.json")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary whole input")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input");return b
def unique(items):
 out={}
 for k,v in items:need(k not in out,"unique complete JSON keys");out[k]=v
 return out
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
def dump(p,v):save(p,(json.dumps(v,sort_keys=True,indent=2)+"\n").encode())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real isolated bootstrap")
raw=read(PACKET);need(pin(raw)=={"bytes":2461610,"sha256":"438f62cdb5eac219fa8ce025a0f17e2df4fd2f68e0e9a276bd7a84bfb5fa56a6"},"whole frozen producer packet")
payload=json.loads(raw,object_pairs_hook=unique)
need(payload["schema"]=="heptatorch.unified3131.saved-sgd.frozen-producer-transfer.v1" and len(payload["files"])==165,"exact entire producer population")
controller=payload["controller"]["content"].encode()
need(pin(controller)=={"bytes":5925,"sha256":"e1153ec4c7f9106a5c5a0d686371e1894ef1c80c5dee051bad47be246410032f"} and pin(controller)=={k:payload["controller"][k] for k in ("bytes","sha256")},"whole source/controller input")
original_controller=controller
controller_edits=[["ROOT=Path(\"/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v1/repository\")","ROOT=Path(\"/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v2/repository\")"],["OUT=Path(\"/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v1/paired-cold\")","OUT=Path(\"/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v2/paired-cold\")"]]
for before,after in controller_edits:
 need(controller.count(before.encode())==1 and after.encode() not in controller,"one complete controller path replacement")
 controller=controller.replace(before.encode(),after.encode(),1)
controller_inverse=controller
for before,after in reversed(controller_edits):controller_inverse=controller_inverse.replace(after.encode(),before.encode(),1)
need(controller_inverse==original_controller and pin(controller)=={"bytes":5925,"sha256":"53ebd0c183d97fdacc8689c9455c2dede8c215123db9dd0cba09a49899aedccd"},"whole original controller inverse")
D.mkdir(exist_ok=False);R=D/"repository"
dump(D/"controller-path-inverse.json",dict(original=pin(original_controller),derived=pin(controller),edits=controller_edits,complete_inverse=True))
seen=set();files={}
for f in payload["files"]:
 rel=Path(f["path"]);need(not rel.is_absolute() and ".." not in rel.parts and str(rel) not in seen,"unique bounded complete input path")
 seen.add(str(rel));body=f["content"].encode();need(pin(body)=={k:f[k] for k in ("bytes","sha256")},"whole producer file bytes")
 save(R/rel,body);files[str(rel)]=pin(body)
mode_indices={}
restored_modes={}
for index_relative in (
 "tools/current_runtime/f64_sgd3118_v1/source/source-index.json",
 "tools/current_runtime/f64_sgd3118_nan_v2/source/source-index.json"):
 index_path=R/index_relative;index_raw=read(index_path)
 need(pin(index_raw)==files[index_relative],"whole original source/mode index")
 index=json.loads(index_raw,object_pairs_hook=unique)
 need(index["schema"]=="heptatorch.complete-small-source-index.v1" and len(index["files"])==4,"exact complete original mode index")
 mode_indices[index_relative]=pin(index_raw);local=set()
 for row in index["files"]:
  part=Path(row["path"]);need(not part.is_absolute() and ".." not in part.parts and str(part) not in local,"unique bounded indexed source path")
  local.add(str(part));relative=str(Path(index_relative).parent/part);p=R/relative
  need(relative in files and pin(read(p))=={k:row[k] for k in ("bytes","sha256")}==files[relative],"whole mode-indexed source bytes")
  mode=row["physical_mode"];need(type(mode) is int and mode==0o644,"exact original ordinary source mode")
  p.chmod(mode)
  st=p.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and (st.st_mode&0o777)==mode,"actual original physical source mode")
  restored_modes[relative]=dict(mode=mode,**pin(read(p)))
 need({str(p.relative_to(index_path.parent)) for p in index_path.parent.rglob("*") if p.is_file()}==local|{"source-index.json"},"all and only original indexed files")
need(len(restored_modes)==8,"all eight complete original indexed source modes")
dump(D/"source-mode-admission.json",dict(schema="heptatorch.unified3131.original-source-modes.v1",status="PASS_ALL_EIGHT_ORIGINAL_SOURCE_BYTES_AND_MODES",indices=mode_indices,files=restored_modes,original_mode_guards_unchanged=True))
sources=Path("/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources")
expected={
 "3125.hepta":dict(bytes=10237090,sha256="16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"),
 "3118.hepta":dict(bytes=10198862,sha256="2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d"),
 "3061.hepta":dict(bytes=10020515,sha256="c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393"),
 "2812.hepta":dict(bytes=9219023,sha256="768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b"),
 "3112.hepta":dict(bytes=10173445,sha256="2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17")}
for name,want in expected.items():need(pin(read(sources/name))==want,"every full existing source parent")
entry=R/"tools/current_runtime/unified3131_saved_sgd_v1"
for name in ("compose.py","build.py","paired-build-derived.py"):compile(read(entry/name),str(entry/name),"exec")
compile(controller,str(D/"controller.py"),"exec")
save(D/"controller.py",controller)
argv=[sys.executable,"-I","-S","-B",str(entry/"build.py"),"--project",str(R),"--parent",str(sources/"3125.hepta"),"--help"]
started=time.monotonic()
p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=R,timeout=30,check=False)
save(D/"build-help.stdout",p.stdout);save(D/"build-help.stderr",p.stderr)
help_record=dict(argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-started,native_executed=False,Torch_executed=False)
dump(D/"build-help-process.json",help_record)
need(p.returncode==0 and not p.stderr and b"--chain-parent" in p.stdout and b"--saved-donor" in p.stdout and b"--base3112" in p.stdout,"actual whole original inverse and new CLI help")
need(all((R/k).stat().st_nlink==1 and ((R/k).stat().st_mode&0o777)==v["mode"] and pin(read(R/k))=={q:v[q] for q in ("bytes","sha256")} for k,v in restored_modes.items()),"all original indexed bytes and physical modes unchanged after help")
need(read(PACKET)==raw and all(pin(read(R/k))==v for k,v in files.items()),"whole packet and every source file unchanged")
for name,want in expected.items():need(pin(read(sources/name))==want,"every complete parent unchanged")
report=dict(schema="heptatorch.unified3131.saved-sgd.H-input-admission.v1",status="PASS_COMPLETE_FROZEN_INPUTS_AND_ACTUAL_BUILD_HELP_ONLY",packet=pin(raw),files=files,complete_frozen_sources=len(files),parents=expected,controller=pin(controller),actual_build_help=help_record,original_source_mode_admission=restored_modes,native_executed=False,Torch_executed=False,numerical_qualification_claimed=False)
dump(D/"input-admission.json",report)
print(json.dumps(dict(input_admission=report["status"],frozen_source_files=len(files),actual_build_help=help_record)),flush=True)
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(D/"controller.py")])
