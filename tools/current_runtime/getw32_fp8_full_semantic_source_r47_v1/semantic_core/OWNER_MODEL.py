"""Execute exact HIA validators and the existing constructor over the original case991 Owner bytes.
The candidate state is an explicit modeled new request, never an observed native result.
Only the complete pinned address/read primitives are interpreted directly.
"""
import base64,hashlib,json,lzma,re,types
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def verify(runtime_raw,spec_raw,vm_raw,snapshot_raw,wire_raw,named_raw):
 S=json.loads(spec_raw);snapshot=json.loads(snapshot_raw);wire=json.loads(wire_raw)
 need(pin(runtime_raw)==ident(S["parent_runtime"]),"whole original runtime")
 need(pin(vm_raw)=={"bytes":16098,"sha256":"cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3"},"complete original byte model")
 old={m[1]:m[0]for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",runtime_raw.decode(),re.M|re.S)}
 need(len(old)==4456,"all current projected definitions")
 new=dict(old);inverse={}
 for name,row in S["functions"].items():
  a=row["before"]["text"];b=row["after"]["text"]
  need(old[name]==a and pin(a.encode())==ident(row["before"])and pin(b.encode())==ident(row["after"]),"whole function endpoints "+name)
  t=a
  for e in row["exact_edits"]:
   need(t.count(e["before"])==1,"unique edit");t=t.replace(e["before"],e["after"],1)
  need(t==b,"whole forward")
  for e in reversed(row["exact_edits"]):
   need(t.count(e["after"])==1,"unique inverse");t=t.replace(e["after"],e["before"],1)
  need(t==a,"whole inverse");new[name]=b;inverse[name]=dict(before=pin(a.encode()),after=pin(b.encode()),whole_inverse=True)
 for name,row in S["new_helpers"].items():
  need(name not in old and pin(row["text"].encode())==ident(row),"new exact helper");new[name]=row["text"]
 packed=base64.b64decode(snapshot["owner"]["compressed_base64"],validate=True)
 need(pin(packed)==ident(snapshot["owner"]["compressed"]),"original whole compressed Owner")
 raw=lzma.decompress(packed);need(pin(raw)==snapshot["owner"]["decoded"],"original whole decoded Owner")
 census_row=snapshot["whole_selected_json"]["batches/0007/native/owners/census-0289.json"]
 census_raw=census_row["whole_utf8"].encode();need(pin(census_raw)==ident(census_row["identity"]),"whole actual census")
 census=json.loads(census_raw)
 need(census["frame"]==38 and census["label"]=="case-991-after" and census["next_node"]==4,"exact historical snapshot")
 vm_edit={"before":"    elif op==\"buffer.len\":need(len(a)==1 and a[0]==1 and typ==\"usize\",\"exact whole modeled state buffer\");v=len(self.memory)\n","after":"    elif op==\"buffer.len\":\n     need(len(a)==1 and typ==\"usize\" and types[aa]in(\"mutbuf\",\"readbuf\"),\"exact whole typed buffer length\")\n     if types[aa]==\"mutbuf\":\n      need(a[0]==1,\"whole modeled state buffer\");v=len(self.memory)\n     else:\n      need(a[0]==2 and isinstance(self.request_body,bytes),\"whole modeled immutable request buffer\");v=len(self.request_body)\n\n"}
 vm_text=vm_raw.decode();need(vm_text.count(vm_edit["before"])==1,"one typed readbuf model extension")
 vm_derived=vm_text.replace(vm_edit["before"],vm_edit["after"],1)
 need(vm_derived.count(vm_edit["after"])==1 and vm_derived.replace(vm_edit["after"],vm_edit["before"],1)==vm_text,"whole model extension inverse")
 vm_output_edits=json.loads("[{\"before\":\"    if line.startswith(\\\"_ = buffer.\\\"):\\n     em=re.fullmatch(r\\\"_ = buffer\\\\.(store|fill_range)\\\\(([^)]*)\\\\)\\\",line);need(em is not None,\\\"modeled exact byte write\\\")\\n     aa=em[2];a=take(aa);names=split(aa);need(a[0]==1 and types[names[0]]==\\\"mutbuf\\\",\\\"whole state write buffer\\\")\\n     if em[1]==\\\"store\\\":\\n      need(len(a)==3 and types[names[1]]==\\\"usize\\\" and types[names[2]]==\\\"u8\\\",\\\"byte store signature\\\")\\n      need(0<=a[1]<len(self.memory) and 0<=a[2]<=255,\\\"byte store bounds\\\");self.memory[a[1]]=a[2]\\n     else:\\n      need(len(a)==4 and types[names[1]]==\\\"usize\\\" and types[names[2]]==\\\"usize\\\" and types[names[3]]==\\\"u8\\\",\\\"byte fill signature\\\")\\n      need(0<=a[1]<=len(self.memory) and 0<=a[2]<=len(self.memory)-a[1] and 0<=a[3]<=255,\\\"byte fill bounds\\\");self.memory[a[1]:a[1]+a[2]]=bytes([a[3]])*a[2]\\n     continue\\n\",\"after\":\"    if line.startswith(\\\"_ = buffer.\\\"):\\n     em=re.fullmatch(r\\\"_ = buffer\\\\.(store|fill_range)\\\\(([^)]*)\\\\)\\\",line);need(em is not None,\\\"modeled exact byte write\\\")\\n     aa=em[2];a=take(aa);names=split(aa);need(a[0]in(1,3)and types[names[0]]==\\\"mutbuf\\\",\\\"whole modeled state or output write buffer\\\");memory=self.memory if a[0]==1 else self.output\\n     if em[1]==\\\"store\\\":\\n      need(len(a)==3 and types[names[1]]==\\\"usize\\\" and types[names[2]]==\\\"u8\\\",\\\"byte store signature\\\")\\n      need(0<=a[1]<len(memory) and 0<=a[2]<=255,\\\"byte store bounds\\\");memory[a[1]]=a[2]\\n     else:\\n      need(len(a)==4 and types[names[1]]==\\\"usize\\\" and types[names[2]]==\\\"usize\\\" and types[names[3]]==\\\"u8\\\",\\\"byte fill signature\\\")\\n      need(0<=a[1]<=len(memory) and 0<=a[2]<=len(memory)-a[1] and 0<=a[3]<=255,\\\"byte fill bounds\\\");memory[a[1]:a[1]+a[2]]=bytes([a[3]])*a[2]\\n     continue\\n\"},{\"before\":\"    elif op==\\\"buffer.load\\\":\\n     need(typ==\\\"u8\\\" and len(a)==2 and types[split(aa)[0]]==\\\"mutbuf\\\" and types[split(aa)[1]]==\\\"usize\\\",\\\"exact u8 buffer read signature\\\")\\n     at=a[1];need(type(at)is int and 0<=at<len(self.memory),\\\"actual buffer byte range\\\")\\n     v=self.memory[at];self.reads+=1\\n\",\"after\":\"    elif op==\\\"buffer.load\\\":\\n     need(typ==\\\"u8\\\" and len(a)==2 and types[split(aa)[0]]==\\\"mutbuf\\\" and types[split(aa)[1]]==\\\"usize\\\",\\\"exact u8 buffer read signature\\\")\\n     need(a[0]in(1,3),\\\"known modeled mutable read buffer\\\");memory=self.memory if a[0]==1 else self.output\\n     at=a[1];need(type(at)is int and 0<=at<len(memory),\\\"actual buffer byte range\\\")\\n     v=memory[at];self.reads+=1\\n\"},{\"before\":\"      need(a[0]==1,\\\"whole modeled state buffer\\\");v=len(self.memory)\\n\",\"after\":\"      need(a[0]in(1,3),\\\"whole modeled state or output buffer\\\");v=len(self.memory if a[0]==1 else self.output)\\n\"}]")
 for ve in vm_output_edits:
  need(vm_derived.count(ve["before"])==1,"one exact output buffer model edit");vm_derived=vm_derived.replace(ve["before"],ve["after"],1)
 vm_back=vm_derived
 for ve in reversed(vm_output_edits):
  need(vm_back.count(ve["after"])==1,"unique output model inverse");vm_back=vm_back.replace(ve["after"],ve["before"],1)
 need(vm_back==vm_text.replace(vm_edit["before"],vm_edit["after"],1),"whole output model inverse")
 C=types.ModuleType("_whole_pinned_owner_model");exec(compile(vm_derived,"SOURCE_MODEL.readbuf-output.py","exec"),C.__dict__)
 frame=next(r for r in wire["requests"]if r["frame"]==38)
 request=bytes.fromhex(frame["hex"]);need(pin(request)==frame["identity"] and request[:8]==b"HTOWNR01","complete actual request frame")
 need(int.from_bytes(request[8:16],"little")==len(request)-16,"actual transport envelope")
 readbuf=request[16:];need(readbuf[:8]==b"HTORCH03","actual native frame")
 getr=wire["functions"]["getr"];need(old["getr"]==getr["whole_utf8"] and pin(old["getr"].encode())==ident(getr),"exact getr primitive")
 class VM(C.VM):
  def __init__(self,functions,owner,request_body):
   super().__init__(functions,owner);self.request_body=request_body;self.request_reads=[];self.output=bytearray(4096);self.depth=0;self.stack=[]
  def node_pointer(self,node):
   need(type(node)is int and 0<=node<65536,"bounded descriptor page address")
   pointer=(self.get(4096+(node>>8)*8)+(node&255)*672)&C.MASK
   physical=self.address(pointer);need(0<=physical<=len(self.memory)-672,"complete descriptor address")
   return pointer
  def call(self,name,args):
   if(name=="getw"or name.startswith("r43_local_getw_")or name=="selfmul_getw_capacity_pub4_v1")and args[0]==3:
    canonical=re.sub(r"^fn \w+\(","fn getw(",self.functions[name],count=1)
    need(pin(canonical.encode())==C.PRIMITIVES["getw"]and len(args)==2,"whole fixed output read primitive")
    at=args[1];need(type(at)is int and 0<=at<=len(self.output)-8,"whole output u64 read range")
    self.calls[name]=self.calls.get(name,0)+1
    return int.from_bytes(self.output[at:at+8],"little")
   if name=="getr":
    need(self.functions[name]==getr["whole_utf8"] and len(args)==2 and args[0]==2,"exact readonly request primitive")
    at=args[1];need(type(at)is int and 0<=at<=len(self.request_body)-8,"whole request u64 range")
    self.calls[name]=self.calls.get(name,0)+1;self.request_reads.append(at)
    return int.from_bytes(self.request_body[at:at+8],"little")
   self.depth+=1;self.stack.append(name)
   try:
    need(self.depth<100,"bounded real HIA call depth")
    return super().call(name,args)
   except BaseException as error:
    if not hasattr(error,"hia_stack"):error.hia_stack=list(self.stack)
    raise
   finally:self.stack.pop();self.depth-=1
 original=VM(old,raw,readbuf)
 tables={}
 for kind in range(1,9):
  rows={}
  for i in range(1,original.slots+1):
   at=128+((kind-1)*original.slots+i-1)*64
   words=[original.get(at+j*8,True)for j in range(8)]
   if words[1]==1:rows[str((words[0]<<32)|(kind<<24)|i)]=words
  tables[str(kind)]=rows
 nodes={}
 for node in range(1,original.end):
  p=original.node_pointer(node);words=[original.get(p+j*8)for j in range(84)]
  if words[38]==1:nodes[str(node)]=words
 need(tables==census["all_eight_live_tables"]and nodes==census["all_live_descriptors84"],"all original eight tables and every live descriptor")
 need(nodes["3"][72]==7 and nodes["3"][0:2]==[1,12]and nodes["3"][4]==1 and nodes["3"][24]==8606711810,"complete actual C64 leaf identity")
 reports=[];all_calls=set()
 def run(label,target,node,expected,mutation=None,functions=new):
  v=VM(functions,raw,readbuf)
  if mutation:mutation(v)
  before=bytes(v.memory);answer=v.call(target,[1,node])
  need(answer==expected,label+" result "+str(answer)+" != "+str(expected))
  need(bytes(v.memory)==before,label+" readonly complete memory")
  all_calls.update(v.calls);reports.append(dict(label=label,target=target,node=node,expected=expected,actual=answer,steps=v.steps,calls=v.calls))
 run("old tracked complex view admission rejected","complex_same_dtype_view_state_v1",3,0,functions=old)
 run("candidate actual leaf","native_complex_named_leaf_valid_r47_v1",3,1)
 run("candidate actual exact root retainer census","native_complex_named_retains_valid_r47_v1",3,1)
 run("candidate tracked admission","complex_same_dtype_view_state_v1",3,1)
 run("candidate actual leaf is not view","native_complex_named_view_valid_r47_v1",3,0)
 for invalid_end,invalid_node in ((65537,65536),((1<<64)-1,65536),(65537,3)):
  run("view rejects out-of-table header "+str(invalid_end)+" node "+str(invalid_node),"native_complex_named_view_valid_r47_v1",invalid_node,0,lambda v,end=invalid_end:v.word(8,end))
 for off,value in ((32,0),(40,44),(48,1),(56,1),(72,1),(176,111),(280,1),(288,1),(296,1),(328,1),(320,0),(600,1),(208,1),(88,1),(576,0),(576,4),(576,13),(304,0),(240,2),(216,0),(224,0)):
  run("leaf rejects word "+str(off)+"="+str(value),"native_complex_named_leaf_valid_r47_v1",3,0,lambda v,off=off,value=value:v.word(v.node_pointer(3)+off,value))
 result=dict(status="STARTED_TRACKED_COMPLEX_OWNER_MODEL",runtime=pin(runtime_raw),spec=pin(spec_raw),vm=pin(vm_raw),snapshot=pin(snapshot_raw),wire=pin(wire_raw),raw_owner=pin(raw),all_original_tables_and_descriptors_exact=True,
  actual_node=3,actual_source_request=frame["identity"],actual_source_status=7,model_extension=dict(original=pin(vm_raw),derived=pin(vm_derived.encode()),edit=vm_edit,output_buffer_edits=vm_output_edits,whole_inverse=True),full_function_inverses=inverse,new_helpers={n:ident(e)for n,e in S["new_helpers"].items()},readonly_controls=reports,source64_gate_executed=False,compiler_executed=False,native_executed=False,original100_qualified=False)
 def graph_checks(state,root,view,source_request,label,expected_origin):
  gv=VM(new,state,source_request)
  original_handles={root:gv.get(gv.node_pointer(root)+192)}
  original_handles[view]=gv.call("publish_tensor",[1,view])
  need(original_handles[view]>0 and gv.get(0)==0,"publish modeled graph view")
  diary=dict(label=label,root=root,view=view,original_state=pin(state),events=[],native_executed=False,request_records_are_modeled=True)
  result.setdefault("graph_lifecycles",[]).append(diary)
  def query(handle,action,index=0):
   record=bytearray(96);record[:32]=source_request[:32]
   for at,value in ((32,96),(40,handle),(48,7),(56,action),(64,index)):
    record[at:at+8]=value.to_bytes(8,"little")
   gv.request_body=bytes(record);gv.output=bytearray(4096)
   before_query=pin(bytes(gv.memory))
   end=gv.call("native_f32_owned_graph_query_r46_v1",[2,3,1,4,32,0,len(record)])
   need(type(end)is int and 32<=end<=len(gv.output),"complete graph query output length")
   output=bytes(gv.output[:end]);words=[int.from_bytes(output[i:i+8],"little")for i in range(0,end,8)]
   event=dict(action=action,index=index,handle=handle,request_hex=bytes(record).hex(),output_hex=output.hex(),output=pin(output),words=words,error=gv.get(0),state_before=before_query,state_after=pin(bytes(gv.memory)))
   diary["events"].append(event)
   need(words[0]==96 and words[1]==0 and gv.get(0)==0,"full graph query action "+str(action)+" "+label+" status "+str(words[1]))
   return words
  for node in(root,view):
   pointer=gv.node_pointer(node);rank=gv.get(pointer);dtype=gv.get(pointer+576);kind=gv.get(pointer+40)
   before_check=bytes(gv.memory)
   need(gv.call("native_half_complex_owned_graph_type_admit_r47_v1",[1,node,rank,dtype,kind])is True,"strict type admission")
   need(gv.call("normalization_cast_complex_owned_r47_v1",[1,node,rank,dtype,kind])is True,"strict complex type admission")
   for bad_args in((rank+1,dtype,kind),(rank,7 if dtype==8 else 8,kind),(rank,dtype,0 if kind else 44)):
    need(gv.call("normalization_cast_complex_owned_r47_v1",[1,node,*bad_args])is False,"actual descriptor fields must match")
   need(bytes(gv.memory)==before_check,"complete complex type checks readonly")
  top=query(original_handles[view],0)
  expected_class={111:3,112:1,113:2}[expected_origin]
  need(len(top)==14 and top[2]==expected_class and top[4]==2 and top[6]==view and top[9]==44 and top[10]==expected_origin and top[11]==1,"exact full named graph payload")
  holder=top[5];holder_node=gv.call("rankn_previous_public_node",[1,holder])
  need(holder_node>view,"whole original graph holder allocation")
  before_check=bytes(gv.memory)
  need(gv.call("native_complex_named_view_valid_r47_v1",[1,view])==1,"strict view with actual graph lease")
  need(gv.call("native_complex_named_leaf_valid_r47_v1",[1,root])==1,"strict root with actual graph lease")
  need(gv.call("native_f32_graph_external_owner_r46_v1",[1,holder])==1,"complete graph external owner")
  need(bytes(gv.memory)==before_check,"leased graph validators readonly")
  saved_action=4 if expected_origin==111 else(5 if expected_origin==113 else 6)
  saved=query(holder,saved_action)
  p=gv.node_pointer(view);rank=gv.get(p)
  if expected_origin==111:
   width=gv.call("dtype_width",[gv.get(p+576)])
   shape=[gv.get(p+96+8*i)for i in range(rank)]
   stride=[gv.get(p+128+8*i)for i in range(rank)]
   need(saved[2]==1 and saved[4:]==[1,rank,gv.get(p+232)//width,*[value for pair in zip(shape,stride)for value in pair]],"exact as_strided saved shape offset stride")
  else:
   hold=gv.get(p+184);pointer=gv.call("rankn_saved_axes_hold_pointer_r47_v1",[1,p,hold,p]);need(pointer>0,"original whole saved axes")
   count=rank if expected_origin==113 else 2;axes=gv.get(pointer+64)
   expected_axes=[]
   for i in range(count):
    value=(axes>>(8*i))&255
    expected_axes.append(value if value<128 else((1<<64)+value-256))
   need(saved[2]==1 and saved[4:]==[1,count,*expected_axes],"exact named saved axes payload")
  parent=query(holder,1,0)
  need(parent[2]==49 and parent[6]==root and parent[9]==0,"exact AccumulateGrad graph payload")
  parent_holder=parent[5];parent_holder_node=gv.call("rankn_previous_public_node",[1,parent_holder])
  need(parent_holder_node>holder_node,"parent graph lease allocation")
  need(gv.call("native_complex_named_leaf_valid_r47_v1",[1,root])==1,"strict leaf with actual enabled63325 lease")
  for node in(view,root):
   answer=gv.call("drop_tensor",[1,original_handles[node]])
   diary["events"].append(dict(drop_original=node,answer=answer,error=gv.get(0),state=pin(bytes(gv.memory))))
   need(answer==1 and gv.get(0)==0,"drop originals while graph leases live")
  held_saved=query(holder,saved_action)
  need(held_saved==saved,"saved attributes remain identical under private graph lifetime")
  for token in(holder,parent_holder):
   answer=gv.call("drop_tensor",[1,token])
   diary["events"].append(dict(drop_graph_lease=token,answer=answer,error=gv.get(0),state=pin(bytes(gv.memory))))
   need(answer==1 and gv.get(0)==0,"whole graph lease final release")
  for node in(root,view,holder_node,parent_holder_node):
   need(all(gv.get(gv.node_pointer(node)+off)==0 for off in(200,208,240,304,600,640,648,656,664)),"complete graph lifecycle retirement")
  initial=VM(old,state,source_request)
  for kind in range(1,9):
   for slot in range(1,gv.slots+1):
    at=128+((kind-1)*gv.slots+slot-1)*64
    if gv.get(at+8,True)==1:
     need(initial.get(at+8,True)==1 and gv.get(at,True)==initial.get(at,True),"no graph query resource leakage")
  diary.update(status="PASS_COMPLETE_GRAPH_QUERY_AND_PRIVATE_LIFETIME",final_state=pin(bytes(gv.memory)),calls=gv.calls,steps=gv.steps)
  all_calls.update(gv.calls)
 v=VM(new,raw,readbuf)
 error_before=v.get(0);v.word(0,0)
 before=bytes(v.memory);handle=int.from_bytes(readbuf[40:48],"little");config=int.from_bytes(readbuf[48:56],"little");minimum=int.from_bytes(readbuf[56:64],"little")
 need(handle==8606711810 and config==96 and minimum==80,"actual source constructor arguments")
 try:
  out=v.call("to_strided_view",[2,1,handle,config,minimum])
  result["constructor"]=dict(answer=out,error=v.get(0),steps=v.steps,calls=v.calls,request_read_offsets=v.request_reads,
   modeled_request_reset=dict(original_error_word=error_before,new_error_word=0,only_bytes=[0,8]),state_before=pin(before),state_after=pin(bytes(v.memory)))
  need(out>0 and v.get(0)==0,"candidate complete constructor")
  for name in ("native_complex_named_view_valid_r47_v1","native_complex_named_leaf_valid_r47_v1","normalization_cast_graph_r46_v1"):
   target=3 if "leaf_valid" in name else out;before_check=bytes(v.memory);answer=v.call(name,[1,target])
   need(answer==1,"post-constructor "+name+" result "+str(answer))
   need(v.memory==before_check,"post-constructor validator readonly")
  all_calls.update(v.calls)
  constructed=bytes(v.memory)
  graph_checks(constructed,3,out,readbuf,"actual-case-991-asstrided",111)
  result["view_controls"]=[]
  def check_view(label,node,expected,mutation=None,target="native_complex_named_view_valid_r47_v1"):
   c=VM(new,constructed,readbuf)
   if mutation:mutation(c)
   before_check=bytes(c.memory);answer=c.call(target,[1,node])
   need(answer==expected,label+" result "+str(answer)+" != "+str(expected))
   need(bytes(c.memory)==before_check,label+" whole readonly state")
   all_calls.update(c.calls);result["view_controls"].append(dict(label=label,node=node,target=target,expected=expected,actual=answer,steps=c.steps))
  check_view("actual constructed view",out,1)
  check_view("actual constructed root retain census",3,1,target="native_complex_named_retains_valid_r47_v1")
  for off,value in ((32,0),(40,0),(48,0),(48,out),(64,3),(72,0),(304,0),(576,0),(576,4),(576,8),(640,0),(640,out),(648,0),(648,1),(664,0),(664,3),(408,0),(320,0),(320,3),(216,0),(224,0),(176,0),(184,1),(232,1),(8,7),(128,3),(600,1)):
   check_view("view rejects word "+str(off)+"="+str(value),out,0,lambda c,off=off,value=value:c.word(c.node_pointer(out)+off,value))
  for off,value in ((600,0),(600,2),(208,1),(320,0),(304,0),(216,0),(224,0)):
   check_view("view rejects root word "+str(off)+"="+str(value),out,0,lambda c,off=off,value=value:c.word(c.node_pointer(3)+off,value))
  result["lifecycles"]=[]
  for order in ((out,3),(3,out)):
   l=VM(new,constructed,readbuf);events=[]
   handles={3:handle}
   view_handle=l.call("publish_tensor",[1,out]);handles[out]=view_handle
   need(view_handle>0 and l.get(0)==0,"whole publish view before lifecycle")
   initial=pin(bytes(l.memory))
   for node in order:
    before_drop=pin(bytes(l.memory));answer=l.call("drop_tensor",[1,handles[node]])
    row={n:[l.get(l.node_pointer(n)+j*8)for j in range(84)]for n in (3,out)}
    event=dict(node=node,handle=handles[node],result=answer,error=l.get(0),state_before=before_drop,state_after=pin(bytes(l.memory)),descriptors84=row)
    events.append(event)
    if answer!=1 or l.get(0)!=0:
     result["lifecycles"].append(dict(order=list(order),initial=initial,events=events,status="FAIL",calls=l.calls,steps=l.steps))
     result["lifecycle_failure_state_hex"]=bytes(l.memory).hex();all_calls.update(l.calls)
     raise AssertionError("complete original drop lifecycle "+str(order)+" node "+str(node)+" returned "+str(answer)+" error "+str(l.get(0)))
    if node==3 and l.get(l.node_pointer(out)+304)==1:
     before_check=bytes(l.memory);answer=l.call("native_complex_named_view_valid_r47_v1",[1,out])
     need(answer==1 and bytes(l.memory)==before_check,"live view after original root public release")
   need(all(l.get(l.node_pointer(n)+o)==0 for n in (3,out)for o in(200,208,240,304,600,640,648,656,664)),"complete last-reference descriptor retirement")
   for kind in range(1,9):
    for i in range(1,l.slots+1):
     at=128+((kind-1)*l.slots+i-1)*64
     if l.get(at+8,True)==1:
      token=(l.get(at,True)<<32)|(kind<<24)|i
      need(str(token)in census["all_eight_live_tables"][str(kind)],"no new resource survives complete cleanup")
   result["lifecycles"].append(dict(order=list(order),initial=initial,events=events,status="PASS",calls=l.calls,steps=l.steps,all_original_eight_tables_checked=True))
   all_calls.update(l.calls)
  need(pin(named_raw)=={"bytes":55359,"sha256":"d918a259f761a121951d768cab2c01c9a6a47caeede532c7b2417c45c1f2a214"},"whole four original named-view inputs")
  named=json.loads(named_raw);need(len(named["cases"])==4,"four original named-view source failures")
  result["named_cases"]=[]
  for case in named["cases"]:
   cr=case["census"]["whole_utf8"].encode();need(pin(cr)==ident(case["census"]["identity"]),"original named census")
   observed=json.loads(cr);label=case["original_index_row"]["label"]
   packed=base64.b64decode(case["owner"]["compressed_base64"],validate=True);need(pin(packed)==ident(case["owner"]["compressed"]),"whole original named compressed Owner")
   owner=lzma.decompress(packed);need(pin(owner)==case["owner"]["decoded"],"whole original named decoded Owner")
   request=bytes.fromhex(case["request"]["hex"]);response=bytes.fromhex(case["response"]["hex"])
   need(pin(request)==case["request"]["identity"] and pin(response)==case["response"]["identity"],"whole original named wire")
   need(request[:8]==b"HTOWNR01" and int.from_bytes(request[8:16],"little")==len(request)-16,"whole named request framing")
   request_body=request[16:];need(request_body[:8]==b"HTORCH03" and int.from_bytes(response[-8:],"little")==7,"actual named source status7")
   words=[int.from_bytes(request_body[i:i+8],"little")for i in range(0,len(request_body),8)]
   need(words[4:7]==[159,1,2] and words[8:12]==[96,4,0,0] and words[12:]==[0,1,3,2],"exact original permutation and full request fields")
   nv=VM(new,owner,request_body);all_tables={}
   for kind in range(1,9):
    rows={}
    for i in range(1,nv.slots+1):
     at=128+((kind-1)*nv.slots+i-1)*64
     row=[nv.get(at+j*8,True)for j in range(8)]
     if row[1]==1:rows[str((row[0]<<32)|(kind<<24)|i)]=row
    all_tables[str(kind)]=rows
   all_nodes={}
   for n in range(1,nv.end):
    p=nv.node_pointer(n);row=[nv.get(p+j*8)for j in range(84)]
    if row[38]==1:all_nodes[str(n)]=row
   need(all_tables==observed["all_eight_live_tables"]and all_nodes==observed["all_live_descriptors84"],"all original named Owner rows")
   roots=[int(n)for n,row in all_nodes.items()if row[72]in(7,8)and row[4]==1]
   need(len(roots)==1,"one original tracked complex leaf");root=roots[0];row=all_nodes[str(root)]
   need(row[0:2]==[4,6]and row[12:16]==[1,1,2,3]and row[16:20]==[6,6,3,1]and row[24]==words[7],"whole actual original named leaf")
   before_reset=nv.get(0);nv.word(0,0);node_start=nv.get(8)
   entry=dict(label=label,owner=pin(owner),census=pin(cr),request=case["request"]["identity"],response=case["response"]["identity"],source_node=root,source_dtype=row[72],modeled_reset=dict(original_error=before_reset,new_error=0,only_bytes=[0,8]),all_original_tables_and_descriptors_exact=True)
   result["named_cases"].append(entry)
   lookup=nv.call("rankn_lookup",[1,words[7]]);need(lookup==root,"whole named public lookup")
   named_out=nv.call("rankn_views_tensor",[2,1,lookup,words[6],words[8],words[9],96])
   entry.update(constructor_result=named_out,error=nv.get(0),steps=nv.steps,calls=nv.calls)
   need(named_out>0 and nv.get(0)==0,"complete original named constructor "+label)
   before_check=bytes(nv.memory)
   need(nv.call("native_complex_named_view_valid_r47_v1",[1,named_out])==1,"strict constructed named view")
   need(nv.call("native_complex_named_leaf_valid_r47_v1",[1,root])==1,"strict constructed named root")
   need(nv.call("normalization_cast_graph_r46_v1",[1,named_out])==1,"complete constructed named graph")
   need(bytes(nv.memory)==before_check,"whole named post-validation readonly")
   pointer=nv.node_pointer(named_out);hold=nv.get(pointer+184)
   saved=nv.call("rankn_saved_axes_hold_pointer_r47_v1",[1,pointer,hold,pointer]);need(saved>0,"whole original saved128 reader")
   entry["saved128_hex"]=bytes(nv.memory[nv.address(saved):nv.address(saved)+128]).hex();entry["saved_hold"]=hold
   public_handle=nv.call("rankn_created_result",[1,named_out,node_start]);need(public_handle>0 and nv.get(0)==0,"complete named published finish")
   ready=bytes(nv.memory);entry["constructed_state"]=pin(ready);entry["lifecycles"]=[];entry["saved_axes_controls"]=[]
   def axes_control(control_label,transform,reader_valid=False,view_valid=0):
    av=VM(new,ready,request_body);ap=av.node_pointer(named_out);ah=av.get(ap+184)
    data=av.call("rankn_saved_axes_hold_pointer_r47_v1",[1,ap,ah,ap]);need(data>0,"complete original named hold before explicit mutation")
    transform(av,ap,data)
    before_axis_check=bytes(av.memory)
    answer=av.call("rankn_saved_axes_hold_pointer_r47_v1",[1,ap,ah,ap])
    accepted=answer!=0
    need(accepted is reader_valid,"saved axes control "+control_label+" reader")
    strict=av.call("native_complex_named_view_valid_r47_v1",[1,named_out])
    need(strict==view_valid,"saved axes control "+control_label+" strict view")
    need(bytes(av.memory)==before_axis_check,"saved axes complete readonly memory")
    all_calls.update(av.calls)
    entry["saved_axes_controls"].append(dict(label=control_label,reader_expected=reader_valid,reader_actual=accepted,view_expected=view_valid,view_actual=strict,state=pin(before_axis_check),calls=av.calls,steps=av.steps,modeled_mutation=True))
   def axes_bytes(av,ap,data,values,origin=113,count=None):
    av.word(ap+176,origin);av.word(data+40,origin);av.word(data+48,len(values)if count is None else count)
    for byte in range(64):av.memory[av.address(data+64)+byte]=values[byte]&255 if byte<len(values)else 0
   axes_control("permutation equivalent negative axes",lambda av,ap,data:axes_bytes(av,ap,data,[-4,-3,-1,-2]),True,1)
   axes_control("permutation duplicate equal dim and stride axes",lambda av,ap,data:axes_bytes(av,ap,data,[0,0,3,2]))
   axes_control("permutation duplicate after signed normalization",lambda av,ap,data:axes_bytes(av,ap,data,[0,-4,3,2]))
   axes_control("permutation positive out of rank",lambda av,ap,data:axes_bytes(av,ap,data,[0,1,4,2]))
   axes_control("permutation negative out of rank",lambda av,ap,data:axes_bytes(av,ap,data,[0,1,-5,2]))
   axes_control("transpose both positive axes out of rank",lambda av,ap,data:axes_bytes(av,ap,data,[4,4],112))
   axes_control("transpose both negative axes out of rank",lambda av,ap,data:axes_bytes(av,ap,data,[-5,-5],112))
   axes_control("transpose equal valid axes remains valid reader",lambda av,ap,data:axes_bytes(av,ap,data,[0,0],112),True,0)
   axes_control("unused saved axis tail nonzero",lambda av,ap,data:av.memory.__setitem__(av.address(data+64)+4,1))
   for header_off in(24,32,40,48):
    axes_control("saved owner header mismatch "+str(header_off),lambda av,ap,data,off=header_off:av.word(data+off,av.get(data+off)+1))
   graph_checks(ready,root,named_out,request_body,label,113)
   all_calls.update(nv.calls)
   for order in((named_out,root),(root,named_out)):
    lv=VM(new,ready,request_body);handles={root:words[7],named_out:public_handle};events=[]
    for node in order:
     answer=lv.call("drop_tensor",[1,handles[node]])
     event=dict(node=node,result=answer,error=lv.get(0),state=pin(bytes(lv.memory)));events.append(event)
     entry["lifecycles"].append(dict(order=list(order),events=list(events),calls=lv.calls,steps=lv.steps))
     need(answer==1 and lv.get(0)==0,"complete named release "+label+" node "+str(node))
    need(all(lv.get(lv.node_pointer(n)+o)==0 for n in(root,named_out)for o in(184,200,208,240,304,600,640,648,656,664)),"named view complete last-reference retirement")
    need(lv.call("so_slot_lookup",[1,6,hold])==0,"original saved128 hold retired")
    for kind in range(1,9):
     for i in range(1,lv.slots+1):
      at=128+((kind-1)*lv.slots+i-1)*64
      if lv.get(at+8,True)==1:
       token=(lv.get(at,True)<<32)|(kind<<24)|i
       need(str(token)in observed["all_eight_live_tables"][str(kind)],"no named-view resource leaked")
    all_calls.update(lv.calls)
   entry["status"]="PASS_CONSTRUCTOR_PUBLISH_AND_BOTH_FULL_GC_ORDERS"
  result.update(status="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT",constructor_state_hex=constructed.hex(),constructor_result=out,named_inputs=pin(named_raw))
 except BaseException as e:
  result.update(status="FAIL_TRACKED_COMPLEX_OWNER_MODEL_DRAFT",error=dict(type=type(e).__name__,text=str(e),hia_stack=getattr(e,"hia_stack",None)),last_calls=v.calls,last_steps=v.steps,current_error_word=v.get(0))
  result["failure_state_hex"]=bytes(v.memory).hex()
  all_calls.update(v.calls)
 result["complete_real_helpers"]={n:dict(pin(new[n].encode()),whole_utf8=new[n])for n in sorted(all_calls)if n in new}
 result["primitives"]={n:dict(pin(old[n].encode()),whole_utf8=old[n])for n in("dptr","getw","so_uget","getr")}
 return result
