"""Use the full actual constructor and state-header domains for AsStrided16."""
import importlib.util,json,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod;spec.loader.exec_module(mod);return mod
def checked(repository,directory,build,bodies,inputs):
 need(__debug__ and not sys.flags.optimize,"all original assertions enabled")
 repository=Path(repository).resolve(strict=True);directory=Path(directory).resolve(strict=True)
 original_path=list(sys.path)
 sys.path[:0]=[str(repository/"tests/current_runtime_original35"),str(repository/"tests")]
 try:
  observer_path=repository/"tests/current_runtime_original35/observer.py"
  inputs.bind(observer_path,"20fe0b249232bfd948d08d4a3c110f46d7bd44c358ed7b6be34dc39d28565b91")
  observer=load(observer_path,"asstrided16_actual_constructor_observer")
  need(observer.ROOT==repository,"original constructor repository binding")
  inputs.bind(observer.PARENT,observer.PARENT_SHA)
  owner=observer.load(observer.PARENT,"asstrided16_original_published_owner")
  for path in owner.dependency_paths().values():inputs.bind(path)
  published=json.loads(inputs.bind(owner.PROFILE_FILE))
  path=repository/"tools/current_runtime/successor_admission/constructor.py"
  inputs.bind(path,"18777e2d82193f13cedc51a21284f41836611ab0f92df6154857f0658645c620")
  constructor=observer.load(path,"asstrided16_actual_full_constructor_domain")
  _,constructor_proof=constructor.checked_transition(build,bodies,published["function_pins"],observer.CONSTRUCTORS,repository,directory,inputs,observer.checked_transition)
  path=repository/"tools/current_runtime/successor_admission/state_header_domain_v1/api.py"
  inputs.bind(path,"e49ba5912e3224c575b2b3f3d2e7d9aed9a258a6229dd9eb76248ac466738579")
  header=observer.load(path,"asstrided16_actual_full_header_domain")
  alias,proof=header.checker(bodies,constructor_proof,inputs)
  need(alias=="ua2019_state_header"and proof["status"]=="PASS_ALL_FOUR_COMPLETE_ORIGINAL_HEADER_PARTITIONS"and len(proof["rows"])==4 and proof["whole_tag_checker_alias_inverse_exact"]and not proof["source_only_historical_body_substituted"]and not proof["writes_or_allocations"],"complete actual original header domain")
  return alias,proof,constructor_proof
 finally:sys.path[:]=original_path
