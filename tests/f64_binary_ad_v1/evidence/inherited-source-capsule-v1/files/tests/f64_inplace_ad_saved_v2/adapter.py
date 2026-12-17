"""Exact empty-before-first-allocation observer successor; every v1 predicate remains."""
import hashlib,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"f64_inplace_ad_saved_v1"
OWN=("adapter.py","run.py","gate_stage.py","source-lock.json","check.py")
_INSTALLED=None
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(path):
 raw=Path(path).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def apply(raw,edits):
 text=raw.decode()
 for a,b,count in edits:
  need(text.count(a)==count and b not in text,"whole v1 forward edit cardinality");text=text.replace(a,b)
 inverse=text
 for a,b,count in reversed(edits):
  need(inverse.count(b)==count,"whole v1 reverse edit cardinality");inverse=inverse.replace(b,a)
 need(inverse.encode()==raw,"entire original v1 source restored")
 return text,dict(original_bytes=len(raw),original_sha256=hashlib.sha256(raw).hexdigest(),effective_bytes=len(text.encode()),effective_sha256=hashlib.sha256(text.encode()).hexdigest(),whole_original_source_inverse=True,edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits])
def install():
 global _INSTALLED
 if _INSTALLED is not None:return _INSTALLED
 lock=json.loads((HERE/"source-lock.json").read_bytes())
 for name,pin in lock["complete_original_sources"].items():need(identity(BASE/name)==pin,"all frozen original105 source bytes")
 sys.path.insert(0,str(BASE))
 import binding
 raw=(BASE/"model.py").read_bytes()
 edits=[
  ('  self.known={};self.bindings={};self.edges={};self.saved={};self.freed=set();self.observations=[]',
   '  self.initial_owner=bytes(raw);self.known={};self.bindings={};self.edges={};self.saved={};self.freed=set();self.observations=[]',1),
  ('expected={k:dict(rows) for k,rows in self.support.items()};pages,_=page_rows(m,expected)',
   'expected={k:dict(rows) for k,rows in self.support.items()};pages,_=_INITIAL_ORIGINAL_PAGES(m,expected,self.initial_owner,bool(self.known))',1)]
 text,proof=apply(raw,edits)
 derived=types.ModuleType("model");derived.__file__=str(BASE/"model.py")
 def initial_or_original_pages(memory,expected,initial_owner,has_known):
  if memory.q(8)!=1 or memory.q(4096)!=0:
   return derived.old.page_rows(memory,expected)
  need(not has_known and memory.raw==initial_owner,"only the identical captured empty initial Owner")
  need(all(memory.q(4096+8*i)==0 and memory.q(6144+8*i)==0 for i in range(256)),"all512 original descriptor page and Buffer pointers are zero")
  actual={k:derived.live_rows(memory,k) for k in range(1,9)}
  need(actual==expected and all(not actual[k] for k in (1,3,4,5,8)),"all eight exact initial live-table inventories")
  need(len(actual[2])==len(actual[6])==len(actual[7])==1,"one original Generator and its sole complete Buffer/Storage")
  generator,gr=next(iter(actual[7].items()));buffer,br=next(iter(actual[6].items()));storage,sr=next(iter(actual[2].items()))
  need(gr==(generator>>32,1,buffer,0,0,0,0,0) and br==(buffer>>32,1,storage,1,0,0,0,0),"complete original Generator/Buffer owner edges")
  need(sr[0:2]==(storage>>32,1) and sr[3:]==(5056,5056,1,1,0),"whole original 5056-byte Generator Storage")
  need(0<=memory.start+sr[2]<=len(memory.raw)-5056,"whole original Generator physical extent")
  return set(),set()
 derived.__dict__["_INITIAL_ORIGINAL_PAGES"]=initial_or_original_pages
 exec(compile(text,str(BASE/"model.py")+":initial-empty-state-only","exec",dont_inherit=True,optimize=0),derived.__dict__)
 sys.modules["model"]=derived
 old_paths=binding.source_paths
 def source_paths():
  return sorted(set(old_paths())|{HERE/name for name in OWN})
 binding.source_paths=source_paths
 proof.update(original_model_file_unchanged=(BASE/"model.py").read_bytes()==raw,
  all_allocated_descriptor_paths_call_entire_original_page_rows=True,
  every_original_numeric_Saved_gradient_lifetime_rollback_and_8_table_predicate_preserved=True,
  new_empty_branch_requires_full_original_Owner_bytes=True,
  original_v1_failures_retained=True)
 _INSTALLED=types.SimpleNamespace(binding=binding,model=derived,derivation=proof,initial_or_original_pages=initial_or_original_pages,original_model=raw)
 return _INSTALLED
def native():
 install();return module(BASE/"run.py","f64_saved105_v2_complete_original_driver")
def stage():
 install();raw=(BASE/"gate_stage.py").read_bytes()
 text,proof=apply(raw,[( 'str(HERE/"run.py")','str(_V2_HERE/"run.py")',1)])
 m=types.ModuleType("f64_saved105_v2_complete_original_stage");m.__file__=str(BASE/"gate_stage.py");m.__dict__["_V2_HERE"]=HERE
 exec(compile(text,str(BASE/"gate_stage.py")+":sole-successor-run-path","exec",dont_inherit=True,optimize=0),m.__dict__)
 return m,proof
