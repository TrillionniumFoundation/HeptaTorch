"""Current warning inspection fixture: real client graph readers, exact modeled frames and balanced temporary leases."""
import copy,struct,types,weakref
def need(v,m):
 if not v:raise AssertionError(m)
def application_trace(trace):
 indices=[i for i,x in enumerate(trace)if x[0]in(57,58)]
 need(len(indices)==1,"one and only one original backward mutation frame")
 return trace[indices[0]:]
def metadata_trace(t):
 return [[96,t.handle,6]]+([[147,1,2,t.handle],[96,t.handle,6]]if t._rankn else[[13,t.handle]])
def bind(module,OriginalTensor,OriginalSession,meta):
 need("complex32-allocation"not in module._TRANSPOSE_WARNED,"fresh current warning state; no already-emitted shortcut")
 class Tensor(OriginalTensor):
  grad_fn=module.Tensor.grad_fn
  def __init__(self,session,handle,snap):
   super().__init__(session,handle,snap);self._released=False;self._graph_variable_finalizer=None
  def _metadata_native(self,*,physical=False):
   if physical:
    need(hasattr(module.Tensor,"_metadata_native"),"matching physical Tensor metadata method")
    return module.Tensor._metadata_native(self,physical=True)
   return OriginalTensor._metadata_native(self)
  @property
  def grad(self):
   raise AssertionError("original160 diagnostic fixtures do not admit complex32 gradient allocation")
 class Session(OriginalSession):
  _sync_native_graph_owners=module.TensorSession._sync_native_graph_owners
  _clear_native_graph_owners=module.TensorSession._clear_native_graph_owners
  _release_owned_public_reference=module.TensorSession._release_owned_public_reference
  def __init__(self,status,*,record_plan=None,**options):
   super().__init__(status,**options)
   self.record_plan=copy.deepcopy(record_plan);self._grad_nodes=weakref.WeakValueDictionary();self._native_graph_owners={};self._tensors=self.tensors
   self._closing_graph=False;self._syncing_graph_owners=False;self._graph_sync_again=False
   self.leases={};self.events=[];self.frames=[];self.main_started=False;self.root=None
   self.warning_before=set(module._TRANSPOSE_WARNED);self.initial_status=status;self.initial_corrupt=self.corrupt
   self.node_lease=(1<<32)|(1<<24)|101;self.root_lease=(1<<32)|(1<<24)|102
  @property
  def closed(self):return False
  def _wrap(self,row):
   need(row.value in self._tensors and row.payload==b"","actual modeled leaf wrapper")
   return self._tensors[row.value]
  def _graph_probe(self,handle,which):
   need(which in(2,3),"only existing graph owner probes")
   row=self.command(96,handle,7,which)
   need(row.value in(0,1)and not row.payload,"whole graph probe response")
   return bool(row.value)
  def _is_differentiable(self,t):
   return t.m.dtype.name in("float32","float64","float16","bfloat16","complex32","complex64","complex128")
  def _root_tensor(self):
   if self.root is not None:return self.root
   out=self.tensors[1];m=out.m;p=self.record_plan
   if p is not None:
    need(p["id"]in(2786,2787)and p["source"]=="float32"and p["target"]=="float64"and p["copy"]is True and p["layout"]=="dense"and p["as_strided"]is None,"the two exact original nonleaf diagnostic plans")
    shape=p["base_shape"];dtype=p["source"]
   else:shape=list(m.shape);dtype=m.dtype.name
   stride=[];n=1
   for size in reversed(shape):stride.insert(0,n);n*=size
   snap=dict(dtype="torch."+dtype,shape=shape,strides=stride,requires_grad=True,is_leaf=True,storage_offset=0,version=0)
   self.root=Tensor(self,3,snap);return self.root
  def _owned_row(self,root=False):
   lease=self.root_lease if root else self.node_lease
   need(self.leases.get(lease,0)==0,"one fresh temporary inspection lease")
   self.leases[lease]=1;self.events.append(dict(action="acquire",lease=lease,root=root))
   code=49 if root else(25 if self.record_plan is not None else 4)
   node=3 if root else 1;kind=0 if root else 63322;arity=0 if root else 1
   payload=struct.pack("<10Q",2,lease,node,1,node,kind,3,arity,0,0)
   return types.SimpleNamespace(value=code,payload=payload)
  def _graph_command(self,op,args):
   self.trace.append([op,*args]);need(self._gate._is_owned(),"all graph inspection under original Session gate")
   if op==117:
    need(args==(self.root_lease,0)and self.leases.get(self.root_lease)==1,"actual held accumulator variable")
    return types.SimpleNamespace(value=self._root_tensor().handle,payload=b"")
   if op==41:
    need(len(args)==1 and args[0]in(self.node_lease,self.root_lease)and self.leases.get(args[0])==1,"release only one acquired inspection lease")
    self.leases[args[0]]=0;self.events.append(dict(action="release",lease=args[0]));return types.SimpleNamespace(value=1,payload=b"")
   need(op==96 and len(args)>=2,"exact graph query opcode")
   handle,mode,*tail=args
   if tail:
    need(mode==7,"owned graph query mode")
    if tail==[2]:
     need(self.leases.get(handle)==1,"probe held temporary lease");return types.SimpleNamespace(value=0,payload=b"")
    if tail==[3]:
     if handle in self.tensors:value=int(self.tensors[handle].m.requires_grad and self._is_differentiable(self.tensors[handle]))
     else:need(handle in(self.node_lease,self.root_lease),"known graph lease");value=int(self.leases.get(handle,0)==1)
     return types.SimpleNamespace(value=value,payload=b"")
    need(tail==[1,0]and handle==self.node_lease and self.leases.get(handle)==1,"exact single unary graph edge")
    return self._owned_row(True)
   need(mode in(5,7)and handle in self.tensors,"actual Tensor graph query")
   t=self.tensors[handle]
   if t.m.is_leaf or not t.m.requires_grad:return types.SimpleNamespace(value=0,payload=b"")
   if not self._is_differentiable(t):raise module.NativeError(7)
   need(mode==7,"modeled differentiable nonleaf uses actual owned ABI");return self._owned_row()
  def command(self,op,*args):
   is_prefix=not self.main_started and op not in(57,58)
   if op in(57,58):self.main_started=True
   try:
    if op in(117,41)or(op==96 and len(args)>=2 and args[1]in(5,7)):
     need(is_prefix,"temporary graph ownership belongs only to warning inspection");row=self._graph_command(op,args)
    else:
     corrupt=self.corrupt
     if is_prefix:self.corrupt=None
     try:row=OriginalSession.command(self,op,*args)
     finally:self.corrupt=corrupt
   except BaseException as e:
    if is_prefix:self.frames.append(dict(command=[op,*args],error=dict(type=type(e).__name__,status=getattr(e,"status",None),message=str(e))))
    raise
   if is_prefix:self.frames.append(dict(command=[op,*args],response=dict(value=row.value,payload_hex=row.payload.hex())))
   return row
  def expected_prefix(self):
   if not self.requires_warning_inspection:return []
   output=self.tensors[1];m=output.m;prefix=metadata_trace(output)
   if not m.requires_grad or 2 not in self.tensors:return prefix
   if hasattr(module.Tensor,"_metadata_native"):
    prefix.extend([[147,1,2,1],[96,1,6]]if output._rankn else[[13,1],[96,1,6]])
   else:prefix.append([96,1,6])
   owned=m.dtype.name in("float32","float64")
   if not owned and m.dtype.name in("float16","bfloat16","complex32","complex64","complex128","float8_e4m3fn","float8_e4m3fnuz","float8_e5m2","float8_e5m2fnuz"):
    prefix.append([96,1,7,3]);owned=self._is_differentiable(output)
   prefix.append([96,1,7 if owned else 5])
   if not m.is_leaf and not self._is_differentiable(output):return prefix
   if m.is_leaf:
    prefix.extend(metadata_trace(output));need(m.dtype.name!="complex32","original diagnostic population has no differentiable complex32 leaf");return prefix
   need(owned,"modeled nonleaf owned route")
   a,b=self.node_lease,self.root_lease
   prefix.extend([[96,a,7,2],[96,a,7,1,0],[117,b,0],[96,a,7,2],[96,b,7,2]])
   root=self._root_tensor();need(root.m.dtype.name!="complex32","original diagnostic root is not complex32")
   prefix.extend(metadata_trace(root));prefix.extend([[96,b,7,3],[41,b],[96,a,7,3],[41,a]])
   return prefix
  def _expected_response(self,command):
   op,*args=command
   if op==41:return dict(value=1,payload_hex="")
   if op==117:return dict(value=3,payload_hex="")
   if op==96 and args[1]in(5,7):
    handle,mode,*tail=args
    if tail==[2]:return dict(value=0,payload_hex="")
    if tail==[3]:return dict(value=1,payload_hex="")
    if tail==[1,0]:
     values=(2,self.root_lease,3,1,3,0,3,0,0,0);return dict(value=49,payload_hex=struct.pack("<10Q",*values).hex())
    t=self.tensors[handle]
    if t.m.is_leaf or not t.m.requires_grad:return dict(value=0,payload_hex="")
    if not self._is_differentiable(t):return None
    code=25 if self.record_plan is not None else 4;values=(2,self.node_lease,1,1,1,63322,3,1,0,0)
    return dict(value=code,payload_hex=struct.pack("<10Q",*values).hex())
   handle=args[2]if op==147 else args[0];m=self.tensors[handle].m;code=m.dtype.value;width=m.dtype.itemsize
   if op==96:
    need(args==[handle,6],"exact physical dtype read");values=(code,width,1,int(m.is_leaf),0);value=code
   elif op==13:
    need(args==[handle],"exact low-rank physical metadata");values=[len(m.shape),m.numel,int(m.requires_grad),*m.shape,*([0]*(4-len(m.shape))),*m.strides,*([0]*(4-len(m.strides))),m.storage_id,m.version_id,m.version,m.storage_offset_bytes,m.storage_bytes];value=handle
   else:
    need(op==147 and args==[1,2,handle],"exact rankn physical metadata");values=[1,code,len(m.shape),m.numel,m.storage_offset_bytes//width,m.storage_bytes//width,m.storage_id,m.version_id,m.version,int(m.requires_grad),0,0,0,0,*m.shape,*m.strides];value=handle
   return dict(value=value,payload_hex=struct.pack("<"+"Q"*len(values),*values).hex())
  def validate_completed_inspection(self):
   expected=self.expected_prefix();main=application_trace(self.trace);n=len(self.trace)-len(main)
   need(self.trace[:n]==expected==[f["command"]for f in self.frames],("every complete warning inspection command in exact order",dict(module=module.__file__,plan=self.record_plan,actual_prefix=self.trace[:n],expected_prefix=expected,frame_commands=[f["command"]for f in self.frames],entire_trace=self.trace,lease_events=self.events)))
   for frame in self.frames:
    response=self._expected_response(frame["command"])
    if response is None:need(frame==dict(command=frame["command"],error=dict(type="NativeError",status=7,message=str(module.NativeError(7)))),"explicit unsupported synthetic graph query error")
    else:need(frame==dict(command=frame["command"],response=response),"all warning inspection response fields and bytes")
   expected_events=[] if not any(c[0]==117 for c in expected)else[dict(action="acquire",lease=self.node_lease,root=False),dict(action="acquire",lease=self.root_lease,root=True),dict(action="release",lease=self.root_lease),dict(action="release",lease=self.node_lease)]
   need(self.events==expected_events and all(v==0 for v in self.leases.values()),"every acquired temporary graph lease released once")
   need(not self._grad_nodes and not self._native_graph_owners and not self._syncing_graph_owners and not self._closing_graph,"complete modeled graph ownership restored before return")
   need(self.status==self.initial_status and self.corrupt==self.initial_corrupt,"original diagnostic status/corruption fixture unchanged")
   need(set(module._TRANSPOSE_WARNED)==self.warning_before and "complex32-allocation"not in module._TRANSPOSE_WARNED,"no warning emitted or artificially suppressed in original diagnostic population")
   return dict(full_prefix=self.frames,lease_events=self.events,application_trace=main,entire_trace=self.trace,original_main_frame=main[0],all_complete_prefix_frames_verified=True,temporary_leases_balanced=True,original_malformed_query_injection_phase="after the original backward mutation frame",original_application_status_retained=True)
 return Tensor,Session
