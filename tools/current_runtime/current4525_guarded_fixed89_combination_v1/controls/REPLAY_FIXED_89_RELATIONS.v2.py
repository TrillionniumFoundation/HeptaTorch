"""Replay only89 complete, already-proved af72 function relations on fixed9f61."""
import copy
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
_FIXED=None
def need(v,m):
 if not v:raise ValueError(m)
def name_of(raw):
 need(raw.startswith(b"fn ")and b"("in raw.split(b"\n",1)[0],"whole parsed function header")
 return raw[3:raw.index(b"(")].decode()
def configure(cf,cse):
 global _FIXED
 need(_FIXED is None,"configure once")
 need(cf["parent_runtime"]["sha256"]=="af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129"and
      cf["candidate_runtime"]["sha256"]==cse["parent_runtime"]["sha256"]=="9c943e5a5954ca77aa0079dcfa048185b31271b9f9bf683a99fe18ac9e9e4adc"and
      cse["candidate_runtime"]["sha256"]=="b23da36369595a50a23ad2e5b1128fb5d84f84968b3eadb379da3cff83afe0a0","fixed original relation chain")
 a=cf["changed_functions"];b=cse["changed_functions"];names=set(a)|set(b)
 need(len(a)==69 and len(b)==28 and len(names)==89 and not names&PROTECTED,"exact89 disjoint from guard")
 fixed={}
 for name in sorted(names):
  x=a.get(name);y=b.get(name)
  before=(x or y)["before_text"].encode()
  middle=x["after_text"].encode()if x else before
  after=y["after_text"].encode()if y else middle
  if y:need(middle==y["before_text"].encode(),"exact stage boundary")
  need(name_of(before)==name_of(middle)==name_of(after)==name,"same complete function")
  need(before.split(b"\n",1)[0]==middle.split(b"\n",1)[0]==after.split(b"\n",1)[0],"fixed ABI")
  folds=copy.deepcopy(x["independent_proof"]["folds"])if x else []
  removed=[]
  for stage,item in (("original_CF",x),("original_CSE",y)):
   if item:removed.extend({"stage":stage,"block":block,"ordinal":copy.deepcopy(i)}for block,ordinals in sorted(item["independent_proof"]["deletion"]["ordinals"].items())for i in ordinals)
  fixed[name]=(before,middle,after,folds,removed)
 _FIXED=fixed
 return {"fixed_functions":sorted(fixed),"protected_functions":sorted(PROTECTED),"CF_count":69,"CSE_count":28,"union_count":89}
def optimize(before,unused_original_VM):
 need(_FIXED is not None,"configured fixed relations")
 name=name_of(before)
 if name in PROTECTED or name not in _FIXED:return before,before,[],[]
 initial,middle,after,folds,removed=_FIXED[name]
 need(before==initial,"current full body equals original fixed proof "+name)
 return middle,after,copy.deepcopy(folds),copy.deepcopy(removed)
