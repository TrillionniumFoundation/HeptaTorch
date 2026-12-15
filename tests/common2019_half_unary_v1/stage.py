"""Stage complete original unary gates in an isolated current2019 source tree."""
import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
BASE=Path("/data/heptatorch-1b03-half-math-current2019-src-v1")
DEST=Path("/data/heptatorch-1b03-half-unary-current2019-src-v1")
BASE_SHA="ec1593f0daff11b15620c9cccb77971c116d630e3042ec3dec543e0aa314967c"
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary source "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source")
 need(expected is None or sha(raw)==expected,"complete SHA "+str(p));return raw
def pin(path):
 raw=read(path);return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode))
def write(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode);need(read(path)==raw,"whole staged file")
def dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
P=json.load(sys.stdin)
need(set(P)=={"schema","package","self_source"}and P["schema"]=="heptatorch.half-unary.current2019.stage-request.v1","exact source request")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated source proof")
fs=os.statvfs(DEST.parent);need(fs.f_bavail*fs.f_frsize>=10*(1<<30),"10GiB before fresh source stage")
need(not DEST.exists(),"fresh immutable source namespace");DEST.mkdir();repo=DEST/"repository"
write(DEST/"stage.py",P["self_source"].encode());dump(DEST/"stage-request.json",P)
before=read(BASE/"source-stage.json",BASE_SHA);base=json.loads(before)
need(base["source_files"]==len(base["files"])==554,"all554 exact frozen input sources")
need({str(p.relative_to(BASE/"repository"))for p in(BASE/"repository").rglob("*")if p.is_file()}==set(base["files"]),"entire input source census")
for name,row in base["files"].items():
 p=BASE/"repository"/name;need(pin(p)==row,"whole source "+name)
 need(name not in P["package"],"do not replace any frozen source")
 write(repo/name,read(p,row["sha256"]),row["mode"])
need(len(P["package"])==7,"seven explicit additional source files")
for name,row in P["package"].items():
 need(name.startswith("tests/common2019_half_unary_v1/"),"owned new namespace only")
 raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete new source")
 write(repo/name,raw)
for path in repo.rglob("*.py"):ast.parse(read(path),filename=str(path))
sys.path.insert(0,str(repo/"tests"))
derive=load(repo/"tests/common2019_half_unary_v1/derive.py","current2019_whole_unary_derivation")
derived={}
for family,count in(("half_neg",371),("wide_neg",405),("typed_relu",776)):
 raw,inverse=derive.derive(read(repo/"tests"/family/"run.py"),family)
 path=repo/"tests/common2019_half_unary_v1"/("run_"+family+".py")
 write(path,raw);dump(DEST/(family+"-inverse.json"),inverse)
 module=load(path,"prepared_current2019_"+family)
 need(module.ROOT==repo and len(module.CASES)==count,"entire original unary case population")
 need(callable(module.main)and callable(module.qualify),"original main and physical reader")
 actual_types={row["input"].get("cast",row["input"].get("dtype"))for row in module.CASES}
 need(actual_types==({2,4,5,6}if family=="typed_relu"else({5,6}if family=="half_neg"else{2,4})),
      "all main reference case dtypes match the actual unary source routes")
 derived[family]=dict(path=str(path.relative_to(repo)),original=pin(repo/"tests"/family/"run.py"),
  adapted=pin(path),inverse=pin(DEST/(family+"-inverse.json")),cases=count,case_sha256=module.CASE_SHA256,
  main_unary_dtypes=sorted(actual_types))
coordinator=repo/"tests/common2019_half_unary_v1/original_coordinator.py"
tree=ast.parse(read(coordinator,"ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618"))
budgets=[ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)and
 any(isinstance(t,ast.Name)and t.id=="SUITE_TIMEOUT_SECONDS"for t in n.targets)]
need(len(budgets)==1 and all(budgets[0][name]==1200 for name in derived),"all three complete original native budgets")
context=read(repo/"tests/common2019_half_unary_v1/reference_context.py")
marker=b"\nclass TypedReluReference:\n"
need(context.count(marker)==1 and sha(context.split(marker,1)[0])=="73b1d83b76232ce72d197fdab3c4d8b6dfa7f6d5504c567a09c201e4cb5b8136",
 "complete original explicit reference context retained with one new physical-reader proxy")
proof=load(repo/"tests/common2019_half_unary_v1/source_binding.py","current2019_complete_unary_source_proof")
baseline,relation=proof.restore(read(BUILD/"runtime.hepta",SOURCE),read)
need(baseline==read(repo/"tools/current_runtime/source/runtime.hepta",proof.BASELINE),"whole historical inverse input only")
dump(DEST/"source-relation.json",relation)
for name,row in base["files"].items():need(pin(BASE/"repository"/name)==row,"original frozen input remains unchanged")
need(read(BASE/"source-stage.json")==before and "torch"not in sys.modules,"no original stage mutation or Torch execution")
files={str(p.relative_to(repo)):pin(p)for p in sorted(repo.rglob("*"))if p.is_file()}
need(len(files)==564,"all554 original plus7 source plus3 complete derived readers")
result=dict(schema="heptatorch.half-unary.current2019.source-stage.v1",
 status="PREPARED_ORIGINAL371_405_776_CURRENT2019_NOT_RUN",repository=str(repo),
 files=files,source_files=len(files),original_source_files=554,base_stage=pin(BASE/"source-stage.json"),
 derived=derived,source_relation=pin(DEST/"source-relation.json"),actual_source_sha256=SOURCE,
 original_main_qualify_Observer_and_every_check_require_AST_exact=True,
 complete_original_source_inverses_exact=True,original_native_budgets={name:1200 for name in derived},
 same_complete4066_original_reference=True,reference_ROOT_argv_PID_not_rewritten=True,
 native_executed=False,Torch_executed=False,runtime_qualified=False)
dump(DEST/"source-stage.json",result)
print(json.dumps(dict(status=result["status"],source_files=len(files),stage=pin(DEST/"source-stage.json"),
 derived=derived,source_relation=result["source_relation"]),sort_keys=True),flush=True)
