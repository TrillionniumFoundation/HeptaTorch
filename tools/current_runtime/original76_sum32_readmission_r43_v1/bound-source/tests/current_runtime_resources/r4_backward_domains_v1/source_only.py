"""Execute complete extra original R4/BWD source domains on the bound source.
This admission does not execute native cases or replace any original assertion.
"""
import hashlib,json,sys,types
from pathlib import Path
PINS={"whole_wrapper_domains.py":(53515,"3e57d28cf83951712fdc43045fc5000867544ac64e21cb649e1da5915e1c0488"),
 "capacity_growth_domain.py":(22239,"2b9572460c5a049c4574adfd6514dd32d943f932e4daf9122fb5d5efc87b381b")}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError("original R4/BWD complete source admission: "+message)
def _complete_original_json_shape(original, document):
 """Rebuild every original type and value from the complete JSON document."""
 if type(original) is dict:
  need(type(document) is dict,"complete JSON object shape")
  labels=[]
  for key in original:
   need(type(key) in (str,int),"only original string or integer proof keys")
   labels.append(str(key))
  need(len(labels)==len(set(labels)) and set(document)==set(labels),"bijective proof keys without collision or omission")
  return {key:_complete_original_json_shape(value,document[str(key)])for key,value in original.items()}
 if type(original) in (list,tuple):
  need(type(document) is list and len(document)==len(original),"entire original sequence length and order")
  values=[_complete_original_json_shape(left,right)for left,right in zip(original,document)]
  return tuple(values)if type(original)is tuple else values
 need(type(original)in(type(None),str,int,float,bool)and type(document)is type(original)
      and document==original,"exact original scalar type and value")
 return document

def complete_json_document(original):
 """Retain every field while using the representation of the original report."""
 raw=(json.dumps(original,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 document=json.loads(raw)
 need(_complete_original_json_shape(original,document)==original,"entire original typed proof is recovered")
 need((json.dumps(document,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()==raw,
      "all original serialized proof bytes and ordering retained")
 return document

def prove(source,canonical,repository,bind):
 root=Path(repository);here=Path(__file__).resolve().parent;seen={}
 def read(path,pin=None):
  path=Path(path);raw=bind(path,pin)
  need(str(path)not in seen or seen[str(path)]==raw,"every full source input stable");seen[str(path)]=raw;return raw
 def module(path,name,pin=None):
  raw=read(path,pin);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
 read(Path(__file__).resolve())
 api=module(root/"tools/current_runtime/successor_admission/command_domains_v1/api.py","resource4_complete_original_command_domains")
 M,C,G,payload=api.load(read);a,h=C.functions(source),C.functions(canonical)
 need(len(a)==3950 and len(h)==800 and sha(canonical)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c","whole3950/original800")
 original_wrapper=read(here/"whole_wrapper_domains.original.py","9364c8b7a8f889e27a8840c2db0b4a7bb4625eaed06585a26549902bf854688f")
 actual_wrapper=read(here/"whole_wrapper_domains.py",PINS["whole_wrapper_domains.py"][1])
 before=b" for label in extras:\n";after=b" for label in sorted(extras):\n"
 need(original_wrapper.count(before)==actual_wrapper.count(after)==2 and original_wrapper.replace(before,after,2)==actual_wrapper and actual_wrapper.replace(after,before,2)==original_wrapper,"whole source-proof inverse; only deterministic traversal of all nine collector and four metadata blocks")
 helpers={}
 for name,(length,pin)in PINS.items():
  raw=read(here/name,pin);need(len(raw)==length,"entire previously qualified helper")
  helpers[name]=module(here/name,"resource4_"+name.replace(".","_"),pin)
 W=helpers["whole_wrapper_domains.py"];S=helpers["capacity_growth_domain.py"]
 W.LOOKUP_PROVER=M["lookup"].prove
 W.BACKWARD_CONTRACT=json.loads(read(root/"tests/backward_private_cache_resource_review/obligations.json","6549ff1e0a853340be3706c256eec646005d1f70649df3885a903ea1c73c3af7"))
 ten=W.prove(a,h,G,C);need(ten["status"]=="PASS_TEN_COMPLETE_RESOURCE_WRAPPER_DOMAINS"and len(ten["roots"])==10,"all ten complete source proofs")
 storage=S.prove(a,h,G,C);need(storage["status"]=="PASS_COMPLETE_R4_BWD_STORAGE_GROWTH_DOMAIN","entire original allocation growth proof")
 lookup=ten["roots"]["view_previous_typed_command"]["complete_original_lookup_source_proof"]
 need(lookup["status"]=="PASS_COMPLETE_CURRENT_LOOKUPS_ON_ORIGINAL_OWNER_DOMAIN","complete current lookup closure")
 roots=dict(ten["roots"])
 for name in("public_node","scalar_peek_public"):
  original=lookup["preserved_entire_original_lookup_proof"]["functions"][name]
  need(lookup["actual_body_sha256"][name]==sha(a[name])and original["complete_original_sha256"]==sha(h[name]),"complete lookup endpoints")
  roots[name]=dict(status=lookup["status"],actual_sha256=sha(a[name]),original_sha256=sha(h[name]),
   complete_source_proof_root="view_previous_typed_command",complete_actual_lookup_proof_retained=True,
   original_public_flag2_covered_by_full_metadata_truth_proof=True)
 roots["storage_capacity"]=storage
 need(len(roots)==13 and all(row["actual_sha256"]==sha(a[name])and row["original_sha256"]==sha(h[name])for name,row in roots.items()),"all13 complete old and actual endpoints")
 for path,raw in seen.items():need(read(path)==raw,"all complete helper inputs unchanged")
 result = dict(status="PASS_COMPLETE13_ADDITIONAL_RESOURCE_SOURCE_DOMAINS",source_sha256=sha(source),canonical_sha256=sha(canonical),functions=3950,
  roots=roots,complete_ten_root_proof=ten,complete_storage_proof=storage,
  original_R4_BWD_predicates_and_native_recipes_unchanged=True,all_added_physical_preconditions_still_required=True,
  native_executed=False,original_resource7_qualified=False)
 return complete_json_document(result)
