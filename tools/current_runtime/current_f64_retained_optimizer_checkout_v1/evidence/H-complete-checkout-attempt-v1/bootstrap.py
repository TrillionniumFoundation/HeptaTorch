import hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
D=Path("/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1")
R=D/"repository"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable entire input");return b,a
def relative(value):
 p=Path(value);need(not p.is_absolute() and ".." not in p.parts and str(p)==value,"canonical relative input");return p
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
def unique(items):
 out={}
 for k,v in items:need(k not in out,"unique JSON keys");out[k]=v
 return out
raw=sys.stdin.buffer.read((1<<20)+1)
need(pin(raw)=={"bytes":129125,"sha256":"a836990940dff7884e5c007da1cb944a2f29ca4dfa297d9c9ee6b4b5598c7d94"},"entire exact current3150 checkout packet")
packet=json.loads(raw,object_pairs_hook=unique)
need(packet["schema"]=="heptatorch.current3150.checkout-frozen-inputs.v1" and len(packet["original_groups"])==2 and len(packet["new_files"])==6,"complete original and new checkout source populations")
roots=[Path("/tmp/HeptaTorch-current-f64-sgd-nan3147-checkout-H-v1/repository"),Path("/tmp/HeptaTorch-current-f64-retained3150-paired-H-v1/repository")]
counts=[232,23]
D.mkdir(exist_ok=False);save(D/"input-packet.json",raw)
expected={};original={}
for group,root,count in zip(packet["original_groups"],roots,counts):
 need(Path(group["root"])==root and len(group["files"])==count,"explicit complete fixed source root")
 for row in group["files"]:
  part=relative(row["path"]);want={k:row[k] for k in ("bytes","sha256")};need(str(part) not in expected,"unique copied input")
  data,st=read(root/part);need(pin(data)==want,"whole original fixed input "+str(part))
  mode=stat.S_IMODE(st.st_mode);need(mode in (0o600,0o644),"ordinary original mode")
  save(R/part,data);(R/part).chmod(mode);expected[str(part)]=want;original[str(root/part)]=dict(mode=mode,**want)
for row in packet["new_files"]:
 part=relative(row["path"]);want={k:row[k] for k in ("bytes","sha256")};data=row["content"].encode()
 need(str(part) not in expected and pin(data)==want,"whole unique added source")
 save(R/part,data);expected[str(part)]=want
entry=R/"tools/current_runtime/current_f64_retained_optimizer_checkout_v1"
lock=json.loads(read(entry/"inputs-lock.json")[0],object_pairs_hook=unique)
need(len(lock["files"])==260 and len(expected)==261,"complete261 source census")
for name,want in lock["files"].items():need(pin(read(R/relative(name))[0])==want==expected[name],"whole checkout producer dependency")
for p in entry.glob("*.py"):compile(read(p)[0],str(p),"exec")
argv=[sys.executable,"-I","-S","-B",str(entry/"build.py"),"--help"]
t=time.monotonic();result=subprocess.run(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
save(D/"entry-help.stdout",result.stdout);save(D/"entry-help.stderr",result.stderr)
help_record=dict(argv=argv,exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr),stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-t)
save(D/"entry-help-process.json",(json.dumps(help_record,indent=2,sort_keys=True)+"\n").encode())
need(result.returncode==0 and not result.stderr and b"--source-only" in result.stdout,"actual complete entry inverse and source/native CLI")
for p,want in expected.items():need(pin(read(R/p)[0])==want,"all complete installed inputs unchanged")
for p,want in original.items():
 b,st=read(p);need(pin(b)=={k:want[k] for k in ("bytes","sha256")} and stat.S_IMODE(st.st_mode)==want["mode"],"all original physical sources unchanged")
compiler=Path("/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/parent2662/native/toolchain/stack-module-compiler")
linker=compiler.parent/"stack-linker-session"
need(pin(read(compiler)[0])==lock["compiler"] and pin(read(linker)[0])==lock["linker_image16"],"whole original native toolchain")
argv=[sys.executable,"-I","-S","-B",str(entry/"build.py"),"--compiler",str(compiler),"--linker-image16",str(linker),"--output",str(D/"checkout")]
record=dict(schema="heptatorch.current3150.checkout-H-input-admission.v1",status="PASS_COMPLETE261_INPUTS_AND_ACTUAL_ENTRY_HELP_ONLY",packet=pin(raw),files=expected,original=original,actual_help=help_record,actual_build_argv=argv,no_prebuilt_runtime_aggregate_copied=True,native_executed=False,Torch_executed=False)
save(D/"input-admission.json",(json.dumps(record,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=record["status"],files=len(expected),actual_help=help_record)),flush=True)
os.execv(sys.executable,argv)
