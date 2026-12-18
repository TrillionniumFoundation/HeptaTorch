import hashlib,json,pathlib
R=pathlib.Path(__file__).resolve().parent/'repository'
H=R/'tests/current_training_union_binary_v1'
H.mkdir(parents=True,exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(name,text):
 p=H/name;p.write_bytes(text.encode());return pin(text.encode())
binding='''"""Delegate all3168 actual paired-cold predicates; retain the complete original96 gate."""
import importlib.util,json,sys
from pathlib import Path
_CONSUMER_HERE=Path(__file__).resolve().parent
ROOT=_CONSUMER_HERE.parents[1]
_SHARED_HERE=ROOT/"tests/current3168_native_v1"
_REFERENCE_HERE=ROOT/"tests/f64_binary_ad_v1"
def _load(name,path):
 spec=importlib.util.spec_from_file_location(name,path)
 value=importlib.util.module_from_spec(spec);sys.modules[name]=value
 spec.loader.exec_module(value);return value
sys.path.insert(0,str(_SHARED_HERE))
_shared=_load("binary96_unchanged_complete3168_binding",_SHARED_HERE/"binding.py")
_pair=_load("paired_readback",_SHARED_HERE/"paired_readback.py")
for _name,_value in vars(_shared).items():
 if not _name.startswith("__"):globals()[_name]=_value
HERE=_REFERENCE_HERE
def _consumer_spec():
 value=json.loads(read(_CONSUMER_HERE/"source-lock.json"))
 need(value["schema"]=="heptatorch.current3168.binary96.consumer-source-lock.v1","explicit independent complete96 consumer")
 need(value["candidate"]==dict(bytes=10356583,sha256=SOURCE),"same exact3168 combined source")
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
'''
write('binding.py',binding)
adapter='''"""Install the new complete cold reader before loading any unchanged96 numeric module."""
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
 scope=dict(__name__="binary96_union_complete_original_source_check",__file__=str(ORIGINAL/"check.py"),_UNION_CONSUMER_SOURCE=lambda:b._consumer_spec(),_UNION_RESOURCE_INVERSE=lambda:resource_module()[1],_UNION_CHECK_INVERSE=inverse)
 exec(compile(effective,str(HERE/"check.py")+":whole-original-check","exec",dont_inherit=True,optimize=0),scope)
 return scope["main"]()
'''
write('adapter.py',adapter)
for kind in ['run','gate_stage','check']:
 write(kind+'.py','#!/usr/bin/env python3\n"""Complete original96 entry with explicit combined3168 admission."""\nimport sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parent))\nimport adapter\nif __name__=="__main__":raise SystemExit(adapter.entry('+repr(kind)+'))\n')
raw=(R/'tests/f64_binary_ad_v1/check.py').read_bytes()
edits=[('heptatorch.f64-binary-ad3161.complete-source-check.v1','heptatorch.current3168.binary96.complete-source-check.v1',1),('whole_binding_inverse=binding.BINDING_DERIVATION,','whole_binding_inverse=binding.BINDING_DERIVATION,whole_consumer_sources=_UNION_CONSUMER_SOURCE(),whole_consumer_resource_inverse=_UNION_RESOURCE_INVERSE(),whole_consumer_check_inverse=_UNION_CHECK_INVERSE,',1)]
s=raw.decode()
for a,b,c in edits:
 assert s.count(a)==c and b not in s;(None);s=s.replace(a,b)
inverse=s
for a,b,c in reversed(edits):assert inverse.count(b)==c;inverse=inverse.replace(b,a)
assert inverse.encode()==raw
write('derivations.json',json.dumps(dict(source_check=dict(original=pin(raw),effective=pin(s.encode()),edits=[dict(before=a,after=b,count=c) for a,b,c in edits],entire_original_source_inverse=True),numerical_and_Owner_modules_changed=False,original_resources_changed=False,shared_complete_reader_bytes_changed=False),sort_keys=True,indent=2)+'\n')
write('README.md','''# Complete binary96 on combined3168\n\nThis independent consumer delegates both complete actual paired-cold readers and all fifteen real parent paths to `tests/current3168_native_v1`. It requires a separately observed caller-pinned execution profile. The checked-in pending profile cannot authorize execution.\n\nThe original fixed96 population, 294 reference events, 270 reference backwards and twelve genuine Saved errors remain complete. The native domain remains the original 84 same-shape both-grad cases plus one old numeric control; eleven unchanged-domain refusal controls are kept. There is no claim that all96 are PyTorch numerical matches.\n\nAll original numerical, dual-parent/two-Saved, full84-word/eight-table Owner, raw request/response and pure-consumption code remains byte-identical. The only coordinator change directs the unchanged resource supervisor to this consumer entrypoint. Physical reference source paths, original producer argv, actual loaded members/inodes/maps, complete P8 custody and immutable raw reference are checked by the complete original reader.\n\nStandalone3161 results do not confer combined3168 qualification. Native and pure results for this consumer have not yet been observed.\n''')
cap=json.loads(R.parent.joinpath('binary-original-capsule.json').read_bytes())
frozen={p:{k:e[k] for k in ('bytes','sha256')} for p,e in cap.items()}
shared=json.loads((R/'tests/current3168_native_v1/source-lock.json').read_bytes())
for p,e in shared['original_sources'].items():
 assert p not in frozen or frozen[p]==e,p;frozen[p]=e
for name in shared['own_sources']:
 p='tests/current3168_native_v1/'+name;frozen[p]=pin((R/p).read_bytes())
frozen['tests/current3168_native_v1/source-lock.json']=pin((R/'tests/current3168_native_v1/source-lock.json').read_bytes())
for p,e in frozen.items():assert pin((R/p).read_bytes())==e,p
own={p.name:pin(p.read_bytes()) for p in sorted(H.iterdir()) if p.is_file()}
lock=dict(schema='heptatorch.current3168.binary96.consumer-source-lock.v1',candidate=dict(bytes=10356583,sha256='d3d3815178172ee96f92abf9bfb8eac4462a744469c4b09ba7c9c385dc2d4a09'),frozen_sources=frozen,own_pins=own,original_numeric_cases=85,original_scope_refusals=11,runtime_qualified=False,actual_profile_required=True,candidate_ELF=None)
write('source-lock.json',json.dumps(lock,sort_keys=True,indent=2)+'\n')
print(json.dumps({'status':'SOURCE_WRITTEN_ONLY','frozen_sources':len(frozen),'own_files':len(own)+1,'source_root':str(H)}))
