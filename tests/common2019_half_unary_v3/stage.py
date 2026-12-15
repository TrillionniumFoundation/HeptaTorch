"""Freeze original sources and explicit unary control successors before execution."""
import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
BASE=Path("/data/heptatorch-1b03-half-unary-current2019-src-v1")
DEST=Path("/data/heptatorch-1b03-half-unary-current2019-src-v3")
BASE_SHA="69caafd6f7e73ec9d6dcd87430671b11b677104001604c64b1ad8e5d9df6007d"
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
REFERENCE=Path("/home/qian-qi/heptatorch-1b03-half-shared-reference-run-v1")
def need(ok,label):
    if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary source")
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source")
    need(expected is None or sha(raw)==expected,"full source SHA "+str(p));return raw
def pin(path):
    raw=read(path);return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode))
def write(path,raw,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(raw)
    path.chmod(mode);need(read(path)==raw,"exact whole staged file")
def dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
P=json.load(sys.stdin)
need(set(P)=={"schema","package","original_additions","self_source"}and P["schema"]=="heptatorch.unary22.explicit-stage.v3","exact stage request")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized stage")
fs=os.statvfs(DEST.parent);need(fs.f_bavail*fs.f_frsize>=10*(1<<30),"at least10GiB source headroom")
need(not DEST.exists(),"new immutable source namespace");DEST.mkdir();repo=DEST/"repository"
write(DEST/"stage.py",P["self_source"].encode());dump(DEST/"stage-request.json",P)
before=read(BASE/"source-stage.json",BASE_SHA);base=json.loads(before)
need(base["source_files"]==len(base["files"])==564,"complete fixed old source")
need({str(p.relative_to(BASE/"repository"))for p in(BASE/"repository").rglob("*")if p.is_file()}==set(base["files"]),"whole old source census")
for name,row in base["files"].items():
    need(pin(BASE/"repository"/name)==row and name not in P["package"]and name not in P["original_additions"],"no frozen source replaced")
    write(repo/name,read(BASE/"repository"/name,row["sha256"]),row["mode"])
need(set(P["original_additions"])=={"tools/current_runtime/typed_relu_observer_transition.py",
    "tools/current_runtime/typed_relu_observer_delta.json","tools/current_runtime/half_addsub_observer_transition.py"},"all three complete actually missing original observer dependencies")
for name,row in P["original_additions"].items():
    raw=row["text"].encode()
    need(row["ref"]=="3bc597535a2ae28accddfaa514e4490d0933196a"and len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole frozen original Git bytes")
    write(repo/name,raw)
need(len(P["package"])==11,"all eleven new adapter/reader files")
for name,row in P["package"].items():
    need(name.startswith("tests/common2019_half_unary_v3/"),"only new owned package")
    raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole new source")
    write(repo/name,raw)
for path in repo.rglob("*.py"):ast.parse(read(path),filename=str(path))
sys.path.insert(0,str(repo/"tests"))
derive=load(repo/"tests/common2019_half_unary_v3/derive.py","unary22_exact_full_deriver")
derived={}
for family,count in(("half_neg",371),("wide_neg",405),("typed_relu",776)):
    raw,inverse=derive.derive(read(repo/"tests"/family/"run.py"),family)
    path=repo/"tests/common2019_half_unary_v3"/("run_"+family+".py")
    write(path,raw);dump(DEST/(family+"-inverse.json"),inverse)
    m=load(path,"prepared_explicit_unary22_"+family)
    need(m.ROOT==repo and len(m.CASES)==count and callable(m.main)and callable(m.qualify),"complete original entry and population")
    derived[family]=dict(path=str(path.relative_to(repo)),original=pin(repo/"tests"/family/"run.py"),
        adapted=pin(path),inverse=pin(DEST/(family+"-inverse.json")),cases=count,case_sha256=m.CASE_SHA256)
coordinator=read(repo/"tests/common2019_half_unary_v1/original_coordinator.py","ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618")
budgets=[ast.literal_eval(n.value)for n in ast.parse(coordinator).body if isinstance(n,ast.Assign)and
    any(isinstance(t,ast.Name)and t.id=="SUITE_TIMEOUT_SECONDS"for t in n.targets)]
need(len(budgets)==1 and all(budgets[0][name]==1200 for name in derived),"all complete original native budgets1200")
old_context=read(repo/"tests/common2019_half_unary_v1/reference_context.py","b68bac6dc0ae28744ecc546788e31233b038f69d36115a2a649c08a7e1d91133")
new_context=read(repo/"tests/common2019_half_unary_v3/reference_context.py")
marker=b"\nclass TypedReluReference:\n"
need(old_context.count(marker)==new_context.count(marker)==1
    and old_context.split(marker,1)[0]==new_context.split(marker,1)[0],"only typed-ReLU dependency context differs")
dump(DEST/"reference-context-inverse.json",dict(original_sha256=sha(old_context),current_sha256=sha(new_context),
    unchanged_prefix_sha256=sha(old_context.split(marker,1)[0]),old_class=old_context.split(marker,1)[1].decode(),
    new_class=new_context.split(marker,1)[1].decode(),complete_inverse_exact=True))
proof=load(repo/"tests/common2019_half_unary_v3/source_binding.py","unary22_complete_current_source")
baseline,relation=proof.restore(read(BUILD/"runtime.hepta",SOURCE),read)
need(baseline==read(repo/"tools/current_runtime/source/runtime.hepta",
    "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"),"complete actual-to800 relation")
dump(DEST/"source-relation.json",relation)
from numeric_predicates.run import Inputs
import current_runtime_typed_relu_controls as original_controls
from common2019_half_unary_v3.reference_context import TypedReluReference
inputs=Inputs();controls=TypedReluReference(original_controls,repo).read_reference(
    repo,REFERENCE/"typed_relu/reference",REFERENCE/"typed_relu/reference-execution",inputs)
need(controls["report"]["cases"]==776 and len(controls["controls"])==4,
    "all original776 physical observation and original four ReLU successors")
inputs.recheck();dump(DEST/"typed-relu-original-reference-preflight.json",dict(
    report_sha256=controls["report_sha256"],admission=controls["admission"],original_inputs=inputs.records,
    original776_physical_reader_and_all_four_original_control_mappings_executed=True,
    current_original_observer_transition_inverse_complete=True,Torch_executed=False,native_executed=False))
for name,row in base["files"].items():need(pin(BASE/"repository"/name)==row,"all old sources unchanged")
need(read(BASE/"source-stage.json")==before and"torch"not in sys.modules,"no old source modification or Torch execution")
files={str(p.relative_to(repo)):pin(p)for p in sorted(repo.rglob("*"))if p.is_file()}
need(len(files)==581,"all564 old+3 restored+11 new+3 derived source files")
result=dict(schema="heptatorch.unary22.current2019.source-stage.v3",
    status="PREPARED_ORIGINAL371_405_776_WITH22_EXPLICIT_SUCCESSORS_NOT_RUN",repository=str(repo),
    files=files,source_files=581,base_stage=pin(BASE/"source-stage.json"),derived=derived,
    source_relation=pin(DEST/"source-relation.json"),
    original_reference_preflight=pin(DEST/"typed-relu-original-reference-preflight.json"),
    original_main_qualify_Observer_AST_exact=True,complete_original_source_inverses_exact=True,
    old_refusal_status7_retained_outside22_explicit_new_successor_positions=True,
    original_native_budgets={name:1200 for name in derived},same_complete4066_original_reference=True,
    additional_oracle_pairs_required=11,native_executed=False,Torch_executed=False,runtime_qualified=False)
dump(DEST/"source-stage.json",result)
print(json.dumps(dict(status=result["status"],source_files=581,stage=pin(DEST/"source-stage.json"),
    derived=derived,source_relation=result["source_relation"],original_reference_preflight=result["original_reference_preflight"]),sort_keys=True),flush=True)
