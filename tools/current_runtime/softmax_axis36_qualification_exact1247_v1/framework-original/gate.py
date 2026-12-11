#!/usr/bin/env python3
"""All frozen Softmin main observations and explicit public same-edge return lifetimes."""
import math,struct
def need(ok,message):
 if not ok:raise AssertionError(message)
def public_composition(session,output,input_handle,expected):
 physical=session.physical();index,n=physical.public(output);_,x=physical.public(input_handle)
 if not n[4]:
  need(n[5]==0 and expected==dict(is_leaf=True,root=None),"actual no-autograd graph")
  return dict(is_leaf=True,root=None)
 if n[5]==84:index=physical.origin(index);n=physical.descriptor(index)
 need(n[5]==20 and n[7]==0 and n[9]==1 and n[10]==0,"actual single-parent SoftmaxBackward")
 negative=physical.descriptor(n[6])
 need(negative[5]==6 and negative[7]==0 and negative[9]==1 and negative[10]==0,"actual single-parent NegBackward")
 leaf=physical.descriptor(negative[6])
 need(leaf[5]==0 and leaf[4]==1 and all(leaf[i]==x[i]for i in(0,1,27,28,29,72)) and
  leaf[12:12+leaf[0]]==x[12:12+x[0]] and leaf[16:16+leaf[0]]==x[16:16+x[0]],
  "actual independently owned input leaf and complete captured geometry")
 observed=dict(is_leaf=False,root=dict(id=0,name="SoftmaxBackward0",next_functions=[
  dict(output_nr=0,node=dict(id=1,name="NegBackward0",next_functions=[
   dict(output_nr=0,node=dict(id=2,name="AccumulateGrad",next_functions=[]))]))]))
 need(observed==expected,"entire actual public Softmax/Neg/AccumulateGrad topology")
 return observed
def physical_fingerprint(session,handle):
 value,physical=session.physical().capture(handle)
 return dict(metadata=value["metadata"],storage_id=physical["storage_id"],version_id=physical["version_id"],
  physical_bytes=physical["physical_bytes"],physical_sha256=physical["physical_sha256"])
def same_edge_return_observation(session,expected,handles,seed):
 s=session;seed_value=s.cap(seed);seed_physical=s.physical().capture(seed)[1]
 actual=dict(count=len(handles),same_tensor_object_as_seed=[h==seed for h in handles],
  same_storage_as_seed=[s.physical().capture(h)[1]["storage_id"]==seed_physical["storage_id"]for h in handles],
  same_version_as_seed=[s.physical().capture(h)[0]["metadata"]["version"]==seed_value["metadata"]["version"]for h in handles],
  pairwise_same_tensor_object=[[u==v for v in handles]for u in handles],seed=seed_value,
  requires_grad=[s.physical().capture(h)[0]["metadata"]["requires_grad"]for h in handles])
 need(actual==expected,"entire frozen returned-object, Storage, Version and seed metadata observation")
def execute_main(state,native,spec,expected,counters):
 n=state["native_session"];s=n.Session(state,native,expected,counters,"main-%04d"%spec["index"])
 need(expected["specification"]==spec,"complete original main specification")
 x=s.shaped("input",spec["shape"],spec["strides"],spec["offset"],spec["input_words"],spec["requires_grad"])
 seed=s.shaped("seed",spec["shape"],spec["seed_strides"],spec["seed_offset"],spec["seed_words"])
 s.equal(x,expected["input"],"input");s.equal(seed,expected["seed"],"seed")
 input_physical=physical_fingerprint(s,x);seed_physical=physical_fingerprint(s,seed)
 if expected["status"]=="OBSERVED_REFERENCE_REFUSAL":
  need(spec["expected_forward"]=="refusal","fixed dimension refusal")
  s.frame("softmin-dimension-refusal",(3,65563,x,spec["dimension_u64"]),"refusal",expected_status=2)
  s.equal(x,expected["input_after"],"input-after-refusal");s.equal(seed,expected["seed_after"],"seed-after-refusal")
  need(physical_fingerprint(s,x)==input_physical and physical_fingerprint(s,seed)==seed_physical,"complete input and seed physical bytes preserved after refusal")
  result=s.end();result.update(index=spec["index"],status=2,direct_gradient_metadata_independently_observed=False)
  return result
 need(expected["status"]=="OBSERVED_SUCCESS" and spec["expected_forward"]=="success","fixed successful main case")
 y=s.tensor("softmin",(3,65563,x,spec["dimension_u64"]))
 s.equal(y,expected["output"],"forward")
 need(expected["output"]==expected["explicit_output"],"entire frozen explicit composition reference")
 topology=public_composition(s,y,x,expected["public_graph"])
 need(topology==expected["explicit_graph"],"frozen explicit composition graph")
 s.audit("after-forward")
 if spec["requires_grad"]:
  a=s.tensor("saved-result",(107,y,2));s.equal(a,expected["saved_result"],"saved-result")
  py,pa=s.physical().public(y)[1],s.physical().public(a)[1]
  need(y!=a and py[27:30]==pa[27:30] and expected["saved_result_shares_output_storage"] is True,
   "distinct public Saved alias shares actual complete Storage/Version/offset")
  need(s.origin(s.node(y))==s.origin(s.node(a)),"same real private SoftmaxBackward identity")
  s.backward("first-leaf-backward",y,seed,True);g=s.grad(x,"first")
  first=s.equal(g,expected["leaf_first"],"first-leaf")
  need(first["words"]==expected["direct_gradient"]["words"],"all independent frozen direct derivative F32 words")
  counters["words"]+=len(first["words"])
  first_identity=s.physical().public(g)[1][27:29]
  s.audit("after-first-backward")
  s.backward("second-final-leaf-backward",y,seed,False);g2=s.grad(x,"second")
  second=s.equal(g2,expected["leaf_second"],"second-leaf")
  s.equal(g,expected["held_first_after_second"],"held-first-after-second")
  need(g2==g and s.physical().public(g2)[1][27:29]==first_identity and
   expected["same_public_gradient_object"] is True and expected["same_gradient_storage"] is True,
   "same held public gradient Tensor/Storage/Version after complete second accumulation")
  need(second==expected["held_first_after_second"],"complete old alias observes second gradient")
 else:need(s.w(s.node(y),32)==s.w(s.node(y),40)==0,"no-autograd result remains without graph")
 s.equal(x,expected["input_after"],"input-after");s.equal(seed,expected["seed_after"],"seed-after")
 need(physical_fingerprint(s,x)==input_physical and physical_fingerprint(s,seed)==seed_physical,"complete input and seed physical bytes preserved after all backward rounds")
 result=s.end();result.update(index=spec["index"],status=0,public_graph=topology,
  direct_gradient_words_compared=bool(spec["requires_grad"]),direct_gradient_metadata_independently_observed=False,
  same_edge_protocol_used_for_cross_edge_gradient=False)
 return result
def post_targeted(session,row,x,y,a,b,seed):
 if row["specification"]["role"]!="partial-target-alias":return
 s=session;expected=row["post_reference_ownership"]
 need(expected["count"]==2 and expected["retain_graph"] is False and expected["leaf_grad_unchanged"] is True,
  "full frozen two-return ownership specification")
 before=s.physical().public(seed)[1];before_counts=s.physical().mem.live_counts()
 response=s.frame("identity-no-retain",(141,y,seed,a,b,2,0,0))
 handles=list(struct.unpack("<2Q",response[64:]));need(handles==[seed,seed],"both returned objects are the original seed Tensor")
 after=s.physical().public(seed)[1]
 need(after[25]==((1<<32)|3) and after[27:30]==before[27:30] and s.physical().mem.live_counts()==before_counts,
  "two owned references, no additional Tensor/Storage/Version objects")
 need(expected["same_tensor_object_as_seed"]==[True,True] and expected["pairwise_same_tensor_object"] is True
  and expected["same_storage_as_seed"]==[True,True],"frozen exact object and storage identities")
 need(s.grad(x,"identity-no-grad")==None,"same-edge return never writes public leaf gradient")
 saved=s.tensor("saved-after-identity-no-retain",(107,y,2))
 s.equal(saved,expected["saved_after_identity_without_retain"],"saved-after-identity-no-retain")
 s.drop("release-first-return",seed)
 need(s.w(s.node(seed),200)==((1<<32)|2),"encoded two remaining public references")
 s.drop("release-original-seed",seed)
 need(s.w(s.node(seed),200)==1,"last surviving result restored to legacy raw1")
 s.handles.add(seed)
 s.equal(seed,expected["surviving_result_after_first_result_and_seed_released"],"surviving-second-return")
 s.backward("actual-backward-after-identity",y,seed,False)
 s.equal(s.grad(x,"after-actual"),expected["leaf_gradient_after_actual_backward"],"after-actual")
 need(type(expected["saved_after_actual_backward"])is dict,"original Saved access really refused after execution")
 s.frame("saved-after-actual-consumption",(107,y,2),"refusal",expected_status=10)
 later=expected["identity_after_actual_graph_consumption"]
 need(later["status"]=="success" and later["same_tensor_object_as_seed"] is True and
  later["same_storage_as_seed"] is True,"original same-edge return remains valid after graph consumption")
 response=s.frame("identity-after-consumption",(141,y,seed,a,0,1,0,0))
 need(struct.unpack("<Q",response[64:])==(seed,),"actual consumed-edge result identity")
 s.equal(seed,later["value"],"identity-after-consumption")
 s.frame("release-consumed-edge-return",(41,seed))
 need(s.w(s.node(seed),200)==1,"surviving original result owns exactly one reference")
