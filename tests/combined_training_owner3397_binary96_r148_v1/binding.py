"""Delegate the whole actual3397 dense admission; retain the complete original96 gate."""
import importlib.util,json,sys
from pathlib import Path
_CONSUMER_HERE=Path(__file__).resolve().parent
ROOT=_CONSUMER_HERE.parents[1]
_SHARED_HERE=ROOT/"tests/combined_training_owner3397_shared_r148_v1"
_REFERENCE_HERE=ROOT/"tests/f64_binary_ad_v1"
def _load(name,path):
 spec=importlib.util.spec_from_file_location(name,path)
 value=importlib.util.module_from_spec(spec);sys.modules[name]=value
 spec.loader.exec_module(value);return value
sys.path.insert(0,str(_SHARED_HERE))
_shared=_load("binary96_unchanged_complete3397_binding",_SHARED_HERE/"binding.py")
_root_cold_admission=_shared.native_admission()
for _name,_value in vars(_shared).items():
 if not _name.startswith("__"):globals()[_name]=_value
HERE=_REFERENCE_HERE
def _complete_consumer_inverses():
 records={}
 for name in ("binding.py","adapter.py","protocol_bridge.py","check.py","run.py","gate_stage.py"):
  proof=json.loads(read(_CONSUMER_HERE/"consumer-inverses.json"))[name]
  before=read(ROOT/proof["basis_path"]);after=read(_CONSUMER_HERE/name)
  need(derive.pin(before)==proof["original"] and derive.pin(after)==proof["effective"],"whole original and current consumer identities "+name)
  effective,inverse=derive.apply(before,[(e["before"],e["after"],e["count"]) for e in proof["edits"]],"entire original3368 consumer "+name)
  need(effective.encode()==after,"whole original3368 consumer inverse "+name);records[name]=inverse
 return records
def _consumer_spec():
 _complete_consumer_inverses()
 value=json.loads(read(_CONSUMER_HERE/"source-lock.json"))
 need(value["schema"]=="heptatorch.combined3397.binary96.consumer-source-lock.r148.v1","explicit independent complete96 consumer")
 need(value["candidate"]==dict(bytes=11126583,sha256=SOURCE),"same exact3397 complete combined source")
 for name,expected in value["frozen_sources"].items():need(identity(ROOT/name)==expected,"every whole frozen old source "+name)
 for name,expected in value["own_pins"].items():need(identity(_CONSUMER_HERE/name)==expected,"every complete new consumer source "+name)
 return value
def source_spec():
 value=dict(_shared.source_spec());_consumer_spec()
 old=json.loads(read(HERE/"source-lock.json"))
 value["own_pins"]=old["own_pins"]
 return value
def source_paths():
 value=_consumer_spec();paths=set(_shared.source_paths())
 paths.update(ROOT/name for name in value["frozen_sources"])
 paths.update(_CONSUMER_HERE/name for name in value["own_pins"])
 paths.add(_CONSUMER_HERE/"source-lock.json")
 return sorted(paths)
def capture_map():
 paths=source_paths();need(len(paths)==len(set(map(str,paths))),"complete one-to-one actual source paths")
 return {"source-%04d/%s"%(i,path.name):str(path) for i,path in enumerate(paths)}
def configure(args):
 _consumer_spec();return _shared.configure(args)
def bind_with_profile(args,observed):
 value=_shared.bind_with_profile(args,observed)
 value["complete_binary96_consumer_sources"]={str(p):identity(p) for p in source_paths()}
 return value
def bind(args):
 value=_shared.bind(args)
 value["complete_binary96_consumer_sources"]={str(p):identity(p) for p in source_paths()}
 return value
