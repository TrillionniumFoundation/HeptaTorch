"""Native-only observations; actual Torch expectations are produced independently."""
def observe(api,s,c):
 owned=[];checks=[];cleanup=[];stage="create";before=None;after=None
 def keep(t):owned.append(t);return t
 def audit(label):checks.append({"stage":label,"audit":s.audit()})
 def snap(t):
  m=t.metadata()
  return {"shape":list(m.shape),"strides":list(m.strides),"numel":m.numel,"dtype":m.dtype.name,
   "element_size":m.dtype.itemsize,"storage_offset":m.storage_offset_bytes//m.dtype.itemsize,
   "storage_bytes":m.storage_bytes,"requires_grad":m.requires_grad,"is_leaf":m.is_leaf,
   "version":t._version,"data_hex":t.to_bytes().hex()}
 def both(base,target):
  bm=base.metadata();tm=target.metadata()
  checks.append({"stage":"shared_version_identity","shared":bm.version_id==tm.version_id})
  return {"base":snap(base),"target":snap(target),"shared_storage":bm.storage_id==tm.storage_id}
 def release(t):
  h=t._handle;t.release();owned.remove(t);cleanup.append({"handle":h,"status":"RELEASED"})
  try:s.native.command(96,h,4)
  except api.NativeError as exc:checks.append({"stage":"released_handle","status":"REJECTED","native_status":exc.status})
  else:checks.append({"stage":"released_handle","status":"ACCEPTED"})
  audit("after_release")
 try:
  base=keep(s.from_bytes(bytes.fromhex(c["input_hex"]),tuple(c["base_shape"]),dtype=getattr(api,c["dtype"])))
  target=base
  if c["variant"]=="offset_stride2_alias":
   stage="as_strided";target=keep(base.as_strided(tuple(c["alias_shape"]),tuple(c["alias_strides"]),c["storage_offset"]))
  stage="before";before=both(base,target);audit("before_fill")
  stage="fill";result=target.fill_(complex(c["fill_real"],c["fill_imag"]))
  stage="after";after=both(base,target);audit("after_fill")
  semantic={"status":"CAPTURED","before":before,"after":after,"fill_return_same":result is target,
   "version_delta":{"base":after["base"]["version"]-before["base"]["version"],
    "target":after["target"]["version"]-before["target"]["version"]}}
 except Exception as exc:
  semantic={"status":"RAISED","stage":stage,"before":before,"after":after,
   "error":{"class":type(exc).__name__,"message":str(exc),"native_status":getattr(exc,"status",None)}}
  try:audit("after_error")
  except Exception as error:checks.append({"stage":"after_error","audit":False,"error":type(error).__name__+": "+str(error)})
 for t in list(reversed(owned)):
  try:release(t)
  except Exception as exc:cleanup.append({"handle":t._handle,"status":"FAILED","error":type(exc).__name__+": "+str(exc)})
 return {"case_id":c["id"],"semantic":semantic,"native_checks":checks,"cleanup":cleanup}
