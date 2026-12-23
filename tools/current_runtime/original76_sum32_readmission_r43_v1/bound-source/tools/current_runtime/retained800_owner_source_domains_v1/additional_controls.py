"""Additional fail-closed controls for joint-v6-only FE proof boundaries."""
import types
def run(capture,old,guard_factory,partition,engine_source):
 outcomes=[]
 def fresh():
  m=types.ModuleType("_joint_fe_extra_control");m.__file__=__file__
  exec(compile(engine_source,"joint-fe-engine-control","exec",dont_inherit=True,optimize=0),m.__dict__)
  m.configure(capture,old,guard_factory(),partition);return m
 def replace(m,name,previous,current):
  b=m.A[name].decode()
  if b.count(previous)!=1:raise LookupError((name,"negative anchor absent",previous))
  m.A[name]=b.replace(previous,current,1).encode()
  assert m.A[name]!=b.encode()
 def reject(name,action):
  try:action()
  except (AssertionError,ValueError,RuntimeError)as e:
   outcomes.append(dict(name=name,rejected=True,error_type=type(e).__name__,message=str(e)))
  else:raise AssertionError("new joint source corruption admitted: "+name)
 e=fresh()
 replace(e,"scanad3845_gradient_incoming",
  '  a48:u64 = const() {"value":1}\n','  a48:u64 = const() {"value":2}\n')
 reject("new-census-skips-an-arbitrary-old-row",e.census_proof)
 e=fresh()
 line='  a26:bool = compare.eq(a25,row_node)\n'
 replace(e,"scanad3845_gradient_incoming",line,line+
  '  hidden:u64 = call(row_s,a25) {"function":"getw"}\n')
 reject("new-census-uses-binding-beyond-the-proved-equality-class",e.census_proof)
 e=fresh()
 line='  epoch_idle:bool = compare.eq(epoch_pending_all,v9)\n'
 replace(e,"scanad3845_basic",line,line+
  '  hidden:u64 = call(metadata_s,epoch_work) {"function":"getw"}\n')
 reject("work-header-equivalence-class-escapes-its-complete-def-use-region",e.basic_header_classes)
 e=fresh()
 replace(e,"typed_load",'  cw_limit:u64 = const() {"value":8}\n',
   '  cw_limit:u64 = const() {"value":1}\n')
 reject("new-word-width-prefix-refuses-original-Half-width",e.additional_variant_proofs)
 e=fresh()
 replace(e,"tget","  cwtype:bool = bool.or(cw64,cw128)\n",
   "  cwtype:bool = compare.eq(v48,v48)\n")
 reject("new-complex-prefix-refuses-original-real-domain",e.additional_variant_proofs)
 e=fresh()
 replace(e,"typed_from_wire",
  '  v19:u64 = call(v12,v13,v14,v15,v16) {"function":"scalar_previous_typed_from_wire"}\n',
  '  v19:u64 = call(v12,v13,v14,v16,v15) {"function":"scalar_previous_typed_from_wire"}\n')
 reject("new-wire-wrapper-swaps-original-shape-and-payload",e.additional_variant_proofs)
 e=fresh()
 replace(e,"storage_capacity","  v37:bool = compare.eq(v35,v36)\n",
   "  v37:bool = compare.ne(v35,v36)\n")
 reject("new-capacity-route-grows-despite-original-fitting-slot-premise",e.additional_variant_proofs)
 e=fresh()
 original=dict(e.X["original_prestate_freshness"])
 e.X=dict(e.X,original_prestate_freshness=dict(original,before_session_gradients_may_be_nonzero=False))
 reject("new-census-cannot-narrow-original-old-gradient-domain",e.census_proof)
 assert len(outcomes)==8 and all(r["rejected"]for r in outcomes)
 return dict(schema="heptatorch.fe97-joint-extra-controls.v1",count=8,all_rejected=True,
   controls=outcomes,original18_population_changed=False,original_guard_limits_changed=False,
   native_or_reference_producer_started=False)
