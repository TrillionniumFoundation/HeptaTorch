"""Original scalar, requires-grad and uint8 transforms on the exact SOURCE11 endpoint."""
import hashlib,json,pathlib,sys,types
RR="tools/current_runtime/source/runtime.hepta"
MR="tools/current_runtime/source/manifest.json"
CK="heptatorch/_tensor.py"
IK="heptatorch/__init__.py"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ids(t):return {n:pin(b)for n,b in t.items()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(p):return {k:p[k]for k in("bytes","sha256")}
def expected(t):return {n:identity(p)for n,p in t.items()}
def original_identity(D,n):return D.index[n]["original"]if hasattr(D,"index")else pin(D.raw(n))
def apply_to_source(source,clients,canonical,D):
 I=D.obj("parent/INDEX.json");ZI=D.obj("combined/INDEX.json")
 need(len(source)==82 and len(clients)==len(canonical)==14,"whole82 and two14 inputs")
 need(ids(source)==expected(I["source82"])and ids(clients)==expected(I["client14"]),"exact SOURCE11 five-package base")
 need(ids(canonical)==expected(I["canonical14"]),"exact separate canonical14")
 B=types.ModuleType("original_sixth_package_builder");B.__file__="tools/current_runtime/build.py";sys.modules[B.__name__]=B
 exec(compile(source[B.__file__],B.__file__,"exec"),B.__dict__)
 need(B.LIMITS==I["limits"]==ZI["limits"],"all original14 limits")
 GT=D.load("sixth_original_requires_T","requires/TRANSFORM.py");GV=D.load("sixth_original_requires_V","requires/INDEPENDENT_VERIFIER.py")
 RT=D.load("sixth_original_rankn_T","rankn/TRANSFORM.py");RV=D.load("sixth_original_rankn_V","rankn/INDEPENDENT_VERIFIER.py")
 ST=D.load("sixth_original_scalar_T","scalar/TRANSFORM.py");SV=D.load("sixth_original_scalar_V","scalar/INDEPENDENT_VERIFIER.py")
 CM=D.load("sixth_original_client_composition","clients/COMPOSE_CLIENTS.py")
 FM=D.load("sixth_original_five_function_composition","combined/COMPOSE_FIVE.py")
 spec=D.obj("scalar/SPEC.json");scope=D.obj("requires/SCOPE.json")
 P=B.parse_source(source[RR]);contracts={n:P["definitions"][n]for n in scope["unchanged_contracts"]}
 for n,e in scope["unchanged_contracts"].items():need(pin(contracts[n])==identity(e),"whole original contract "+n)
 req=FM.requires_apply(source,B,GT);rank,_=RT.apply(source,B)
 req_clients=dict(clients);req_clients[CK]=GT.client_forward(clients[CK])
 scalar=dict(clients)
 for rel,key in((CK,"tensor"),(IK,"init")):scalar[rel]=ST.transform(clients[rel],spec[key])
 finalclients=dict(scalar);finalclients[CK]=GT.client_forward(scalar[CK])
 need(spec["canonical_source"]["sha256"]==pin(canonical[CK])["sha256"]and spec["canonical_source"]["bytes"]==len(canonical[CK]),"canonical scalar donor is exact current canonical endpoint")
 final,proof,inverse,stages=FM.compose(B,GT,GV,RT,RV,CM,ST,SV,source,req,rank,clients,req_clients,scalar,finalclients,contracts,spec,canonical[CK])
 for label,value in(("combined/PROOF.json",proof),("combined/INVERSE.json",inverse),("requires/PROOF.json",stages["requires"]),("rankn/PROOF.json",stages["rankn"]),("clients/PROOF.json",stages["clients"]),("clients/INVERSE.json",stages["client_inverse"]),("clients/CONTEXT.json",stages["client_context"])):
  need(enc(value)==D.raw(label),"complete original recomputed proof "+label)
 need(ids(final)==expected(ZI["source82"])and ids(finalclients)==expected(ZI["client14"]),"complete actual new96 bytes")
 PZ,units,summary,owners,counts=FM.check(B,final,"sixth-package-final")
 need(counts==dict(functions=4415,blocks=44808,instructions=210156,external_calls=24245),"exact final counts")
 CT=D.load("sixth_canonical_error_T","canonical/TRANSFORM.py");CV=D.load("sixth_canonical_error_V","canonical/INDEPENDENT_VERIFIER.py")
 requires_only=dict(canonical);requires_only[CK]=CT.transform(canonical[CK]);canonical_proof=CV.verify(canonical[CK],requires_only[CK],GT.CLIENT["after"].encode())
 numeric=D.obj("canonical/INVERSE.json")
 need(CT.inverse(requires_only[CK])==canonical[CK]and all(requires_only[n]==canonical[n]for n in canonical if n!=CK),"original canonical requires inverse and thirteen unchanged")
 UT=D.load("sixth_canonical_uint8_T","canonical-union/TRANSFORM.py");UV=D.load("sixth_canonical_uint8_V","canonical-union/INDEPENDENT_VERIFIER.py")
 uint8_only=UT.apply(canonical);canon=UT.apply(requires_only)
 need(UT.requires_patch(uint8_only,CT.BEFORE.encode(),CT.AFTER.encode())==canon and UT.reverse(canon)==requires_only,"both exact canonical operation orders")
 union_proof=UV.verify(canonical,requires_only,uint8_only,canon,numeric,finalclients[CK],UT.EDITS)
 need(enc(union_proof)==D.raw("canonical-union/PROOF.json"),"complete original independent canonical four-context proof")
 UI=D.obj("canonical-union/INVERSE.json");UX=D.obj("canonical-union/INDEX.json")
 for field,tree in(("before_utf8",canonical),("requires_parent_utf8",requires_only),("uint8_only_utf8",uint8_only),("after_utf8",canon)):
  need({n:b.decode()for n,b in tree.items()}==UI[field],"complete original canonical whole14 context "+field)
 need(UI["six_splices"]==UT.EDITS and UI["requires_before"]==CT.BEFORE and UI["requires_after"]==CT.AFTER and UI["complete_two_order_inverse"],"six uint8 splices and exact independent requires method")
 need(ids(canon)==expected(UX["client14"])and len([n for n in canon if canon[n]==canonical[n]])==12,"exact joint canonical14 and twelve unchanged")
 for name,tree in(("matching",finalclients),("canonical",canon)):
  for rel,b in tree.items():compile(b,name+"/"+rel,"exec")
 inverse14=dict(before14=ids(canonical),after14=ids(canon),whole_before={n:canonical[n].decode()for n in(CK,IK)},whole_after={n:canon[n].decode()for n in(CK,IK)},changed_files=[CK,IK],whole_method_before=CT.BEFORE,whole_method_after=CT.AFTER,original_uint8_six_splices=UT.EDITS,unchanged_twelve={n:pin(canonical[n])for n in canonical if n not in(CK,IK)},full_four_context_AST_inverse=True,complete_two_order_inverse=True,original_requires_inverse=pin(D.raw("canonical/INVERSE.json")),original_union_inverse=original_identity(D,"canonical-union/INVERSE.json"),actual_canonical_native=D.obj("PACKAGE_BOUNDARY.json")["actual_canonical_native"])
 perunit={e["name"]:sum(t.decode()in z["imports"]for b in z["definitions"].values()for t in B.CALL.findall(b))for e,_,z in units}
 result=dict(status="PASS_SIXTH_SCALAR_REQUIRES_UINT8_ORIGINAL_STATIC_APPLICATION",
  source82=ids(final),client14=ids(finalclients),canonical14=ids(canon),summary=summary,
  per_unit_external_calls=perunit,original14_limits=B.LIMITS,**counts,
  original_five_function_proof=pin(enc(proof)),original_source_and_client_two_order_inverse=pin(enc(inverse)),
  original_requires_proof=pin(enc(stages["requires"])),original_rankn_proof=pin(enc(stages["rankn"])),
  original_client_proof=pin(enc(stages["clients"])),original_client_inverse=original_identity(D,"clients/INVERSE.json"),
  canonical_proof=canonical_proof,canonical_union_proof=union_proof,
  source_changes=sorted(n for n in source if source[n]!=final[n]),
  client_changes=sorted(n for n in clients if clients[n]!=finalclients[n]),
  canonical_changes=[CK,IK],source11_unchanged=True,
  this_execution_compiler_native_Torch_SOURCE_or_cold=False,
  actual_source12=None,actual_canonical_candidate_native=D.obj("PACKAGE_BOUNDARY.json")["actual_canonical_native"],full_pytorch_qualification=False)
 return final,finalclients,canon,result,inverse14
