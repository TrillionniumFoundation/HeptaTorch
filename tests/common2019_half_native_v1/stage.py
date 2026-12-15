"""Stage unchanged original packages plus explicitly derived current-image readers."""
import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
BASE=Path("/home/qian-qi/heptatorch-1b03-half-cohort-reference-src-v1")
DEST=Path("/data/heptatorch-1b03-half-math-current2019-src-v1")
BASE_SHA="855428061afb3d050baa1b958331010f3434770a2a084124934503cd363297da"
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary source "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable source")
 need(expected is None or sha(raw)==expected,"complete SHA "+str(p));return raw
def pin(path):
 raw=read(path);return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode))
def write(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode);need(read(path)==raw,"whole staged source")
def dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 sys.modules[name]=m;exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
P=json.load(sys.stdin)
need(set(P)=={"schema","package","self_source"} and P["schema"]=="heptatorch.half-math.current2019.stage-request.v1","exact source request")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated predicates")
fs=os.statvfs(DEST.parent);need(fs.f_bavail*fs.f_frsize>=20*(1<<30),"20GiB before fresh source stage")
need(not DEST.exists(),"fresh immutable source namespace");DEST.mkdir();repo=DEST/"repository"
write(DEST/"stage.py",P["self_source"].encode());dump(DEST/"stage-request.json",P)
before=read(BASE/"source-stage.json",BASE_SHA);base=json.loads(before)
need(base["source_files"]==len(base["files"])==542,"all542 exact original cohort sources")
need({str(p.relative_to(BASE/"repository"))for p in (BASE/"repository").rglob("*")if p.is_file()}==set(base["files"]),"complete original source census")
for name,row in base["files"].items():
 p=BASE/"repository"/name;need(pin(p)==row,"complete original source "+name)
 need(name not in P["package"],"do not overwrite any frozen source")
 write(repo/name,read(p,row["sha256"]),row["mode"])
for name,row in P["package"].items():
 need(name.startswith(("tests/common2019_half_native_v1/","tests/common2019_dtype_fixture_adapter_v1/")),"owned new namespace only")
 raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"entire added producer")
 write(repo/name,raw)
for path in repo.rglob("*.py"):ast.parse(read(path),filename=str(path))
sys.path.insert(0,str(repo/"tests"))
derive=load(repo/"tests/common2019_half_native_v1/derive.py","half_whole_producer_derivation")
derived={}
for family,count in (("half_mul",312),("half_addsub",1006),("half_div",1196)):
 original=read(repo/"tests"/family/"run.py")
 raw,inverse=derive.derive(original,family)
 path=repo/"tests/common2019_half_native_v1"/("run_"+family+".py")
 write(path,raw);dump(DEST/(family+"-inverse.json"),inverse)
 m=load(path,"prepared_actual2019_"+family)
 need(m.ROOT==repo and len(m.CASES)==count,"complete original case population")
 need(callable(m.main)and callable(m.qualify),"full original main and physical replay remain")
 derived[family]=dict(path=str(path.relative_to(repo)),original=pin(repo/"tests"/family/"run.py"),
                     adapted=pin(path),inverse=pin(DEST/(family+"-inverse.json")),cases=count,case_sha256=m.CASE_SHA256)
proof=load(repo/"tests/common2019_dtype_fixture_adapter_v1/source_binding.py","half_full_current_image_source_proof")
baseline,relation=proof.restore(read(BUILD/"runtime.hepta",SOURCE),read)
need(baseline==read(repo/"tools/current_runtime/source/runtime.hepta",proof.BASELINE),"whole historical inverse input only")
dump(DEST/"source-relation.json",relation)
for name,row in base["files"].items():need(pin(BASE/"repository"/name)==row,"original cohort source remains unchanged")
need(read(BASE/"source-stage.json")==before,"original reference-source stage unchanged")
need("torch"not in sys.modules,"source stage executes no Torch")
files={str(p.relative_to(repo)):pin(p)for p in sorted(repo.rglob("*"))if p.is_file()}
result=dict(schema="heptatorch.half-math.current2019.source-stage.v1",
 status="PREPARED_ORIGINAL312_1006_1196_CURRENT2019_NOT_RUN",repository=str(repo),
 files=files,source_files=len(files),original_source_files=542,base_stage=pin(BASE/"source-stage.json"),
 derived=derived,source_relation=pin(DEST/"source-relation.json"),
 reference_producer_root=str(BASE/"repository"),actual_source_sha256=SOURCE,
 original_main_qualify_Observer_AST_exact=True,all_original_check_require_calls_exact=True,
 whole_original_run_inverses_exact=True,original_case_reference_sources_unmodified=True,
 native_executed=False,Torch_executed=False,runtime_qualified=False)
dump(DEST/"source-stage.json",result)
print(json.dumps(dict(status=result["status"],source_files=len(files),stage=pin(DEST/"source-stage.json"),
 derived=derived,source_relation=result["source_relation"]),sort_keys=True),flush=True)
