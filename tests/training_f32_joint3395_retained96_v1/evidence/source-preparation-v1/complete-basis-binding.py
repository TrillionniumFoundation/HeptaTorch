"""Complete shared3150 cold admission with a separately fixed retained96 reference path."""
import hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SHARED=ROOT/"tests/current3150_native_v1"
def _need(ok,message):
 if not ok:raise ValueError(message)
def _pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
_LOCK_RAW=(HERE/"native-source-lock.json").read_bytes()
_SPEC=json.loads(_LOCK_RAW)
_need(_SPEC["schema"]=="heptatorch.retained96.complete-native-source-lock.v1","explicit consumer source contract")
for _path,_expected in _SPEC["shared_static_sources"].items():
 _need(_pin((ROOT/_path).read_bytes())==_expected,"all whole immutable shared admission source bytes")
def _load_fixed(name,path):
 old=sys.modules.get(name)
 if old is not None:
  _need(Path(old.__file__).resolve()==path.resolve(),"no mixed candidate source modules")
  return old
 raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
 value=importlib.util.module_from_spec(spec);sys.modules[name]=value
 spec.loader.exec_module(value)
 _need(path.read_bytes()==raw,"whole module unchanged during actual import")
 return value
derive=_load_fixed("derive",SHARED/"derive.py")
_shared=_load_fixed("retained96_complete_shared3150_binding",SHARED/"binding.py")
paired_readback=_load_fixed("paired_readback",SHARED/"paired_readback.py")
_need(_shared.HERE==ROOT/"tests/unified3131_sgd_saved_v2" and _shared.ROOT==ROOT,"shared original56 physical reference path remains untouched")
_need(_pin(_shared._effective.encode())==_SPEC["shared_effective_binding"] and _pin(paired_readback.source.encode())==_SPEC["shared_effective_pair"],"whole six-layer shared bodies, without edits")
SOURCE=_shared.SOURCE
PARENT=_shared.PARENT
COMPOSER=_shared.COMPOSER
FIELDS=_shared.FIELDS
need=_shared.need
sha=_shared.sha
read=_shared.read
identity=_shared.identity
save=_shared.save
load=_shared.load
arguments=_shared.arguments
configure=_shared.configure
profile=_shared.profile
native_modules=_shared.native_modules
original_binding=_shared.original_binding
def source_spec():
 need(read(HERE/"native-source-lock.json")==_LOCK_RAW,"whole consumer native source contract unchanged")
 need(_SPEC["candidate_source"]==dict(bytes=10302012,sha256=SOURCE),"one entire actual3150 candidate")
 for names in ("shared_static_sources","reference_static_sources"):
  for path,pin in _SPEC[names].items():need(identity(ROOT/path)==pin,"every complete fixed "+names+" "+path)
 for name,pin in _SPEC["own_sources"].items():need(identity(HERE/name)==pin,"every complete retained96 native producer "+name)
 return _SPEC
def source_paths():
 spec=source_spec()
 paths=set(_shared.source_paths())|{ROOT/p for p in spec["reference_static_sources"]}|{ROOT/p for p in spec["shared_static_sources"]}
 paths.update(HERE/p for p in spec["own_sources"]);paths.add(HERE/"native-source-lock.json")
 return sorted(paths)
def capture_map():
 paths=source_paths();need(len(paths)==len(set(map(str,paths))),"complete one-to-one source population")
 return {"source-%04d/%s"%(i,path.name):str(path) for i,path in enumerate(paths)}
def bind(args):
 configure(args)
 before={str(p):identity(p) for p in source_paths()}
 complete=_shared.bind(args)
 need(complete["source_sha256"]==SOURCE and complete["native_sha256"]==_SPEC["candidate_ELF"]["sha256"] and identity(args.binary)==_SPEC["candidate_ELF"],"same actual3150 image in complete shared admission")
 after={str(p):identity(p) for p in source_paths()}
 need(before==after,"every entire shared/consumer/physical input unchanged through full admission")
 complete["complete_retained96_consumer_admission"]=dict(schema="heptatorch.retained96.complete-admission.v1",
  all_source_inputs=before,complete_shared_bind_invoked=True,shared_reference_path=str(_shared.HERE),
  actual_retained_reference_path=str(HERE),whole_shared_binding_unmodified=True,
  all_six_paired_build_inverses_preserved=True,numerical_qualification_transferred=False)
 return complete
BINDING_DERIVATION=dict(whole_shared_binding_file_unchanged=True,whole_shared_pair_file_unchanged=True,
 complete_original_binding_derivation=_shared.BINDING_DERIVATION,complete_original_pair_derivation=paired_readback.DERIVATION,
 shared_reference_path_unchanged=True,separate_consumer_reference_path=True,
 complete_shared_bind_delegated=True,all_original_source_paths_retained=True,
 native_executed=False,Torch_executed=False)
