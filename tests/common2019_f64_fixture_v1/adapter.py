"""Explicit current2019 admission around the complete original F64_48 gate."""
from contextlib import contextmanager
import hashlib,importlib,json,sys,types
from pathlib import Path
from common2019_dtype_fixture_adapter_v2 import factory
from common2019_f64_fixture_v1 import derive,reference_context
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
SOURCE=factory.SOURCE
IMAGE=factory.IMAGE
BUILD="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
FACTORY="4cf42fe672b739257caf11d11a0ae1afddf7f4f1b34255d5bdf58b62a31ffc1b"
FIXTURE="16fc0df715400049a09cd38a00122d1f0eeb40c2a0fa5b74467dc281100d61b9"
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def raw(path,pin=None):
 data=factory.regular(path);need(pin is None or sha(data)==pin,"complete fixed source module")
 return data
def module(path,name,pin=None):
 path=Path(path).resolve(strict=True);data=raw(path,pin);value=types.ModuleType(name);value.__file__=str(path)
 exec(compile(data,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
 return value
def constructor_adapter(original,derived,base,repository,reader,reference):
 New=type("ActualReference"+original.Successor.__name__,(original.Successor,),{"__init__":derived.Successor.__init__})
 for name,value in original.Successor.__dict__.items():
  if isinstance(value,types.FunctionType)and name!="__init__":
   need(getattr(New,name)is value,"every original numerical/Owner method inherited unchanged")
 globals_=dict(original.adapter_type.__globals__,Successor=New)
 fn=types.FunctionType(original.adapter_type.__code__,globals_,original.adapter_type.__name__,
                       original.adapter_type.__defaults__,original.adapter_type.__closure__)
 fn.__kwdefaults__=original.adapter_type.__kwdefaults__
 need(fn.__code__ is original.adapter_type.__code__,"whole original adapter factory code retained")
 return fn(base,repository,reader,reference)
def bind_derived(inputs):
 manifest_raw=inputs.bind(HERE/"source-files.json");manifest=json.loads(manifest_raw)
 expected={p.name for p in HERE.iterdir()if p.is_file()}
 need(expected==set(manifest["files"])|{"source-files.json"},"whole isolated F64 adapter source census")
 for name,pin in sorted(manifest["files"].items()):
  data=inputs.bind(HERE/name,pin["sha256"]);need(len(data)==pin["bytes"],"every complete new adapter source")
 inputs.bind(Path(factory.__file__).resolve(),FACTORY);proofs={}
 for kind,name,original in(
  ("neg","neg_reference.py",ROOT/"tests/current_runtime_f64_neg_successor.py"),
  ("arithmetic","arithmetic_reference.py",ROOT/"tests/current_runtime_f64_arithmetic_successor.py"),
  ("readback","readback.py",ROOT/"tests/current_runtime_f64_readback.py")):
  changed,proof=derive.derive(inputs.bind(original),kind)
  need(inputs.bind(HERE/name)==changed,"complete generated constructor/physical-reader inverse");proofs[kind]=proof
 return proofs
def current_fe_owner(successor,repository,inputs):
 path=repository/"tests/current_runtime_f64_arithmetic_fe_owner.py";data=inputs.bind(path)
 need(hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
      =="3ac0ef52272576e589cd7954c2c660d015d04cde",
      "whole frozen original FE84-word/eight-table helper")
 original=successor.fe_owner
 need(Path(original.__file__).resolve()==path
      and original.SOURCE=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
      and original.IMAGE=="083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5",
      "explicit historical FE helper identity before current namespace binding")
 previous=original.verify_fe_promotion_tombstone
 namespace=dict(previous.__globals__,SOURCE=SOURCE,IMAGE=IMAGE)
 current=types.FunctionType(previous.__code__,namespace,previous.__name__,
                            previous.__defaults__,previous.__closure__)
 current.__kwdefaults__=previous.__kwdefaults__
 need(current.__code__ is previous.__code__ and current.__closure__==previous.__closure__,
      "every original FE numeric/84-word/eight-table predicate code retained")
 value=types.ModuleType("f6448_complete_original_FE_owner_current2019")
 value.__dict__.update(original.__dict__,SOURCE=SOURCE,IMAGE=IMAGE,
                       verify_fe_promotion_tombstone=current)
 successor.fe_owner=value
 return dict(schema="heptatorch.current2019.f6448.original-FE-owner-identity.v1",
  original_helper_sha256=sha(data),original_helper_git_blob_sha1="3ac0ef52272576e589cd7954c2c660d015d04cde",
  historical_SOURCE=original.SOURCE,historical_IMAGE=original.IMAGE,
  actual_SOURCE=SOURCE,actual_IMAGE=IMAGE,
  current_binding_occurs_only_after_full_source_and117_artifact_admission=True,
  original_verify_code_object_and_closure_unchanged=True,
  full84word_and_all8table_predicates_unchanged=True,original_helper_module_not_mutated=True)

class StrictInputs:
 def __init__(self,original):self.original,self.bind=original,original.bind
 def recheck(self):
  if hasattr(self.original,"unchanged"):need(self.original.unchanged()is True,"all original physical input identities unchanged")
  else:need(self.original.recheck()in(None,[]),"all complete original input rechecks passed")

def deferred_view_adapter(base,repository,reader_directory,binding):
 class Adapter(base):
  def bind_package(self,inputs):
   digest=super().bind_package(inputs);self._derived_proof=bind_derived(inputs);self._view_binding_done=False
   return digest
  def candidate_admission(self,directory,inputs):
   result=super().candidate_admission(directory,inputs)
   need(not self._view_binding_done,"full actual source admission precedes view binding")
   self._current_source_proof=result
   result.update(current_f6448_complete_source_inverses=self._derived_proof,
     original87_recipe_code_and_all_numeric_Owner_methods_unchanged=True,
     reference_constructor_changes_are_only_two_explicit_read_calls=True,
     shared_actual_reference_contexts=dict(getattr(inputs,"_current2019_f6448_reference_contexts",{})),
     view_binding_completed_after_current_cold_admission=False)
   return result
  def cold_admission(self,directory,image_sha,report_sha,*args):
   result=super().cold_admission(directory,image_sha,report_sha,*args);inputs=args[-1]
   need(not self._view_binding_done and report_sha==BUILD and image_sha==IMAGE
        and result["artifact_files"]==117 and result["exact_native_directory_files"]==119
        and result["all_external_build_inputs_and_complete_ancestry_rechecked"]is True,
        "whole actual current cold admission before constructing view successor")
   need(Path(directory).resolve(strict=True)==Path(binding["build"]).resolve(strict=True)
        and binding["build_sha"]==BUILD,"one same actual current build across every view successor")
   built=json.loads(inputs.bind(Path(directory)/"build.json",BUILD))
   need(built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE
        and built["functions"]==2019 and len(built["units"])==37,
        "the complete actual build report, never a historical-count substitute")
   fe_proof=current_fe_owner(self.public_f64_arithmetic_successor,repository,inputs)
   with reference_context.actual_reference(repository,inputs,"view")as(evidence,proof):
    observed=evidence.read_reference(Path(binding["root"]).resolve(strict=True),
      Path(binding["execution"]).resolve(strict=True),StrictInputs(inputs))
   need(proof["all_scoped_module_objects_restored"]and observed.get("strict_reference_qualified")is True,
        "whole original strict188 reference and physical producer restoration")
   legacy=importlib.import_module("f64_view.legacy_successors")
   need(Path(legacy.__file__).resolve()==repository/"tests/f64_view/legacy_successors.py",
        "original current-copy legacy view predicates")
   successor=legacy.Successor(observed,built,inputs,repository/"tests/f64_view/legacy_successors.py")
   successor.proof.update(actual_build_sha256=BUILD,
     reference_directory=str(Path(binding["root"]).resolve(strict=True)),
     reference_execution=str(Path(binding["execution"]).resolve(strict=True)))
   self.public_f64_view_successor=successor
   self.public_f64_arithmetic_successor=legacy.EntryOverlay(self.public_f64_arithmetic_successor,successor)
   active=types.ModuleType("current2019_f6448_all_original87_controls")
   active.__dict__.update(self.current_controls.__dict__)
   active.entry_controls=self.public_f64_arithmetic_successor.wrap_entry(self.current_controls.entry_controls)
   sys.modules["controls"]=active;self._view_binding_done=True
   self._current_source_proof.update(current2019_FE_owner_identity=fe_proof,public_f64_view_successor=successor.proof,
     actual_view_reference_context=proof,arithmetic24_is_preserved_predecessor_scoped_contract=True,
     retained_refusals=61,actual_numeric_successors=24,actual_view_successors=2,
     unchanged_other_refusal_expectations=59,view_binding_completed_after_current_cold_admission=True,
     original_main_imports_controls_only_after_complete_cold_admission=True)
   return result
 return Adapter

@contextmanager
def current_reader(repository,reader_directory,wide_neg=None,public_f64_arithmetic=None,public_f64_view=None):
 repository=Path(repository).resolve(strict=True);directory=Path(reader_directory).resolve(strict=True)
 need(repository==ROOT and wide_neg is not None and public_f64_arithmetic is not None and public_f64_view is not None,
      "one actual native source and all original shared references")
 fixture=module(repository/"tests/current_runtime_f64_fixtures.py","f6448_complete_original_factory",FIXTURE)
 raw(Path(factory.__file__).resolve(),FACTORY)
 entry=module(directory/"current48.py","f6448_complete_original_entry",
      "32196771085c4dbf24751ce9fa3b052a35655bd9c7cddb392d019174ffa50a44")
 bridge=module(directory/"bridge.py","f6448_complete_original_bridge",entry.BRIDGE)
 with reference_context.current_imports(repository)as imports:
  adapter=factory.current_adapter_type(entry.adapter_type(bridge),bridge,repository,tuple(HERE.glob("*.py")),"f64")
  for kind,original_name,derived_name,reference in(
   ("neg","current_runtime_f64_neg_successor.py","neg_reference.py",wide_neg),
   ("arithmetic","current_runtime_f64_arithmetic_successor.py","arithmetic_reference.py",public_f64_arithmetic)):
   path=repository/"tests"/original_name;original_raw=raw(path)
   expected,proof=derive.derive(original_raw,kind)
   need(raw(HERE/derived_name)==expected,"whole original helper inverse before any constructor executes")
   original=module(path,"f6448_original_"+kind)
   derived=module(HERE/derived_name,"f6448_actual_reference_"+kind)
   adapter=constructor_adapter(original,derived,adapter,repository,directory,reference)
  adapter=deferred_view_adapter(adapter,repository,directory,public_f64_view)
  with bridge.original_modules()as(originals,old_run,startup):
   yield adapter(originals,old_run,startup)
 need(imports["all_scoped_module_objects_restored"],"all native/reference module isolation restored")

def original_main():
 fixture=module(ROOT/"tests/current_runtime_f64_fixtures.py","f6448_original_main",FIXTURE)
 namespace=dict(fixture.main.__globals__,current_reader=current_reader)
 main=types.FunctionType(fixture.main.__code__,namespace,fixture.main.__name__,
                         fixture.main.__defaults__,fixture.main.__closure__)
 main.__kwdefaults__=fixture.main.__kwdefaults__
 need(main.__code__ is fixture.main.__code__,"the complete original F64 CLI main remains unchanged")
 return main()
