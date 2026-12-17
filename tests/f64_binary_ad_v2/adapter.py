"""Binding-only repair for the actual3161 three-result composition interface.

The original96 gate, reference, Model and all numerical/resource predicates
remain whole immutable inputs. The old failed attempts remain separate.
"""
import hashlib,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/f64_binary_ad_v1"
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def sources():
 raw=(HERE/"source-lock.json").read_bytes();lock=json.loads(raw)
 need(lock["schema"]=="heptatorch.f64-binary-ad.binding-successor.v2","explicit binding-only successor lock")
 paths={HERE/"source-lock.json"}
 for relative,expected in lock["complete_original_sources"].items():
  path=ROOT/relative;need(pin(path.read_bytes())==expected,"entire original source "+relative);paths.add(path)
 for name,expected in lock["own_sources"].items():
  path=HERE/name;need(pin(path.read_bytes())==expected,"entire new binding source "+name);paths.add(path)
 need((HERE/"source-lock.json").read_bytes()==raw,"entire successor lock unchanged")
 return paths
def original_module(name):
 path=ORIGINAL/(name+".py")
 spec=importlib.util.spec_from_file_location("_binary_v2_original_"+name,path)
 module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
 return module
def install():
 sources()
 sys.path.insert(0,str(ORIGINAL))
 prior=original_module("binding")
 import derive
 raw=prior._effective.encode()
 need(pin(raw)=={"bytes":7788,"sha256":"337188689a5bcb5188e05b4b192b8663366239b0ddcd2c1066b72466b561d35f"},"whole actual v1 binding basis")
 before="'generated,proof=composer.compose(parent_source,PARENT3146,PARENT3143,PARENT3131,PARENT3125,CHAIN_PARENT,SAVED_DONOR,SEED_PARENT,BASE3112)'"
 after=repr('generated,kernels,proof=composer.compose(parent_source,PARENT3146,PARENT3143,PARENT3131,PARENT3125,CHAIN_PARENT,SAVED_DONOR,SEED_PARENT,BASE3112)\n    need(read(source.parent/"kernels.hepta")==kernels and identity(source.parent/"kernels.hepta")==proof["emission"]["kernels"],"entire actual generated kernels and original emission identity")')
 old_paths=' return sorted(paths)\ndef capture_map():'
 new_paths=' paths.update(_SUCCESSOR_SOURCE_PATHS())\n if _ARGS is not None:paths.add(_ARGS.aggregate.parent/"kernels.hepta")\n return sorted(paths)\ndef capture_map():'
 effective,inverse=derive.apply(raw,[(before,after,1),(old_paths,new_paths,1)],"complete v1 binding inverse: exact triple composition and full kernel capture")
 module=types.ModuleType("binding");module.__file__=str(ORIGINAL/"binding.py")
 module._SUCCESSOR_SOURCE_PATHS=sources
 module.BINDING_DERIVATION=dict(complete_original_v1=prior.BINDING_DERIVATION,complete_binding_only_v2=inverse)
 sys.modules["binding"]=module
 exec(compile(effective,str(HERE/"adapter.py")+":complete-v2-binding","exec",dont_inherit=True,optimize=0),module.__dict__)
 module.BINDING_SUCCESSOR_SOURCE=str(HERE/"adapter.py")
 return module,inverse
def entry(kind):
 need(kind in ("run","gate_stage","observe_build","check"),"explicit complete original entrypoint")
 binding,inverse=install()
 old=original_module(kind)
 if kind!="gate_stage":return old.main()
 import derive
 before='str(HERE/"run.py")'
 after='str(_SUCCESSOR_RUN)'
 effective,resource_inverse=derive.apply(old.source.encode(),[(before,after,1)],"whole resource stage: only explicit successor child entry")
 scope=dict(__name__="binary_v2_complete_original_resource_stage",__file__=str(ORIGINAL/"gate_stage.py"),_SUCCESSOR_RUN=HERE/"run.py")
 exec(compile(effective,str(HERE/"gate_stage.py")+":complete-original-resource","exec",dont_inherit=True,optimize=0),scope)
 return scope["main"]()
