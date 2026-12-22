"""Frozen public memory-format observations; all numerical work belongs to Torch or HIA."""
import contextlib,json,struct,warnings
FORMATS=("contiguous_format","preserve_format","channels_last","channels_last_3d")
def observe(api,session,case):
 native=session is not None;spec=case["original_spec"];held=[];details=[];native_checks=[]
 def own(label,t):
  if not any(v is t for _,v in held):held.append((label,t))
  return t
 def fail(e):
  return {"status":"RAISED","type":type(e).__name__,"message":str(e)}
 def result(fn):
  try:return {"status":"RETURNED","value":fn()}
  except Exception as e:return fail(e)
 def call(t,method):
  method=getattr(t,method)
  control=case.get("control")
  if control:
   kind=control["kind"]
   if kind=="raw":
    value=object()if control.get("object")else control["value"]
    return method(memory_format=value)
   if kind=="positional":return method(api.contiguous_format)
   if kind=="two_positional":return method(api.contiguous_format,api.contiguous_format)
   if kind=="unknown_keyword":return method(memory_format=api.contiguous_format,bogus=1)
   raise AssertionError("unfrozen control")
  fmt=spec["memory_format"]
  if fmt=="omitted":return method()
  return method(memory_format=None if fmt=="none"else getattr(api,FORMATS[fmt]))
 def snapshot(t):
  if native:
   m=t.metadata();raw=session.native.command(96,t._handle,3)
   if raw.value!=m.storage_bytes or len(raw.payload)!=m.storage_bytes:raise AssertionError("complete native Storage payload")
   typed=session.native.command(96,t._handle,2)
   if len(typed.payload)!=40:raise AssertionError("complete native inspection")
   dtype,width,incarnation,leaf,view=struct.unpack("<5Q",typed.payload)
   if dtype!=m.dtype.value or width!=m.dtype.itemsize or incarnation!=m.incarnation or leaf!=int(m.is_leaf)or view not in(0,1):raise AssertionError("exact public metadata/inspection binding")
   return {"shape":list(m.shape),"strides":list(m.strides),"numel":m.numel,"storage_offset_bytes":m.storage_offset_bytes,"storage_bytes":m.storage_bytes,"version":m.version,"requires_grad":m.requires_grad,"is_leaf":m.is_leaf,"is_view":bool(view),"physical_hex":raw.payload.hex(),"logical_hex":t.to_bytes().hex()}
  raw=bytes(t.untyped_storage());width=t.element_size()
  logical=t.detach().reshape(-1).clone(memory_format=api.contiguous_format).view(api.uint8)
  return {"shape":list(t.shape),"strides":list(t.stride()),"numel":t.numel(),"storage_offset_bytes":t.storage_offset()*width,"storage_bytes":len(raw),"version":t._version,"requires_grad":t.requires_grad,"is_leaf":t.is_leaf,"is_view":t._is_view(),"physical_hex":raw.hex(),"logical_hex":bytes(logical.tolist()).hex()}
 def storage(t):return t.metadata().storage_id if native else t.untyped_storage()._cdata
 def make():
  raw=bytes.fromhex(spec["physical_hex"]);dtype=getattr(api,spec["dtype_name"])
  root=own("root",session.from_bytes(raw,(len(raw)//spec["width"],),dtype=dtype)if native else api.frombuffer(bytearray(raw),dtype=dtype))
  tmp=own("temporary_view",root.as_strided(tuple(spec["shape"]),tuple(spec["strides"]),spec["offset"]))
  t=own("input",tmp.detach())
  if spec["requires_grad"]:t.requires_grad_(True)
  return root,t
 def seed_for(t):
  n=t.numel();raw=b"".join(v.to_bytes(4,"little")for v in([0x3f800000,0xc0000000,0,0x80000000,0x3f000000]*((n+4)//5))[:n])
  if native:s=session.from_bytes(raw,tuple(t.shape),dtype=api.float32)
  elif n:s=api.frombuffer(bytearray(raw),dtype=api.float32).reshape(tuple(t.shape)).clone()
  else:s=api.empty(tuple(t.shape),dtype=api.float32)
  return own("seed",s)
 semantic={"case_id":case["id"],"original_case_index":spec["index"],"operation":case["operation"],"no_grad":case.get("no_grad",False)}
 with warnings.catch_warnings(record=True)as caught:
  warnings.simplefilter("always")
  try:
   root,t=make();semantic["before"]=snapshot(t);semantic["root_before"]=snapshot(root)
   with api.no_grad()if case.get("no_grad")else contextlib.nullcontext():
    semantic["query_first"]=result(lambda:bool(call(t,"is_contiguous")))
    semantic["query_second"]=result(lambda:bool(call(t,"is_contiguous")))
    semantic["after_queries"]=snapshot(t)
    try:
     y=own("output",call(t,case["operation"]));semantic["operation_result"]={"status":"RETURNED"}
    except Exception as e:y=None;semantic["operation_result"]=fail(e)
    if y is not None:
     semantic["output"]=snapshot(y);semantic["same_tensor"]=y is t;semantic["same_storage"]=storage(y)==storage(t)
     if case["operation"]=="contiguous":
      repetitions=[]
      for i in range(case.get("repeat",2)):
       try:
        again=own("repeat_"+str(i),call(y,"contiguous"))
        repetitions.append({"status":"RETURNED","same_tensor":again is y,"same_storage":storage(again)==storage(y)})
       except Exception as e:repetitions.append(fail(e))
      semantic["repetitions"]=repetitions;semantic["output_after_repeat"]=snapshot(y)
   semantic["input_after_operation"]=snapshot(t)
   if y is not None:
    if spec["requires_grad"]and not case.get("no_grad"):
     g=seed_for(y);semantic["seed"]=snapshot(g)
     for traversal,retain in(("first",True),("second",False)):
      try:
       y.backward(g,retain_graph=retain);semantic["backward_"+traversal]={"status":"RETURNED"}
      except Exception as e:semantic["backward_"+traversal]=fail(e)
      try:
       grad=t.grad
       if grad is None:semantic["gradient_"+traversal]=None
       else:
        own("gradient_"+traversal,grad);semantic["gradient_"+traversal]=snapshot(grad)
        if traversal=="first":first=grad
        else:semantic["same_gradient_tensor"]=grad is first
      except Exception as e:semantic["gradient_"+traversal]=fail(e)
    semantic["input_after_backward"]=snapshot(t)
    try:
     with api.no_grad():mutated=y.fill_(2)
     semantic["mutation"]={"status":"RETURNED","same_tensor":mutated is y}
    except Exception as e:semantic["mutation"]=fail(e)
    semantic["output_after_mutation"]=snapshot(y);semantic["input_after_mutation"]=snapshot(t);semantic["root_after_mutation"]=snapshot(root)
   if native:native_checks.append({"stage":"before_cleanup","audit":session.audit()})
  except Exception as e:semantic["body_error"]=fail(e)
  finally:
   released=[];cleanup=[]
   for label,t in reversed(held):
    try:
     if native:
      handle=t._handle;t.release();released.append((label,handle))
     cleanup.append({"label":label,"status":"RELEASED"})
    except Exception as e:cleanup.append({"label":label,**fail(e)})
   semantic["cleanup"]=cleanup
   if native:
    native_checks.append({"stage":"after_cleanup","audit":session.audit()})
    for label,handle in released:
     try:
      session.native.command(96,handle,0);native_checks.append({"stage":"released_handle","label":label,"status":"UNEXPECTED_LIVE"})
     except api.NativeError as e:native_checks.append({"stage":"released_handle","label":label,"status":"REJECTED","native_status":e.status})
   semantic["warnings"]=[{"category":w.category.__name__,"message":str(w.message)}for w in caught]
   details=[{"category":w.category.__name__,"message":str(w.message),"filename":w.filename,"lineno":w.lineno}for w in caught]
 return {"semantic":semantic,"native_checks":native_checks,"warning_details":details}
