"""Delegate the entire3368 paired admission and capture the actual new56 producer root."""
import importlib.util,json,sys
from pathlib import Path
_NATIVE_HERE=Path(__file__).resolve().parent
ROOT=_NATIVE_HERE.parents[1]
_SHARED_HERE=ROOT/"tests/training_joint3368_shared_v1"
REFERENCE_HERE=ROOT/"tests/current_f64_sgd_strided_v2"
def _load(name,path):
 spec=importlib.util.spec_from_file_location(name,path)
 value=importlib.util.module_from_spec(spec);sys.modules[name]=value
 spec.loader.exec_module(value);return value
sys.path.insert(0,str(_SHARED_HERE))
_shared=_load("strided56_unchanged_complete3368_binding",_SHARED_HERE/"binding.py")
# The complete root3368 cold admission is delegated through _shared.
for _name,_value in vars(_shared).items():
 if not _name.startswith("__"):globals()[_name]=_value
HERE=REFERENCE_HERE
def _consumer_spec():
 value=json.loads(read(_NATIVE_HERE/"source-lock.json"))
 need(value["schema"]=="heptatorch.training-joint3368.strided56.native-source-lock.v1","explicit independent56 consumer")
 need(value["candidate"]==dict(bytes=11037028,sha256=SOURCE),"same exact3368 combined candidate")
 for name,expected in value["frozen_sources"].items():
  need(identity(ROOT/name)==expected,"every whole old and new consumer source "+name)
 return value
def source_paths():
 value=_consumer_spec()
 paths=set(_shared.source_paths())
 paths.update(ROOT/name for name in value["frozen_sources"])
 paths.update(_NATIVE_HERE/name for name in value["own_sources"])
 return sorted(paths)
def capture_map():
 paths=source_paths()
 need(len(paths)==len(set(map(str,paths))),"explicit actual-path one-to-one source census")
 return {"source-%04d/%s"%(i,path.name):path for i,path in enumerate(paths)}
def configure(args):
 _consumer_spec();return _shared.configure(args)
def bind_with_profile(args,observed):
 value=_shared.bind_with_profile(args,observed)
 value["complete_strided56_consumer_sources"]={str(p):identity(p) for p in source_paths()}
 return value
def bind(args):
 value=_shared.bind(args)
 value["complete_strided56_consumer_sources"]={str(p):identity(p) for p in source_paths()}
 return value
