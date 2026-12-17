"""Fixed thirteen actual cold builds and all exact original observer sources for F64 Saved tests."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE="a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd"
SHARED=ROOT/"tests/common2805_native_v1"
OWN=("binding.py","model.py","engine.py","reader.py","run.py","gate-lock.json","cases.py","reference.py","collect_reference.py","inputs-lock.json","reference_stage.py","reference_preflight.py","gate_stage.py")
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name):
 raw=Path(path).read_bytes();spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(Path(path).read_bytes()==raw,"complete source import unchanged");return m
old_path=ROOT/"tests/f64_clone_autograd_smoke_v1/binding.py"
need(sha(old_path.read_bytes())=="b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b","whole original physical reader")
historical=load(old_path,"f64_saved_original_complete_reader")
identity,read,save,native_modules=historical.identity,historical.read,historical.save,historical.native_modules
def shared():
 lock=json.loads(read(HERE/"gate-lock.json"))
 for name,pin in lock["shared_sources"].items():need(identity(SHARED/name)==pin,"fixed shared full thirteen-build reader")
 return load(SHARED/"binding.py","f64_saved_full_thirteen_actual_builds")
def arguments(parser):return shared().arguments(parser)
_ARGS=None
_CONTEXT=None
def configure(args):
 global _ARGS,_CONTEXT
 need(args.candidate_kind=="f64","only the exact F64 candidate")
 _ARGS=args;_CONTEXT=shared().configure(args);return _CONTEXT
def context():
 need(_ARGS is not None,"complete actual arguments configured before capture");return _ARGS
def source_paths():
 args=context();s=shared();paths=set(s.source_paths(args))|set(historical.source_paths())
 lock=json.loads(read(HERE/"gate-lock.json"))
 for name,pin in lock["fixed_sources"].items():
  need(identity(ROOT/name)==pin,"complete original helper")
  paths.add(ROOT/name)
 paths.update(HERE/name for name in OWN)
 return sorted(paths)
def capture_map():
 args=context();mapping=dict(shared().capture_map(args));seen={str(v) for v in mapping.values()}
 for p in source_paths():
  if str(p) not in seen:
   need(p.is_relative_to(ROOT),"new producers use the declared actual D source root")
   name="saved-gate/"+str(p.relative_to(ROOT));need(name not in mapping,"no capture name collision")
   mapping[name]=p;seen.add(str(p))
 need(len(mapping)==len({str(v) for v in mapping.values()}),"whole one-to-one absolute source mapping")
 return dict(sorted(mapping.items()))
def bind(args):
 value=shared().bind(args)
 need(value["source_sha256"]==SOURCE and value["total_actual_cold_builds"]==13,"complete actual F64 thirteen cold layers")
 return value
