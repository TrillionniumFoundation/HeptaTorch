"""Fixed F32 no-grad fill alias/version and Saved-invalidation observations."""
import contextlib,struct,warnings
def observe(api,session,case):
 native=session is not None;held=[];messages=[];warnings_raw=[];checks=[];semantic={"case_id":case["id"],"geometry":case["geometry"],"kind":case["kind"],"phase":case["phase"],"no_grad":case["no_grad"]}
 def own(name,t):
  if not any(v is t for _,v in held):held.append((name,t))
  return t
 def call(name,fn):
  try:
   value=fn();return {"status":"RETURNED"},value
  except Exception as e:
   messages.append({"stage":name,"type":type(e).__name__,"message":str(e)})
   return {"status":"RAISED","type":type(e).__name__},None
 def snap(t):
  if native:
   m=t.metadata();r=session.native.command(96,t._handle,3);q=session.native.command(96,t._handle,2)
   assert r.value==m.storage_bytes==len(r.payload)and len(q.payload)==40
   dtype,width,inc,leaf,view=struct.unpack("<5Q",q.payload);assert(dtype,width,inc,leaf)==(m.dtype.value,m.dtype.itemsize,m.incarnation,int(m.is_leaf))
   return {"shape":list(m.shape),"strides":list(m.strides),"numel":m.numel,"storage_bytes":m.storage_bytes,"storage_offset_bytes":m.storage_offset_bytes,"version":m.version,"requires_grad":m.requires_grad,"is_leaf":m.is_leaf,"is_view":bool(view),"physical_hex":r.payload.hex(),"logical_hex":t.to_bytes().hex()}
  b=bytes(t.untyped_storage());logical=t.detach().reshape(-1).clone(memory_format=api.contiguous_format).view(api.uint8)
  return {"shape":list(t.shape),"strides":list(t.stride()),"numel":t.numel(),"storage_bytes":len(b),"storage_offset_bytes":t.storage_offset()*t.element_size(),"version":t._version,"requires_grad":t.requires_grad,"is_leaf":t.is_leaf,"is_view":t._is_view(),"physical_hex":b.hex(),"logical_hex":bytes(logical.tolist()).hex()}
 def sid(t):return t.metadata().storage_id if native else t.untyped_storage()._cdata
 def gradient(name,leaf):
  try:
   g=leaf.grad
   return None if g is None else snap(own(name,g))
  except Exception as e:
   messages.append({"stage":name,"type":type(e).__name__,"message":str(e)});return {"status":"RAISED","type":type(e).__name__}
 with warnings.catch_warnings(record=True)as caught:
  warnings.simplefilter("always")
  try:
   raw=bytes.fromhex(case["physical_hex"]);root=own("root",session.from_bytes(raw,(12,),dtype=api.float32)if native else api.frombuffer(bytearray(raw),dtype=api.float32))
   view=own("literal_view",root.as_strided(tuple(case["shape"]),tuple(case["strides"]),case["offset"]))
   leaf=own("leaf",view.detach().requires_grad_(True))
   target=leaf if case["kind"]=="leaf"else own("target",leaf.clone()if case["kind"]=="nonleaf"else leaf.transpose(0,1))
   alias=own("alias",target.detach());saved=own("saved",target*target)
   seed=own("seed",session.ones(tuple(saved.shape),dtype=api.float32)if native else api.ones(tuple(saved.shape),dtype=api.float32))
   semantic["alias_same_storage"]=sid(alias)==sid(target);semantic["mode_before"]=api.is_grad_enabled()
   semantic["before"]={name:snap(t)for name,t in(("root",root),("leaf",leaf),("target",target),("alias",alias))}
   if case["phase"]=="retained":
    semantic["backward_before"],_=call("backward_before",lambda:saved.backward(seed,retain_graph=True))
    semantic["gradient_before"]=gradient("gradient_before",leaf)
   with api.no_grad()if case["no_grad"]else contextlib.nullcontext():
    semantic["mode_during"]=api.is_grad_enabled();semantic["fill"],returned=call("fill",lambda:target.fill_(2))
    if semantic["fill"]["status"]=="RETURNED":semantic["fill"]["same_tensor"]=returned is target
   semantic["mode_after"]=api.is_grad_enabled()
   semantic["after_fill"]={name:snap(t)for name,t in(("root",root),("leaf",leaf),("target",target),("alias",alias))}
   semantic["backward_after"],_=call("backward_after",lambda:saved.backward(seed))
   semantic["gradient_after"]=gradient("gradient_after",leaf)
   if native:checks.append({"stage":"before_cleanup","audit":session.audit()})
  except Exception as e:
   semantic["body_error"]={"type":type(e).__name__};messages.append({"stage":"body","type":type(e).__name__,"message":str(e)})
  finally:
   released=[];cleanup=[]
   for name,t in reversed(held):
    try:
     if native:
      handle=t._handle;t.release();released.append((name,handle))
     cleanup.append({"label":name,"status":"RELEASED"})
    except Exception as e:
     cleanup.append({"label":name,"status":"RAISED","type":type(e).__name__});messages.append({"stage":"cleanup:"+name,"type":type(e).__name__,"message":str(e)})
   semantic["cleanup"]=cleanup
   if native:
    checks.append({"stage":"after_cleanup","audit":session.audit()})
    for name,handle in released:
     try:session.native.command(96,handle,0);checks.append({"stage":"released_handle","label":name,"status":"UNEXPECTED_LIVE"})
     except api.NativeError as e:checks.append({"stage":"released_handle","label":name,"status":"REJECTED","native_status":e.status})
   warnings_raw=[{"type":w.category.__name__,"message":str(w.message),"filename":w.filename,"lineno":w.lineno}for w in caught]
 return {"semantic":semantic,"native_checks":checks,"raw_exceptions":messages,"raw_warnings":warnings_raw}
