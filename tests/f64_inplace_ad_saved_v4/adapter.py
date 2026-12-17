"""Full-source successor for witnessed reference TensorImpl generation reuse only."""
import hashlib,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=HERE.parent/"f64_inplace_ad_saved_v1"
PREVIOUS=HERE.parent/"f64_inplace_ad_saved_v3"
OWN=("adapter.py","lifetime.py","run.py","gate_stage.py","source-lock.json")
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
 need(lock["schema"]=="heptatorch.f64-saved105.live-generation-source-lock.v1","one explicit observer successor")
 for path,pin in lock["complete_original_sources"].items():need(identity(ROOT/path)==pin,"all complete original producer bytes")
 previous=module(PREVIOUS/"adapter.py","f64_saved_v4_complete_v3")
 installed=previous.install()
 need("engine" not in sys.modules,"fresh process before loading the entire original engine")
 need(identity(HERE/"lifetime.py")==lock["lifetime_source"],"entire fixed actual lifetime witness implementation")
 lifetime=module(HERE/"lifetime.py","f64_saved_v4_actual_reference_lifetimes")
 raw=(BASE/"engine.py").read_bytes()
 need(hashlib.sha256(raw).hexdigest()==lifetime.ENGINE_SHA,"whole original engine")
 need(hashlib.sha256((BASE/"reference.py").read_bytes()).hexdigest()==lifetime.REFERENCE_SHA,"whole original actual reference")
 edits=[
  (' controls=[];tokens={};held={};by_actual={};records=[];constant_released=False',
   ' controls=[];tokens={};held={};by_actual={};records=[];constant_released=False\n identity_plan=_REFERENCE_LIVE_GENERATIONS(sample,actual)',1),
  ('   if identity in by_actual:',
   '   if _EXISTING_REFERENCE_GENERATION(identity_plan,by_actual,identity,expected,state,event,index,owner,constant_released):',1),
  ('  complete_owner_contract=final,checks=n.checks,expected_numerical_values_or_layouts_calculated_by_host=False)',
   '  complete_owner_contract=final,checks=n.checks,expected_numerical_values_or_layouts_calculated_by_host=False,\n  actual_TensorImpl_generations=_FINISH_REFERENCE_GENERATIONS(identity_plan))',1)]
 text,proof=previous.apply(raw,edits)
 derived=types.ModuleType("engine");derived.__file__=str(BASE/"engine.py")
 derived.__dict__.update(_REFERENCE_LIVE_GENERATIONS=lifetime.plan,_EXISTING_REFERENCE_GENERATION=lifetime.existing_reference_generation,_FINISH_REFERENCE_GENERATIONS=lifetime.finish)
 exec(compile(text,str(BASE/"engine.py")+":actual-reference-live-generations","exec",dont_inherit=True,optimize=0),derived.__dict__)
 sys.modules["engine"]=derived
 old_paths=installed.binding.source_paths
 def source_paths():return sorted(set(old_paths())|{HERE/name for name in OWN})
 installed.binding.source_paths=source_paths
 installed.live_generation_derivation=proof;installed.live_generation=lifetime;installed.engine=derived
 need((BASE/"engine.py").read_bytes()==raw,"entire original engine file unchanged")
 _INSTALLED=types.SimpleNamespace(previous=previous,installed=installed,binding=installed.binding,engine=derived,lifetime=lifetime,derivation=proof)
 return _INSTALLED
def native():
 item=install();return item.previous.native()
def stage():
 item=install();raw=(BASE/"gate_stage.py").read_bytes()
 text,proof=item.previous.apply(raw,[('str(HERE/"run.py")','str(_V4_HERE/"run.py")',1)])
 value=types.ModuleType("f64_saved_v4_complete_original_resource");value.__file__=str(BASE/"gate_stage.py");value.__dict__["_V4_HERE"]=HERE
 exec(compile(text,str(BASE/"gate_stage.py")+":sole-live-generation-successor","exec",dont_inherit=True,optimize=0),value.__dict__)
 return value,proof
