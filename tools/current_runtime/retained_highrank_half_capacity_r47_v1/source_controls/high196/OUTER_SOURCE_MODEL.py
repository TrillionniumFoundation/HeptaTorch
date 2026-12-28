"""Execute complete high196 HIA bodies over explicit bounded synthetic resources.
The original196 cases and588 seeds are read; no Torch/compiler/native is run.
"""
import ast,copy,hashlib,itertools,json,math,re,struct,types
MASK=(1<<64)-1
FLOATS=(0,4,5,6,7,8,13,14,15,16,17)
DT={"float32":0,"bool":1,"int64":2,"float64":4,"float16":5,"bfloat16":6,"complex64":7,"complex128":8,"uint8":9,"int8":10,"int16":11,"int32":12,"complex32":13,"float8_e4m3fn":14,"float8_e4m3fnuz":15,"float8_e5m2":16,"float8_e5m2fnuz":17}
WIDTH={0:4,1:1,2:8,4:8,5:2,6:2,7:8,8:16,9:1,10:1,11:2,12:4,13:4,14:1,15:1,16:1,17:1}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def scalar(v,dt):
 if dt==0:return int.from_bytes(struct.pack("<f",v),"little")
 if dt==4:return int.from_bytes(struct.pack("<d",v),"little")
 if dt==5:return int.from_bytes(struct.pack("<e",v),"little")
 if dt==6:
  b=scalar(v,0);return((b+32767+((b>>16)&1))>>16)&65535
 raise AssertionError("finite scalar target")
def number(b,dt):
 if dt==0:return struct.unpack("<f",b.to_bytes(4,"little"))[0]
 if dt==4:return struct.unpack("<d",b.to_bytes(8,"little"))[0]
 if dt==5:return struct.unpack("<e",b.to_bytes(2,"little"))[0]
 if dt==6:return number(b<<16,0)
 raise AssertionError("finite scalar source")
def fp8_decode(b,dt):
 need(dt in(14,15,16,17)and 0<=b<=255,"fp8 finite input")
 mant=3 if dt in(14,15)else 2;bias={14:7,15:8,16:15,17:16}[dt];e=(b&127)>>mant;m=b&((1<<mant)-1)
 if dt in(15,17)and b==128:return None
 if dt==14 and e==15 and m==7:return None
 if dt==16 and e==31:return None
 v=(m/(1<<mant))*2.**(1-bias)if e==0 else(1+m/(1<<mant))*2.**(e-bias)
 return -v if b&128 else v
def fp8_encode(v,dt):
 need(math.isfinite(v),"finite fp8 oracle only")
 if v==0:return 128 if math.copysign(1.,v)<0 and dt in(14,16)else 0
 return min((abs(fp8_decode(b,dt)-v),b&1,b)for b in range(256)if fp8_decode(b,dt)is not None)[2]
EXTRA={
 "so_storage_live":"synthetic live Storage rows with exact lengths; no real Owner claim",
 "so_tensor_live":"synthetic public handle storage/version/node identity",
 "so_slot_lookup":"synthetic geometry hold rows, explicit dead/generation control",
 "so_uget":"bounded synthetic owner-row unsigned64 read",
 "private_hold":"synthetic live private allocation and exact requested bytes",
 "rankn_cast_ad_reference_counts_r46_v1":"explicit positive/negative reference-census contract",
 "rankn_previous_private_tensor":"synthetic node/birth/private-reference identity",
 "r45_ad_leaf_valid":"live tracked leaf contract; inner structural bodies tested separately",
 "stridedretain60025_readonly_view_valid":"valid named-view contract; inner geometry/epoch/hold model separately bound",
 "stridedretain60025_view_valid":"same synthetic named-view contract",
 "cast_retired_view_metadata_r48_v1":"no retired fixture rows; live path only",
 "scanad3845_input":"synthetic geometry/resource leaf input contract",
 "scanad3845_leaf":"synthetic tracked leaf contract",
 "scanad3845_selected":"fixtures have no scan operator",
 "r41_selfmul_valid":"fixtures have no selfmul",
 "to_view_sync_requires":"fixture shared-view requires-grad synchronization",
 "rankn_previous_public_node":"synthetic public handle to live node",
 "version_can_bump":"controlled Version capacity, before data writes",
 "bump_version":"per-node synthetic Version counter, complete call order retained",
 "gradient_reference_retain":"synthetic private reference install and exact birth",
 "retainedlayout_binding_valid":"exact gradient node/birth/type/shape/reference fixture binding",
 "retainedlayout_gradient_valid":"untracked contribution resource fixture",
 "native_gradient_layout_record_v1":"layout event observation",
 "record":"synthetic parent edge; no_grad leaves untracked",
 "so_audit":"explicit whole-resource audit result, not actual Owner census",
 "u1524_rankn_fill_admit":"old fallback refuses unsupported synthetic state",
 "scanad3845_previous_backward_command":"old fallback refusal in negative controls",
 "r41_rankn_external_seed_valid":"ordinary contiguous seed resource contract",
 "half_mul_cast":"finite IEEE F32/F64/F16/BF16 conversion; NaN payloads excluded",
 "half_mul_to_f32":"finite F32 conversion; NaN payloads excluded",
 "widen32":"finite IEEE F32 to F64",
 "wrapped_f64_to_f32":"finite IEEE F64 to F32",
 "to_f32_to_i64":"finite in-range signed64 truncation represented u64",
 "integer_i64_to_f32":"finite signed64 to F32",
 "integer_i64_to_f64":"finite signed64 to F64",
 "scalar_float_fill_convert":"finite FP8 encode/decode, four exact encodings and ties-to-even",
}
def verify(runtime_raw,inner_spec_raw,outer_spec_raw,inner_model_raw,read_vm_raw,population_raw,reference_raw,client_spec_raw):
 I=json.loads(inner_spec_raw);O=json.loads(outer_spec_raw);C=json.loads(client_spec_raw)
 marker="\n rows=[]\n";original=inner_model_raw.decode();need(original.count(marker)==1,"one factory extraction")
 factory=original.split(marker)[0]+"\n return dict(VM=VM,old=old,new=new,cutpoints=cut,base_module=B)\n"
 F=types.ModuleType("_frozen_inner_vm_factory");exec(compile(factory,"INNER_VM_FACTORY.py","exec"),F.__dict__)
 context=F.verify(runtime_raw,inner_spec_raw,read_vm_raw);old=context["old"];inner=context["new"];new=dict(inner)
 need(not set(I["functions"])&set(O["functions"]),"disjoint inner/outer")
 for n,row in O["functions"].items():
  need(old[n]==row["before"]["text"],"exact41fa outer "+n);x=old[n]
  for e in row["exact_edits"]:need(x.count(e["before"])==1,"unique forward");x=x.replace(e["before"],e["after"],1)
  need(x==row["after"]["text"],"whole result")
  for e in reversed(row["exact_edits"]):need(x.count(e["after"])==1,"unique inverse");x=x.replace(e["after"],e["before"],1)
  need(x==old[n],"whole inverse");new[n]=row["after"]["text"]
 Base=context["VM"];Raw=context["base_module"].VM
 resource_contracts={n:dict(identity=pin(new[n].encode()),whole_utf8=new[n],semantics=s)for n,s in EXTRA.items()}
 executed=set();globals()["PROGRESS"]=dict(stage="initializing")
 class VM(Base):
  def __init__(self,functions=None):
   super().__init__(new if functions is None else functions);globals()["LAST_VM"]=self
   self.nextnode=10;self.end=100;self.word(8,self.end);self.word(120,1000);self.word(4080,0)
   self.resources={};self.holds={};self.handles={};self.versions={};self.ref_ok=1;self.audit=0;self.bump_ok=1;self.bad_nodes=set();self.dead_storage=set()
   self.layout_events=[];self.executed=[];self.semantic_returns=[];self.current_version=0;self.report=1900000
  def address(self,at):
   need(type(at)is int and 0<=at<=MASK,"bounded modeled address");p=at&((1<<63)-1);need(p<len(self.memory),"synthetic physical address");return p
  def get(self,at,owner=False):
   need(not owner,"synthetic owner rows use explicit addresses");self.reads+=1;return self.physical(self.address(at))
  def record_write(self,at,data):super().record_write(self.address(at),data)
  def word(self,at,value,owner=False):super().word(self.address(at),value,owner)
  def node_pointer(self,node):
   need(type(node)is int and 0<=node<self.end,"bounded descriptor table");return 8192+node*672
  def fld(self,node,off):return self.get(self.node_pointer(node)+off)
  def make(self,node,dt,shape,strides=None,offset=0,data=None,parent=0,req=0,kind=0):
   super().make(node,dt,shape,strides,offset,data,parent,req,kind)
   p=self.node_pointer(node);z=self.nodes[node];rank=len(shape);num=math.prod(shape);birth=node+1
   sid=10000+node;vid=20000+node;hid=30000+node;handle=40000+node
   sr=850000+node*128;tr=870000+node*64;hr=880000+node*64;geo=300000+node*1200
   self.resources[sid]=sr;self.handles[handle]=tr;self.versions[node]=0
   if parent:self.setfield(parent,208,self.fld(parent,208)+1)
   for off,v in{16:(1<<63)|z["data"],48:parent,64:node,72:int(parent!=0),96:5931051888428469041,104:hid,112:64+16*rank,120:node,128:birth,136:rank,144:0,152:0,192:handle,216:sid,224:vid,240:1,600:0,640:0,648:0,656:0,664:0}.items():self.setfield(node,off,v)
   length=(max(F.offsets(shape,z["strides"]),default=-1)+1)*WIDTH[dt]+offset
   for off,v in{0:1,8:1,16:z["data"]-offset,24:length,32:length,40:1,48:1,56:0}.items():self.word(sr+off,v)
   for off,v in{16:sid,24:vid,32:offset,48:node}.items():self.word(tr+off,v)
   geo_sid=50000+node;geo_sr=890000+node*64;self.resources[geo_sid]=geo_sr
   for off,v in{16:geo,24:64+16*rank,40:1,48:1}.items():self.word(geo_sr+off,v)
   for off,v in{16:geo_sid,24:1,32:4,40:node,48:birth,56:64+16*rank}.items():self.word(hr+off,v)
   self.holds[hid]=(geo,64+16*rank,hr)
   for off,v in{0:5931051888428470065,8:1,16:rank,24:node,32:birth,40:num,48:64+16*rank,56:0}.items():self.word(geo+off,v)
   for i,v in enumerate(shape):self.word(geo+64+i*8,v)
   for i,v in enumerate(z["strides"]):self.word(geo+64+rank*8+i*8,v)
   return node
  def fresh(self,dt,shape,strides=None,parent=0,req=0,kind=0):
   node=self.nextnode;self.nextnode+=1;need(node<95,"bounded nodes");return self.make(node,dt,shape,strides,parent=parent,req=req,kind=kind)
  def bytes_logical(self,node):
   if not node:return None
   z=self.nodes[node];w=WIDTH[z["dtype"]]
   return b"".join(bytes(self.memory[self.logical_address(node,i):self.logical_address(node,i)+w])for i in range(math.prod(z["shape"])))
  def load_raw(self,node,raw):
   z=self.nodes[node];w=WIDTH[z["dtype"]];need(len(raw)==math.prod(z["shape"])*w,"exact raw logical bytes")
   for i in range(math.prod(z["shape"])):a=self.logical_address(node,i);self.memory[a:a+w]=raw[i*w:(i+1)*w]
  def valid_node(self,n):return n in self.nodes and n not in self.bad_nodes and self.fld(n,304)==1
  def leaf(self,n):return int(self.valid_node(n)and self.fld(n,32)==1 and self.fld(n,40)==0 and self.nodes[n]["dtype"]in(0,4,5,6))
  def view(self,n):
   if not self.valid_node(n)or self.fld(n,40)!=44 or self.fld(n,176)not in(112,113):return 0
   p=self.fld(n,48);return int(self.leaf(p)and self.fld(n,184)!=0 and self.nodes[n]["dtype"]==self.nodes[p]["dtype"]and math.prod(self.nodes[n]["shape"])==math.prod(self.nodes[p]["shape"]))
  def logical_address(self,node,index):
   z=self.nodes[node];need(0<=index<math.prod(z["shape"]),"logical index");off=0
   for size,step in reversed(list(zip(z["shape"],z["strides"]))):off+=(index%size)*step;index//=size
   return z["data"]+off*WIDTH[z["dtype"]]
  def call(self,name,args):
   executed.add(name);self.executed.append(name)
   if name in EXTRA:need(pin(self.functions[name].encode())==resource_contracts[name]["identity"],"whole resource cutpoint "+name)
   if name=="getw"or name.startswith("r43_local_getw_")or name in("selfmul_getw_capacity_pub4_v1","r45_leaf_view_getw"):
    return self.get(args[1])
   if name=="typed_load":
    _,at,w=args;at=self.address(at);need(w in(1,2,4,8)and at+w<=len(self.memory),"bounded typed load")
    return int.from_bytes(self.memory[at:at+w],"little")
   if name=="typed_store":
    _,at,w,v=args;at=self.address(at);need(w in(1,2,4,8)and type(v)is int and 0<=v<=MASK,"typed u64 low-byte store")
    self.record_write(at,(v&((1<<(8*w))-1)).to_bytes(w,"little"));return 1
   if name=="rankn_descriptor_valid":return int(self.valid_node(args[1]))
   if name=="private_hold":
    h=self.holds.get(args[1]);return h[0]if h and args[2]==h[1]else 0
   if name=="so_slot_lookup":
    if args[1]==1:return self.handles.get(args[2],0)
    h=self.holds.get(args[2]);return h[2]if args[1]==6 and h else 0
   if name=="so_uget":return self.get(args[1])
   if name=="so_storage_live":return 0 if args[1]in self.dead_storage else self.resources.get(args[1],0)
   if name=="so_tensor_live":return self.handles.get(args[1],0)
   if name=="rankn_cast_ad_reference_counts_r46_v1":return self.ref_ok
   if name=="rankn_previous_private_tensor":
    n,b=args[1:];return self.node_pointer(n)if self.valid_node(n)and self.fld(n,320)==b and self.fld(n,400)>0 else 0
   if name=="r45_ad_leaf_valid":return self.leaf(args[1])
   if name in("stridedretain60025_readonly_view_valid","stridedretain60025_view_valid"):return self.view(args[1])
   if name=="cast_retired_view_metadata_r48_v1":return 0
   if name=="scanad3845_input":return int(self.valid_node(args[1])and self.nodes[args[1]]["dtype"]in(0,4,5,6))
   if name=="scanad3845_leaf":return self.leaf(args[1])
   if name in("scanad3845_selected","r41_selfmul_valid"):return 0
   if name=="rankn_previous_public_node":
    n=args[1]-40000 if args[1]>=40000 else args[1]
    return n if self.valid_node(n)and self.fld(n,200)>0 else 0
   if name=="to_view_sync_requires":return 1
   if name=="version_can_bump":return int(self.bump_ok and self.valid_node(args[1])and self.versions[args[1]]<=MASK-args[2])
   if name=="bump_version":
    n=args[1]
    if not self.bump_ok or self.versions[n]==MASK:return 0
    self.versions[n]+=1;self.version_count+=1;return 1
   if name=="gradient_reference_retain":
    n,b=args[1:]
    if not self.valid_node(n)or self.fld(n,320)!=b or self.fld(n,400)!=0:return 0
    self.setfield(n,400,1);return 1
   if name=="retainedlayout_binding_valid":
    n=args[1];g=self.fld(n,384)
    return int(self.fld(n,360)==1 and self.valid_node(g)and self.fld(n,392)==self.fld(g,320)and self.fld(g,400)==1 and self.nodes[n]["shape"]==self.nodes[g]["shape"]and self.nodes[n]["dtype"]==self.nodes[g]["dtype"])
   if name=="retainedlayout_gradient_valid":
    n=args[1];return int(self.valid_node(n)and self.fld(n,32)==0 and self.fld(n,40)==0 and self.fld(n,200)in(0,1))
   if name=="native_gradient_layout_record_v1":self.layout_events.append(list(args));return 1
   if name=="record":
    _,n,k,p,right=args;need(k==43 and right==0 and self.valid_node(p),"cast edge fixture")
    if self.get(4080):self.setfield(n,32,0);return 1
    self.setfield(n,40,k);self.setfield(n,48,p);self.setfield(n,72,1);self.setfield(p,208,self.fld(p,208)+1);return 1
   if name=="so_audit":return self.audit
   if name=="u1524_rankn_fill_admit":return 0
   if name=="scanad3845_previous_backward_command":self.error=5;self.word(0,5);return 0
   if name=="r41_rankn_external_seed_valid":
    n=args[1];return int(self.valid_node(n)and self.fld(n,32)==0 and self.fld(n,40)==0)
   if name=="rankn_make_descriptor":
    _,dt,rank,count,storage,offset,geo,hold,req=args;self.last_ctor=tuple(args)
    sh=[self.get(geo+64+i*8)for i in range(rank)];st=[self.get(geo+64+rank*8+i*8)for i in range(rank)]
    need(math.prod(sh)==count and offset==0,"bounded complete descriptor constructor")
    return self.fresh(dt,sh,st,req=req)
   if name in("rankn_to_copy_tensor","rankn_to_copy_value","u1524_rankn_fill_address"):return Raw.call(self,name,args)
   if name=="half_mul_to_f32":
    b,dt=args;v=number(b,dt);need(math.isfinite(v),"finite decode");return scalar(v,0)
   if name=="half_mul_cast":
    b,source,target,nan=args;need(source in(0,4,5,6)and target in(0,4,5,6),"finite conversion domain")
    v=number(b,source);need(math.isfinite(v),"finite source");return scalar(v,target)
   if name=="widen32":return scalar(number(args[0],0),4)
   if name=="wrapped_f64_to_f32":return scalar(number(args[0],4),0)
   if name=="to_f32_to_i64":
    v=number(args[0],0);need(math.isfinite(v)and -(1<<63)<=v<(1<<63),"finite signed64 conversion");return math.trunc(v)&MASK
   if name in("integer_i64_to_f32","integer_i64_to_f64"):
    v=args[0]if args[0]<(1<<63)else args[0]-(1<<64);return scalar(v,0 if name.endswith("f32")else 4)
   if name=="scalar_float_fill_convert":
    _,kind,word,dt,mode=args;need(dt in(14,15,16,17),"finite fp8 domain")
    if kind==8:
     need(mode==0,"decode mode");v=fp8_decode(word,dt);need(v is not None,"finite fp8 source");return scalar(v,0)
    need(kind==4 and mode==MASK,"encode mode");return fp8_encode(number(word,4),dt)
   if name=="tversion":return self.versions[args[1]]
   if name=="rankn_readonly_version_at_least":return int(args[2]<=self.versions[args[1]])
   if name=="terror":self.error=args[1];self.word(0,args[1]);return 0
   result=super().call(name,args)
   if name not in("dptr","rankn_shape_base","rankn_stride_base","tensor_dtype"):self.semantic_returns.append(dict(function=name,args=list(args),result=result))
   return result
  def metadata(self,n):
   if not n:return None
   z=self.nodes[n]
   return dict(dtype="torch."+next(k for k,v in DT.items()if v==z["dtype"]),shape=z["shape"],strides=z["strides"],storage_offset=self.fld(n,232)//WIDTH[z["dtype"]],raw_hex=self.bytes_logical(n).hex(),requires_grad=bool(self.fld(n,32)),is_leaf=self.fld(n,40)==0,version=self.versions[n])
 rows=[];case_rows=[]
 def check(group,label,actual,expected,detail=None):
  row=dict(group=group,label=label,actual=actual,expected=expected,detail=detail);rows.append(row);globals()["PROGRESS"]=dict(controls=len(rows),last=row)
  need(actual==expected,"source model "+group+"/"+label+": "+repr(actual)+" != "+repr(expected))
 for rank,dt,kind in itertools.product((0,1,4,5,6,64,65),range(18),(0,43,44,64162,17)):
  a=VM(old);b=VM();before=Raw.call(a,"native_half_owned_graph_type_admit_r47_v1",[rank,dt,kind]);after=Raw.call(b,"native_half_owned_graph_type_admit_r47_v1",[rank,dt,kind])
  extra=5<=rank<=64 and((dt in(5,6)and kind in(0,44))or(dt in FLOATS and kind==43))
  check("type_admit","%s/%s/%s"%(rank,dt,kind),bool(after),bool(before or extra))
 for source,target,rank in itertools.product((0,4,5,6),FLOATS,(5,6,64)):
  v=VM();shape=[1]*(rank-2)+[2,3];v.make(1,source,shape,req=1);v.make(2,target,shape,parent=1,req=1,kind=43)
  result=v.call("rankn_cast_ad_header_r46_v1",[0,2]);expected=int(source in(5,6)or target in(0,4))
  check("whole_header","%s/%s/%s"%(source,target,rank),result,expected)
 for off,value in((48,2),(304,0),(240,0),(32,0),(72,0),(64,1),(320,0),(184,1),(664,1),(96,0),(112,0),(120,1),(128,0),(136,6),(144,1),(152,1),(216,0),(224,0),(192,0)):
  v=VM();v.make(1,5,[1,1,1,2,3],req=1);v.make(2,7,[1,1,1,2,3],parent=1,req=1,kind=43);v.setfield(2,off,value)
  before=bytes(v.memory);result=v.call("rankn_cast_ad_header_r46_v1",[0,2])
  check("whole_header_negative",str(off),result,0);check("whole_header_readonly",str(off),bytes(v.memory)==before,True)
 population=json.loads(population_raw);reference=json.loads(reference_raw)
 need(len(population["cases"])==len(reference["rows"])==196,"complete196 population")
 refs={r["case"]["id"]:r for r in reference["rows"]};need(len(refs)==196,"unique reference cases")
 original_expected_errors=0;actual_errors=0;backward_total=0
 for case in population["cases"]:
  cid=case["id"];r=refs[cid];need(r["case"]==case,"whole original case");e=r["expected"];v=VM();source=DT[case["source"]];target=DT[case["target"]]
  root=v.make(1,source,case["base_shape"]);v.load_raw(root,bytes.fromhex(case["raw_hex"]))
  check("constructor_requires",str(cid),v.call("leaf_requires_grad",[0,40001,int(case["requires_grad"])]),40001)
  inp=root;permutation=case["permutation"]
  if permutation!=list(range(len(permutation))):
   z=v.nodes[root];inp=v.make(2,source,[z["shape"][i]for i in permutation],[z["strides"][i]for i in permutation],data=z["data"],parent=root,req=int(case["requires_grad"]),kind=44)
   for off,value in{72:1,160:v.fld(root,320),176:113,184:77,216:v.fld(root,216),224:v.fld(root,224),408:1,600:0,640:root,648:v.fld(root,320),656:0,664:1}.items():v.setfield(inp,off,value)
   v.setfield(root,600,1);hp=950000;hs=970000;v.holds[77]=(hp,128,hs)
   for off,value in{0:3544424464039105608,8:1,16:len(permutation),24:v.node_pointer(inp),32:v.fld(inp,320),40:113,48:len(permutation),56:0}.items():v.word(hp+off,value)
   v.memory[hp+64:hp+128]=bytes(permutation)+bytes(64-len(permutation))
  need(v.nodes[inp]["shape"]==case["shape"],"case shape/permutation")
  check("input_metadata",str(cid),v.metadata(inp),e["before"]["input"]["value"])
  v.word(4080,int(case["no_grad"]))
  if not case["copy"]and source==target:out=inp
  else:
   mode={"preserve_format":0,"contiguous_format":1,"channels_last_3d":3}[case["memory_format"]]
   out=v.call("rankn_to_copy_tensor",[0,inp,inp,mode,target])
  need(out!=0,"forward allocation case"+str(cid)+" error="+str(v.error))
  check("forward_metadata",str(cid),v.metadata(out),e["forward"]["state"]["output"]["value"])
  v.word(4080,0);mutation=case["mutation"]
  if mutation:
   n=inp if mutation["where"]=="input"else out;dt=v.nodes[n]["dtype"];word=scalar(mutation["value"],5 if dt==13 else dt)
   check("mutation",str(cid),v.call("f32_grad_fill_previous_tensor_v1",[0,n,word,1]),1)
   check("mutation_metadata",str(cid),v.metadata(n),e["backward"][0]["before"][mutation["where"]]["value"])
   check("mutation_graph",str(cid),v.call("normalization_cast_graph_r46_v1",[0,out]),2)
  observations=[]
  for j,seed in enumerate(case["backward"]):
   expected=e["backward"][j];v.steps=0;v.error=0;v.word(0,0);v.memory[v.report:v.report+32]=bytes(32)
   g=v.fresh(DT[seed["seed_dtype"]],seed["seed_shape"]);v.load_raw(g,bytes.fromhex(seed["seed_raw_hex"]));seed_before=v.metadata(g)
   check("seed_before",str(cid)+"/"+str(j),seed_before,expected["seed"]["value"])
   if v.fld(out,32):
    check("backward_selected",str(cid)+"/"+str(j),v.call("normalization_cast_selected_r46_v1",[0,out]),1)
    result=v.call("normalization_cast_backward_r46_v1",[0,out,g,int(seed["retain_graph"]),v.report])
   else:result=v.call("backward_command",[0,40000+out,40000+g,int(seed["retain_graph"])])
   want=int(expected["result"]["kind"]=="value");original_expected_errors+=not want;actual_errors+=not bool(result);backward_total+=1
   check("backward_result",str(cid)+"/"+str(j),result,want,dict(error=v.error,report=[v.get(v.report+i*8)for i in range(3)],last_returns=v.semantic_returns[-40:]))
   if not want:check("backward_error",str(cid)+"/"+str(j),v.error,2 if seed["seed_kind"]!="normal"else 12)
   check("seed_unchanged",str(cid)+"/"+str(j),v.metadata(g),expected["seed_after"]["value"])
   grad=v.fld(root,384);metadata=v.metadata(grad)
   check("gradient",str(cid)+"/"+str(j),metadata,expected["after"]["root_grad"]["value"])
   observations.append(dict(index=j,result=result,error=v.error,root_grad=metadata,seed_before=seed_before,seed_after=v.metadata(g)))
  case_rows.append(dict(id=cid,whole_case=case,reference_identity=pin(enc(e)),forward=v.metadata(out),backward=observations,executed_functions=sorted(set(v.executed))))
 check("population","all588",backward_total,588);check("population","expected92errors",original_expected_errors,92);check("population","actual92errors",actual_errors,92)
 for dt,rank,failure in itertools.product((5,6,13),(5,6),("valid","short_storage","dead_storage","bad_stride","version_overflow","audit_error")):
  v=VM();shape=[1]*(rank-2)+[2,3];v.make(1,5,shape,req=1);v.make(2,dt,shape,parent=1,req=1,kind=43);v.load_raw(2,b"".join((scalar(x,5 if dt==13 else dt)).to_bytes(WIDTH[dt],"little")for x in(1,2,.5,-1,-2,0)))
  if failure=="short_storage":v.word(v.resources[v.fld(2,216)]+24,5*WIDTH[dt])
  if failure=="dead_storage":v.dead_storage.add(v.fld(2,216))
  if failure=="bad_stride":v.nodes[2]["strides"][-2]=100;v.word(v.nodes[2]["stride_pointer"]+(rank-2)*8,100);geo=v.holds[v.fld(2,104)][0];v.word(geo+64+rank*8+(rank-2)*8,100)
  if failure=="version_overflow":v.bump_ok=0
  if failure=="audit_error":v.audit=9
  data=v.nodes[2]["data"];before=bytes(v.memory[data:data+256]);version=v.versions[2];word=scalar(2,5 if dt==13 else dt)
  result=v.call("f32_grad_fill_previous_tensor_v1",[0,2,word,1]);label="%s/%s/%s"%(dt,rank,failure)
  check("fill_rejection",label,result,int(failure=="valid"))
  if failure!="valid":
   check("fill_no_data_write",label,bytes(v.memory[data:data+256])==before,True);check("fill_no_version_write",label,v.versions[2],version)
  else:check("fill_one_version",label,v.versions[2],version+1)
 for name,row in C["files"].items():
  before=row["before"]["text"];after=row["after"]["text"];need(pin(before.encode())=={k:row["before"][k]for k in("bytes","sha256")}and pin(after.encode())=={k:row["after"][k]for k in("bytes","sha256")},"whole client spec")
  x=before
  for change in row["exact_edits"]:need(x.count(change["before"])==1,"client forward unique");x=x.replace(change["before"],change["after"],1)
  need(x==after,"whole client after")
  for change in reversed(row["exact_edits"]):need(x.count(change["after"])==1,"client inverse unique");x=x.replace(change["after"],change["before"],1)
  need(x==before,"whole client inverse");ast.parse(after)
  check("client_full_ast",name,True,True)
 client_protocol=verify_clients(client_spec_raw,population_raw);rows.extend(client_protocol["results"])
 groups={g:sum(r["group"]==g for r in rows)for g in sorted({r["group"]for r in rows})}
 return dict(schema="r47.high196.outer.bounded-source-model.v1",status="PASS_BOUNDED_HIGH196_OUTER_SOURCE_MODEL",controls=len(rows),groups=groups,results=rows,case_count=196,backward_count=588,original196=case_rows,
  synthetic_resources=True,actual_owner_model=False,resource_contracts=resource_contracts,client_protocol=client_protocol,typed_store_low_byte_contract=dict(identity=pin(new["typed_store"].encode()),whole_utf8=new["typed_store"],semantics="u64 right shift and wrap-u8 for each byte; low width bytes only"),
  inner_factory_projection=dict(original=pin(inner_model_raw),derived=pin(factory.encode()),whole_after_utf8=factory,operation="exact prefix before first rows collection plus explicit VM/fn return"),
  executed_whole_functions={n:dict(identity=pin(new[n].encode()),whole_utf8=new[n])for n in sorted(executed)},
  inputs=dict(runtime=pin(runtime_raw),inner_spec=pin(inner_spec_raw),outer_spec=pin(outer_spec_raw),inner_model=pin(inner_model_raw),read_vm=pin(read_vm_raw),population=pin(population_raw),reference=pin(reference_raw),client_spec=pin(client_spec_raw)),
  compiler_executed=False,native_executed=False,Torch_executed=False,original196_native_qualification=None,
  scope="Complete HIA numerical and control bodies with explicit synthetic allocation/resource cutpoints; exact original196 finite data and588 backward metadata; no actual Owner/native or general NaN-payload qualification.")

def verify_clients(client_spec_raw,population_raw):
 import enum,sys,textwrap
 spec=json.loads(client_spec_raw);population=json.loads(population_raw);results=[];method_records={}
 DType=enum.IntEnum("DType",{n:c for n,c in DT.items()})
 DType.itemsize=property(lambda value:WIDTH[int(value)])
 class NativeError(RuntimeError):
  def __init__(self,status):self.status=status;super().__init__(status)
 class ProtocolError(RuntimeError):pass
 def metadata_value(shape,strides,numel,dtype,requires,is_leaf,incarnation,*tail):
  return types.SimpleNamespace(shape=tuple(shape),strides=tuple(strides),numel=numel,dtype=dtype,requires_grad=requires,is_leaf=is_leaf,incarnation=incarnation,storage_id=tail[0],version_id=tail[1],version=tail[2],storage_offset_bytes=tail[3],storage_bytes=tail[4])
 def ordinary(meta):
  return None if meta is None else {k:(int(v)if isinstance(v,DType)else list(v)if isinstance(v,tuple)else v)for k,v in vars(meta).items()}
 def add(label,actual,expected):
  need(actual==expected,"client protocol "+label+": "+repr(actual)+" != "+repr(expected));results.append(dict(group="client_protocol",label=label,actual=actual,expected=expected))
 def selected(text,name):
  tree=ast.parse(text);matches=[n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name==name];need(len(matches)==1,"one complete method "+name)
  n=matches[0];return textwrap.dedent("".join(text.splitlines(keepends=True)[n.lineno-1:n.end_lineno]))
 def make_role(role,when):
  name="_r47high_client_"+role+"_"+when;package=types.ModuleType(name);package.__path__=[];sys.modules[name]=package
  n=types.ModuleType(name+"._native");n.MAX_BODY_BYTES=1<<20;n.Payload=lambda b:("payload",b.hex());n.ProtocolError=ProtocolError;n.reference=lambda x:("reference",x);sys.modules[n.__name__]=n
  t=types.ModuleType(name+"._tensor");t.DType=DType;t.TensorMetadata=metadata_value;t._InvalidNoGradViewMetadata=lambda *a:metadata_value(*a);sys.modules[t.__name__]=t
  rk=types.ModuleType(name+"._rankn");rk.__package__=name;sys.modules[rk.__name__]=rk
  rk_text=spec["files"][role+"/heptatorch/_rankn.py"][when]["text"];exec(compile(rk_text,rk.__name__,"exec"),rk.__dict__)
  tensor_text=spec["files"][role+"/heptatorch/_tensor.py"][when]["text"];helper=selected(tensor_text,"_physical_backward_metadata")
  ns=dict(DType=DType,TensorMetadata=metadata_value,NativeError=NativeError,ProtocolError=ProtocolError,struct=struct,math=math,_rankn=rk,**{n:DType(c)for n,c in DT.items()if n!="bool"})
  exec(compile(helper,role+"."+when+".physical_helper.py","exec"),ns)
  method_records[role+"/"+when]=dict(physical=dict(whole_utf8=helper,**pin(helper.encode())),rankn=dict(**pin(rk_text.encode())))
  return rk,ns,ns["_physical_backward_metadata"]
 class Native:
  def __init__(self,rank,dt,fail=0,corrupt=False,probe=True):
   self.shape=tuple([1]*(rank-2)+[2,3])if rank>=2 else((),(3,))[rank];self.strides=tuple(F for F in dense_for_client(self.shape))
   self.dt=DType(dt);self.calls=[];self.fail=fail;self.corrupt=corrupt;self.probe=probe
  def command(self,*args):
   self.calls.append(list(args))
   if len(self.calls)==self.fail:raise NativeError(2)
   count=math.prod(self.shape);rank=len(self.shape);code=int(self.dt);handle=51;w=self.dt.itemsize
   if args[:2]==(96,handle):
    return types.SimpleNamespace(value=code+int(self.corrupt),payload=struct.pack("<5Q",code,w,1,1,0))
   if args==(147,1,2,handle):
    words=[1,code,rank,count,0,count,9,10,0,1,0,0,11,64+16*rank,*self.shape,*self.strides]
    return types.SimpleNamespace(value=handle,payload=struct.pack("<"+"Q"*len(words),*words))
   if args==(13,handle):
    sh=list(self.shape[:4])+[0]*max(0,4-rank);st=list(self.strides[:4])+[0]*max(0,4-rank)
    words=[rank,count,1,*sh,*st,9,10,0,0,count*w];need(len(words)==16,"inline metadata fixture")
    return types.SimpleNamespace(value=handle,payload=struct.pack("<16Q",*words))
   raise AssertionError("unexpected metadata command "+repr(args))
  def _graph_probe(self,handle,action):self.calls.append(["probe",handle,action]);return self.probe
 def dense_for_client(shape):
  result=[0]*len(shape);step=1
  for i in range(len(shape)-1,-1,-1):result[i]=step;step*=max(1,shape[i])
  return result
 def tensor_for(native,rank):
  return types.SimpleNamespace(_rankn=rank>4,_session=types.SimpleNamespace(native=native,_handle=lambda tensor:51))
 for role in("client14","canonical_client14"):
  rk,ns,helper=make_role(role,"after");oldrk,oldns,oldhelper=make_role(role,"before")
  for rank,dt,half_only,complex_output in itertools.product((0,1,4,5,6,64),FLOATS,(False,True),(False,True)):
   native=Native(rank,dt);tensor=tensor_for(native,rank);meta=helper(tensor,half_only=half_only,complex_output=complex_output)
   allowed=not half_only or dt in(5,6)or complex_output and dt in(7,8,13)
   label="%s/%s/%s/%s/%s"%(role,rank,dt,half_only,complex_output)
   if allowed:
    expected=ordinary(metadata_value(native.shape,native.strides,math.prod(native.shape),DType(dt),True,True,1,9,10,0,0,math.prod(native.shape)*WIDTH[dt]))
    add(label+"/value",ordinary(meta),expected)
    trace=[[96,51,6],[147,1,2,51],[96,51,6]]if rank>4 else[[96,51,6],[13,51]]
    add(label+"/readonly_commands",native.calls,trace)
   else:add(label+"/filtered",(ordinary(meta),native.calls),(None,[[96,51,6]]))
   if rank<=4:
    previous=Native(rank,dt);oldmeta=oldhelper(tensor_for(previous,rank),half_only=half_only,complex_output=complex_output)
    add(label+"/old_inline",(ordinary(meta),native.calls),(ordinary(oldmeta),previous.calls))
  for rank,dt,failure in itertools.product((5,6,64),(5,6,7,8,13),(1,2,3)):
   native=Native(rank,dt,fail=failure);meta=helper(tensor_for(native,rank),half_only=True,complex_output=True)
   add("%s/native_error/%s/%s/%s"%(role,rank,dt,failure),meta,None)
  for rank,dt in itertools.product((0,4,5,6,64),(5,6,7,8,13)):
   native=Native(rank,dt,corrupt=True);caught=None
   try:helper(tensor_for(native,rank),half_only=True,complex_output=True)
   except ProtocolError:caught="ProtocolError"
   add("%s/protocol/%s/%s"%(role,rank,dt),caught,"ProtocolError")
  for case in population["cases"]:
   raw=bytes.fromhex(case["raw_hex"]);shape=tuple(case["base_shape"]);dtype=DType(DT[case["source"]]);req=case["requires_grad"]
   cmds=rk.literal_commands(raw,shape,dtype,req,lambda *a:("inline",))
   config=rk.geometry(shape,rk.contiguous_strides(shape),dtype,0,math.prod(shape));expected=[(147,1,1,("payload",config.hex()),len(config),("payload",raw.hex()),len(raw),0)]
   if req:expected.append((90,("reference",1),1))
   add("%s/literal196/%s"%(role,case["id"]),cmds,expected)
  for rank,dt,req in itertools.product((1,4,5,6,64),range(18),(False,True)):
   if dt==3:continue
   dtype=DType(dt);shape=(1,)*rank;raw=bytes(WIDTH[dt]);legacy=lambda *args:("inline",)
   def attempt(module):
    try:return("value",module.literal_commands(raw,shape,dtype,req,legacy))
    except TypeError as e:return("TypeError",str(e))
   a=attempt(oldrk);b=attempt(rk)
   if rank>4 and req and dt in(5,6):
    add("%s/literal_extension/%s/%s"%(role,rank,dt),(a[0],b[0]),("TypeError","value"))
   else:add("%s/literal_legacy/%s/%s/%s"%(role,rank,dt,req),b,a)
  for rank,dt in itertools.product((5,6,64),FLOATS):
   native=Native(rank,dt);a=rk.metadata(tensor_for(native,rank),51)
   add("%s/default_metadata_mode/%s/%s"%(role,rank,dt),native.calls[-1],[96,51,2])
   add("%s/default_metadata_shape/%s/%s"%(role,rank,dt),list(a.shape),list(native.shape))
 return dict(status="PASS_HIGH196_CLIENT_SOURCE_PROTOCOL_MODEL",controls=len(results),results=results,whole_methods=method_records,native_executed=False,source_only=True)
