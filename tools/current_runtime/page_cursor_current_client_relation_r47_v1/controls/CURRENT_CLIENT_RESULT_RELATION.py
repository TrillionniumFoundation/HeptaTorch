"""Exact current-to-e09 client result relation; complete read-only record verification."""
import ast,copy,hashlib,json,math,struct,types,zlib
CURRENT_RESULT={"bytes":14845600,"sha256":"99edce9a95781a382e4bd72fac2c22015212d4c8e6ecb67a81d821d47241698a"}
OLD_ZLIB={"bytes":380901,"sha256":"f004480273f776e242f8b6695d60f38c0ebce9b493f2edd83d3fb3d82f04d34a"}
OLD_JSON={"bytes":5191661,"sha256":"768d41429912cbb81e5148ef10adc1af552b36c6f3249bf30a9770b71a31065a"}
MODEL={"bytes":15832,"sha256":"3112b2d1d57c30e2a6ce0536abe95e9947111e063143e7a1368471a96e539bac"}
FIXTURE={"bytes":11640,"sha256":"70c965fdc5d04bda1756fc238ff8384361528fd0a859138b1011d81802766519"}
ROLES=("canonical_client14","client14")
SUPPORT_CHANGES={"heptatorch/_tensor.py","heptatorch/_rankn.py"}
META_FIELDS=("shape","strides","numel","dtype","requires_grad","is_leaf","incarnation","storage_id","version_id","version","storage_offset_bytes","storage_bytes")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"whole immutable bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def same(a,b):return enc(a)==enc(b)
def class_record(raw,name):
 tree=ast.parse(raw);rows=[n for n in tree.body if isinstance(n,ast.ClassDef)and n.name==name]
 need(len(rows)==1,"one complete "+name+" class")
 n=rows[0];first=min([n.lineno]+[x.lineno for x in n.decorator_list])
 return n,b"".join(raw.splitlines(keepends=True)[first-1:n.end_lineno])
def module_view(role,before,after):
 dtype,dc=class_record(after,"DType");old_dtype,odc=class_record(before,"DType")
 metadata,mc=class_record(after,"TensorMetadata");old_metadata,omc=class_record(before,"TensorMetadata")
 need(dc==odc and mc==omc,"entire dtype and metadata declarations unchanged")
 values={}
 for n in dtype.body:
  if isinstance(n,ast.Assign):
   need(len(n.targets)==1 and isinstance(n.targets[0],ast.Name),"literal dtype member")
   v=ast.literal_eval(n.value);need(type(v)is int and v>=0,"literal unsigned dtype value");values[n.targets[0].id]=v
 methods={n.name:n for n in dtype.body if isinstance(n,ast.FunctionDef)}
 fmt=methods["format"];need(len(fmt.body)==1 and isinstance(fmt.body[0],ast.Return)and isinstance(fmt.body[0].value,ast.Subscript),"whole format lookup")
 formats=ast.literal_eval(fmt.body[0].value.value)
 need(set(formats)==set(values.values())and len(values)==len(set(values.values()))==17,"complete dtype table")
 fields=tuple(n.target.id for n in metadata.body if isinstance(n,ast.AnnAssign))
 need(fields==META_FIELDS,"original complete metadata constructor field order")
 table={name:types.SimpleNamespace(name=name,value=value,itemsize=struct.calcsize("<"+formats[value]))for name,value in values.items()}
 tensor,_=class_record(after,"Tensor");has_native=any(isinstance(n,ast.FunctionDef)and n.name=="_metadata_native"for n in tensor.body)
 need(has_native==(role=="client14"),"actual complete role physical-metadata route")
 def Metadata(*args):
  need(len(args)==len(META_FIELDS),"whole metadata constructor");return types.SimpleNamespace(**dict(zip(META_FIELDS,args)))
 tensor_view=types.SimpleNamespace(_metadata_native=True)if has_native else types.SimpleNamespace()
 return types.SimpleNamespace(DType=table,TensorMetadata=Metadata,Tensor=tensor_view),dict(dtype=pin(dc),metadata=pin(mc),matching_physical_metadata=has_native)
class Tensor:
 def __init__(self,session,handle,snapshot):
  self.handle=handle;self.m=meta(session.module,snapshot);self._rankn=len(self.m.shape)>4;session.tensors[handle]=self
class _InspectionView:
 def __init__(self,module,record):
  self.module=module;self.tensors={};self.record_plan=copy.deepcopy(record["original_input"]["record_plan"]);self.root=None
  self.node_lease=(1<<32)|(1<<24)|101;self.root_lease=(1<<32)|(1<<24)|102
  self.requires_warning_inspection=record["method_role"]!="original_before"
  Tensor(self,1,record["original_input"]["output"])
  if record["original_input"]["seed"]is not None:Tensor(self,2,record["original_input"]["seed"])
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
 def expected_prefix(self):
  if not self.requires_warning_inspection:return []
  output=self.tensors[1];m=output.m;prefix=metadata_trace(output)
  if not m.requires_grad or 2 not in self.tensors:return prefix
  if hasattr(self.module.Tensor,"_metadata_native"):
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

def application_trace(trace):
 indices=[i for i,x in enumerate(trace)if x[0]in(57,58)]
 need(len(indices)==1,"one and only one original backward mutation frame")
 return trace[indices[0]:]
def metadata_trace(t):
 return [[96,t.handle,6]]+([[147,1,2,t.handle],[96,t.handle,6]]if t._rankn else[[13,t.handle]])
def meta(module,snap):
 dtype=module.DType[snap["dtype"].removeprefix("torch.")];shape=tuple(snap["shape"]);strides=tuple(snap["strides"])
 offset=snap.get("storage_offset",0);n=math.prod(shape);end=offset+sum((n-1)*s for n,s in zip(shape,strides))+1 if n else offset
 return module.TensorMetadata(shape,strides,n,dtype,bool(snap["requires_grad"]),bool(snap["is_leaf"]),1,101,102,snap.get("version",0),offset*dtype.itemsize,max(end,n)*dtype.itemsize)

def verify_inspection(module,record):
 keys={"all_complete_prefix_frames_verified","application_trace","entire_trace","full_prefix","lease_events","method_role","original_application_status_retained","original_input","original_main_frame","original_malformed_query_injection_phase","temporary_leases_balanced"}
 need(type(record)is dict and set(record)==keys,"complete inspection record shape")
 need(record["method_role"]in("original_before","current_after","current_after_mutant"),"original complete method role")
 inp=record["original_input"]
 need(set(inp)=={"output","seed","status","retain_graph","record_plan"}and type(inp["status"])is int and type(inp["retain_graph"])is bool,"whole original inspection input")
 view=_InspectionView(module,record);expected=view.expected_prefix();main=application_trace(record["entire_trace"]);n=len(record["entire_trace"])-len(main)
 need(same(record["entire_trace"][:n],expected)and same(expected,[f["command"]for f in record["full_prefix"]]),"every complete warning prefix command in original order")
 need(same(main,record["application_trace"])and same(main[0],record["original_main_frame"]),"entire application suffix and original main frame")
 need(main[0][0]in(57,58)and same(main[0][1:],[1,0 if inp["seed"]is None else 2,int(inp["retain_graph"])]),"original application handle/seed/retain arguments")
 need(all(type(c)is list and c and c[0]in(57,58,96,13,147)for c in main),"only original application commands")
 for frame in record["full_prefix"]:
  response=view._expected_response(frame["command"])
  expected_frame=dict(command=frame["command"],error=dict(type="NativeError",status=7,message="HIA request rejected with status 7: invalid argument or incompatible native state"))if response is None else dict(command=frame["command"],response=response)
  need(same(frame,expected_frame),"all prefix response fields, payload bytes and errors")
 events=[]if not any(c[0]==117 for c in expected)else[dict(action="acquire",lease=view.node_lease,root=False),dict(action="acquire",lease=view.root_lease,root=True),dict(action="release",lease=view.root_lease),dict(action="release",lease=view.node_lease)]
 need(same(record["lease_events"],events),"complete acquire/release events and balanced original temporary leases")
 need(record["all_complete_prefix_frames_verified"]is True and record["temporary_leases_balanced"]is True and record["original_application_status_retained"]is True,"all original full verification flags retained")
 need(record["original_malformed_query_injection_phase"]=="after the original backward mutation frame","original corruption injection phase")
 return dict(full_prefix_frames=len(expected),lease_events=len(events),method_role=record["method_role"],complete_original_record=copy.deepcopy(record),all_prefix_commands_and_response_bytes_recomputed=True,all_recorded_temporary_lease_events_recomputed=True,complete_application_suffix_checked=True)
def at(root,path):
 for key in path:root=root[key]
 return root
def replace_at(root,path,value):
 parent=at(root,path[:-1]);parent[path[-1]]=copy.deepcopy(value)
def occurrence_links(client):
 role=client["role"];ins=client["complete_warning_inspection_prefixes"];links=[];unreferenced=[];cursor=0
 def use(path,method,category):
  nonlocal cursor
  need(cursor<len(ins)and ins[cursor]["method_role"]==method,"original whole inspection occurrence order")
  if path is not None:
   need(same(at(client,path),ins[cursor]["entire_trace"]),"complete output trace equals its exact inspection occurrence")
   links.append(dict(path=list(path),inspection_ordinal=cursor,method_role=method,category=category))
  else:unreferenced.append(dict(inspection_ordinal=cursor,method_role=method,category=category))
  cursor+=1
 def pair(a,b,category):
  start=cursor;use(a,"original_before",category);use(b,"current_after",category)
  need(same(ins[start]["original_input"],ins[start+1]["original_input"]),"original paired complete model input")
  return ins[start+1]["original_input"]
 need(len(client["fixed"])==480 and len(client["unchanged_paths"])==88 and len(client["negative_requires_leaf"])==24 and len(client["additional_status5_negatives"])==24 and len(client["malformed_metadata"])==7,"all original complete saved populations")
 for j,row in enumerate(client["fixed"]):
  inp=pair(("fixed",j,"old_trace"),("fixed",j,"candidate_trace"),"original160_480")
  need(inp["record_plan"]["id"]==row["case_id"] and inp["record_plan"]["backward"][row["backward_index"]]["retain_graph"]==inp["retain_graph"],"complete original case and backward position")
 dtypes=("float32","bool","int64","float64","float16","bfloat16","complex64","complex128")
 statuses=(0,1,3,4,6,8,9,10,12,63272,64114)
 for di,dtype in enumerate(dtypes):
  for si,status in enumerate(statuses):
   j=11*di+si;inp=pair(None,("unchanged_paths",j,"trace"),"original_unchanged_paths")
   row=client["unchanged_paths"][j]
   need(row["dtype"]==dtype and row["status"]==status==inp["status"]and inp["output"]["dtype"]=="torch."+dtype,"original stable input order")
  for ni,(requires,leaf)in enumerate(((True,True),(True,False),(False,False))):
   j=3*di+ni;inp=pair(None,("negative_requires_leaf",j,"trace"),"original_requires_leaf_negatives");row=client["negative_requires_leaf"][j]
   need(row["dtype"]==dtype and row["requires_grad"]is requires and row["is_leaf"]is leaf and inp["status"]==7 and inp["output"]["dtype"]=="torch."+dtype and inp["output"]["requires_grad"]is requires and inp["output"]["is_leaf"]is leaf,"all original requires/leaf inputs")
 for di,dtype in enumerate(dtypes):
  for ni,(requires,leaf)in enumerate(((True,True),(True,False),(False,False))):
   j=3*di+ni;inp=pair(None,("additional_status5_negatives",j,"trace"),"original_status5_negatives");row=client["additional_status5_negatives"][j]
   need(row["dtype"]==dtype and row["requires_grad"]is requires and row["is_leaf"]is leaf and inp["status"]==5 and inp["output"]["dtype"]=="torch."+dtype and inp["output"]["requires_grad"]is requires and inp["output"]["is_leaf"]is leaf,"all original status5 inputs")
 corruptions=("short","width","incarnation","leaf","view","dtype","query_failure")
 for j,corruption in enumerate(corruptions):
  need(client["malformed_metadata"][j]["corruption"]==corruption,"original malformed controls in order")
  use(("malformed_metadata",j,"trace"),"current_after","original_malformed_metadata")
  if corruption=="query_failure":use(None,"original_before","original_query_failure_baseline")
 expected_partial=9 if role=="client14"else 0;need(len(client["partial_semantic"])==expected_partial,"whole original partial population")
 for j,row in enumerate(client["partial_semantic"]):
  inp=pair(("partial_semantic",j,"old",1),("partial_semantic",j,"candidate",1),"original_partial_semantics")
  need(row["status"]==inp["status"]and inp["output"]["dtype"]=="torch."+row["dtype"],"original complete partial input")
 names=("missing_status7","requires_guard","leaf_guard","f64_gate","shape_guard","complexity_guard")
 need(len(client["mutations"])==6,"all six original semantic mutants")
 for j,name in enumerate(names):
  need(client["mutations"][j]["mutation"]==name and client["mutations"][j]["rejected"]is True,"all original semantic mutant results retained")
  if name in("requires_guard","leaf_guard"):use(None,"original_before","original_mutant_required_baseline")
  use(None,"current_after_mutant","original_semantic_mutant_"+name)
 expected=1266 if role=="client14"else 1248
 need(cursor==len(ins)==expected,"all original inspection occurrences consumed exactly once")
 need(len(links)==(1121 if role=="client14"else 1103)and len(unreferenced)==145,"every saved and unsaved inspection occurrence retained")
 need(sorted([r["inspection_ordinal"]for r in links+unreferenced])==list(range(expected)),"complete one-to-one occurrence inventory")
 return links,unreferenced

def unpack_old(raw):
 p=pin(raw)
 if p==OLD_ZLIB:
  decoded=zlib.decompress(raw);encoding="exact-original-zlib"
 else:
  need(p==OLD_JSON,"exact original client envelope");decoded=raw;encoding="exact-original-json"
 need(pin(decoded)==OLD_JSON,"entire old envelope decoded identity")
 value=json.loads(decoded)
 need(set(value)=={"all_original_trace_error_warning_negative_mutation_records_equal","complete_support_identity_changes","counts","current","current_module_changes","original"}and value["all_original_trace_error_warning_negative_mutation_records_equal"]is True,"complete original envelope structure")
 return value,encoding
def verify(fresh_raw,expected_current_raw,old_envelope_raw,old_groups,current_groups):
 need(pin(expected_current_raw)==CURRENT_RESULT and fresh_raw==expected_current_raw,"fresh entire current model result equals fixed complete record byte for byte")
 current=json.loads(fresh_raw);old,old_encoding=unpack_old(old_envelope_raw);legacy=old["current"]
 need(set(old_groups)==set(current_groups)==set(ROLES),"both complete client support groups")
 need([r["role"]for r in current["clients"]]==[r["role"]for r in legacy["clients"]]==list(ROLES),"original complete ordered roles")
 need(set(current)==set(legacy)=={"Torch_executed","clients","model_only","native_executed","schema"}and current["schema"]==legacy["schema"]=="r47.diagnostics160.client-model-complete.v1","whole original client model schema")
 need(current["model_only"]is True and current["native_executed"]is False and current["Torch_executed"]is False,"model record scope")
 normalized=copy.deepcopy(current);proof_roles=[];support_rows=[]
 for position,role in enumerate(ROLES):
  c=current["clients"][position];prior=legacy["clients"][position];n=normalized["clients"][position]
  need(set(c)==set(prior)|{"complete_warning_inspection_prefixes"},"only the complete inspection record collection is added")
  a,b=old_groups[role],current_groups[role]
  need(len(a)==len(b)==len(c["support_inputs"])==len(prior["support_inputs"])==14 and set(a)==set(b)==set(c["support_inputs"])==set(prior["support_inputs"]),"every complete original and current support member")
  changed=[]
  for name in a:
   before,after=a[name],b[name]
   need(pin(before)==prior["support_inputs"][name]and pin(after)==c["support_inputs"][name],"all original/current whole support bytes")
   row=dict(role=role,name=name,before=pin(before),after=pin(after),whole_bytes_equal=before==after)
   if before!=after:
    need(name in SUPPORT_CHANGES,"only exact tensor/rankn support changes")
    changed.append(name);row.update(whole_before_utf8=before.decode(),whole_after_utf8=after.decode())
   support_rows.append(row)
  need(set(changed)==SUPPORT_CHANGES,"both whole tensor/rankn changes explicit per role")
  module,abi=module_view(role,a["heptatorch/_tensor.py"],b["heptatorch/_tensor.py"])
  reviews=[dict(ordinal=i,**verify_inspection(module,r))for i,r in enumerate(c["complete_warning_inspection_prefixes"])]
  links,unreferenced=occurrence_links(c);replacements=[]
  for link in links:
   i=link["inspection_ordinal"];r=c["complete_warning_inspection_prefixes"][i];path=link["path"]
   need(same(at(prior,path),r["application_trace"]),"entire legacy output trace equals proved application suffix")
   replace_at(n,path,r["application_trace"])
   replacements.append(dict(**link,entire_trace=copy.deepcopy(r["entire_trace"]),application_trace=copy.deepcopy(r["application_trace"]),prefix_frames=len(r["full_prefix"])))
  del n["complete_warning_inspection_prefixes"]
  for name in SUPPORT_CHANGES:n["support_inputs"][name]=pin(a[name])
  need(same(n,prior),"all counts/480 candidate/expected/1428 fields/216 differences/six mutants and every other client field exactly equal")
  frames=sum(r["full_prefix_frames"]for r in reviews);events=sum(r["lease_events"]for r in reviews)
  need(frames==(2498 if role=="canonical_client14"else 2690)and events==(84 if role=="canonical_client14"else 96),"all complete original frame and lease populations")
  proof_roles.append(dict(role=role,counts=copy.deepcopy(c["counts"]),complete_prefix_inspections=reviews,trace_links=replacements,original_unsaved_inspections_retained=unreferenced,inspection_count=len(reviews),full_prefix_frame_count=frames,lease_event_count=events,complete_dtype_metadata_abi=abi,whole_role_after_only_explicit_trace_and_support_rebinding_equal=True))
 need(same(normalized,legacy),"entire normalized current object equals entire old e09 current object")
 need(len(support_rows)==28 and sum(r["whole_bytes_equal"]for r in support_rows)==24,"all28 complete supports and other24 unchanged")
 proof=dict(schema="r47.current47.exact-current-client-result-relation.v1",status="PASS_COMPLETE_CURRENT_TO_E09_CLIENT_RECORD_RELATION",current_complete_result=pin(fresh_raw),expected_complete_result=pin(expected_current_raw),old_complete_envelope=OLD_JSON,old_input_encoding=old_encoding,original_model=MODEL,original_warning_fixture=FIXTURE,
  normalized_complete_result=pin(enc(normalized)),complete_old_current_result=pin(enc(legacy)),roles=proof_roles,complete_support_identity_changes=support_rows,
  inspection_count=sum(r["inspection_count"]for r in proof_roles),full_prefix_frame_count=sum(r["full_prefix_frame_count"]for r in proof_roles),lease_event_count=sum(r["lease_event_count"]for r in proof_roles),
  every_complete_prefix_record_retained=True,all_actual_original_inputs_and_method_roles_retained=True,all_original_trace_error_warning_negative_mutation_records_equal=True,source_files_modified=False,model_executed_by_this_relation=False,native_executed=False,full_SOURCE_admission=None,
  scope="Strict complete result and input relation. The SOURCE caller must separately establish actual fresh model execution under its original gate; this read-only function does not transfer an earlier model or SOURCE qualification.")
 return normalized,proof
