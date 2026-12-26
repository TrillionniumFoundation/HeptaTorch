"""Apply the original fresh90, state90 and typed-truth transformations to bridge8."""
import hashlib,json,pathlib,sys,types
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
RR="tools/current_runtime/source/runtime.hepta"
MR="tools/current_runtime/source/manifest.json"
UP="tools/current_runtime/source/units/"
def data(root):
 p=pathlib.Path(root)/"PORTABLE_DATA.py";m=types.ModuleType("complex_state_truth_portable_data");m.__file__=str(p);sys.modules[m.__name__]=m;exec(compile(p.read_bytes(),str(p),"exec"),m.__dict__);return m.Data(root)
def ids(tree):return {n:pin(b)for n,b in tree.items()}
def expected_rows(I):return {n:{k:e[k]for k in("bytes","sha256")}for n,e in I.items()}
def apply_to_source(source,client,root):
 D=data(root);D.verify_files()
 S0=D.obj("parent/source8.json");S9=D.obj("parent/source9.json");SI=D.obj("state/index.json");ZI=D.obj("combined/index.json")
 need(ids(source)==expected_rows(S0["after"])and ids(client)==expected_rows(S0["client_after"]),"exact whole published bridge8 82+14")
 need(len(source)==82 and len(client)==14,"whole membership")
 B=types.ModuleType("complex_state_truth_original_builder");B.__file__="tools/current_runtime/build.py";sys.modules[B.__name__]=B;exec(compile(source[B.__file__],B.__file__,"exec"),B.__dict__)
 need(B.LIMITS==S0["limits"]==S9["limits"]==SI["limits"]==ZI["limits"],"all original fourteen limits")
 FT=D.load("original_fresh90_transform","fresh/transform.py");FV=D.load("original_fresh90_verifier","fresh/verifier.py")
 ST=D.load("original_state90_transform","state/transform.py");SV=D.load("original_state90_verifier","state/verifier.py")
 RT=D.load("original_typed_truth_transform","truth/TRANSFORM.py");RV=D.load("original_typed_truth_verifier","truth/INDEPENDENT_VERIFIER.py")
 P=D.load("original_typed_truth_parser","truth/READBUF_TYPED_PARSER.py");F32V=D.load("original_truth_f32_verifier","truth/ORIGINAL_F32_VERIFIER.py")
 CT=D.load("original_state_truth_composition","combined/transform.py");CV=D.load("original_state_truth_composition_verifier","combined/verifier.py")
 spec=D.obj("truth/spec.json");CH=D.obj("combined/FINAL_HANDOFF_v2.json")
 X0=D.obj("fresh/inverse.json");X1=D.obj("state/inverse.json");X2=D.obj("combined/stage11_inverse.json");XX=D.obj("combined/whole_source9_state10_truth11_inverse.json")
 def check(tree,index,tag):
  expected=index.get("source82",index.get("after"));need(ids(tree)==expected_rows(expected),"whole82 exact "+tag)
  base=pathlib.Path("/portable-current-source")
  def rd(p,sha):
   b=tree["tools/current_runtime/source/"+p.relative_to(base).as_posix()];need(pin(b)["sha256"]==sha,"manifest source "+tag);return b
  runtime,units,summary=B.check_sources(json.loads(tree[MR]),base,rd);need(runtime==tree[RR]and len(units)==64,"full runtime and64 units")
  parsed=B.parse_source(runtime)
  calls=sum(t.decode()in z["imports"]for _,_,z in units for b in z["definitions"].values()for t in B.CALL.findall(b))
  need((parsed["functions"],parsed["blocks"],parsed["instructions"],calls)==(index["functions"],index["blocks"],index["instructions"],index.get("external_calls",index.get("external_calls_after"))),"complete counts "+tag)
  owners={n:e["name"]for e,_,z in units if e["name"]not in B.SUPPORT for n in z["definitions"]}
  return parsed,units,summary,owners,calls
 def manifest(tree,whole):
  m=json.loads(whole);p=B.parse_source(tree[RR]);m["runtime"].update(sha256=pin(tree[RR])["sha256"],**{k:p[k]for k in("functions","blocks","instructions")})
  for e in m["units"]:
   b=tree["tools/current_runtime/source/"+e["path"]]
   if e["sha256"]!=pin(b)["sha256"]:e["sha256"]=pin(b)["sha256"];e.pop("expected_object_sha256",None)
  m.pop("expected_native_sha256",None);tree[MR]=enc(m)
 def transform_stage(old,T,import_owner,import_fn,whole):
  z=dict(old);parsed=B.parse_source(old[RR])
  for n,e in T.EDITS.items():
   before=parsed["definitions"][n];after=T.transform(n,before)
   need(T.inverse(n,after)==before,"whole original function inverse "+n)
   for rel in(RR,UP+e["owner"]+".hepta"):z[rel]=CT.one(z[rel],before,after)
  z[UP+import_owner+".hepta"]=import_fn(z[UP+import_owner+".hepta"])
  manifest(z,whole);return z
 # Fresh90 was originally proved on marker7's client14. The already published
 # bridge changes only three client methods and no HIA bytes. Reconstruct that
 # exact original14 with its full published inverse, then keep bridge8's client
 # for the current composition. No historical client identity is relabelled.
 BI=D.obj("parent/bridge14-complete-inverse.json");original_fresh_client=dict(client)
 original_fresh_client["heptatorch/_tensor.py"]=BI["whole_before"].encode()
 need(client["heptatorch/_tensor.py"]==BI["whole_after"].encode()and ids(original_fresh_client)==expected_rows(BI["before"])and ids(client)==expected_rows(BI["after"]),"exact two original client14 contexts")
 current=BI["whole_before"].encode()
 for e in BI["edits"]:
  old=e["old"].encode();new=e["new"].encode();need(current.count(old)==1,"one original bridge span");current=current.replace(old,new,1)
 need(current==client["heptatorch/_tensor.py"],"published three-edit bridge forward")
 for e in reversed(BI["edits"]):
  old=e["old"].encode();new=e["new"].encode();need(current.count(new)==1,"one original bridge inverse");current=current.replace(new,old,1)
 need(current==original_fresh_client["heptatorch/_tensor.py"]and all(original_fresh_client[n]==client[n]for n in client if n!="heptatorch/_tensor.py"),"complete bridge inverse and thirteen unchanged")
 p0,u0,s0,o0,c0=check(source,S0,"bridge8")
 F=transform_stage(source,FT,"scan3920v1_25",FT.owner25_import,D.raw("manifests/source9.json"))
 pF,uF,sF,oF,cF=check(F,S9,"fresh9")
 need(ids(source)==X0["before_source82"]and ids(F)==X0["after_source82"]and ids(original_fresh_client)==X0["client14_before"]==X0["client14_after"],"original fresh whole inverse identities")
 need(source[MR]==X0["whole_manifest_before"].encode()and F[MR]==X0["whole_manifest_after"].encode(),"original fresh complete manifests")
 fscope=D.obj("fresh/scope.json");fcontracts={n:p0["definitions"][n]for n in fscope["unchanged_contracts"]}
 for n,e in fscope["unchanged_contracts"].items():need(pin(fcontracts[n])=={k:e[k]for k in("bytes","sha256")}and pF["definitions"][n]==fcontracts[n],"original full fresh contracts "+n)
 fsigs={n:B.parse_source(F[UP+e["owner"]+".hepta"],unit=True)["signatures"]for n,e in FT.EDITS.items()}
 fp=FV.verify({n:p0["definitions"][n]for n in FT.EDITS},{n:pF["definitions"][n]for n in FT.EDITS},fsigs,fcontracts)
 need(enc(fp)==D.raw("fresh/proof.json"),"complete original fresh independent proof")
 A=transform_stage(F,ST,"complex_ad_low_r46_v1",ST.owner_import,D.raw("manifests/state10.json"))
 pA,uA,sA,oA,cA=check(A,SI,"state10")
 need(ids(F)==X1["source82_before"]and ids(A)==X1["source82_after"]and ids(client)==X1["client14_before"]==X1["client14_after"],"original state whole inverse identities")
 need(F[MR]==X1["manifest_before"].encode()and A[MR]==X1["manifest_after"].encode(),"original state complete manifests")
 before_canonical={n:D.raw("canonical/before/"+n)for n in ZI["canonical14"]}
 both=dict(bridge=dict(client),canonical=before_canonical)
 expected_context=D.obj("combined/context_spec.json");D.original("state/index.json",expected_context["base_source"])
 Z,clients,context,xi,context_changes=CT.apply(A,both,spec,CH["stage11_truth"]["spec"],expected_context["base_source"],B,RT,FT)
 need(enc(context)==D.raw("combined/context_spec.json")and enc(xi)==D.raw("combined/stage11_inverse.json"),"whole original context and truth inverse")
 pZ,uZ,sZ,oZ,cZ=check(Z,ZI,"truth11")
 need(o0==oF==oA==oZ and p0["signatures"]==pF["signatures"]==pA["signatures"]==pZ["signatures"],"all original4415 ABI and owner assignments")
 need(ids(clients["bridge"])==expected_rows(ZI["client14"])and ids(clients["canonical"])==expected_rows(ZI["canonical14"]),"both complete fourteen client contexts")
 ss=D.obj("state/scope.json");contracts={n:pF["definitions"][n]for n in ss["unchanged_contracts"]}
 for n,e in ss["unchanged_contracts"].items():need(pin(contracts[n])=={k:e[k]for k in("bytes","sha256")},"original complete state contract")
 proof=CV.verify(B,P,RV,F32V,FT,ST,SV,A,Z,both,clients,spec,context,contracts,F)
 need(enc(proof)==D.raw("combined/proof.json")and enc(proof["state_proof"])==D.raw("state/proof.json")and enc(proof["truth_proof"])==D.raw("truth/proof.json"),"complete three original independent proofs")
 # Recompute the isolated truth branch and its original inverse; then apply the
 # same fresh/state spans in the opposite order and compare all82 exact bytes.
 root_after,root_clients,root_inverse=RT.apply(source,both,spec,B)
 need(enc(root_inverse)==D.raw("truth/inverse.json")and root_clients==clients,"original complete two-context truth inverse")
 rp=RV.verify(B,P,F32V,source,root_after,both,root_clients,spec)
 need(enc(rp)==D.raw("truth/proof.json"),"original isolated truth proof")
 alternate=dict(root_after)
 for n,e in FT.EDITS.items():
  old=B.parse_source(alternate[RR])["definitions"][n]
  new=CT.one(old,e["before_block"],e["after_block"])if n=="complex_command_refusal_v1"else FT.transform(n,old)
  for rel in(RR,UP+e["owner"]+".hepta"):alternate[rel]=CT.one(alternate[rel],old,new)
 alternate[UP+"scan3920v1_25.hepta"]=FT.owner25_import(alternate[UP+"scan3920v1_25.hepta"])
 for n,e in ST.EDITS.items():
  old=B.parse_source(alternate[RR])["definitions"][n];new=ST.transform(n,old)
  for rel in(RR,UP+e["owner"]+".hepta"):alternate[rel]=CT.one(alternate[rel],old,new)
 alternate[UP+"complex_ad_low_r46_v1.hepta"]=ST.owner_import(alternate[UP+"complex_ad_low_r46_v1.hepta"])
 manifest(alternate,root_after[MR]);need(alternate==Z,"all82 alternate order commutativity")
 back,bc=CT.reverse(Z,clients,A[MR],context,xi);need(back==A and bc==both,"truth whole inverse")
 back[UP+"complex_ad_low_r46_v1.hepta"]=ST.owner_import_inverse(back[UP+"complex_ad_low_r46_v1.hepta"])
 for n,e in reversed(list(ST.EDITS.items())):
  before=pF["definitions"][n];after=pA["definitions"][n];need(ST.inverse(n,after)==before,"state original inverse")
  for rel in(RR,UP+e["owner"]+".hepta"):back[rel]=CT.one(back[rel],after,before)
 back[MR]=F[MR];need(back==F,"whole82 state inverse")
 back[UP+"scan3920v1_25.hepta"]=FT.owner25_import_inverse(back[UP+"scan3920v1_25.hepta"])
 for n,e in reversed(list(FT.EDITS.items())):
  before=p0["definitions"][n];after=pF["definitions"][n];need(FT.inverse(n,after)==before,"fresh original inverse")
  for rel in(RR,UP+e["owner"]+".hepta"):back[rel]=CT.one(back[rel],after,before)
 back[MR]=source[MR];need(back==source and bc["bridge"]==client,"all96 complete return to published bridge8")
 need(ids(F)==XX["source9"]and ids(A)==XX["state10"]and ids(Z)==XX["truth11"]and ids(client)==XX["client9"]and ids(clients["bridge"])==XX["client11"],"original combined all96 inverse")
 for n,e in XX["whole_units"].items():
  need(e["before"].encode()==F[n]and e["state"].encode()==A[n]and e["after"].encode()==Z[n],"complete original three-version owner "+n)
 for n,b in clients["bridge"].items():compile(b,n,"exec")
 for n,b in clients["canonical"].items():compile(b,n,"exec")
 changed=sorted(n for n in source if source[n]!=Z[n]);body_changes=sorted(n for n in p0["definitions"]if p0["definitions"][n]!=pZ["definitions"][n])
 need(set(body_changes)==set(FT.EDITS)|set(ST.EDITS)|{e["name"]for e in spec["functions"]},"only original target bodies")
 per_unit={e["name"]:sum(t.decode()in z["imports"]for b in z["definitions"].values()for t in B.CALL.findall(b))for e,_,z in uZ}
 result=dict(per_unit_external_calls=per_unit,status="PASS_ORIGINAL_BRIDGE8_FRESH90_STATE90_TYPED_TRUTH_STATIC",source_files=82,client_files=14,unit_count=64,functions=pZ["functions"],blocks=pZ["blocks"],instructions=pZ["instructions"],external_calls=cZ,summary=sZ,original14_limits=B.LIMITS,source_changes=changed,whole_function_changes=body_changes,bridge_client_changes=sorted(n for n in client if client[n]!=clients["bridge"][n]),canonical_client_changes=sorted(n for n in before_canonical if before_canonical[n]!=clients["canonical"][n]),complete82_and_both14_inverse=True,fresh90_original_client14=ids(original_fresh_client),published_bridge8_client14=ids(client),published_bridge_three_edit_full_inverse=True,complete_original_proofs=True,alternate_order_whole82_equal=True,compiler_native_Torch_source_or_cold_executed=False,source82=ids(Z),client14=ids(clients["bridge"]),canonical14=ids(clients["canonical"]))
 return Z,clients["bridge"],clients["canonical"],result
