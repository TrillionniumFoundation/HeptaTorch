"""Independent gradient layout warning timing and process-once observations."""
import struct,warnings
def observe(api,session,case):
 native=session is not None;held=[];checks=[];errors=[]
 semantic={"group_id":case["id"],"shape":case["shape"],"strides":case["strides"],"operation":case["operation"],"steps":[]}
 def own(label,t):
  if not any(x is t for _,x in held):held.append((label,t))
  return t
 def snap(t):
  if native:
   m=t.metadata();return {"shape":list(m.shape),"strides":list(m.strides),"version":m.version,"dtype":m.dtype.name,"requires_grad":m.requires_grad,"is_leaf":m.is_leaf,"logical_hex":t.to_bytes().hex()}
  logical=t.detach().reshape(-1).clone(memory_format=api.contiguous_format).view(api.uint8)
  return {"shape":list(t.shape),"strides":list(t.stride()),"version":t._version,"dtype":str(t.dtype).split(".")[-1],"requires_grad":t.requires_grad,"is_leaf":t.is_leaf,"logical_hex":bytes(logical.tolist()).hex()}
 def warnings_of(rows):return [{"category":w.category.__name__,"message":str(w.message)}for w in rows]
 try:
  raw=bytes.fromhex(case["physical_hex"])
  root=own("root",session.from_bytes(raw,(24,),dtype=api.float32)if native else api.frombuffer(bytearray(raw),dtype=api.float32))
  view=own("view",root.as_strided(tuple(case["shape"]),tuple(case["strides"]),0))
  leaf=own("leaf",view.detach().requires_grad_(True))
  target=leaf if case["operation"]=="leaf"else own("target",leaf.clone()if case["operation"]=="clone"else leaf*leaf)
  seed=own("seed",session.ones(tuple(target.shape),dtype=api.float32)if native else api.ones(tuple(target.shape),dtype=api.float32))
  semantic["leaf_before"]=snap(leaf);semantic["seed"]=snap(seed);last=None
  for step in range(case["backwards"]):
   item={"step":step+1}
   with warnings.catch_warnings(record=True)as caught:
    warnings.simplefilter("always")
    try:target.backward(seed,retain_graph=True);item["backward"]={"status":"RETURNED"}
    except Exception as e:item["backward"]={"status":"RAISED","type":type(e).__name__,"message":str(e)}
   item["backward_warnings"]=warnings_of(caught)
   with warnings.catch_warnings(record=True)as caught_get:
    warnings.simplefilter("always")
    try:
     gradient=leaf.grad;repeat=leaf.grad
     item["getter_same_object"]=gradient is repeat;item["gradient_same_as_previous"]=last is None or gradient is last
     item["gradient"]=None if gradient is None else snap(own("gradient",gradient));last=gradient
    except Exception as e:item["getter_error"]={"type":type(e).__name__,"message":str(e)}
   item["getter_warnings"]=warnings_of(caught_get);semantic["steps"].append(item)
  semantic["leaf_after"]=snap(leaf)
  if native:checks.append({"stage":"before_cleanup","audit":session.audit()})
 except Exception as e:semantic["body_error"]={"type":type(e).__name__,"message":str(e)}
 finally:
  cleanup=[];released=[]
  for label,t in reversed(held):
   try:
    if native:handle=t._handle;t.release();released.append((label,handle))
    cleanup.append({"label":label,"status":"RELEASED"})
   except Exception as e:cleanup.append({"label":label,"status":"RAISED","type":type(e).__name__,"message":str(e)})
  semantic["cleanup"]=cleanup
  if native:
   checks.append({"stage":"after_cleanup","audit":session.audit()})
   for label,handle in released:
    try:session.native.command(96,handle,0);checks.append({"stage":"released_handle","label":label,"status":"UNEXPECTED_LIVE"})
    except api.NativeError as e:checks.append({"stage":"released_handle","label":label,"status":"REJECTED","native_status":e.status})
 return {"semantic":semantic,"native_checks":checks}
