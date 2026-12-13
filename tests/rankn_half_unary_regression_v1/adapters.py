"""Rebind frozen float-family controllers to the standalone complete1660 image."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
from types import FunctionType, SimpleNamespace
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PROFILE="half_unary1660"
PINS_SHA256="adea6cf222a6e93d2c52bdb2fa1f805749a53a2888a328881c72c6e7eb505cad"
BINDER="tests/rankn_half_unary_v1/check_build.py"
BINDER_SHA256="62f7660a791c3fcf6d97cbc44e7c97ee5f862a4a0a9f00c87a6b2a7eb775b65a"
ADAPTERS={"core":"tests/rankn_float_complete_v1/adapters.py",
 "classify":"tests/rankn_float_half_regression_v1/adapters.py",
 "half":"tests/rankn_float_half_complete_v1/adapters.py"}
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 path=Path(path);before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary single-link input: "+str(path))
 raw=path.read_bytes();after=path.lstat()
 identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(identity(before)==identity(after) and len(raw)==before.st_size,"stable complete bytes")
 need(expected is None or sha(raw)==expected,"fixed complete source: "+str(path))
 return raw
def record(path):
 raw=read(path)
 return dict(bytes=len(raw),sha256=sha(raw))
def config():
 value=json.loads(read(HERE/"pins.json",PINS_SHA256))
 need(value["schema"]=="heptatorch.half-unary-regression.pins.v1" and value["profile"]==PROFILE,
      "explicit finite standalone successor population")
 return value
def inventory():
 value={}
 for path,expected in config()["sources"].items():
  value[path]=record(ROOT/path)
  need(value[path]==expected,"whole frozen original source: "+path)
 for path in sorted(HERE.glob("*.py")):value[str(path.relative_to(ROOT))]=record(path)
 value[str((HERE/"pins.json").relative_to(ROOT))]=record(HERE/"pins.json")
 return value
def load(relative,name):
 path=ROOT/relative;expected=config()["sources"][relative]
 raw=read(path,expected["sha256"]);need(len(raw)==expected["bytes"],"whole fixed file")
 spec=importlib.util.spec_from_file_location(name,path)
 module=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),"exec"),module.__dict__)
 return module

def binding(profile):
 need(profile==PROFILE,"only standalone complete1660")
 reader=load(BINDER,"unary_successor_complete_build_reader")
 need(sha(read(ROOT/BINDER))==BINDER_SHA256,"unchanged strict standalone binder")
 def bind_build(report,binary):
  before=inventory();result=reader.bind_build(report,binary);fixed=config()
  need(result["functions"]==1660 and result["objects"]==31 and
       result["source_sha256"]==fixed["source_sha256"] and result["native_sha256"]==fixed["native_sha256"],
       "whole actual source, objects and selected native ELF")
  need(inventory()==before,"all original predicates and profile inputs unchanged")
  result.update(standalone_profile=PROFILE,profile_registered=False,
                successor_adapter_sha256=sha(read(Path(__file__))),
                profile_registry_sha256=fixed["registry_sha256"])
  return result
 return SimpleNamespace(bind_build=bind_build,Inputs=reader.shared.Inputs,
                        document=reader.shared.document,identity=reader.shared.identity)

def references(family):
 if family.endswith("-controls"):
  family="unary" if family=="core-controls" else family.removesuffix("-controls")
 fixed=config()["references"][family];directory=Path(fixed["directory"])
 need({str(p.relative_to(directory)) for p in directory.rglob("*") if p.is_file()}==set(fixed["files"]),
      "entire fixed original reference directory")
 for name,expected in fixed["files"].items():
  need(record(directory/name)==expected,"unchanged original actual Torch reference")
 for path,expected in fixed.get("sidecars",{}).items():
  need(record(Path(path))==expected,"original complete-environment reference sidecar")
 return fixed

def scope(profile,family,mode=None):
 need(profile==PROFILE,"one exact standalone successor")
 return dict(schema="heptatorch.half-unary-regression.adapter.v1",standalone_profile=PROFILE,
  registered_profile=False,family=family,mode=mode,
  original_source_bytes_and_numerical_owner_predicates_unchanged=True,
  delegated_functions=["binding","inventory","scope"],
  delegation_scope="strict build selection and source/provenance metadata only",
  predecessor_population_metadata_is_not_native_acceptance=True,
  parent_native_acceptance_inherited=False,full_pytorch_rewrite_complete=False,
  adapter_sha256=sha(read(Path(__file__))),pins_sha256=PINS_SHA256)

def controller(kind,relative):
 need(kind in ADAPTERS,"one frozen controller family")
 before=inventory()
 wrapper=load(relative,"unchanged_wrapper_"+kind)
 adapter=wrapper.a
 need(Path(adapter.__file__).resolve()==ROOT/ADAPTERS[kind],"expected original adapter")
 old_codes={name:value.__code__ for name,value in vars(adapter).items() if isinstance(value,FunctionType)}
 old_inventory=adapter.inventory
 def inventory_with_successor():
  result=old_inventory();new=inventory()
  for path,value in new.items():
   expected=value["sha256"] if kind=="core" else value
   need(path not in result or result[path]==expected,"consistent entire source pin")
   result[path]=expected
  return result
 def successor_scope(*args):
  if kind=="half":
   name,profile,mode=args
   return scope(profile,name,mode)
  profile,family=args
  return scope(profile,family)
 adapter.binding=binding
 adapter.inventory=inventory_with_successor
 adapter.scope=successor_scope
 changed={name for name,code in old_codes.items() if getattr(adapter,name).__code__ is not code}
 need(changed=={"binding","inventory","scope"},"only declared build/provenance delegations")
 need(inventory()==before,"all executed original source bytes unchanged")
 return wrapper,dict(original_controller=relative,original_adapter=ADAPTERS[kind],
  original_controller_identity=record(ROOT/relative),original_adapter_identity=record(ROOT/ADAPTERS[kind]),
  original_source_bytes_changed=False,delegated_functions=sorted(changed),
  numerical_and_ownership_callables_changed=False)
