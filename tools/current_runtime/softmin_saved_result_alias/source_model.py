#!/usr/bin/env python3
"""Execute the new HIA alias/routing instructions against explicit source-model boundaries.

This is a control/data-layout model. It is not a native allocator, a numerical
backward engine, or a claim about transactional Owner rollback.
"""
import copy,hashlib,json,math,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
MASK=(1<<64)-1
NEW={"native_softmin_saved_alias_origin","native_softmin_saved_result_unpack","native_softmin_saved_result_get",
 "binary_saved_get","history_backward_root","history_route_new_edges","retained_enable"}
def need(v,m):
 if not v:raise ValueError("Saved-output source model: "+m)
def sha(v):return hashlib.sha256(v).hexdigest()
def parse(body):
 text=body.decode("ascii");head=re.match(r"fn (\w+)\(([^)]*)\).*entry\((\w+)\)\n",text)
 need(head is not None and text.endswith("end\n"),"entire actual HIA body")
 blocks={}
 for m in re.finditer(r"^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)",text,re.M|re.S):
  need(m[1]not in blocks,"unique actual block")
  blocks[m[1]]=([x.split(":")[0]for x in m[2].split(",")]if m[2]else[],[s.strip()for s in m[3].splitlines()if s.strip()])
 return head[3],blocks
def simulate(functions,name,arguments,primitive):
 definitions={n:parse(b)for n,b in functions.items()};steps=[0]
 def run(name,args):
  entry,blocks=definitions[name];block=entry;env={};incoming=list(args)
  while True:
   steps[0]+=1;need(steps[0]<=20000,"fixed bounded control interpretation")
   params,lines=blocks[block];need(len(params)==len(incoming),"exact native block ABI");env.update(zip(params,incoming))
   def actual(s):
    names=[]if not s else s.split(",");need(all(n in env for n in names),"defined native operands");return[env[n]for n in names]
   moved=False
   for line in lines:
    m=re.fullmatch(r"ret\(([^)]*)\)",line)
    if m:
     a=actual(m[1]);need(len(a)==1,"one native return");return a[0]
    m=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line)
    if m:block=m[1];incoming=actual(m[2]);moved=True;break
    m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
    if m:
     test=env[m[1]];need(type(test)is bool,"actual boolean branch")
     block=m[2]if test else m[4];incoming=actual(m[3]if test else m[5]);moved=True;break
    m=re.fullmatch(r"(\w+):(u64|bool|mutbuf|readbuf) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
    need(m is not None,"complete actual instruction")
    out,typ,op=m.group(1,2,3);a=actual(m[4]);attr=json.loads(m[5])if m[5]else{}
    if op=="const":need(not a and set(attr)=={"value"},"constant ABI");v=attr["value"]
    elif op.startswith("compare."):
     need(len(a)==2 and not attr,"comparison ABI");v={"eq":lambda:a[0]==a[1],"ne":lambda:a[0]!=a[1],
      "lt":lambda:a[0]<a[1],"le":lambda:a[0]<=a[1],"gt":lambda:a[0]>a[1],"ge":lambda:a[0]>=a[1]}[op[8:]]()
    elif op.startswith("bool."):
     need(len(a)==2 and not attr and all(type(x)is bool for x in a),"boolean ABI")
     v=a[0]and a[1]if op=="bool.and"else a[0]or a[1]
    elif op.startswith("int.")or op.startswith("bit."):
     need(len(a)==2 and not attr and all(type(x)is int for x in a),"integer ABI")
     v={"int.add.wrap":lambda:a[0]+a[1],"int.sub.wrap":lambda:a[0]-a[1],
      "int.mul.wrap":lambda:a[0]*a[1],"bit.or":lambda:a[0]|a[1],"bit.and":lambda:a[0]&a[1]}[op]()&MASK
    elif op=="select":need(len(a)==3 and type(a[0])is bool and not attr,"select ABI");v=a[1]if a[0]else a[2]
    elif op=="call":
     need(set(attr)=={"function"},"exact native call target")
     target=attr["function"];v=run(target,a)if target in definitions else primitive(target,a)
    else:raise ValueError("unsupported actual instruction "+op)
    if typ=="u64":need(type(v)is int and 0<=v<=MASK,"native uint64 value")
    elif typ=="bool":need(type(v)is bool,"native bool value")
    env[out]=v
   need(moved,"all blocks terminate explicitly")
 return run(name,list(arguments))
class State:
 """Explicit descriptor/Saved/Tensor-row model; parent allocator/history are named boundaries."""
 def __init__(self,metadata,retained=False,fail=None):
  self.words={0:0,8:2,120:2};self.so={};self.refs={};self.handles={};self.saved_rows={};self.trace=[];self.fail=fail;self.occurrences={}
  self.storage_refs=2;self.version_refs=2;self.saved_count=1;self.published=[]
  self.new_node(1,metadata,public=True)
  d=self.dp(1);self.words[d+40]=20;self.words[d+296]=701;self.words[d+48]=0;self.words[d+72]=0
  self.so[self.tr(1)+56]=int(retained);self.words[8]=2;self.words[120]=2
  row=500000;meta=700000;self.saved_rows[701]=row
  for off in range(0,128,8):self.so[row+off]=0;self.words[meta+off]=0
  self.so.update({row+16:801,row+24:901,row+40:metadata["offset"]*4,row+48:math.prod(metadata["shape"])*4,row+56:1101})
  self.hold_metadata={1101:meta};self.words[meta]=len(metadata["shape"]);self.words[meta+16]=0
  for i,x in enumerate(metadata["shape"]):self.words[meta+32+8*i]=x
  for i,x in enumerate(metadata["strides"]):self.words[meta+64+8*i]=x
  self.so.update({600000+16:800000,600000+24:1048576})
 def dp(self,n):return 10000+n*672
 def tr(self,n):return 900000+n*64
 def new_node(self,n,meta,public=True):
  d=self.dp(n)
  for off in range(0,672,8):self.words[d+off]=0
  self.words.update({d:len(meta["shape"]),d+8:math.prod(meta["shape"]),d+16:(1<<63)+800000+meta["offset"]*4,
   d+32:int(meta["requires_grad"]),d+192:(100+n)*(1<<32)+n,d+200:1 if public else 2,d+216:801,d+224:901,
   d+232:meta["offset"]*4,d+240:1,d+304:1,d+320:100+n,d+576:0})
  for i,x in enumerate(meta["shape"]):self.words[d+96+8*i]=x
  for i,x in enumerate(meta["strides"]):self.words[d+128+8*i]=x
  self.handles[self.words[d+192]]=n;self.refs[n]=0
  for off in range(0,64,8):self.so[self.tr(n)+off]=0
  self.so[self.tr(n)+48]=n
  return n
 def node_metadata(self,n):
  d=self.dp(n);rank=self.words[d];return dict(dtype="torch.float32",shape=[self.words[d+96+i*8]for i in range(rank)],
   strides=[self.words[d+128+i*8]for i in range(rank)],offset=self.words[d+232]//4,
   requires_grad=bool(self.words[d+32]),version=0)
 def errno(self,n):self.words[0]=n;return 0
 def call(self,name,args):
  self.trace.append([name,list(args)]);self.occurrences[name]=self.occurrences.get(name,0)+1
  if self.fail and self.fail==(name,self.occurrences[name]):
   self.errno(3);return 1 if name in("so_storage_retain","so_version_retain")else 0
  need(args and args[0]==0,"one modeled Owner argument");a=args[1:]
  if name=="getw":need(a[0]in self.words,"bounded initialized logical word");return self.words[a[0]]
  if name=="putw":need(a[0]in self.words,"bounded initialized logical store");self.words[a[0]]=a[1];return a[1]
  if name=="dptr":need(0<a[0]<65536,"descriptor identifier domain");return self.dp(a[0])
  if name=="terror":return self.errno(a[0])
  if name=="history_order":
   d=self.dp(a[0]);return self.words[d+632]or self.words[d+320]
  if name=="public_node":return self.handles.get(a[0],0)or self.errno(1)
  if name=="retained_row":return self.tr(a[0])
  if name=="so_uget":need(a[0]in self.so,"initialized SO word");return self.so[a[0]]
  if name=="so_uput":need(a[0]in self.so,"initialized SO store");self.so[a[0]]=a[1];return 0
  if name=="so_saved_live":return self.saved_rows.get(a[0],0)
  if name=="graph_saved_check":return 1 if a[0]in self.saved_rows else self.errno(6)
  if name=="private_hold":need(a[1]==128 and a[0]in self.hold_metadata,"actual Saved metadata extent");return self.hold_metadata[a[0]]
  if name=="typed_descriptor":
   rank,shape,requires,data,dtype=a;need(data==0 and dtype==0,"new alias never allocates independent data or changes dtype")
   dims=[self.words[shape+8*i]for i in range(rank)];strides=[];z=1
   for extent in reversed(dims):strides.insert(0,z);z*=max(extent,1)
   n=self.words[8];self.words[8]=n+1;self.words[120]+=1
   self.new_node(n,dict(shape=dims,strides=strides,offset=0,requires_grad=bool(requires)),public=False)
   return n
  if name=="so_slot_lookup":
   kind,handle=a;need(kind==1 and handle in self.handles,"real modeled Tensor row");return self.tr(self.handles[handle])
  if name=="so_storage_retain":need(a[0]==801,"same Saved Storage");self.storage_refs+=1;return 0
  if name=="so_version_retain":need(a[0]==901,"same Saved Version");self.version_refs+=1;return 0
  if name=="so_storage_live":need(a[0]==801,"same actual Saved Storage");return 600000
  if name=="history_capture":
   y=a[0];yd=self.dp(y);need(self.words[yd+40]==20,"only first graph20 conversion")
   h=self.words[8];self.words[8]=h+1;self.words[120]+=1
   meta=self.node_metadata(y);self.new_node(h,meta,public=False);hd=self.dp(h);self.words[hd+240]=0;self.words[hd+200]=0
   self.words[hd+192]=0;self.words[hd+632]=self.call("history_order",[0,y])
   for off in(40,48,56,72,80,160,176,184,256,264,272,280,288,296,328,344,352,584,592):
    self.words[hd+off]=self.words[yd+off];self.words[yd+off]=0
   for other in range(1,h):
    if other==y:continue
    od=self.dp(other)
    for edge in range(2):
     if self.words[od+72+8*edge] and self.words[od+48+8*edge]==y:
      self.words[od+48+8*edge]=h;self.refs[h]+=1;self.refs[y]-=1
   if self.so[self.tr(y)+56]==1 and not self.words[yd+608]&131072:
    self.words[hd+608]=65536|y;self.words[hd+624]=self.words[yd+320];self.words[yd+608]|=131072
   self.words[yd+632]=self.words[hd+320]
   return h
  if name=="record":
   y,operation,parent,second=a;need(operation==84 and second==0 and self.words[self.dp(parent)+240]==0,"transparent sole actual shared origin")
   d=self.dp(y);need(self.words[d+32]==1,"Saved alias keeps actual requires_grad")
   self.words.update({d+40:84,d+48:parent,d+56:0,d+72:1,d+80:0});self.refs[parent]+=1
   return y
  if name=="publish_tensor":
   n=a[0];d=self.dp(n);self.words[d+200]=1;self.published.append(n);return self.words[d+192]
  if name=="softmin_output_previous_saved_get":return 4321
  if name=="softmin_output_previous_backward_root":return a[0]
  if name=="softmin_output_previous_route_new_edges":return 1
  if name=="gradient_parent_count":return 2
  if name=="gradient_parent_at":
   n,edge=a;d=self.dp(n);return self.words[d+48+8*edge]if self.words[d+72+8*edge]else 0
  if name=="history_edge_address":return self.dp(a[0])+48+8*a[1]
  if name=="node_retain":self.refs[a[0]]+=1;return 1
  if name=="node_release":need(self.refs[a[0]]>0,"release only an actual held graph edge");self.refs[a[0]]-=1;return 1
  raise ValueError("undeclared original primitive boundary "+name)
def select(functions):
 selected={n:functions[n]for n in NEW}
 # The original retained-enable body executes, rather than emulating registration.
 selected["softmin_output_previous_retained_enable"]=functions["softmin_output_previous_retained_enable"]
 selected["terror"]=functions["terror"]
 return selected
def exercise(functions):
 selected=select(functions);references=json.loads((HERE/"reference/observations.json").read_bytes())
 need(len(references)==40 and sha((HERE/"reference/observations.json").read_bytes())=="027de67d8448031ab95d0009ef362959706ddaff3b64f5c5f3eef113f298230d",
  "complete original forty real Torch observations")
 rows=[];representatives=[r for r in references if r["specification"]["role"]=="shared-retain-hooks"]
 need(len(representatives)==5,"all five actual reference geometries")
 for reference in representatives:
  meta=reference["initial"]["y"]["metadata"]
  for originally_retained in(False,True):
   st=State(meta,originally_retained)
   run=lambda name,args:simulate(selected,name,[0,*args],st.call)
   a_handle=run("binary_saved_get",[1,2]);need(a_handle in st.handles and st.words[0]==0,"first real alias path")
   a=st.handles[a_handle];h=st.words[st.dp(1)+48]
   b_handle=run("binary_saved_get",[1,2]);b=st.handles[b_handle]
   need(a!=b and a!=1 and b!=1 and a_handle!=b_handle,"distinct Tensor on every lookup")
   need(st.node_metadata(a)==st.node_metadata(b)==meta,"entire saved Tensor public metadata")
   need(st.words[st.dp(h)+40]==20 and st.words[st.dp(h)+296]==701 and st.saved_count==1,
    "one actual graph and transferred original Saved handle")
   need(all(st.words[st.dp(n)+40]==84 and st.words[st.dp(n)+48]==h for n in(1,a,b)),"all public Tensors anchor same graph")
   need(st.storage_refs==4 and st.version_refs==4 and st.refs[h]==3,"two actual retain operations and three graph holds")
   for n in(1,a,b):need(run("history_backward_root",[n])==h,"same actual root for every alias")
   for n in(1,a,b):
    need(run("retained_enable",[st.words[st.dp(n)+192]])==1,"actual retained-enable success")
    need(st.words[st.dp(h)+608]==65536|n and st.words[st.dp(h)+624]==st.words[st.dp(n)+320],"one last registered weak target")
    need(st.words[st.dp(n)+608]&131072==131072,"public Tensor registration is routed to the existing private weak hook")
   need(run("retained_enable",[st.words[st.dp(a)+192]])==1 and st.words[st.dp(h)+608]==65536|b,
    "repeated retain_grad is an existing-hook no-op")
   # Reuse both aliases in one real two-edge graph: both edges must target the common origin.
   child=st.words[8];st.words[8]=child+1;st.new_node(child,meta);cd=st.dp(child)
   st.words.update({cd+40:1,cd+48:a,cd+56:b,cd+72:1,cd+80:1});st.refs[a]+=1;st.refs[b]+=1
   need(run("history_route_new_edges",[child])==1 and st.words[cd+48]==st.words[cd+56]==h and
    st.refs[h]==5 and st.refs[a]==st.refs[b]==0,"all enabled contributions merge at exactly the shared graph")
   before=copy.deepcopy((st.words,st.so,st.refs,st.storage_refs,st.version_refs,st.saved_count))
   st.words[st.dp(h)+328]=1;pre=copy.deepcopy((st.words,st.so,st.refs))
   need(run("binary_saved_get",[a,2])==0 and st.words[0]==10,"shared SavedFreed refusal")
   st.words[0]=0;need((st.words,st.so,st.refs)==pre,"no capture or allocation on consumed graph")
   rows.append(dict(geometry=reference["specification"]["name"],originally_retained=originally_retained,
    graph_origin=h,alias_nodes=[a,b],last_retained_target=b,shared_graph_holds=5,
    metadata=meta,consumed_error=10,old_math_graph=20,math_node84_executed=False))
  # Every legacy opcode/selector still delegates without touching alias machinery.
  for operation in(0,1,2,3,4,6,20,21,71,72,73,75,77,78,81,82,83,84,65535):
   for selector in(0,1,3,MASK):
    st=State(meta);st.words[st.dp(1)+40]=operation
    result=simulate(selected,"binary_saved_get",[0,1,selector],st.call)
    need(result==4321 and not st.published and st.trace[-1][0]=="softmin_output_previous_saved_get",
     "entire unselected getter path delegates")
    rows.append(dict(legacy_operation=operation,selector=selector,delegated=True))
  for failure in(("history_capture",1),("record",1),("typed_descriptor",1),("so_storage_retain",1),("so_version_retain",1),("record",2)):
   st=State(meta,fail=failure);result=simulate(selected,"binary_saved_get",[0,1,2],st.call)
   need(result==0 and st.words[0]in(3,9)and not st.published,"original allocation/refcount failure stops before public publication")
   rows.append(dict(geometry=reference["specification"]["name"],primitive_failure=list(failure),returned_zero=True,
    transactional_Owner_rollback_modeled=False))
  st=State(meta);st.saved_rows.clear();before=copy.deepcopy((st.words,st.so,st.refs))
  result=simulate(selected,"binary_saved_get",[0,1,2],st.call);need(result==0 and st.words[0]==6,"Saved version refusal before capture")
  st.words[0]=0;need((st.words,st.so,st.refs)==before,"failed version gate precedes every graph mutation")
  rows.append(dict(geometry=reference["specification"]["name"],saved_version_refusal=6))
 for reference in representatives:
  meta=reference["initial"]["y"]["metadata"]
  for label,which,offset,value in(
   ("alias_requires", "alias",32,0),("alias_dtype","alias",576,1),("alias_live","alias",304,0),
   ("parent_missing","alias",48,0),("parent_out_of_range","alias",48,65535),("second_parent","alias",56,1),
   ("first_edge_disabled","alias",72,0),("second_edge_enabled","alias",80,1),
   ("parent_public","origin",240,1),("parent_dead","origin",304,0),("parent_wrong_op","origin",40,21),
   ("parent_wrong_storage","origin",216,802),("parent_wrong_version","origin",224,902),
   ("parent_wrong_offset","origin",232,1234),("parent_requires","origin",32,0),("parent_dtype","origin",576,1),
   ("parent_bad_order","origin",632,1000000),("rank_mismatch","origin",0,4),("numel_mismatch","origin",8,19)):
   st=State(meta);handle=simulate(selected,"binary_saved_get",[0,1,2],st.call);a=st.handles[handle];h=st.words[st.dp(a)+48]
   st.words[st.dp(a if which=="alias"else h)+offset]=value
   before=copy.deepcopy((st.words,st.so,st.refs))
   result=simulate(selected,"native_softmin_saved_alias_origin",[0,a],st.call)
   need(result==0 and st.words[0]==9,"exact malformed alias/graph refusal "+label)
   st.words[0]=0;need((st.words,st.so,st.refs)==before,"origin validation is read-only except explicit errno")
   rows.append(dict(geometry=reference["specification"]["name"],corrupted_state=label,error=9))
  if meta["shape"]:
   for offset in(96,128):
    st=State(meta);handle=simulate(selected,"binary_saved_get",[0,1,2],st.call);a=st.handles[handle];h=st.words[st.dp(a)+48]
    st.words[st.dp(a)+offset]+=1
    result=simulate(selected,"native_softmin_saved_alias_origin",[0,a],st.call)
    need(result==0 and st.words[0]==9,"complete active axis shape/stride compatibility")
    rows.append(dict(geometry=reference["specification"]["name"],active_dimension_corruption=offset,error=9))
 for r in references:
  initial=r["initial"];need(initial["alias_is_y"]is False and initial["aliases_same_tensor_object"]is False and
   initial["alias_same_grad_fn"]is True and initial["other_same_grad_fn"]is True,"all actual Torch Tensor and graph identities")
  if r["specification"]["role"]=="shared-retain-hooks":
   need(r["after_original"]["y"]is None and r["after_original"]["alias"]is None and r["after_original"]["other"]is not None,
    "real last registered retained hook observation")
 return dict(status="PASS_SAVED_OUTPUT_ACTUAL_HIA_CONTROL_MODEL_ONLY",cases=len(rows),reference_observations=40,
  actual_HIA_functions={n:sha(v)for n,v in selected.items()},observations=rows,
  primitive_boundaries=["logical word and SO memory","parent descriptor allocator","parent history_capture","parent record",
   "original getter/root/edge delegation","Storage/Version retain and graph holds"],
  original_retained_enable_executed_as_HIA=True,all_new_HIA_bodies_executed=True,
  real_allocator_executed=False,whole_Owner_transaction_modeled=False,numerical_backward_executed=False,
  native_execution_performed=False,numerical_qualification_transferred=False)
