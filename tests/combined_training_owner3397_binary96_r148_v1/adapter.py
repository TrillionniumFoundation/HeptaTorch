"""Install the new complete cold reader before loading any unchanged96 numeric module."""
import importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/f64_binary_ad_v1"
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path)
 value=importlib.util.module_from_spec(spec);sys.modules[name]=value
 spec.loader.exec_module(value);return sys.modules[name]
def install():
 if "binding" in sys.modules:
  value=sys.modules["binding"]
  if Path(value.__file__).resolve()!=HERE/"binding.py":raise ValueError("complete new admission must precede numerical imports")
  return value
 sys.path.insert(0,str(ORIGINAL))
 b=load("binding",HERE/"binding.py");b._consumer_spec()
 sys.path.insert(0,str(ORIGINAL))
 b.need(b.HERE==ORIGINAL and b.ROOT==ROOT,"original complete physical reference source path")
 load("cases",ORIGINAL/"cases.py")
 load("model",ORIGINAL/"model.py")
 load("reader",ORIGINAL/"reader.py")
 load("engine",ORIGINAL/"engine.py")
 b.need("torch" not in sys.modules,"numeric and replay imports do not execute Torch")
 return b
def original(kind):
 return load("binary96_union_original_"+kind,ORIGINAL/(kind+".py"))
def protocol_bridge():
 return load("binary96_complete_current3397_protocol_bridge",HERE/"protocol_bridge.py")
def resource_module():
 b=install();old=original("gate_stage")
 import derive
 before='str(HERE/"run.py")';after='str(_UNION_RUN)'
 effective,inverse=derive.apply(old.source.encode(),[(before,after,1)],"whole original96 resource stage: only explicit new child entry")
 scope=dict(__name__="binary96_union_complete_original_resource",__file__=str(ORIGINAL/"gate_stage.py"),_UNION_RUN=HERE/"run.py")
 exec(compile(effective,str(HERE/"gate_stage.py")+":complete-original-resource","exec",dont_inherit=True,optimize=0),scope)
 return scope,inverse
def entry(kind):
 b=install();b.need(kind in ("run","gate_stage","check"),"only the frozen whole original entrypoints")
 if kind=="gate_stage":return resource_module()[0]["main"]()
 if kind=="run":return original(kind).main()
 import derive
 raw=b.read(ORIGINAL/"check.py")
 proof=json.loads(b.read(HERE/"derivations.json"))["source_check"]
 b.need(derive.pin(raw)==proof["original"],"entire original96 source/reference controls")
 effective,inverse=derive.apply(raw,[(x["before"],x["after"],x["count"]) for x in proof["edits"]],"whole original96 source checker with explicit union identity")
 b.need(derive.pin(effective.encode())==proof["effective"],"complete source-check inverse")
 scope=dict(__name__="binary96_union_complete_original_source_check",__file__=str(ORIGINAL/"check.py"),_UNION_CONSUMER_SOURCE=lambda:b._consumer_spec(),_UNION_RESOURCE_INVERSE=lambda:resource_module()[1],_UNION_CHECK_INVERSE=inverse,_CURRENT_PROTOCOLS=lambda raw,path,contract,rows,observed:protocol_bridge().verify(raw,path,contract,rows,observed),_ROOT_ADMISSION_INVERSE=lambda:b.native_admission().validate_inverse(),_ROOT_OBSERVER_SOURCES=lambda:dict(complete_root_source_files=b._shared.source_spec()["admission_sources"],original_execution_lock=b.identity(b._shared.SUCCESSOR_HERE/"execution-lock.json"),original_execution_profile=json.loads(b.read(b._shared.SUCCESSOR_HERE/"execution-lock.json")),native_executed=False,Torch_executed=False))
 exec(compile(effective,str(HERE/"check.py")+":whole-original-check","exec",dont_inherit=True,optimize=0),scope)
 return scope["main"]()
