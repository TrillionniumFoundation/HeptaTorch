import hashlib,importlib.util,inspect,json,os,sys
from pathlib import Path
ROOT=Path("/data/heptatorch-native-retainedview2748-normal304-execution-v1")
SOURCE=ROOT/"source/tests/typed_retained_view2748_native_v1"
BASIS=ROOT/"source/tests/typed_clone_view2743_native_v3"
ORIGINAL=Path("/data/heptatorch-native2743-normal144-execution-v3/source/tests/typed_clone_view2743_native_v3")
REPO=Path("/data/heptatorch-native2743-normal144-execution-v2/repository")
SOURCE.mkdir(parents=True,exist_ok=False);BASIS.mkdir()
payload=json.loads(sys.stdin.read())
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest())
old=(ORIGINAL/"source-manifest.json").read_bytes()
need(hashlib.sha256(old).hexdigest()=="455c16f68ffd7c7e21b5dc236b0b38e20d6e2e54eb41e1e668ce08242fba0f7a","entire predecessor manifest")
basis_rows=json.loads(old)["files"]
need({p.name for p in ORIGINAL.iterdir() if p.is_file()}==set(basis_rows)|{"source-manifest.json"},"entire original basis file population")
for name,row in basis_rows.items():
 p=ORIGINAL/name;raw=p.read_bytes();need(pin(raw)==row and not p.is_symlink(),"full exact original source")
 (BASIS/name).write_bytes(raw);os.chmod(BASIS/name,p.stat().st_mode&0o777)
(BASIS/"source-manifest.json").write_bytes(old)
for name,body in payload.items():
 need(Path(name).name==name,"flat complete source package");raw=body.encode();(SOURCE/name).write_bytes(raw)
 if name.endswith(".py"):compile(raw,str(SOURCE/name),"exec")
manifest=(SOURCE/"source-manifest.json").read_bytes()
need(hashlib.sha256(manifest).hexdigest()=="571f20ed6f1f16d9e23721bb0ff9ddb012d3b5804cb5374e9c78a4c0d19e7c06","entire new39 source manifest")
need(set(payload)==set(json.loads(manifest)["files"])|{"source-manifest.json"},"entire new source census")
for name,row in json.loads(manifest)["files"].items():need(pin((SOURCE/name).read_bytes())==row,"every exact current source")
path=REPO/"tests/fixed_torch_ci_v2/basis-process.py";raw=path.read_bytes()
need(len(raw)==9586 and hashlib.sha256(raw).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","whole original supervisor")
spec=importlib.util.spec_from_file_location("retained2748_complete_original_process",path)
process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
command=["/usr/bin/python3","-I","-S","-B",str(SOURCE/"run.py"),
 "--repository",str(REPO),"--paired","/data/heptatorch-native-retainedview2748-paired-v1/paired",
 "--basis-restored","/data/heptatorch-root26f138-r33-native2743/normal4-basis-restored",
 "--actual","/data/heptatorch-native2743-normal144-execution-v2/reference48","--family","retained48",
 "--output",str(ROOT/"native48"),"--source-manifest-sha256","571f20ed6f1f16d9e23721bb0ff9ddb012d3b5804cb5374e9c78a4c0d19e7c06"]
directory=ROOT/"native48-launch";directory.mkdir()
kwargs=dict(cwd=ROOT,mirror_stderr=True)
inspect.signature(process.execute).bind(command,directory,8500,**kwargs)
(directory/"request-intent.json").write_text(json.dumps(dict(argv=command,cwd=str(ROOT),timeout_seconds=8500),sort_keys=True,indent=2)+"\n")
receipt=process.execute(command,directory,8500,**kwargs)
print(json.dumps(dict(event="EXACT2748_ORIGINAL48_NATIVE_AND_PURE_TERMINAL",receipt=receipt),sort_keys=True),flush=True)
raise SystemExit(0 if receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["forced_cleanup"] else 1)
