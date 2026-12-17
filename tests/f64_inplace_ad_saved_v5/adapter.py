"""Bind the entire actual105 observer-v4 to the new private seed candidate; no Model changes."""
import hashlib,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=HERE.parent/"f64_inplace_ad_saved_v1"
V3=HERE.parent/"f64_inplace_ad_saved_v3"
V4=HERE.parent/"f64_inplace_ad_saved_v4"
OWN=("adapter.py","run.py","gate_stage.py","source-lock.json","check.py")
_INSTALLED=None
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(path):
 raw=Path(path).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def install():
 global _INSTALLED
 if _INSTALLED is not None:return _INSTALLED
 lock=json.loads((HERE/"source-lock.json").read_bytes())
 need(lock["schema"]=="heptatorch.f64-saved105.private-seed-binding-lock.v1","one explicit seed-only bound successor")
 for path,pin in lock["complete_original_sources"].items():need(identity(ROOT/path)==pin,"all whole original105 producers unchanged")
 original3=module(V3/"adapter.py","f64_seed15_original_full_v3")
 raw3=(V3/"adapter.py").read_bytes()
 edits=[
  [
    "'SOURCE=\"768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b\"'",
    "'SOURCE=\"9fb8a2df88f89dfce2f9680566000244f44604379845782349176f0fa1ace9e4\"'",
    1
  ],
  [
    "'SHARED=ROOT/\"tests/common2812_native_v1\"'",
    "'SHARED=ROOT/\"tests/common2814_native_v1\"'",
    1
  ],
  [
    "\"fixed complete fourteen-build successor\"",
    "\"fixed complete fifteen-build seed successor\"",
    1
  ],
  [
    "\"f64_saved_full_fourteen_actual_builds\"",
    "\"f64_saved_full_fifteen_actual_builds\"",
    1
  ],
  [
    "'value[\"total_actual_cold_builds\"]==14'",
    "'value[\"total_actual_cold_builds\"]==15'",
    1
  ],
  [
    "'\"complete actual F64 fourteen cold layers\"'",
    "'\"complete actual F64 fifteen cold layers\"'",
    1
  ],
  [
    "binding.__dict__[\"_FIX_SHARED_PINS\"]=lock[\"complete_shared_sources\"]",
    "binding.__dict__[\"_FIX_SHARED_PINS\"]=_SEED_SHARED_PINS",
    1
  ]
]
 text3,proof3=original3.apply(raw3,edits)
 need(hashlib.sha256(text3.encode()).hexdigest()==lock["whole_v3_binding_effective"]["sha256"],"complete derived sole binding implementation")
 derived3=types.ModuleType("f64_seed15_complete_v3_binding");derived3.__file__=str(V3/"adapter.py")
 derived3.__dict__["_SEED_SHARED_PINS"]=lock["complete_shared_sources"]
 exec(compile(text3,str(V3/"adapter.py")+":sole-seed15-binding","exec",dont_inherit=True,optimize=0),derived3.__dict__)
 raw4=(V4/"adapter.py").read_bytes()
 text4,proof4=original3.apply(raw4,[('previous=module(PREVIOUS/"adapter.py","f64_saved_v4_complete_v3")','previous=_SEED_BINDING_ADAPTER',1)])
 need(hashlib.sha256(text4.encode()).hexdigest()==lock["whole_v4_effective"]["sha256"],"entire original live-generation observer except fixed binding dependency")
 derived4=types.ModuleType("f64_seed15_complete_v4_observer");derived4.__file__=str(V4/"adapter.py")
 derived4.__dict__["_SEED_BINDING_ADAPTER"]=derived3
 exec(compile(text4,str(V4/"adapter.py")+":sole-seed15-dependency","exec",dont_inherit=True,optimize=0),derived4.__dict__)
 item=derived4.install()
 need(item.binding.SOURCE=="9fb8a2df88f89dfce2f9680566000244f44604379845782349176f0fa1ace9e4","observed new full native source")
 previous_paths=item.binding.source_paths
 def source_paths():return sorted(set(previous_paths())|{HERE/name for name in OWN})
 item.binding.source_paths=source_paths
 need((V3/"adapter.py").read_bytes()==raw3 and (V4/"adapter.py").read_bytes()==raw4,"all original observer sources unchanged")
 _INSTALLED=types.SimpleNamespace(v4=derived4,installed=item,binding=item.binding,apply=original3.apply,
  whole_v3_binding_inverse=proof3,whole_v4_observer_inverse=proof4,engine=item.engine,lifetime=item.lifetime)
 return _INSTALLED
def native():
 item=install();return item.v4.native()
def stage():
 item=install();raw=(BASE/"gate_stage.py").read_bytes()
 text,proof=item.apply(raw,[('str(HERE/"run.py")','str(_SEED_HERE/"run.py")',1)])
 value=types.ModuleType("f64_seed15_complete_original_resource");value.__file__=str(BASE/"gate_stage.py");value.__dict__["_SEED_HERE"]=HERE
 exec(compile(text,str(BASE/"gate_stage.py")+":sole-seed15-driver","exec",dont_inherit=True,optimize=0),value.__dict__)
 return value,proof
