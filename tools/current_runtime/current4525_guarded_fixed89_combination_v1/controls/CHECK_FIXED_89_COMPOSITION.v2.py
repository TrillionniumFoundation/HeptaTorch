"""Independently compose the two unchanged whole-function semantic checkers."""
import hashlib,json,re
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
_STATE=None
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def canon(j):return json.dumps(j,sort_keys=True,separators=(",",":"),allow_nan=False)
def configure(cf,cse,cf_checker,cse_checker):
 global _STATE
 need(_STATE is None,"independent configuration once")
 need(cf["parent_runtime"]=={"bytes":15733074,"sha256":"af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129"},"original af72 proof parent")
 need(cf["candidate_runtime"]==cse["parent_runtime"]=={"bytes":15729941,"sha256":"9c943e5a5954ca77aa0079dcfa048185b31271b9f9bf683a99fe18ac9e9e4adc"},"whole intermediate source identity")
 need(cse["candidate_runtime"]=={"bytes":15725275,"sha256":"b23da36369595a50a23ad2e5b1128fb5d84f84968b3eadb379da3cff83afe0a0"},"whole original b23 source identity")
 a=cf["changed_functions"];b=cse["changed_functions"];names=set(a)|set(b)
 need(len(a)==69 and len(b)==28 and len(names)==89 and not names&PROTECTED,"complete independently fixed population")
 _STATE=(a,b,cf_checker,cse_checker)
 return {"CF_functions":sorted(a),"CSE_functions":sorted(b),"protected_functions":sorted(PROTECTED),"union_count":89}
def verify(before,middle,after,expected,vm,graph):
 need(_STATE is not None,"configured independent checker")
 need([pin(b)for b in(before,middle,after)]==expected,"whole caller input pins")
 header=re.match(rb"fn ([A-Za-z_][A-Za-z_0-9]*)\(",before);need(header is not None,"full original function header")
 name=header[1].decode();a,b,cf_checker,cse_checker=_STATE
 need(name not in PROTECTED and name in set(a)|set(b),"only originally proved functions")
 x=a.get(name);y=b.get(name);first=second=None
 if x is None:need(before==middle,"unchanged CF stage")
 else:
  need(before==x["before_text"].encode()and middle==x["after_text"].encode(),"actual complete CF boundary")
  intra=x["intermediate_text"].encode()
  first=cf_checker.verify(before,intra,middle,[pin(t)for t in(before,intra,middle)],vm,graph)
  need(canon(first)==canon(x["independent_proof"]),"whole independently recomputed original CF proof")
 if y is None:need(middle==after,"unchanged CSE stage")
 else:
  need(middle==y["before_text"].encode()and after==y["after_text"].encode(),"actual complete CSE boundary")
  intra=y["intermediate_text"].encode()
  second=cse_checker.verify(middle,intra,after,[pin(t)for t in(middle,intra,after)],vm,graph)
  need(canon(second)==canon(y["independent_proof"]),"whole independently recomputed original CSE proof")
 need(first is not None or second is not None,"nonempty proved chain")
 folds=first["folds"]if first is not None else []
 deleted=[];totality=[];removed=0
 for label,item in (("original_CF",first),("original_CSE",second)):
  if item is not None:
   deleted.extend({"stage":label,"block":block,"ordinal":i}for block,ordinals in sorted(item["deletion"]["ordinals"].items())for i in ordinals)
   totality.extend(item["deletion"]["totality"]);removed+=item["deletion"]["removed"]
 need(len(deleted)==removed==len(totality),"complete typed deletion census")
 return {"schema":"heptatorch.fixed89.sequential-independent-whole-function-proof.v1",
  "name":name,"actual_complete_boundaries":[pin(t)for t in(before,middle,after)],
  "original_CF_proof":first,"original_CSE_proof":second,
  "folds":folds,"deletion":{"removed":removed,"ordinals":deleted,"totality":totality},
  "protected_guard_function_transformed":False,
  "scope":"Composition of the unchanged fixed CF and CSE whole-function proofs; VM instrumentation step counts and step-limit outcomes excluded"}
