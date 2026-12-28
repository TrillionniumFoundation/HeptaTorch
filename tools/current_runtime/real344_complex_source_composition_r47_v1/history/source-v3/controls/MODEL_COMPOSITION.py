"""Bind frozen low224 and high120 controls to complete 0aac+low224+high120.
All344 original cases and expectations are preserved. The complex selector is an additional isolated bounded model. Low224 checks dispatch
and synthetic layout contracts. High120 checks bounded finite forward/backward
metadata. No344 numerical/native/Owner qualification is asserted.
"""
import hashlib,json,math,re,types
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def functions(b):
 return{m[1].decode():m[0].decode()for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n",b,re.M)}
def edits(s,es,reverse=False):
 for e in(reversed(es)if reverse else es):
  a,b=(e["after"],e["before"])if reverse else(e["before"],e["after"]);need(s.count(a)==1,"one exact component span");s=s.replace(a,b,1)
 return s
def verify(base_raw,final_raw,composition_raw,low_spec_raw,high_spec_raw,low_model_raw,high_model_raw,population344_raw,reference344_raw,census344_raw,high_arguments,complex_spec_raw,complex_transform_raw):
 B=functions(base_raw);F=functions(final_raw);S=json.loads(composition_raw);L=json.loads(low_spec_raw);H=json.loads(high_spec_raw);C=json.loads(complex_spec_raw)
 CT=types.ModuleType("_real344_complex_exact_transform");exec(compile(complex_transform_raw,"COMPLEX_TRANSFORM.original.py","exec"),CT.__dict__);complex_structure=CT.verify(C)
 need(len(B)==len(F)==4456 and set(B)==set(F),"all4456 final bodies")
 expected=dict(B)
 for component in(L,H):
  for n,r in component["functions"].items():expected[n]=edits(expected[n],r["exact_edits"])
 for family in("cast","audit"):
  n=C[family]["name"];expected[n]=CT.transform_function(expected[n].encode(),C,family,profile="high").decode()
 need(F==expected,"model executes actual five-body result")
 for n,r in S["functions"].items():need(B[n]==r["before"]["text"]and F[n]==r["after"]["text"],"composition complete endpoint "+n)
 release="unifiedhalf2876_previous_tensor_row_release";need(B[release]==F[release]==S["root_release"]["text"],"unchanged full root release")
 LM=types.ModuleType("_real344_exact_low_model");exec(compile(low_model_raw,"LOW224_MODEL.original.py","exec"),LM.__dict__);TOKEN_CACHE.install(LM,low_model_raw,"low224-final-composition")
 original_low=LM.verify(L)
 # The two donor functions are independently replayed on every original bounded
 # state using complete final function bodies, with the original oracle intact.
 public="cast_public_to_copy_r48_v1";layout_name="normalization_cast_real_gradient_layout_r47_v1"
 need(B[public]==L["functions"][public]["before"]["text"]and F[public]==C["cast"]["after"]["text"],"unchanged exact low224 dispatcher endpoints")
 dispatch_rows=[]
 for row in original_low["dispatch_rows"]:
  state=row["state"];a=LM.dispatch(B[public],*state);b=LM.dispatch(F[public],*state)
  middle=LM.dispatch(L["functions"][public]["after"]["text"],*state)
  want=LM.expected_route(*state,True)
  src,tgt,rank,mode,req,grad,valid=state
  if valid and src in(7,8)and tgt in(7,8)and rank<=4 and mode<=1 and req==1 and grad==0:want=dict(reached="refresh",arguments=["s",11,tgt,mode])
  need(LM.route(a)==LM.expected_route(*state,False)and LM.route(middle)==LM.expected_route(*state,True)and LM.route(b)==want,"actual final low/complex bounded dispatch")
  need(b["calls"]==middle["calls"],"complex extension preserves all low224 preallocation calls")
  dispatch_rows.append(dict(state=state,before=a,low224=middle,after=b))
 def dense_strides(shape):
  result=[];size=1
  for dim in reversed(shape):result.append(size);size*=max(1,dim)
  return list(reversed(result))
 layout_rows=[]
 for row in original_low["layout_rows"]:
  shape=row["shape"];ps=dense_strides(shape);old=list(ps);new=list(ps);variant=row["variant"]
  if variant==1:old=[2*x for x in old]
  elif variant==2:new=[2*x for x in new]
  elif variant==3:old=[0 for x in old];new=[0 for x in new]
  args=(64162,row["source"],row["parent"],shape,ps,old,new,row["dense"],row["new_contiguous"])
  a=LM.layout(B[layout_name],*args);b=LM.layout(F[layout_name],*args)
  need(a["value"]==LM.layout_oracle(*args,False)and b["value"]==LM.layout_oracle(*args,True),"actual final lowrank gradient layout")
  if row["parent"]in(5,6):need(a==b,"entire original half lowrank trace")
  layout_rows.append(dict(state=row,actual_before=a,actual_after=b))
 negative_rows=[]
 for row in original_low["rejection_rows"]:
  if row["kind"]==43:continue
  rank=row["rank"];shape=(()if rank==0 else(2,)+(1,)*(rank-1))if rank<=4 else(2,);st=tuple(dense_strides(shape))
  args=(row["kind"],row["source"],row["parent"],shape,st,st,st,True,True)
  a=LM.layout(B[layout_name],*args,rank_override=rank);b=LM.layout(F[layout_name],*args,rank_override=rank)
  need(a["value"]==b["value"]==0,"actual lowrank negative layout")
  negative_rows.append(dict(state=row,before=a,after=b))
 # One explicit full-body model binding is inserted after the original exact
 # high120 transformation checks. No original120 assertion/loop is removed.
 original=high_model_raw.decode()
 anchor=" I=json.loads(inner_spec_raw);O0=json.loads(outer_spec_raw);original_parent=functions(parent41fa_raw);model_view=base22c_raw.decode();view_rows=[]\n"
 injection=' need(set(new)==set(FINAL_BOUND_FUNCTIONS),"complete final model function set")\n new=dict(FINAL_BOUND_FUNCTIONS)\n'+anchor
 need(original.count(anchor)==1,"one high120 factory binding point");projected=original.replace(anchor,injection,1)
 need(projected.count(injection)==1 and projected.replace(injection,anchor,1)==original,"full high120 control inverse")
 HM=types.ModuleType("_real344_actual_high_model");HM.FINAL_BOUND_FUNCTIONS=F;exec(compile(projected,"HIGH120_FINAL_BODY_MODEL.py","exec"),HM.__dict__)
 kwargs=dict(high_arguments);need(kwargs["spec_raw"]==high_spec_raw,"fixed high120 spec argument");kwargs["base22c_raw"]=base_raw
 high=HM.verify(**kwargs)
 need(high["status"]=="PASS_BOUNDED_REAL_HIGH120_SOURCE_MODEL"and high["case_count"]==120 and high["backward_count"]==360 and high["controls"]==4733,"original120/360/4733 controls retained")
 need(set(high["whole_source_bindings"])==set(F)and all(high["whole_source_bindings"][n]["after"]==pin(F[n])for n in F),"all final4456 model bindings")
 pop=json.loads(population344_raw);refs=json.loads(reference344_raw);census_cluster=json.loads(census344_raw)["exact_cluster"]
 ids=pop["original_case_ids"];low=pop["low224_ids"];hi=pop["high120_ids"]
 need(ids==census_cluster["case_ids"]and len(ids)==344 and len(low)==224 and len(hi)==120 and not(set(low)&set(hi))and sorted(low+hi)==ids,"original344 disjoint partition")
 cases={c["id"]:c for c in pop["cases"]};by_id={r["case"]["id"]:r for r in refs["rows"]};need(set(cases)==set(by_id)==set(ids),"all344 complete cases/reference")
 high_rows={r["id"]:r for r in high["original120"]};need(set(high_rows)==set(hi),"same original120 subpopulation")
 DT=HM.FACTORY_MODULE.DT;case_controls=[]
 for cid in ids:
  c=cases[cid];r=by_id[cid];need(r["case"]==c and pin(enc(r["expected"]))==census_cluster["observation_identities"][str(cid)]["expected"],"whole original344 identity")
  expected_ref=r["expected"];need(c["requires_grad"]is True and c["source"]in("float32","float64"),"unchanged tracked real-source population")
  if cid in low:
   mode={"preserve_format":0,"contiguous_format":1,"channels_last":2,"channels_last_3d":3}[c["memory_format"]]
   state=[DT[c["source"]],DT[c["target"]],len(c["shape"]),mode,int(c["requires_grad"]),int(c["no_grad"]),True]
   a=LM.dispatch(B[public],*state);b=LM.dispatch(F[public],*state)
   need(LM.route(a)==LM.expected_route(*state,False)and LM.route(b)==LM.expected_route(*state,True),"exact original224 actual dispatcher")
   need(b.get("reached")=="refresh"and expected_ref["forward"]["state"]["output"]["kind"]=="value","original224 accepted preallocation route")
   item=dict(id=cid,case=c,expected_identity=pin(enc(expected_ref)),scope="dispatcher before allocation and synthetic layout boundary; numeric/gradient execution not performed",dispatcher_before=a,dispatcher_after=b,numerical_forward=False,numerical_backward=False)
  else:
   h=high_rows[cid];need(h["whole_case"]==c and h["reference_identity"]==pin(enc(expected_ref)),"same high120 complete original observation")
   item=dict(id=cid,case=c,expected_identity=pin(enc(expected_ref)),scope="bounded finite forward/three backward metadata with explicit resource/conversion cutpoints",high120_row=h,numerical_forward=True,numerical_backward=3)
  case_controls.append(item)
 return dict(schema="r47.real344.composition-model.v1",status="PASS_EXACT344_IDENTITIES_AND_SEPARATE_LOW_HIGH_BOUNDED_MODELS",case_count=344,low224_count=224,high120_count=120,low224_dispatch_case_count=224,high120_backward_count=360,high120_control_count=4733,
  original_low224_model=original_low,actual_low224_dispatch=dispatch_rows,actual_lowrank_layout=layout_rows,actual_lowrank_negative_layout=negative_rows,actual_high120_model=high,original344_case_controls=case_controls,
  high120_control_projection=dict(original=pin(high_model_raw),derived=pin(projected),whole_before_utf8=original,whole_after_utf8=projected,unique_edits=[dict(before=anchor,after=injection)],whole_inverse=True),
  source_bindings={n:dict(before=pin(B[n]),after=pin(F[n]))for n in sorted(F)},release_unchanged=pin(F[release]),complex_structure=complex_structure,complex_source_bindings={family:pin(F[C[family]["name"]])for family in("cast","audit")},inputs={k:pin(v)for k,v in dict(base=base_raw,final=final_raw,composition=composition_raw,low_spec=low_spec_raw,high_spec=high_spec_raw,complex_spec=complex_spec_raw,complex_transform=complex_transform_raw,low_model=low_model_raw,high_model=high_model_raw,population344=population344_raw,reference344=reference344_raw,census344=census344_raw).items()},
  numeric344_qualification=None,compiler=None,native=None,Torch=None,actual_Owner=False,scope="All344 identities preserved; low224 dispatch/layout and high120 bounded finite numerical models are distinct. No source/native success is transferred.")
