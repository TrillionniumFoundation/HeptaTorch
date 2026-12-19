"""Start only the frozen independent reference admission under original resources."""
import ast,gzip,hashlib,json,os,pathlib,stat,sys
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,mode=0o644):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==mode,"complete ordinary input and actual mode")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole stable input");return b
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    p.chmod(0o644);need(read(p)==b,"whole create-only controller input")
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated flags")
compressed=read(pathlib.Path('/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/generation3-reference-admission-payload-v1.json.gz'),mode=0o600);need(pin(compressed)=={'bytes': 18676, 'sha256': '937da5f590dd7cdc692ddb6c0d550c274f69e08aa678dd33751b13e1e79d72b1'},"whole create-only frozen controller payload");raw=gzip.decompress(compressed);need(pin(raw)=={'bytes': 101529, 'sha256': '3ba2c4e7e6b7d146abf75f5f81490f6373994e7a9efeca823fc87a1d94729d19'},"whole exact controller payload");v=json.loads(raw)
root=pathlib.Path(v["root"]);need(root.is_absolute() and ".." not in root.parts and not root.exists(),"fresh distinct admission output");root.mkdir(parents=True)
write(root/"exact-stage-input.json",raw)
source=pathlib.Path(v["source"]);proof=read(pathlib.Path(v["source_proof_path"]),mode=0o600)
need(pin(proof)==v["source_proof"] and json.loads(proof)["status"]=="PASS_COMPLETE_ORIGINAL_ELEVEN_GENERATION3_REFERENCE_SOURCE_ONLY","entire actual completed88-source gate")
lock=read(source/"source-lock.json");need(pin(lock)==v["source_lock"],"complete current source lock")
for name,want in json.loads(lock)["files"].items():need(pin(read(source/name))==want,"every full actual source and0644 mode")
wrapper=root/"wrapper"
for name,text in v["wrapper_files"].items():
    p=pathlib.Path(name);need(p.name==name and type(text) is str,"flat frozen controller source")
    write(wrapper/p,text.encode())
    if name.endswith(".py"):ast.parse(text,filename=name)
inverse=json.loads(read(wrapper/"reference-wrapper-inverse.json"));basis=read(wrapper/"run_pure.py");derived=read(wrapper/"basis-generation2-run_reference.py")
need(pin(basis)==inverse["original"] and pin(derived)==inverse["derived"] and len(inverse["edits"])==9,"entire original resource wrapper and complete successor")
text=basis.decode()
for e in inverse["edits"]:
    need(text.count(e["before"])==e["count"]==1,"full unique wrapper edit");text=text.replace(e["before"],e["after"])
need(text.encode()==derived,"whole forward resource wrapper")
for e in reversed(inverse["edits"]):
    need(text.count(e["after"])==e["count"],"full unique wrapper inverse");text=text.replace(e["after"],e["before"])
need(text.encode()==basis,"every original resource wrapper byte preserved")

for name,before_name,after_name in (("generation3-runner-inverse.json","basis-generation2-runner.py","runner.py"),("generation3-run_reference-inverse.json","basis-generation2-run_reference.py","run_reference.py")):
    original_new=read(wrapper/before_name);derived_new=read(wrapper/after_name);row=json.loads(read(wrapper/name))
    need(pin(original_new)==row["original"] and pin(derived_new)==row["derived"] and row["whole_original_inverse"] and len(row["edits"])==2,"all exact original worker/resource changes")
    current=original_new.decode()
    for e in row["edits"]:
        need(e["count"]==1 and current.count(e["before"])==1,"one whole forward worker/resource edit");current=current.replace(e["before"],e["after"])
    need(current.encode()==derived_new,"complete new worker/resource source")
    for e in reversed(row["edits"]):
        need(current.count(e["after"])==1,"one whole reverse worker/resource edit");current=current.replace(e["after"],e["before"])
    need(current.encode()==original_new,"every original worker/resource source byte recovered")
config=encode(v["configuration"]);write(root/"config.json",config)
argv=[sys.executable,"-I","-S","-B",str(wrapper/"run_reference.py"),"--build-output",v["configuration"]["build_output"],"--supervisor",str(wrapper/"current_runtime_process.py"),"--repository",v["repository"],"--output",str(root/"observed"),"--source",str(source),"--config",str(root/"config.json"),"--config-sha256",pin(config)["sha256"],"--manifest-sha256",v["source_lock"]["sha256"]]
write(root/"exact-wrapper-argv.json",encode(dict(argv=argv,timeout_seconds=3600,durable_timeout_seconds=3900)))
os.execv(sys.executable,argv)
