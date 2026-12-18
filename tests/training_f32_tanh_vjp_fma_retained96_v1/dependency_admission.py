"""Check actual code global dependencies without executing a native request."""
import builtins,dis,types
from pathlib import Path

NAMES=("_REFERENCE_LIVE_GENERATIONS","_EXISTING_REFERENCE_GENERATION","_FINISH_REFERENCE_GENERATIONS")
def global_names(code):
 result={instruction.argval for instruction in dis.get_instructions(code) if instruction.opname=="LOAD_GLOBAL"}
 for value in code.co_consts:
  if isinstance(value,types.CodeType):result.update(global_names(value))
 return result
def missing(code,namespace):
 original_builtins=namespace.get("__builtins__",builtins)
 builtin_names=set(original_builtins if isinstance(original_builtins,dict) else vars(original_builtins))
 return sorted(global_names(code)-set(namespace)-builtin_names)
def check(binding,engine):
 root=Path(__file__).resolve().parents[2]
 original=root/"tests/f64_retained_optimizer_v3/engine.py"
 old=binding.load(original,"retained96_missing_lifetime_scope_original_failure")
 code=engine.execute.__code__
 binding.need(binding.derive.pin(engine.source.encode())==dict(bytes=13141,sha256="f66c58c674d4a7a356984f995423c3628a346f860f9fed6330438951bc5c368c"),"complete unchanged numerical engine source")
 binding.need(engine.source==old.source and code.co_code==old.execute.__code__.co_code,"same complete effective source and instructions")
 original_missing=missing(old.execute.__code__,old.execute.__globals__)
 binding.need(original_missing==sorted(NAMES),"exact three actual missing original wrapper dependencies")
 binding.need(missing(code,engine.execute.__globals__)==[],"all actual effective engine globals are bound")
 binding.need(engine.execute.__globals__ is engine.scope,"actual function globals use the restored execution dictionary")
 identities={}
 for name in NAMES:
  original_object=engine.prior["scope"][name]
  binding.need(engine.scope[name] is original_object and original_object is old.prior["scope"][name],"same full original lifetime callable object")
  identities[name]=dict(module=original_object.__module__,name=original_object.__name__,code_filename=original_object.__code__.co_filename)
 controls=[]
 for name in NAMES:
  altered=dict(engine.scope);del altered[name]
  unresolved=missing(code,altered)
  binding.need(unresolved==[name],"each missing original dependency is independently rejected")
  controls.append(dict(deleted=name,actual_unresolved=unresolved,rejected=True))
 return dict(schema="heptatorch.retained96.effective-execution-global-admission.v1",status="PASS_COMPLETE_ORIGINAL_LIFETIME_BINDINGS",complete_engine=binding.derive.pin(engine.source.encode()),actual_engine_global_dependencies=sorted(global_names(code)),original_missing_dependencies=original_missing,restored_original_callable_identities=identities,controls=controls,native_executed=False,Torch_executed=False,reference_expected_values_changed=False)
