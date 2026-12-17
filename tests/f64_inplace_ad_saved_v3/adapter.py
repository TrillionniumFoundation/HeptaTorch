"""Binding-only successor for all original105 cases and the complete v2 empty-Owner fix."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=HERE.parent/"f64_inplace_ad_saved_v1"
PREVIOUS=HERE.parent/"f64_inplace_ad_saved_v2"
OWN=("adapter.py","run.py","gate_stage.py","source-lock.json","check.py")
_INSTALLED=None


def need(ok,message):
 if not ok:raise ValueError(message)


def identity(path):
 raw=Path(path).read_bytes()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path)
 value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value


def apply(raw,edits):
 text=raw.decode()
 for a,b,n in edits:
  need(text.count(a)==n and b not in text,"whole binding forward cardinality")
  text=text.replace(a,b)
 inverse=text
 for a,b,n in reversed(edits):
  need(inverse.count(b)==n,"whole binding inverse cardinality")
  inverse=inverse.replace(b,a)
 need(inverse.encode()==raw,"every original binding byte restored")
 return text,dict(original_bytes=len(raw),original_sha256=hashlib.sha256(raw).hexdigest(),
  effective_bytes=len(text.encode()),effective_sha256=hashlib.sha256(text.encode()).hexdigest(),
  whole_original_source_inverse=True,edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits])


def install():
 global _INSTALLED
 if _INSTALLED is not None:return _INSTALLED
 lock=json.loads((HERE/"source-lock.json").read_bytes())
 need(lock["schema"]=="heptatorch.f64-saved105.fix-binding-lock.v1","explicit correction-bound successor")
 for path,pin in lock["complete_original_sources"].items():
  need(identity(ROOT/path)==pin,"all complete original105/v2 producers unchanged")
 raw=(BASE/"binding.py").read_bytes()
 edits=[
  ('SOURCE="a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd"',
   'SOURCE="768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b"',1),
  ('SHARED=ROOT/"tests/common2805_native_v1"','SHARED=ROOT/"tests/common2812_native_v1"',1),
  ('for name,pin in lock["shared_sources"].items():need(identity(SHARED/name)==pin,"fixed shared full thirteen-build reader")',
   'for name,pin in lock["shared_sources"].items():need(identity(ROOT/"tests/common2805_native_v1"/name)==pin,"fixed shared full thirteen-build reader")',1),
  (' return load(SHARED/"binding.py","f64_saved_full_thirteen_actual_builds")',
   ' for name,pin in _FIX_SHARED_PINS.items():need(identity(SHARED/name)==pin,"fixed complete fourteen-build successor")\n return load(SHARED/"binding.py","f64_saved_full_fourteen_actual_builds")',1),
  ('value["total_actual_cold_builds"]==13','value["total_actual_cold_builds"]==14',1),
  ('"complete actual F64 thirteen cold layers"','"complete actual F64 fourteen cold layers"',1)]
 text,proof=apply(raw,edits)
 need("binding" not in sys.modules,"fresh process uses the explicitly derived binding")
 binding=types.ModuleType("binding");binding.__file__=str(BASE/"binding.py")
 binding.__dict__["_FIX_SHARED_PINS"]=lock["complete_shared_sources"]
 exec(compile(text,str(BASE/"binding.py")+":exact-fix14-candidate","exec",dont_inherit=True,optimize=0),binding.__dict__)
 sys.modules["binding"]=binding
 previous=module(PREVIOUS/"adapter.py","f64_saved_fix_original_empty_owner_adapter")
 installed=previous.install()
 need(installed.binding is binding and installed.derivation["whole_original_source_inverse"],
      "entire original v2 empty-Owner implementation installed without another observer change")
 original_paths=binding.source_paths
 def source_paths():
  return sorted(set(original_paths())|{HERE/name for name in OWN})
 binding.source_paths=source_paths
 installed.binding_derivation=proof
 installed.complete_original_v2_adapter=identity(PREVIOUS/"adapter.py")
 installed.original_model_file_unchanged=(BASE/"model.py").read_bytes()==installed.original_model
 need(installed.original_model_file_unchanged,"complete original model remains frozen")
 _INSTALLED=installed
 return _INSTALLED


def native():
 install()
 return module(BASE/"run.py","f64_saved_fix_entire_original105_driver")


def stage():
 install()
 raw=(BASE/"gate_stage.py").read_bytes()
 text,proof=apply(raw,[('str(HERE/"run.py")','str(_FIX_HERE/"run.py")',1)])
 value=types.ModuleType("f64_saved_fix_entire_original_resource")
 value.__file__=str(BASE/"gate_stage.py")
 value.__dict__["_FIX_HERE"]=HERE
 exec(compile(text,str(BASE/"gate_stage.py")+":sole-fix-binding-driver","exec",dont_inherit=True,optimize=0),value.__dict__)
 return value,proof
