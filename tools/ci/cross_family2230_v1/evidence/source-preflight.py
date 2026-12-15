"""Materialize and source-check CI helpers without claiming native or CI execution."""
import ast,hashlib,importlib.util,json,stat,sys,types
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-cross2230-ci-authoring-v2");ROOT.mkdir(exist_ok=False)
REPO=ROOT/"repository";REPO.mkdir()
files=json.load(sys.stdin)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):b=p.read_bytes();return dict(bytes=len(b),sha256=sha(b))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
for name,text in files.items():
 p=REPO/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
 if p.suffix==".py":ast.parse(p.read_bytes(),filename=name)
here=REPO/"tools/ci/cross_family2230_v1"
build=load(here/"build.py","ci_mixed2230_preflight_builder")
source=Path("/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3/source")
cold=Path("/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3/cold-a")
old=json.loads((cold/"report.json").read_bytes())
invs=[Path(n)for n,row in old["inputs"].items()if row["sha256"]==build.OLD_INVENTORY];assert len(invs)==1
_,derived,namespace,proof=build.derive(source,invs[0]);ast.parse(derived)
config=load(here/"configure.py","ci_mixed2230_preflight_config")
gate=ROOT/"source-preflight/gate";gate.mkdir(parents=True);copied={}
original=Path("/home/qian-qi/heptatorch-1b03-cross217220-gate88-src-v4/tests/cross_family_views_v3")
for p in sorted(original.rglob("*")):
 assert not p.is_symlink()
 if p.is_dir():continue
 rel=p.relative_to(original);dest=gate/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes());dest.chmod(stat.S_IMODE(p.stat().st_mode));copied[rel.as_posix()]=pin(p)
for n,w in config.PINS.items():assert pin(gate/n)["sha256"]==w
prefix=Path("/data/heptatorch-1b03-original35/private-v2")
manifest=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json");raw=manifest.read_bytes();count=len(json.loads(raw))+1
prior=Path("/data/heptatorch-1b03-owned-sgd2191-v1/source")
context=dict(original_source_commit="da191c69699db2c4160474cdc623c57910b630bf",
 actual_parent_inventory=pin(invs[0]),build_adapter=proof,private_files=count)
dump(gate/"ci-context.json",context)
args=types.SimpleNamespace(reference_output=ROOT/"source-preflight/fresh-reference-not-executed",evidence=ROOT/"source-preflight")
adapters=config.adapt_gate(source,prior,prefix,manifest,raw,count,count-12567-1,gate,args,context,copied)
sys.path.insert(0,str(gate))
import build_binding,execution_support,execution_adapter
path,reader,reader_proof=build_binding.derive();ast.parse(reader)
assert reader_proof["declared_changes"]==9
producer=execution_support.producer_inventory()
assert set(producer)==set(execution_support.PRODUCERS)and len(producer)==33
for role in("run","qualify","read_record"):
 body,pr=execution_adapter.derive(role);ast.parse(body);assert pr["whole_source_inverse"]
for p in gate.rglob("*.py"):ast.parse(p.read_bytes(),filename=str(p))
assert all((REPO/n).read_text()==text for n,text in files.items())
result=dict(status="PASS_COMPLETE_CI_SOURCE_DERIVATIONS_ONLY",files={n:pin(REPO/n)for n in files},
 builder_derivation=proof,gate_adapters=adapters["adapters"],derived_build_reader=reader_proof,
 complete_staged_producers=len(producer),producer_files=producer,
 original_numerical_Owner_and_lifecycle_sources_unchanged=True,
 native_runtime_executed=False,Torch_executed=False,independent_CI_executed=False)
dump(ROOT/"report.json",result);(ROOT/"validate.py").write_text(sys.argv[1])
print(json.dumps(dict(status=result["status"],files=len(files),producer_files=len(producer),builder_derived_sha256=proof["derived_sha256"],report=pin(ROOT/"report.json")),sort_keys=True))
