"""Recompute all public client transforms before selecting either complete interface."""
import hashlib,json,sys,types,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify(read,q,I,bound_fact):
 U=q["unified_interface"];assert U["before_index"]==q["source_index"]and I==json.loads(read(U["before_index"]))
 S=json.loads(read(U["spec"]));m=types.ModuleType("_bound_unified_interfaces");m.__file__=U["composer"]["path"];sys.modules[m.__name__]=m;exec(compile(read(U["composer"]),m.__file__,"exec"),m.__dict__)
 final,fact,proof=m.compose(read,I,S)
 A=json.loads(read(U["after_index"]));assert set(A)==set(I)
 assert all(A[k]==I[k]for k in I if k not in("client14","canonical_client14"))
 for g in("client14","canonical_client14"):
  assert len(A[g])==14 and set(A[g])==set(final[g])
  for n,e in A[g].items():assert read(e)==final[g][n]
 compressed=read(U["proof"]);decoded=zlib.decompress(compressed);assert pin(decoded)==U["proof"]["decoded"]
 assert json.loads(decoded)==proof
 group={"matching":"client14","canonical":"canonical_client14"}[q["client_kind"]]
 for n,e in A[group].items():assert e["path"]==str(Path(q["client_root"])/n)
 assert bound_fact["status"]==q["saved_axes_binding_contract"]["binding_status"]
 return A[group],dict(status="PASS_BOUND_UNIFIED_DEFAULT_GRAPH_AND_SEED_INTERFACES",complete_source_binding=bound_fact,interface_fact=fact,source_index=U["before_index"],effective_index=U["after_index"],all28_reread=True,all_native_and_HIA_source_unchanged=True,native_executed=False,Torch_executed=False)
