"""Replay every original client-model predicate under the outer SOURCE resource gate."""
import ast,base64,hashlib,importlib,json,math,os,pathlib,resource,signal,stat,struct,sys,textwrap,threading,time,types,warnings,zlib
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=P(e["path"]);assert p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents))
 with p.open("rb") as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode);b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k] for k in ("bytes","sha256")},e["path"]
 return b
def put(name,b):
 if not isinstance(b,bytes):b=enc(b)
 p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 files[name]=dict(path=str(p),**pin(b));return files[name]
def pointer(v,p):
 for k in p.split("/")[1:]:v=v[int(k)] if isinstance(v,list) else v[k.replace("~1","/").replace("~0","~")]
 return v
def main():
 ix_raw=read(spec["parent_source_index"]);ix=json.loads(ix_raw)
 selected_raw=read(cfg["selected"]);selected=json.loads(selected_raw)
 wanted={x["case_id"] for x in fields["cases"]};assert len(wanted)==160 and fields["field_count"]==1428
 selected={r["case_id"]:r for r in selected["rows"] if r["case_id"] in wanted};assert set(selected)==wanted
 records={}
 for r in fields["cases"]:
  cid=r["case_id"];entry=selected[cid]
  decoded={}
  for name in ("plan","reference","observed","differences"):
   raw=entry[name]["whole_utf8"].encode();assert pin(raw)=={k:entry[name][k] for k in ("bytes","sha256")}
   decoded[name]=json.loads(raw)
  assert decoded["plan"]==r["case"] and len(decoded["plan"]["backward"])==3
  for d in r["fields"]:
   assert d["path"].endswith(("/error/message","/error/type","/error/qualified_type"))
   assert pointer(decoded["observed"],d["path"])==d["actual"] and pointer(decoded["reference"],d["path"])==d["expected"]
  records[cid]=decoded
 complete=[];counts={};changes={}
 for role,part in spec["clients"].items():
  original=read(part["source_file"]);before=original.decode();after=before
  for name in ("backward","physical_backward_metadata"):
   pair=part[name]
   for k in ("before","after"):assert pin(pair[k]["whole_utf8"].encode())=={n:pair[k][n] for n in ("bytes","sha256")}
   a=pair["before"]["whole_utf8"];b=pair["after"]["whole_utf8"];assert after.count(a)==1
   after=after.replace(a,b,1)
  restored=after
  for name in reversed(("backward","physical_backward_metadata")):
   pair=part[name];assert restored.count(pair["after"]["whole_utf8"])==1
   restored=restored.replace(pair["after"]["whole_utf8"],pair["before"]["whole_utf8"],1)
  assert restored==before
  ast.parse(before);ast.parse(after);compile(after,str(out/(role+"/_tensor.py")),"exec")
  put(role+"/ORIGINAL_tensor.py",original);put(role+"/_tensor.py",after.encode())
  changes[role]=dict(before=pin(original),after=pin(after.encode()),whole_inverse=True)
  support={}
  for name,e in ix[role].items():support[name]=pin(read(e))
  for name in list(sys.modules):
   if name=="heptatorch" or name.startswith("heptatorch."):del sys.modules[name]
  package=types.ModuleType("heptatorch");package.__path__=[str(P(ix[role]["heptatorch/_tensor.py"]["path"]).parent)];sys.modules["heptatorch"]=package
  module=importlib.import_module("heptatorch._tensor")
  NativeError=module.NativeError;ProtocolError=module.ProtocolError
  def compiled(method,helper):
   ns=dict(module.__dict__)
   exec(compile(helper,"<physical-helper>","exec"),ns)
   exec(compile(textwrap.dedent(method),"<backward-method>","exec"),ns)
   return ns["backward"]
  old=compiled(part["backward"]["before"]["whole_utf8"],part["physical_backward_metadata"]["before"]["whole_utf8"])
  new=compiled(part["backward"]["after"]["whole_utf8"],part["physical_backward_metadata"]["after"]["whole_utf8"])
  def meta(snap):
   dtype=module.DType[snap["dtype"].removeprefix("torch.")];shape=tuple(snap["shape"]);strides=tuple(snap["strides"])
   offset=snap.get("storage_offset",0);n=math.prod(shape);end=offset+sum((n-1)*s for n,s in zip(shape,strides))+1 if n else offset
   return module.TensorMetadata(shape,strides,n,dtype,bool(snap["requires_grad"]),bool(snap["is_leaf"]),1,101,102,snap.get("version",0),offset*dtype.itemsize,max(end,n)*dtype.itemsize)
  class FakeTensor:
   def __init__(self,session,handle,snap):
    self._session=session;self.handle=handle;self.m=meta(snap);self._rankn=len(self.m.shape)>4
    self.dtype=self.m.dtype;self.ndim=len(self.m.shape);self.requires_grad=self.m.requires_grad;self.is_leaf=self.m.is_leaf
    session.tensors[handle]=self
   def metadata(self):return self.m
   def _metadata_native(self):return self.m
   def _copy_saved_failure_message(self):return None
   def _saved_failure_message(self):return None
  class FakeSession:
   def __init__(self,status,semantic=False,original_partial=False,corrupt=None):
    self._gate=threading.RLock();self._requires_partial_backward=original_partial;self.native=self;self.tensors={};self.status=status;self.semantic=semantic;self.corrupt=corrupt;self.trace=[]
   def _handle(self,t):
    assert t._session is self and self.tensors[t.handle] is t
    return t.handle
   def _take_gradient_layout_warning(self):return None
   def command(self,op,*args):
    assert self._gate._is_owned();self.trace.append([op,*args])
    if op in (57,58):
     assert len(args)==3 and args[0]==1 and args[1] in (0,2) and args[2] in (0,1)
     if self.status and not (self.semantic and op==58):raise NativeError(self.status)
     value=self.status if self.semantic else 0
     return types.SimpleNamespace(value=value,payload=struct.pack("<4Q",value,0,0,0) if op==58 else b"")
    assert op in (96,13,147),"unexpected mutation or query"
    handle=args[2] if op==147 else args[0];m=self.tensors[handle].m;code=m.dtype.value;width=m.dtype.itemsize
    if self.corrupt=="query_failure":raise NativeError(5)
    if op==96:
     assert args==(handle,6),"rebasing query forbidden"
     words=[code,width,1,int(m.is_leaf),0];value=code
     if self.corrupt=="width":words[1]+=1
     elif self.corrupt=="incarnation":words[2]=0
     elif self.corrupt=="leaf":words[3]=3
     elif self.corrupt=="view":words[4]=2
     elif self.corrupt=="dtype":words[0]=999
     payload=struct.pack("<5Q",*words)
     if self.corrupt=="short":payload=payload[:-1]
     return types.SimpleNamespace(value=value,payload=payload)
    if op==13:
     words=[len(m.shape),m.numel,int(m.requires_grad),*m.shape,*([0]*(4-len(m.shape))),*m.strides,*([0]*(4-len(m.strides))),m.storage_id,m.version_id,m.version,m.storage_offset_bytes,m.storage_bytes]
     assert len(words)==16
     return types.SimpleNamespace(value=handle,payload=struct.pack("<16Q",*words))
    assert args==(1,2,handle)
    words=[1,code,len(m.shape),m.numel,m.storage_offset_bytes//width,m.storage_bytes//width,m.storage_id,m.version_id,m.version,int(m.requires_grad),0,0,0,0,*m.shape,*m.strides]
    return types.SimpleNamespace(value=handle,payload=struct.pack("<"+str(len(words))+"Q",*words))
  FakeTensor,FakeSession=WARNING_ADAPTER.bind(module,FakeTensor,FakeSession,meta)
  warning_inspections=[]
  def run(fn,snapshot,seed,status,retain=False,record_plan=None,**options):
   session=FakeSession(status,record_plan=record_plan,**options);t=FakeTensor(session,1,snapshot);g=FakeTensor(session,2,seed) if seed is not None else None
   session.requires_warning_inspection=(fn is not old)
   with warnings.catch_warnings(record=True) as got:
    warnings.simplefilter("always")
    try:
     result=fn(t,g,retain_graph=retain)
     observed={"kind":"value","value":result,"warnings":[]}
    except Exception as e:
     observed={"kind":"error","error":{"message":str(e),"type":type(e).__name__,"qualified_type":type(e).__module__+"."+type(e).__qualname__},"warnings":[]}
    observed["warnings"]=[str(x.message) for x in got]
   assert sum(x[0] in (57,58) for x in session.trace)==1,(module.__file__,record_plan,snapshot,seed,status,observed,session.trace,session.frames,session.events)
   assert all(x[0] in (57,58,96,13,147) for x in WARNING_ADAPTER.application_trace(session.trace))
   inspection=session.validate_completed_inspection()
   inspection["original_input"]=dict(output=snapshot,seed=seed,status=status,retain_graph=retain,record_plan=record_plan)
   inspection["method_role"]="original_before" if fn is old else "current_after" if fn is new else "current_after_mutant"
   warning_inspections.append(inspection)
   return observed,session.trace
  fixed=[];changed_fields=0
  for cid,rec in sorted(records.items()):
   actual=rec["observed"];reference=rec["reference"]
   for index,(a,e,plan) in enumerate(zip(actual["backward"],reference["backward"],rec["plan"]["backward"])):
    snapshot=a["before"]["output"]["value"];seed=a["seed"]["value"]
    status=int(a["result"]["error"]["message"].split("status ",1)[1].split(":",1)[0]) if a["result"]["kind"]=="error" else 0
    old_result,old_trace=run(old,snapshot,seed,status,plan["retain_graph"],record_plan=rec["plan"])
    new_result,new_trace=run(new,snapshot,seed,status,plan["retain_graph"],record_plan=rec["plan"])
    assert old_result in (a["result"],e["result"]),(role,cid,index,"baseline",old_result,a["result"],e["result"])
    assert new_result==e["result"],(role,cid,index,"candidate",new_result,e["result"])
    assert WARNING_ADAPTER.application_trace(old_trace)[0]==WARNING_ADAPTER.application_trace(new_trace)[0]
    changed_fields+=sum(old_result.get("error",{}).get(k)!=new_result.get("error",{}).get(k) for k in ("message","type","qualified_type"))
    fixed.append(dict(case_id=cid,backward_index=index,old=old_result,candidate=new_result,expected=e["result"],old_trace=old_trace,candidate_trace=new_trace))
  assert len(fixed)==480 and changed_fields==216
  def snap(dtype,rank=1,requires=True,leaf=True,shape=None):
   shape=shape or ([1]*(rank-1)+[2]);strides=[];n=1
   for d in reversed(shape):strides.insert(0,n);n*=d
   return dict(dtype="torch."+dtype,shape=shape,strides=strides,requires_grad=requires,is_leaf=leaf,version=0,storage_offset=0)
  dtypes=("float32","bool","int64","float64","float16","bfloat16","complex64","complex128")
  stable=[];negative=[];malformed=[];semantic=[]
  for dtype in dtypes:
   for status in (0,1,3,4,6,8,9,10,12,63272,64114):
    s=snap(dtype);a=run(old,s,s,status);b=run(new,s,s,status)
    assert a[0]==b[0] and WARNING_ADAPTER.application_trace(a[1])==WARNING_ADAPTER.application_trace(b[1]),(role,dtype,status,a,b)
    stable.append(dict(dtype=dtype,status=status,result=b[0],trace=b[1]))
   for requires,leaf in ((True,True),(True,False),(False,False)):
    s=snap(dtype,rank=5,requires=requires,leaf=leaf);a=run(old,s,s,7);b=run(new,s,s,7)
    assert a[0]==b[0],(role,"negative",dtype,requires,leaf,a,b)
    negative.append(dict(dtype=dtype,requires_grad=requires,is_leaf=leaf,result=b[0],trace=b[1]))
  status5_negative=[]
  for dtype in dtypes:
   for requires,leaf in ((True,True),(True,False),(False,False)):
    s=snap(dtype,rank=5,requires=requires,leaf=leaf);a=run(old,s,s,5);b=run(new,s,s,5)
    assert a[0]==b[0] and WARNING_ADAPTER.application_trace(a[1])[0]==WARNING_ADAPTER.application_trace(b[1])[0],(role,"status5-negative",dtype,requires,leaf,a,b)
    status5_negative.append(dict(dtype=dtype,requires_grad=requires,is_leaf=leaf,result=b[0],trace=b[1]))
  s=snap("float16",requires=False)
  for corruption in ("short","width","incarnation","leaf","view","dtype"):
   b=run(new,s,s,7,corrupt=corruption)
   assert b[0]["error"]["type"]=="ProtocolError",(role,corruption,b)
   malformed.append(dict(corruption=corruption,result=b[0],trace=b[1]))
  b=run(new,s,s,7,corrupt="query_failure");assert b[0]==run(old,s,s,7,corrupt="query_failure")[0]
  malformed.append(dict(corruption="query_failure",result=b[0],trace=b[1]))
  if role=="client14":
   for dtype in ("float16","bfloat16","float64"):
    for status in (2,5,7):
     s=snap(dtype,requires=(status==2),leaf=(status!=2));g=snap(dtype,shape=[3] if status==2 else [2])
     a=run(old,s,g,status,semantic=True,original_partial=True);b=run(new,s,g,status,semantic=True,original_partial=True)
     if status==2:expected="Mismatch in shape: grad_output[0] has a shape of torch.Size([3]) and output[0] has a shape of torch.Size([2])."
     else:expected="element 0 of tensors does not require grad and does not have a grad_fn"
     if expected is None:assert a[0]==b[0] and WARNING_ADAPTER.application_trace(a[1])==WARNING_ADAPTER.application_trace(b[1])
     else:assert b[0]["error"]==dict(type="RuntimeError",qualified_type="builtins.RuntimeError",message=expected),(dtype,status,b)
     semantic.append(dict(dtype=dtype,status=status,old=a,candidate=b))
  method=part["backward"]["after"]["whole_utf8"];helper=part["physical_backward_metadata"]["after"]["whole_utf8"]
  status_name="error.status" if role=="canonical_client14" else "failure_status"
  mutations=[]
  fixtures=[
   ("missing_status7",method.replace("or "+status_name+" in (5, 7):","or "+status_name+" == 5:",1),helper,2377,None),
   ("requires_guard",method.replace("not output_metadata.requires_grad","True",1),helper,None,snap("float32",requires=True,leaf=True)),
   ("leaf_guard",method.replace("and output_metadata.is_leaf):","and True):",1),helper,None,snap("float32",requires=False,leaf=False)),
   ("f64_gate",method.replace("f64_output=("+status_name+" == 2)","f64_output=False",1),helper,2786,None),
   ("shape_guard",method.replace("gradient_metadata.shape != output_metadata.shape","False",1),helper,2786,None),
   ("complexity_guard",method,helper.replace("and not (f64_output and dtype is float64)","and not False",1),2787,None)]
  for label,m,h,cid,custom in fixtures:
   assert m!=method or h!=helper
   mutant=compiled(m,h)
   if cid is not None:
    rec=records[cid];a=rec["observed"]["backward"][0];s=a["before"]["output"]["value"];g=a["seed"]["value"];status=2 if cid in (2786,2787) else 7
    wanted_result=rec["reference"]["backward"][0]["result"];got=run(mutant,s,g,status,a["retain_graph"])[0]
   else:
    wanted_result=run(old,custom,custom,7)[0];got=run(mutant,custom,custom,7)[0]
   assert got!=wanted_result,(role,label,"mutation escaped")
   mutations.append(dict(mutation=label,rejected=True,result=got,required=wanted_result))
  counts[role]=dict(original_cases=160,original_backward_calls=480,original_error_fields=1428,changed_error_fields_since_b85abd37=changed_fields,unchanged_successful_calls=4,unchanged_path_controls=len(stable),negative_requires_leaf_controls=len(negative),additional_status5_negative_controls=len(status5_negative),malformed_or_failed_query_controls=len(malformed),partial_semantic_controls=len(semantic),rejected_mutations=len(mutations))
  complete.append(dict(role=role,counts=counts[role],fixed=fixed,unchanged_paths=stable,negative_requires_leaf=negative,additional_status5_negatives=status5_negative,malformed_metadata=malformed,partial_semantic=semantic,mutations=mutations,support_inputs=support,complete_warning_inspection_prefixes=warning_inspections))
  assert read(part["source_file"])==original
 assert "torch" not in sys.modules
 raw=enc(dict(schema="r47.diagnostics160.client-model-complete.v1",clients=complete,model_only=True,native_executed=False,Torch_executed=False))
 return raw,counts,changes

def verify(spec_raw,fields_raw,selected_entry,output):
 global cfg,spec,fields,out,files,started
 cfg={"selected":selected_entry}
 spec=json.loads(spec_raw);fields=json.loads(fields_raw)
 out=P(output);assert not out.exists();out.mkdir(parents=True)
 files={};started=time.monotonic()
 return main()
