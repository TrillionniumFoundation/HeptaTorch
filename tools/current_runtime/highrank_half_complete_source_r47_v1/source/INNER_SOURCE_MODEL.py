"""Bounded source model for high-rank half geometry and finite accumulation.

This runs complete HIA function bodies with explicit, pinned primitive and
resource-validation cutpoints over synthetic buffers. It is not an actual Owner
snapshot, native execution, Torch comparison, or general NaN-payload qualification.
"""
import copy,hashlib,itertools,json,math,re,struct,types
MASK=(1<<64)-1
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def word32(v):return int.from_bytes(struct.pack("<f",v),"little")
def float32(v):return struct.unpack("<f",v.to_bytes(4,"little"))[0]
def word64(v):return int.from_bytes(struct.pack("<d",v),"little")
def float64(v):return struct.unpack("<d",v.to_bytes(8,"little"))[0]
def width(dt):return {0:4,4:8,5:2,6:2,7:8,8:16,13:4,14:1,15:1,16:1,17:1}.get(dt,4)
def narrow(value,dt):
 if dt==0:return word32(value)
 if dt==4:return word64(value)
 if dt==5:return int.from_bytes(struct.pack("<e",value),"little")
 need(dt==6,"finite oracle dtype")
 bits=word32(value)
 if math.isnan(value):return 32704
 return ((bits+32767+((bits>>16)&1))>>16)&65535
def real(bits,dt):
 if dt==0:return float32(bits)
 if dt==4:return float64(bits)
 if dt==5:return struct.unpack("<e",bits.to_bytes(2,"little"))[0]
 need(dt==6,"finite decode dtype");return float32(bits<<16)
def dense(shape):
 out=[0]*len(shape);step=1
 for i in range(len(shape)-1,-1,-1):out[i]=step;step*=max(shape[i],1)
 return out
def offsets(shape,strides):
 if math.prod(shape)==0:return []
 return [sum(i*s for i,s in zip(point,strides))for point in itertools.product(*[range(x)for x in shape])]
def whole_functions(raw):
 return {m[1]:m[0]for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",raw.decode(),re.M)}
CUTPOINTS={
 "dptr":"synthetic descriptor address; no Owner table claim",
 "getw":"complete bounded little-endian unsigned64 read",
 "r43_local_getw_f64_bcast_union_r38_v1":"same pinned complete unsigned64 primitive",
 "r43_local_getw_scan3920v1_08":"same pinned complete unsigned64 primitive",
 "r43_local_getw_alpha_f64_partition_r39_v1":"same pinned complete unsigned64 primitive",
 "r43_local_getw_scan3920v1_04":"same pinned complete unsigned64 primitive",
 "selfmul_getw_capacity_pub4_v1":"same pinned complete unsigned64 primitive",
 "r45_leaf_view_getw":"bounded synthetic descriptor word read",
 "putw":"complete bounded unsigned64 store",
 "typed_load":"complete bounded2/4/8-byte raw load",
 "typed_store":"complete bounded1/2/4/8-byte raw store",
 "rankn_shape_base":"fixture shape-array address",
 "rankn_stride_base":"fixture stride-array address",
 "tensor_dtype":"fixture descriptor word576",
 "u1524_rankn_fill_address":"independent logical-index geometry oracle",
 "rankn_copy_same_buffer_bytes":"range-checked byte copy",
 "rankn_i64_binary_strides":"canonical strides with empty dimensions preserved",
 "alloc":"bounded synthetic zeroed allocation; records exactrequestedbytes, not real resources",
 "rankn_make_descriptor":"records allconstructorargs and creates synthetic geometry only",
 "hold_release":"synthetic release log only; no resource-lifecycle qualification",
 "bump_version":"synthetic version count only",
 "rankn_fill_tensor":"exactlogicalelement typed store",
 "terror":"records actualerrorcode and returns0",
 "half_mul_to_f32":"finite F16/BF16/F32/F64 decode-to-F32",
 "half_mul_cast":"finite F32-to-half round-to-nearest-even plus canonical factory quietNaN",
 "scalar_add_preserving_bits":"finite F32 add rounded toF32; NaN payload excluded",
 "strided_numeric_add64_v1":"finite F64 add; mode/originaltrace retained",
 "rankn_descriptor_valid":"explicit valid/invalid fixture control, completebody pin",
 "so_version_live":"explicit live/dead Version control, completebody pin",
 "u1542_rankn_adview_geometry_valid":"explicit completegeometry contract control, fullbody pin",
 "r41_rankn_external_seed_valid":"explicit legacyseed return control, fullbody pin",
 "rankn_to_copy_tensor":"records complete highseed conversion dispatch; conversion arithmetic not replaced qualification",
 "rankn_to_copy_value":"only exact scalarone for existing0/4/5/6 path in this model",
 "private_hold":"explicit exact128B live/private-storage contract; raw128B reader executes unchanged",
 "so_slot_lookup":"fixture type6 handle lookup only; fullOwner table verification not claimed",
 "so_uget":"bounded synthetic role-row word read",
 "r45_physical_root_valid":"explicit validated parent-resource contract; fullbody pinned",
 "rankn_readonly_version_at_least":"capturedvalue <= controlled currentversion, fullbody pinned",
 "tversion":"controlled parent-shared Version counter; fullbody pinned",
}
def verify(runtime_raw,spec_raw,vm_raw):
 S=json.loads(spec_raw);old=whole_functions(runtime_raw);new=dict(old)
 for name,row in S["functions"].items():
  need(old[name]==row["before"]["text"],"whole runtime preimage "+name)
  text=old[name]
  for edit in row["exact_edits"]:
   need(text.count(edit["before"])==1,"unique source forward");text=text.replace(edit["before"],edit["after"],1)
  need(text==row["after"]["text"],"whole source after");new[name]=text
 for name,row in S["new_functions"].items():need(name not in new,"fresh helper");new[name]=row["body"]
 B=types.ModuleType("_high196_pinned_read_vm");exec(compile(vm_raw,"READ_MODEL.multi.py","exec"),B.__dict__)
 cut={name:dict(identity=pin(new[name].encode()),whole_utf8=new[name],semantics=meaning)for name,meaning in CUTPOINTS.items()}
 class VM(B.VM):
  def __init__(self,functions):
   self.functions=functions;self.memory=bytearray(2097152);self.cache={};self.steps=0;self.calls={};self.reads=0
   self.nodes={};self.trace=[];self.writes=[];self.error=0;self.nextalloc=1048576;self.nextnode=60
   self.valid=1;self.live=1;self.geometry=1;self.legacy=1;self.fail_alloc=False;self.last_ctor=None;self.copy_args=None;self.version_count=0;self.releases=[]
   self.end=100;self.pool_base=0;self.word(8,self.end);self.word(80,999)
   self.hold_live=1;self.hold_data=300000;self.hold_slot=310000;self.root_valid=1;self.current_version=1
  def address(self,at):need(type(at)is int and 0<=at<len(self.memory),"synthetic address");return at
  def get(self,at,owner=False):
   need(not owner,"no synthesizedOwner");self.reads+=1;return self.physical(at)
  def node_pointer(self,node):need(node in self.nodes,"known fixture node");return self.nodes[node]["pointer"]
  def word(self,at,value,owner=False):
   need(not owner and type(value)is int and 0<=value<=MASK and 0<=at<=len(self.memory)-8,"boundedword")
   self.memory[at:at+8]=value.to_bytes(8,"little")
  def record_write(self,at,data):
   need(0<=at<=len(self.memory)-len(data),"complete writerange");self.memory[at:at+len(data)]=data;self.writes.append((at,data.hex()))
  def make(self,node,dt,shape,strides=None,offset=0,data=None,parent=0,req=0,kind=0):
   shape=list(shape);strides=list(dense(shape)if strides is None else strides);need(len(shape)==len(strides)<=65,"fixture rank")
   ptr=8192+node*672;sp=100000+node*1200;st=sp+544
   base=400000+node*4096 if data is None else data
   self.nodes[node]=dict(pointer=ptr,shape=shape,strides=strides,shape_pointer=sp,stride_pointer=st,data=base+offset,dtype=dt,offset=offset)
   for i,v in enumerate(shape):self.word(sp+i*8,v)
   for i,v in enumerate(strides):self.word(st+i*8,v)
   for at,v in {0:len(shape),8:math.prod(shape),16:base+offset,32:req,40:kind,48:parent,64:node,200:1,216:101,224:201,232:offset,304:1,320:node+1,576:dt,600:1,640:node,648:node+1,656:0,664:1}.items():self.word(ptr+at,v)
   return node
  def setfield(self,node,at,value):self.word(self.node_pointer(node)+at,value)
  def logical_address(self,node,index):
   n=self.nodes[node];shape=n["shape"];stride=n["strides"];need(0<=index<math.prod(shape),"logicalindex")
   off=0
   for size,step in reversed(list(zip(shape,stride))):off+=(index%size)*step;index//=size
   return n["data"]+off*width(n["dtype"])
  def populate(self,node,values):
   n=self.nodes[node];need(len(values)==math.prod(n["shape"]),"valuecount")
   for i,value in enumerate(values):
    at=self.logical_address(node,i);w=width(n["dtype"]);self.memory[at:at+w]=narrow(value,n["dtype"]).to_bytes(w,"little")
  def call(self,name,args):
   if name not in CUTPOINTS:return super().call(name,args)
   need(pin(self.functions[name].encode())==cut[name]["identity"],"fixed primitive wholebody "+name)
   self.trace.append((name,tuple(args)));self.calls[name]=self.calls.get(name,0)+1
   if name=="private_hold":return self.hold_data if args[1:]==[77,128]and self.hold_live else 0
   if name=="so_slot_lookup":return self.hold_slot if args[1:]==[6,77]and self.hold_live else 0
   if name=="so_uget":need(self.hold_slot<=args[1]<=self.hold_slot+56,"fixture role range");return self.get(args[1])
   if name=="r45_physical_root_valid":return self.root_valid
   if name=="rankn_readonly_version_at_least":return args[2]<=self.current_version
   if name=="tversion":return self.current_version
   if name=="dptr":return self.node_pointer(args[1])
   if name=="getw"or name.startswith("r43_local_getw_")or name in("selfmul_getw_capacity_pub4_v1","r45_leaf_view_getw"):return self.get(args[1])
   if name=="putw":self.record_write(args[1],args[2].to_bytes(8,"little"));return 1
   if name=="typed_load":
    _,at,w=args;need(w in(2,4,8)and 0<=at<=len(self.memory)-w,"typedloadwidth/range");return int.from_bytes(self.memory[at:at+w],"little")
   if name=="typed_store":
    _,at,w,v=args;need(w in(1,2,4,8)and type(v)is int and 0<=v<1<<(8*w),"typedstorewidth/value");self.record_write(at,v.to_bytes(w,"little"));return 1
   if name=="rankn_shape_base":return self.nodes[args[1]]["shape_pointer"]
   if name=="rankn_stride_base":return self.nodes[args[1]]["stride_pointer"]
   if name=="tensor_dtype":return self.get(self.node_pointer(args[1])+576)
   if name=="u1524_rankn_fill_address":return self.logical_address(args[1],args[2])
   if name=="rankn_copy_same_buffer_bytes":
    _,src,dst,n=args;need(0<=src<=len(self.memory)-n,"copyreadrange");self.record_write(dst,bytes(self.memory[src:src+n]));return 1
   if name=="rankn_i64_binary_strides":
    _,rank,sp,st=args;sh=[self.get(sp+i*8)for i in range(rank)]
    for i,v in enumerate(dense(sh)):self.record_write(st+i*8,v.to_bytes(8,"little"))
    return 1
   if name=="alloc":
    if self.fail_alloc:return 0
    n=args[1];at=self.nextalloc;need(0<=n<=65536 and at+n<=len(self.memory),"boundedfixtureallocation")
    self.nextalloc+=(n+15)//16*16;self.memory[at:at+n]=bytes(n);self.word(80,at+100);return at
   if name=="rankn_make_descriptor":
    _,dt,rank,count,storage,offset,geo,hold,req=args;self.last_ctor=tuple(args)
    sh=[self.get(geo+64+i*8)for i in range(rank)];st=[self.get(geo+64+rank*8+i*8)for i in range(rank)]
    need(math.prod(sh)==count,"constructorcount");node=self.nextnode;self.nextnode+=1
    self.make(node,dt,sh,st,offset*width(dt),data=720000+(node-60)*8192,req=req)
    return node
   if name=="hold_release":self.releases.append(args[1]);return 1
   if name=="bump_version":self.version_count+=1;return 1
   if name=="rankn_fill_tensor":
    node=args[1];dt=self.nodes[node]["dtype"];w=width(dt)
    for i in range(math.prod(self.nodes[node]["shape"])):self.record_write(self.logical_address(node,i),args[2].to_bytes(w,"little"))
    return 1
   if name=="terror":self.error=args[1];return 0
   if name=="half_mul_to_f32":return word32(real(args[0],args[1]))
   if name=="half_mul_cast":
    x,source,target,nan=args;need(source==0 and target in(5,6),"fixedfinitecastdomain");v=float32(x)
    need(math.isfinite(v)or (x==2143289344 and nan==32704),"onlyfinite/canonicalfactoryNaN")
    return narrow(v,target)
   if name=="scalar_add_preserving_bits":
    a,b=map(float32,args);need(math.isfinite(a)and math.isfinite(b),"finiteonly");return word32(a+b)
   if name=="strided_numeric_add64_v1":
    a,b,alpha,mode=args;need(alpha==1 and mode in(0,1),"originalf64addmode");x,y=float64(a),float64(b);need(math.isfinite(x)and math.isfinite(y),"finitewide");return word64(x+y)
   if name=="rankn_descriptor_valid":return self.valid
   if name=="so_version_live":return self.live
   if name=="u1542_rankn_adview_geometry_valid":return self.geometry
   if name=="r41_rankn_external_seed_valid":return self.legacy
   if name=="rankn_to_copy_tensor":self.copy_args=tuple(args);return 919
   if name=="rankn_to_copy_value":
    _,x,source,target,neg,conj=args;need(source==0 and x==1065353216 and neg==conj==0 and target in(0,4,5,6),"onlyimplicitrealone");return narrow(1.0,target)
   raise AssertionError("unhandledcutpoint "+name)
 rows=[]
 def check(group,label,actual,expected,details=None):
  need(actual==expected,group+"/"+label+" actual="+repr(actual)+" expected="+repr(expected));rows.append(dict(group=group,label=label,actual=actual,expected=expected,details=details))
 # Whole edited functions, ABI-preserving unique fragments and inverse are checked again.
 for name,row in S["functions"].items():
  b=row["after"]["text"]
  for e in reversed(row["exact_edits"]):need(b.count(e["after"])==1,"whole inverse unique");b=b.replace(e["after"],e["before"],1)
  check("whole_inverse",name,b==old[name],True)
 # Complete type/rank/shape comparison, including rank64 and every mismatched axis.
 for dt in (0,4,5,6,7,8,13,14,17):
  for rank in (0,1,4,5,6,64):
   sh=[1]*rank
   for same in (True,False):
    vm=VM(new);vm.make(1,dt,sh);vm.make(2,dt if same else (6 if dt!=6 else 5),sh)
    expected=1 if same and (dt in(0,4)or dt in(5,6)and rank>4)else 0
    check("shape",str((dt,rank,same)),vm.call("strided60015_shape_equal",[0,1,2]),expected)
 for rank in(5,6,64):
  for axis in range(rank):
   vm=VM(new);sh=[1]*rank;other=list(sh);other[axis]=2;vm.make(1,5,sh);vm.make(2,5,other)
   check("shape_axis",str((rank,axis)),vm.call("strided60015_shape_equal",[0,1,2]),0)
 # Complete header functions with explicit geometry/Version boundary controls.
 for name in("strided60015_header","r41_rankn_strided_header"):
  for dt in(0,4,5,6,7,8,13,14,17):
   for rank in(0,4,5,6,64):
    vm=VM(new);vm.make(1,dt,[1]*rank,req=1)
    expected=int(rank>4 and dt in(0,4,5,6))
    check("header",str((name,dt,rank)),vm.call(name,[0,1]),expected)
  for dt in(5,6):
   for field,value in((32,0),(64,2),(320,0)):
    vm=VM(new);vm.make(1,dt,[1]*5,req=1);vm.setfield(1,field,value)
    check("header_reject",str((name,dt,field)),vm.call(name,[0,1]),0)
   for gate in("geometry","live"):
    vm=VM(new);vm.make(1,dt,[1]*5,req=1);setattr(vm,gate,0)
    check("header_gate",str((name,dt,gate)),vm.call(name,[0,1]),0)
 # Finite half arithmetic. Existing0/4 bodies have identical output, memory and primitive trace.
 values=(-3.0,-1.5,-0.0,0.0,0.25,1.0,3.5)
 for dt in(5,6):
  for mode in(0,1):
   for a,b in itertools.product(values,repeat=2):
    vm=VM(new);aa=narrow(a,dt);bb=narrow(b,dt);out=vm.call("strided_numeric_real_add_v1",[aa,bb,dt,mode])
    expected=narrow(float32(word32(real(aa,dt)+real(bb,dt))),dt)
    check("finite_add",str((dt,mode,a,b)),out,expected)
 for dt,tag in((0,4),(4,8)):
  for mode in(0,1):
   for a,b in itertools.product(values,repeat=2):
    x,y=VM(old),VM(new);args=[narrow(a,dt),narrow(b,dt),tag,mode]
    check("legacy_add",str((dt,mode,a,b)),(y.call("strided_numeric_real_add_v1",args),y.trace),(x.call("strided_numeric_real_add_v1",args),x.trace))
 # Complete span/constructor, gather/reduce/scatter and accumulation loops.
 for dt in(0,4,5,6):
  for rank in(5,6,64):
   shape=[1]*(rank-2)+[2,3];perm=list(range(rank));perm[-2:]=[rank-1,rank-2]
   pshape=[shape[i]for i in perm];pstrides=[dense(shape)[i]for i in perm]
   for offset_elements in(0,1,3):
    off=offset_elements*width(dt);vm=VM(new);vm.make(1,dt,shape,offset=off,req=1);vm.make(2,dt,pshape,pstrides,off,data=404096,parent=1,req=1,kind=44)
    span=vm.call("strided60015_span",[0,2]);check("span",str((dt,rank,off)),span,offset_elements+6)
    out=vm.call("strided60015_allocate_gradient",[0,1,2])
    check("allocation",str((dt,rank,off)),vm.last_ctor[1:6],(dt,rank,6,6,0))
    check("allocation_strides",str((dt,rank,off)),vm.nodes[out]["strides"],dense(shape))
    vm.make(3,dt,pshape,pstrides,off);vm.populate(3,[1.,2.,3.,4.,5.,6.]);scratch=900000
    result=vm.call("stridedlayout60021_reduce",[0,2,3,scratch]);check("reduce",str((dt,rank,off)),result,1)
    stored=[int.from_bytes(vm.memory[vm.get(scratch+520)+i*width(dt):vm.get(scratch+520)+(i+1)*width(dt)],"little")for i in range(6)]
    check("gather_payload",str((dt,rank,off)),stored,[narrow(v,dt)for v in(1.,2.,3.,4.,5.,6.)])
    dest0=bytes(vm.memory);v=vm.call("strided60015_scatter",[0,2,out,scratch]);check("scatter",str((dt,rank,off)),v,1)
    expected=bytearray(dest0);start=vm.nodes[out]["data"]
    for i,j in enumerate(offsets(pshape,pstrides)):expected[start+j*width(dt):start+(j+1)*width(dt)]=narrow(float(i+1),dt).to_bytes(width(dt),"little")
    check("scatter_full_buffer",str((dt,rank,off)),bytes(vm.memory)==bytes(expected),True)
    # Accumulation on a permuted leaf/gradient writes only the original left bytes.
    ad=VM(new);ad.make(1,dt,pshape,pstrides,off);ad.make(2,dt,pshape,dense(pshape),off);ad.populate(1,[1.]*6);ad.populate(2,[2.]*6)
    oldmem=bytes(ad.memory);want=bytearray(oldmem)
    for i in range(6):
     at=ad.logical_address(1,i);want[at:at+width(dt)]=narrow(3.,dt).to_bytes(width(dt),"little")
    check("accumulate",str((dt,rank,off)),ad.call("strided60015_add_gradient",[0,1,2,1,1]),1)
    check("accumulate_full_buffer",str((dt,rank,off)),bytes(ad.memory)==bytes(want),True)
 for dt in(5,6):
  for zero_stride in(0,1):
   vm=VM(new);sh=[1,1,1,2,3];st=dense(sh);st[-1]=zero_stride;st[-2]=1
   vm.make(1,dt,sh,st);vm.make(2,dt,sh);saved=bytes(vm.memory)
   check("overlap_reject",str((dt,zero_stride)),vm.call("stridedlayout60021_reduce",[0,1,2,900000]),0)
   check("overlap_no_write",str((dt,zero_stride)),bytes(vm.memory)==saved,True)
  for rank in(5,6):
   for factory in(0,3):
    vm=VM(new);sh=[1]*(rank-2)+[0,3];vm.make(1,dt,sh,req=1);vm.make(2,dt,sh,parent=1,req=1,kind=44);vm.make(3,dt,sh);vm.word(4064,factory)
    g=vm.call("stridedlayout60021_raw_scatter",[0,2,3]);check("empty",str((dt,rank,factory)),g!=0,True)
    check("empty_geometry",str((dt,rank,factory)),(vm.nodes[g]["shape"],vm.nodes[g]["strides"]),(sh,dense(sh)))
    check("empty_no_version",str((dt,rank,factory)),vm.version_count,0)
 # New explicitseed helper executes complete new body and unchanged public-count/layout readers.
 for dt in(5,6,7,8,13,14,15,16,17,1,2,9):
  for rank in(0,4,5,6,64):
   vm=VM(new);vm.make(1,dt,[1]*rank)
   check("seed_helper",str((dt,rank)),vm.call("half_rankn_external_seed_valid_r47_v1",[0,1,0]),1)
 for dt in(5,6,7,8,13,14):
  for field,value in((32,1),(40,43),(200,0)):
   vm=VM(new);vm.make(1,dt,[1]*5);vm.setfield(1,field,value)
   check("seed_reject",str((dt,field)),vm.call("half_rankn_external_seed_valid_r47_v1",[0,1,0]),0)
  for gate in("valid","live"):
   vm=VM(new);vm.make(1,dt,[1]*5);setattr(vm,gate,0)
   check("seed_contract",str((dt,gate)),vm.call("half_rankn_external_seed_valid_r47_v1",[0,1,0]),0)
  vm=VM(new);vm.make(1,dt,[1]*5)
  check("seed_scratch",str(dt),vm.call("half_rankn_external_seed_valid_r47_v1",[0,1,1]),0)
 for dt in(0,4):
  for gate in(0,1):
   vm=VM(new);vm.make(1,dt,[1]*5);vm.legacy=gate
   check("seed_legacy",str((dt,gate)),vm.call("half_rankn_external_seed_valid_r47_v1",[0,1,0]),gate)
   check("seed_legacy_dispatch",str((dt,gate)),[a for n,a in vm.trace if n=="r41_rankn_external_seed_valid"],[(0,1,0)])
 # Highseed shape/category and original conversion argument order.
 for outdt in(0,4,5,6,7,8,13,14,15,16,17):
  for seeddt in(0,4,5,6,7,8,13):
   vm=VM(new);vm.make(1,outdt,[1,1,1,2,3],req=1,kind=43);vm.make(2,seeddt,[1,1,1,2,3])
   expected=919 if (outdt in(7,8,13))==(seeddt in(7,8,13))else 0
   check("seed_category",str((outdt,seeddt)),vm.call("normalization_cast_seed_r46_v1",[0,1,2]),expected)
   check("seed_error",str((outdt,seeddt)),vm.error,0 if expected else 2)
   if expected:check("seed_copy_argv",str((outdt,seeddt)),vm.copy_args,(0,2,2,1,outdt))
 for dt in(0,4,5,6,7,8,13,14,15,16,17):
  vm=VM(new);vm.make(1,dt,[1,1,1,2,3],req=1,kind=43);vm.make(2,0,[1,1,1,3,2])
  check("seed_bad_shape",str(dt),vm.call("normalization_cast_seed_r46_v1",[0,1,2]),0);check("seed_bad_shape_code",str(dt),vm.error,2)
 for dt in(0,4,5,6,7,8,13):
  vm=VM(new);vm.make(1,dt,[1]*5,req=1,kind=43);r=vm.call("normalization_cast_seed_r46_v1",[0,1,0])
  if dt in(7,8,13):check("implicit_complex",str(dt),(r,vm.error),(0,2))
  else:check("implicit_real",str(dt),int.from_bytes(vm.memory[vm.nodes[r]["data"]:vm.nodes[r]["data"]+width(dt)],"little"),narrow(1.,dt))
 # Complete named geometry, original128B reader, both root structures and epoch body.
 def named_fixture(dt,rank=5,origin=113,same_axis=False):
  vm=VM(new);sh=[1]*(rank-2)+[2,3];perm=list(range(rank))
  if not same_axis:perm[-2:]=[rank-1,rank-2]
  ps=[sh[i]for i in perm];st=[dense(sh)[i]for i in perm]
  vm.make(1,dt,sh,offset=2,req=1);vm.make(2,dt,ps,st,2,data=404096,parent=1,req=1,kind=44)
  vm.setfield(1,320,100);vm.setfield(2,320,200);vm.word(120,300)
  for off,v in{72:1,160:100,176:origin,184:77,408:1,600:0,640:1,648:100,656:0,664:1}.items():vm.setfield(2,off,v)
  axes=([rank-1,rank-1]if same_axis else[rank-2,rank-1])if origin==112 else perm
  for off,v in{0:3544424464039105608,8:1,16:rank,24:vm.node_pointer(2),32:200,40:origin,48:len(axes),56:0}.items():vm.word(vm.hold_data+off,v)
  vm.memory[vm.hold_data+64:vm.hold_data+128]=bytes(axes)+bytes(64-len(axes))
  return vm
 for dt in(5,6):
  for rank in(5,6,64):
   for origin,same in((112,False),(112,True),(113,False)):
    vm=named_fixture(dt,rank,origin,same);before=bytes(vm.memory)
    check("named_geometry",str((dt,rank,origin,same)),vm.call("rankn_named_view_geometry_admit_r47_v1",[0,2]),(1,1))
    check("named_hold",str((dt,rank,origin,same)),vm.call("rankn_saved_axes_hold_pointer_r47_v1",[0,vm.node_pointer(2),77,vm.node_pointer(2)]),vm.hold_data)
    for name in("stridedretain60025_root_structure","stridedretain60025_readonly_root_structure"):
     check("named_root",str((name,dt,rank,origin,same)),vm.call(name,[0,2]),1)
    check("named_epoch",str((dt,rank,origin,same)),vm.call("r43_view_edge_epoch_valid",[0,2,1]),1)
    check("named_no_write",str((dt,rank,origin,same)),bytes(vm.memory)==before,True)
  for name in("stridedretain60025_root_structure","stridedretain60025_readonly_root_structure"):
   for label,change in(
    ("hold_absent",lambda v:v.setfield(2,184,0)),
    ("hold_bad_handle",lambda v:v.setfield(2,184,78)),
    ("hold_dead",lambda v:setattr(v,"hold_live",0)),
    ("hold_owner",lambda v:v.word(v.hold_data+24,v.node_pointer(1))),
    ("hold_birth",lambda v:v.word(v.hold_data+32,199)),
    ("hold_origin",lambda v:v.word(v.hold_data+40,112)),
    ("hold_count",lambda v:v.word(v.hold_data+48,4)),
    ("hold_rank",lambda v:v.word(v.hold_data+16,6)),
    ("hold_magic",lambda v:v.word(v.hold_data,1)),
    ("hold_axis_range",lambda v:v.memory.__setitem__(v.hold_data+64,5)),
    ("hold_role",lambda v:v.word(v.hold_slot+32,1)),
    ("hold_tail",lambda v:v.memory.__setitem__(v.hold_data+127,1)),
    ("permute_duplicate",lambda v:v.memory.__setitem__(v.hold_data+65,v.memory[v.hold_data+64])),
    ("parent_birth_old",lambda v:v.setfield(2,648,99)),
    ("parent_birth_not_before",lambda v:v.setfield(1,320,200)),
    ("storage_mismatch",lambda v:v.setfield(2,216,102)),
    ("version_mismatch",lambda v:v.setfield(2,224,202)),
    ("parent_refs_absent",lambda v:v.setfield(1,600,0)),
    ("epoch632_at_birth",lambda v:v.setfield(2,632,200)),
    ("epoch632_past_clock",lambda v:v.setfield(2,632,301)),
    ("captured_version656",lambda v:v.setfield(2,656,2)),
    ("captured_version660",lambda v:v.memory.__setitem__(slice(v.node_pointer(2)+660,v.node_pointer(2)+664),(1).to_bytes(4,"little"))),
    ("flags664_low_named",lambda v:v.setfield(2,664,273)),
    ("flags664_zero",lambda v:v.setfield(2,664,0)),
    ("flags664_highbits",lambda v:v.setfield(2,664,(1<<32)|1)),
    ("not_named",lambda v:v.setfield(2,176,111))):
     vm=named_fixture(dt);change(vm);before=bytes(vm.memory)
     check("named_reject",str((name,dt,label)),vm.call(name,[0,2]),0)
     check("named_reject_no_write",str((name,dt,label)),bytes(vm.memory)==before,True)
   for epoch in(0,201,300):
    vm=named_fixture(dt);vm.setfield(2,632,epoch)
    check("named_rebased",str((name,dt,epoch)),vm.call(name,[0,2]),1)
  for captured,expected in((0,0),(99,0),(100,1),(101,0),(199,0),(200,0),(301,0)):
   vm=named_fixture(dt);vm.setfield(2,160,captured)
   check("captured_epoch160",str((dt,captured)),vm.call("r43_view_edge_epoch_valid",[0,2,1]),expected)
  for parent_epoch,captured,expected in((150,100,1),(150,150,1),(150,151,0),(301,100,0)):
   vm=named_fixture(dt);vm.setfield(1,632,parent_epoch);vm.setfield(2,160,captured)
   check("captured_parent_rebase",str((dt,parent_epoch,captured)),vm.call("r43_view_edge_epoch_valid",[0,2,1]),expected)
 for dt in(0,4):
  for name in("stridedretain60025_root_structure","stridedretain60025_readonly_root_structure"):
   for hold in(0,77):
    a=named_fixture(dt);b=named_fixture(dt);a.functions=old;a.setfield(2,184,hold);b.setfield(2,184,hold)
    ra=a.call(name,[0,2]);rb=b.call(name,[0,2])
    need(bytes(b.memory)==bytes(a.memory),"legacy named complete buffer equality")
    check("legacy_named_root",str((dt,name,hold)),(rb,b.trace,pin(bytes(b.memory))),(ra,a.trace,pin(bytes(a.memory))))
    check("legacy_named_root_positive",str((dt,name,hold)),rb,1)
 groups={}
 for r in rows:groups[r["group"]]=groups.get(r["group"],0)+1
 return dict(status="PASS_BOUNDED_HIGH_HALF_SOURCE_GEOMETRY_FINITE_MODEL",controls=len(rows),groups=groups,results=rows,primitive_contracts=cut,old_runtime=pin(runtime_raw),specification=pin(spec_raw),read_model=pin(vm_raw),complete_hia_bodies_executed=True,full_actual_owner_model=False,synthetic_fixture=True,compiler_executed=False,native_executed=False,Torch_executed=False,native_population196_qualification=None,nan_payload_qualification=None,scope="finite half layouts, complete scratch/read/store loops and explicit validation contracts; does not qualify real allocation/census/Storage/Version lifecycle")
