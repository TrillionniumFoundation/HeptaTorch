"""Use the unchanged complete original low-rank typed observer and Owner reader."""
import hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=HERE/"observer-basis"
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def verify():
 raw=(HERE/"observer-basis-pins.json").read_bytes();pins=json.loads(raw)
 if {p.relative_to(BASIS).as_posix() for p in BASIS.rglob("*") if p.is_file()}!=set(pins):raise ValueError("whole unchanged observer census")
 for name,want in pins.items():
  if pin((BASIS/name).read_bytes())!=want:raise ValueError("whole original observer dependency "+name)
 return pins
PINS=verify()
P=load(BASIS/"probe.py","whole_original_rankn_and_lowrank_observer")
wire,memory,life=(P.G.module(n) for n in ("protocol","memory","lifetime"))
INVERSE=dict(original=pin((BASIS/"original/probe.py").read_bytes()),unchanged_complete_legacy_tensor_observer=True,typed_factory_opcode=97,query_opcodes=[13,96,98],release_opcode=41,whole_original_inverse=True)
class Observer(P.Observer):
 def create(self,spec):
  P.need(len(spec["shape"])<=4 and spec["dtype"]==0 and "strides" not in spec,"complete literal low-rank F32 population")
  return P.G.Observer.create(self,spec)
 def tensor(self,token):return P.G.Observer.tensor(self,token)
 def release(self,token):self.one((41,token))
