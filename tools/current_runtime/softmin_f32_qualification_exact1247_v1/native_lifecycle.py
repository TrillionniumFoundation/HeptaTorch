#!/usr/bin/env python3
"""Entire frozen40/110 model case loops; actual public transport replaces the HIA interpreter."""
import json,struct

def need(v,message):
 if not v:raise AssertionError(message)

def execute_aliases(state,native,reference,counters):
 results=[];ns=state["native_session"];gate=state["gate"]
 Session=lambda label:state["native_session"].Session(state,native,row,counters,label)
 for index,row in enumerate(reference):
  spec=row["specification"];s=Session("alias-%02d-%s-%s"%(index,spec["name"],spec["role"]))
  x=s.shaped("input",spec["shape"],spec["strides"],spec["offset"],[0xc0000000,0xbf800000,0x80000000,0,0x3f800000,0x40000000],True)
  y=s.tensor("softmin",(3,65563,x,(1<<64)-1));a=s.tensor("saved-alias",(107,y,2));b=s.tensor("saved-other",(107,y,2))
  numel=1
  for size in spec["shape"]:numel*=size
  seed=s.factory("seed",spec["shape"],[0x3f800000]*numel)
  for name,h in (("x",x),("y",y),("alias",a),("other",b)):s.equal(h,row["initial"][name],"initial-"+name)
  ns=[s.node(h)for h in (y,a,b)];origins=[s.origin(n)for n in ns]
  need(len(set(origins))==1 and origins[0]>0 and len(set(ns))==3,"real shared SoftmaxBackward node with three distinct public Tensor objects")
  gate.public_composition(s,y,x,row["initial"]["y_graph"])
  gate.public_composition(s,a,x,row["initial"]["alias_graph"])
  need(row["initial"]["alias_is_y"] is False and row["initial"]["aliases_same_tensor_object"] is False and row["initial"]["alias_same_grad_fn"] is True and row["initial"]["other_same_grad_fn"] is True,"complete frozen distinct Tensor/shared backward identity")
  role=spec["role"]
  if role=="shared-retain-hooks":
   for h in (y,a,b):s.retain(h)
   s.backward("backward-original",y,seed,True);s.gradients(x,y,a,b,row["after_original"],"after-original")
   s.backward("backward-alias",a,seed,False);s.gradients(x,y,a,b,row["after_alias"],"after-alias")
  elif role=="detach-only-alias":
   s.frame("detach-alias-in-place",(101,a))
   for name,h in (("y",y),("alias",a),("other",b)):s.equal(h,row["after_detach"][name],"after-detach-"+name)
   s.backward("backward-detached-alias",a,seed,False,"refusal");s.backward("backward-original",y,seed,False)
   s.gradients(x,y,a,b,row["after_original"],"after-original")
  elif role=="partial-target-alias":
   for i,(out,targets) in enumerate(((y,[a]),(a,[y]),(y,[a,b]))):
    r=s.frame("identity-grad-"+str(i),(141,out,seed,targets[0],targets[1]if len(targets)==2 else 0,len(targets),1,0))
    hs=list(struct.unpack("<"+"Q"*len(targets),r[64:]));need(hs==[seed]*len(targets),"same Tensor object result")
    gate.same_edge_return_observation(s,row["return_reference_observations"][row["events"][i]["label"]],hs,seed)
    for j,h in enumerate(hs):s.equal(h,row["events"][i]["value"][j],"identity-result-%d-%d"%(i,j));s.frame("drop-result-%d-%d"%(i,j),(41,h))
    need(s.w(s.node(seed),200)==1,"raw1 after returned references released")
  elif role=="release-original":
   s.drop("release-original",y);y=None
   s.backward("surviving-alias-first",a,seed,True);s.gradients(x,y,a,b,row["after_first"],"after-first")
   s.backward("other-alias-final",b,seed,False);s.gradients(x,y,a,b,row["after_final"],"after-final")
   s.backward("first-alias-after-shared-consumption",a,seed,False,"refusal")
  elif role=="all-three-join":
   for h in(y,a,b):s.retain(h)
   join0=s.tensor("join-first",(2,1,y,a));joined=s.tensor("join-second",(2,1,join0,b));s.equal(joined,row["joined"],"joined")
   s.backward("joined-backward",joined,seed,False);s.gradients(x,y,a,b,row["after_join"],"after-join")
  elif role=="saved-getter-after-consumption":
   s.backward("final-original",y,seed,False)
   s.frame("saved-getter-after-consumption",(107,y,2),"refusal")
   s.backward("held-alias-after-consumption",a,seed,False,"refusal")
  elif role=="independent-requires-leaf-refusal":
   s.frame("disable-nonleaf-alias",(90,a,0),"refusal")
   for name,h in(("y",y),("alias",a),("other",b)):s.equal(h,row["after_refusal"][name],"after-refusal-"+name)
   s.backward("original-backward",y,seed,False);s.gradients(x,y,a,b,row["after_original"],"after-original")
  elif role=="alias-no-grad-mutation":
   s.frame("alias-mutation",(95,a,0x3f800000))
   for name,h in(("y",y),("alias",a),("other",b)):s.equal(h,row["after_mutation"][name],"after-mutation-"+name)
   s.backward("original-version-refusal",y,seed,False,"refusal");s.backward("other-version-refusal",b,seed,False,"refusal")
   s.gradients(x,y,a,b,row["after_refusals"],"after-refusals")
  else:raise AssertionError("unlisted frozen alias role")
  gate.post_targeted(s,row,x,y,a,b,seed)
  results.append(s.end())
  if(index+1)%8==0:print(json.dumps(dict(stage="alias",completed=index+1,total=40)),flush=True)
 return results

def execute_lifecycle(state,native,lifecycle,counters):
 results=[];ns=state["native_session"];view=ns.view
 Session=lambda label:state["native_session"].Session(state,native,row,counters,label)
 for index,row in enumerate(lifecycle):
  spec=row["specification"];s=Session("life-%03d-%s-%s"%(index,spec["geometry"],spec["kind"]));shape=spec["shape"];strides=spec["strides"];off=spec["offset"];count=1
  for size in shape:count*=size
  span=max(1,off+1+(sum((d-1)*st for d,st in zip(shape,strides))if count else 0))
  x=s.factory("root",[span],[spec["input_words"][i%len(spec["input_words"])]for i in range(span)],1)
  q=view(x,shape,strides,off);v=s.tensor("view",struct.unpack("<8Q",q[32:96]),q[96:]);s.retain(v)
  seed=s.shaped("seed",shape,spec["seed_strides"],spec["seed_offset"],spec["seed_words"])
  for h,key in((x,"root"),(v,"input"),(seed,"seed")):s.equal(h,row[key],"initial-"+key)
  y=s.tensor("softmin",(140,v,spec["dimension_u64"],0)if spec["kind"]=="no-grad"else(3,65563,v,spec["dimension_u64"]));s.equal(y,row["output"],"output")
  saved=None
  if spec["kind"]!="no-grad":
   saved=s.tensor("saved-result",(107,y,2));s.equal(saved,row["saved_result"],"saved-result")
  def snap(expected,label):
   s.equal(x,expected["root"],label+"-root");s.equal(seed,expected["seed"],label+"-seed")
   s.equal(s.grad(x,label+"-root-grad"),expected["root_gradient"],label+"-root-grad")
   s.equal(s.grad(v,label+"-retained")if v is not None else None,expected["retained_gradient"],label+"-retained")
  def event(i,target,retain):
   e=row["events"][i];snap(e["before"],"event%d-before"%i);s.backward(e["label"],target,seed,retain,e["status"]);snap(e["after"],"event%d-after"%i)
  role=spec["kind"]
  if role in("input-version","metadata-after-input-mutation","gradfn-after-input-mutation","same-view-reforward"):
   s.frame("root-mutation",(95,x,0x3f800000));s.equal(x,row["mutated_root"],"mutated-root")
   if role=="metadata-after-input-mutation":s.frame("read-view-metadata",(13,v,0));s.equal(v,row["metadata_read_after_mutation"],"metadata-after-mutation")
   if role=="gradfn-after-input-mutation":s.frame("read-view-gradfn",(13,v,1))
   if role=="same-view-reforward":
    newer=s.tensor("new-softmin",(3,65563,v,spec["dimension_u64"]));s.equal(newer,row["new_output"],"new-output");event(0,y,True);event(1,newer,False)
   else:event(0,y,False)
  elif role in("output-version","saved-result-version"):
   s.frame("saved-output-mutation",(95,y if role=="output-version"else saved,0x3f800000));s.equal(y,row["mutated_output"],"mutated-output");s.equal(saved,row["mutated_saved"],"mutated-saved");event(0,y,False)
  elif role=="retained-repeat":
   event(0,y,True);oldroot=s.grad(x,"held-root");oldview=s.grad(v,"held-view")
   event(1,y,True);s.equal(oldroot,row["held_first_root_gradient"],"held-root-after-repeat");s.equal(oldview,row["held_first_view_gradient"],"held-view-after-repeat")
   need((s.grad(x,"repeat-root") == oldroot)==row["root_gradient_identity_preserved"],"root grad public object identity")
   need((s.grad(v,"repeat-view") == oldview)==row["view_gradient_identity_preserved"],"view grad public object identity")
   event(2,y,False)
  elif role=="freed-graph":event(0,y,False);event(1,y,False)
  elif role=="release-input":s.drop("release-view",v);v=None;event(0,y,False)
  elif role=="release-output-saved":s.drop("release-output",y);y=None;event(0,saved,False)
  elif role=="no-grad":
   yn=s.node(y);need(s.w(yn,32)==0 and s.w(yn,40)==0 and s.w(yn,296)==0,"no-grad produced no graph or Saved, input requires unchanged")
   need(s.w(s.node(v),32)==1,"no-grad does not toggle input requires")
   event(0,y,False)
  else:raise AssertionError("unlisted frozen lifecycle role")
  snap(row["final"],"final");results.append(s.end())
  if(index+1)%11==0:print(json.dumps(dict(stage="lifecycle",completed=index+1,total=110)),flush=True)
 return results
