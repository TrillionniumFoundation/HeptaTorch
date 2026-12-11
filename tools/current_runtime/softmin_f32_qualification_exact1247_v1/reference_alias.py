#!/usr/bin/env python3
"""Complete original forty-case observer body, reused without changing any observation."""
import warnings

def observe_alias(torch,observer,helper,spec):
 capture=lambda t:None if t is None else observer.capture(torch,t)
 x=helper.make(torch,spec["shape"],spec["strides"],spec["offset"],[0xc0000000,0xbf800000,0x80000000,0,0x3f800000,0x40000000],True)
 y=torch.nn.functional.softmin(x,dim=-1);alias=y.grad_fn._saved_result;other=y.grad_fn._saved_result
 seed=torch.ones_like(y)
 row=dict(specification=spec,initial=dict(x=capture(x),y=capture(y),alias=capture(alias),other=capture(other),
  alias_is_y=alias is y,aliases_same_tensor_object=alias is other,alias_same_grad_fn=alias.grad_fn is y.grad_fn,
  other_same_grad_fn=other.grad_fn is y.grad_fn,alias_graph=observer.graph(alias),y_graph=observer.graph(y)),
  events=[])
 def event(label,fn):
  try:
   value=fn()
   if label.startswith("gradient-") and isinstance(value,tuple):
    row.setdefault("return_reference_observations",{})[label]=dict(
     count=len(value),same_tensor_object_as_seed=[v is seed for v in value],
     same_storage_as_seed=[v.untyped_storage().data_ptr()==seed.untyped_storage().data_ptr() for v in value],
     same_version_as_seed=[v._version==seed._version for v in value],
     pairwise_same_tensor_object=[[u is v for v in value]for u in value],
     seed=capture(seed),requires_grad=[v.requires_grad for v in value])
   if isinstance(value,tuple):value=[capture(t)for t in value]
   elif isinstance(value,torch.Tensor):value=capture(value)
   row["events"].append(dict(label=label,status="success",value=value))
  except Exception as e:row["events"].append(dict(label=label,status="refusal",error=dict(type=type(e).__name__,message=str(e))))
 def gradients():
  with warnings.catch_warnings():
   warnings.simplefilter("ignore")
   return dict(root=capture(x.grad),y=capture(y.grad)if y is not None else None,alias=capture(alias.grad),other=capture(other.grad))
 role=spec["role"]
 if role=="shared-retain-hooks":
  y.retain_grad();alias.retain_grad();other.retain_grad()
  event("backward-original",lambda:y.backward(seed,retain_graph=True));row["after_original"]=gradients()
  event("backward-alias",lambda:alias.backward(seed));row["after_alias"]=gradients()
 elif role=="detach-only-alias":
  event("detach-alias-in-place",lambda:alias.detach_());row["after_detach"]=dict(y=capture(y),alias=capture(alias),other=capture(other),alias_graph=observer.graph(alias),y_graph=observer.graph(y))
  event("backward-detached-alias",lambda:alias.backward(seed));event("backward-original",lambda:y.backward(seed));row["after_original"]=gradients()
 elif role=="partial-target-alias":
  event("gradient-original-wrt-alias",lambda:torch.autograd.grad(y,alias,seed,retain_graph=True,allow_unused=True))
  event("gradient-alias-wrt-original",lambda:torch.autograd.grad(alias,y,seed,retain_graph=True,allow_unused=True))
  event("gradient-original-wrt-both-aliases",lambda:torch.autograd.grad(y,(alias,other),seed,retain_graph=True,allow_unused=True))
 elif role=="release-original":
  y=None
  event("surviving-alias-first",lambda:alias.backward(seed,retain_graph=True));row["after_first"]=gradients()
  event("other-alias-final",lambda:other.backward(seed));row["after_final"]=gradients()
  event("first-alias-after-shared-consumption",lambda:alias.backward(seed))
 elif role=="all-three-join":
  y.retain_grad();alias.retain_grad();other.retain_grad()
  joined=y+alias+other;row["joined"]=capture(joined)
  event("joined-backward",lambda:joined.backward(seed));row["after_join"]=gradients()
 elif role=="saved-getter-after-consumption":
  event("final-original",lambda:y.backward(seed))
  event("saved-getter-after-consumption",lambda:y.grad_fn._saved_result)
  event("held-alias-after-consumption",lambda:alias.backward(seed))
 elif role=="independent-requires-leaf-refusal":
  event("disable-nonleaf-alias",lambda:alias.requires_grad_(False))
  row["after_refusal"]=dict(y=capture(y),alias=capture(alias),other=capture(other))
  event("original-backward",lambda:y.backward(seed));row["after_original"]=gradients()
 elif role=="alias-no-grad-mutation":
  with torch.no_grad():alias.add_(1)
  row["after_mutation"]=dict(y=capture(y),alias=capture(alias),other=capture(other))
  event("original-version-refusal",lambda:y.backward(seed))
  event("other-version-refusal",lambda:other.backward(seed));row["after_refusals"]=gradients()
 else:raise AssertionError("undeclared role")
 if role=="partial-target-alias":
  out0,out1=torch.autograd.grad(y,(alias,other),seed,retain_graph=False,allow_unused=True)
  extra=dict(count=2,retain_graph=False,same_tensor_object_as_seed=[out0 is seed,out1 is seed],
   pairwise_same_tensor_object=out0 is out1,
   same_storage_as_seed=[out0.untyped_storage().data_ptr()==seed.untyped_storage().data_ptr(),
    out1.untyped_storage().data_ptr()==seed.untyped_storage().data_ptr()],
   leaf_grad_unchanged=x.grad is None,
   saved_after_identity_without_retain=capture(y.grad_fn._saved_result))
  out0=None;seed=None
  extra["surviving_result_after_first_result_and_seed_released"]=capture(out1)
  y.backward(out1)
  extra["leaf_gradient_after_actual_backward"]=capture(x.grad)
  try:y.grad_fn._saved_result;extra["saved_after_actual_backward"]="accessible"
  except Exception as error:extra["saved_after_actual_backward"]=dict(type=type(error).__name__,message=str(error))
  try:
   after=torch.autograd.grad(y,alias,out1,retain_graph=False,allow_unused=True)[0]
   extra["identity_after_actual_graph_consumption"]=dict(status="success",same_tensor_object_as_seed=after is out1,
    same_storage_as_seed=after.untyped_storage().data_ptr()==out1.untyped_storage().data_ptr(),value=capture(after))
  except Exception as error:
   extra["identity_after_actual_graph_consumption"]=dict(status="refusal",type=type(error).__name__,message=str(error))
  row["post_reference_ownership"]=extra
 return row
