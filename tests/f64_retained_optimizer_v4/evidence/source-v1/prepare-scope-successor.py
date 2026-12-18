from pathlib import Path
import hashlib,json
W=Path(__file__).resolve().parent
R=W/'repository'
OLD=R/'tests/f64_retained_optimizer_v3'
NEW=R/'tests/f64_retained_optimizer_v4'
NEW.mkdir(exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
old=(OLD/'engine.py').read_bytes()
before='scope=dict(__name__="retained96_successor_complete_engine",__file__=str(ORIGINAL),SUCCESSOR_HERE=HERE)\n'
after=before+'''_original_lifetime_names=("_REFERENCE_LIVE_GENERATIONS","_EXISTING_REFERENCE_GENERATION","_FINISH_REFERENCE_GENERATIONS")
_need(all(name in prior["scope"] and callable(prior["scope"][name]) for name in _original_lifetime_names),"all three complete original lifetime entry objects")
scope.update({name:prior["scope"][name] for name in _original_lifetime_names})
_need(all(scope[name] is prior["scope"][name] for name in _original_lifetime_names),"same actual original lifetime entry objects in effective exec scope")
'''
assert old.decode().count(before)==1 and after not in old.decode()
effective=old.decode().replace(before,after)
assert effective.replace(after,before).encode()==old
proof=dict(schema='heptatorch.retained96.original-lifetime-scope-restoration.v1',original=pin(old),effective=pin(effective.encode()),whole_original_wrapper_inverse=True,edits=[dict(before=before,after=after,count=1)],complete_engine_effective=dict(bytes=13141,sha256='f66c58c674d4a7a356984f995423c3628a346f860f9fed6330438951bc5c368c'),numeric_Model_reference_and_lifetime_source_unchanged=True)
wrapper='''"""Restore the original lifetime objects in the complete effective engine scope."""
import json
from pathlib import Path
import binding
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parents[1]/"tests/f64_retained_optimizer_v3/engine.py"
_raw=binding.read(ORIGINAL,%r)
_edits=json.loads(%r)
_text,_scope_inverse=binding.derive.apply(_raw,_edits,"complete v3 wrapper and its original lifetime scope")
binding.need(binding.derive.pin(_text.encode())==%r,"whole scope-restored engine wrapper")
_module=dict(__name__="retained96_complete_scope_successor",__file__=str(HERE/"engine.py"))
exec(compile(_text,str(ORIGINAL)+":explicit-lifetime-scope-successor","exec",dont_inherit=True,optimize=0),_module)
scope=_module["scope"]
source=_module["source"]
execute=_module["execute"]
prior=_module["prior"]
binding.need(binding.derive.pin(source.encode())==%r and execute.__globals__ is scope,"same whole numeric engine and actual effective execution dictionary")
DERIVATION=dict(_module["DERIVATION"],complete_v3_wrapper_inverse=_scope_inverse,original_lifetime_entries_restored=True)
'''%(pin(old)['sha256'],json.dumps([(before,after,1)]),pin(effective.encode()),proof['complete_engine_effective'])
(NEW/'engine.py').write_text(wrapper)
for name in ('adapter.py','binding.py','run.py','gate_stage.py'):(NEW/name).write_bytes((OLD/name).read_bytes())
(NEW/'dependency_admission.py').write_text('''"""Check actual code global dependencies without executing a native request."""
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
''')
pre=(OLD/'native_preflight.py').read_bytes()
(NEW/'native_preflight.py').write_text('''#!/usr/bin/env python3
"""Keep the entire previous source gate and reject its observed missing-global failure."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import adapter
binding=adapter.numeric()
ORIGINAL=binding.ROOT/"tests/f64_retained_optimizer_v3/native_preflight.py"
_raw=binding.read(ORIGINAL,%r)
_prior=dict(__name__="retained96_whole_previous_source_preflight",__file__=str(HERE/"native_preflight.py"))
exec(compile(_raw,str(ORIGINAL)+":complete-scope-successor","exec",dont_inherit=True,optimize=0),_prior)
dependency=binding.load(HERE/"dependency_admission.py","retained96_actual_execution_dependency_admission")
DERIVATION=dict(complete_previous_wrapper=binding.derive.pin(_raw),complete_previous_derivation=_prior["DERIVATION"],whole_previous_source_gate_unchanged=True)
def main():
 proof=dependency.check(binding,sys.modules["engine"])
 result=_prior["main"]()
 output=Path(sys.argv[sys.argv.index("--output")+1])
 binding.save(output/"execution-dependencies.json",proof)
 return result
if __name__=="__main__":main()
'''%pin(pre)['sha256'])
(NEW/'scope-derivation.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
(NEW/'derivations.json').write_bytes((OLD/'derivations.json').read_bytes())
(NEW/'README.md').write_text('''# Retained96 with the original lifetime execution scope restored

The full parameter-NaN image attempt 3890 executed96 native sessions but every case stopped with the same NameError for _REFERENCE_LIVE_GENERATIONS after two frames and five Owner reads. It executed no forward, backward, SGD or zero event. The complete original failed report, all sessions and original v3 sources remain retained.

This successor restores the three exact callable objects that the original v2 wrapper installed in its effective execution dictionary: lifetime.plan, lifetime.existing_reference_generation and lifetime.finish. The v3 wrapper is wholly inverted around this single scope addition. The entire13141-byte numerical engine (f66c58c6...), Model, lifetime implementation, reference, cases, run and resource predicates are unchanged.

The new source admission checks LOAD_GLOBAL dependencies of the actual execute code, confirms that the frozen failed v3 has exactly the three missing globals, verifies the same original callable objects in execute.__globals__, and rejects deletion of each restored entry. This is source admission; the full96 native and full original raw replay still must execute.

The candidate remains the independently built parameter-NaN image d153f0ba14ee4bb3b75ddf35f1f1a0a74bcb69419a09dd0a5be380dc1ebd7771. Its full paired admission and original physical reference remain mandatory. No previous image or source-only result supplies numerical qualification.
''')
spec=json.loads((OLD/'native-source-lock.json').read_bytes())
for p in OLD.iterdir():
 if p.is_file():spec['original_consumer_sources'][str(p.relative_to(R))]=pin(p.read_bytes())
spec['own_sources']={p.name:pin(p.read_bytes()) for p in sorted(NEW.iterdir()) if p.is_file()}
spec['original_wrapper_failure_retained']=True
spec['restored_original_lifetime_scope_only']=True
(NEW/'native-source-lock.json').write_text(json.dumps(spec,indent=2,sort_keys=True)+'\n')
for p in NEW.glob('*.py'):compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0)
summary=dict(status='PASS_COMPLETE_SCOPE_SUCCESSOR_GENERATION_ONLY',files={str(p.relative_to(R)):pin(p.read_bytes()) for p in NEW.iterdir() if p.is_file()},complete_engine_unchanged=proof['complete_engine_effective'],actual_native_or_Torch_executed=False)
(W/'scope-successor-generation.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print(json.dumps(summary))
