"""Execute the two complete HIA loop bodies with exact finite memory primitives.
This is a source model. No compiler, native process, Torch, or historical Owner
execution is performed. Allocation and validated-address contracts are explicit
synthetic cutpoints whose complete source bodies and identities are recorded.
"""
import hashlib,itertools,json,math,re,struct,types
MASK=(1<<64)-1
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(raw):
 text=raw.decode();out={}
 for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> [^\n]* entry\(\w+\)\n",text,re.M):
  stop=text.find("\nend\n",m.end());need(stop>=0 and m[1]not in out,"complete unique function");out[m[1]]=text[m.start():stop+5]
 return out
def widths(dt):return{0:4,4:8,5:2,6:2,7:8,8:16}[dt]
def dense(shape):
 out=[0]*len(shape);n=1
 for i in range(len(shape)-1,-1,-1):out[i]=n;n*=max(shape[i],1)
 return out
def addresses(shape,strides):
 if any(x==0 for x in shape):return []
 return[sum(c*s for c,s in zip(coord,strides))for coord in itertools.product(*(range(x)for x in shape))]
def bits(x,w):
 return int.from_bytes(struct.pack("<f"if w==4 else"<d",x),"little")
def val(x,w):return struct.unpack("<f"if w==4 else"<d",x.to_bytes(w,"little"))[0]
def rounded_add(a,b,w):
 x=val(a,w);y=val(b,w);need(math.isfinite(x)and math.isfinite(y),"finite source arithmetic contract")
 try:return bits(x+y,w)
 except OverflowError:return bits(math.copysign(math.inf,x+y),w)
CUT={
 "dptr":"Synthetic descriptor address corresponding to a complete fixture node.",
 "getw":"Exact bounded little endian 64-bit read.",
 "tensor_dtype":"Exact descriptor word576.",
 "dtype_width":"Pinned dtype width mapping for tested types.",
 "taddr":"Validated logical element index mapped using fixture shape, strides and byte offset.",
 "tget":"Pinned single-word logical load; width16 is deliberately rejected.",
 "typed_load":"Bounded exact little endian 4/8-byte word read.",
 "typed_store":"Bounded exact little endian 4/8-byte word write.",
 "normalization_cast_allocate_r46_v1":"Fresh contiguous output with exact parent shape, selected dtype, req0/own1, or explicit allocation failure.",
 "normalization_cast_add_word_r46_v1":"The existing dtype0 and dtype4 scalar additions, rounded separately to their component width.",
 "terror":"Record the requested error value and return zero."
}
def verify(runtime_raw,spec_raw,vm_raw):
 spec=json.loads(spec_raw);old=whole(runtime_raw);new=dict(old)
 need(pin(runtime_raw)=={k:spec["parent_runtime"][k]for k in("bytes","sha256")},"whole runtime identity")
 for name,row in spec["functions"].items():
  need(old[name]==row["before"]["text"],"whole original body")
  text=old[name]
  for e in row["exact_edits"]:
   need(text.count(e["before"])==1,"unique forward");text=text.replace(e["before"],e["after"],1)
  need(text==row["after"]["text"],"whole after");new[name]=text
  back=text
  for e in reversed(row["exact_edits"]):
   need(back.count(e["after"])==1,"unique inverse");back=back.replace(e["after"],e["before"],1)
  need(back==old[name],"whole inverse")
 B=types.ModuleType("_fixed_read_vm");exec(compile(vm_raw,"READ_MODEL.multi.py","exec"),B.__dict__)
 primitives={n:dict(whole_utf8=old[n],**pin(old[n].encode()),semantics=m)for n,m in CUT.items()}
 class VM(B.VM):
  def __init__(self,functions):
   self.functions=functions;self.cache={};self.memory=bytearray(524288);self.steps=0;self.calls={};self.reads=0
   self.nodes={};self.trace=[];self.writes=[];self.error=0;self.fail_alloc=False;self.end=10;self.pool_base=0
  def address(self,at):
   need(type(at)is int and 0<=at<len(self.memory),"synthetic physical address");return at
  def node_pointer(self,n):need(n in self.nodes,"known synthetic node");return 4096+n*672
  def word(self,at,v,owner=False):
   need(not owner and 0<=at<=len(self.memory)-8 and 0<=v<=MASK,"fixtureword");self.memory[at:at+8]=v.to_bytes(8,"little")
  def get(self,at,owner=False):
   need(not owner,"no fabricated Owner table");self.reads+=1;return self.physical(at)
  def make(self,n,dt,shape,strides=None,base=65536,offset=0):
   sh=list(shape);st=dense(sh)if strides is None else list(strides)
   need(len(sh)==len(st)<=4 and all(type(v)is int and v>=0 for v in sh+st),"low rank fixture")
   self.nodes[n]=dict(dtype=dt,shape=sh,strides=st,base=base+offset*widths(dt))
   ptr=4096+n*672
   for at,value in {0:len(sh),8:math.prod(sh),16:base+offset*widths(dt),576:dt}.items():self.word(ptr+at,value)
   return n
  def addr(self,n,i):
   d=self.nodes[n];count=math.prod(d["shape"]);need(0<=i<count,"logical element index")
   offset=0
   for dim,stride in reversed(list(zip(d["shape"],d["strides"]))):offset+=(i%dim)*stride;i//=dim
   at=d["base"]+offset*widths(d["dtype"]);need(0<=at<=len(self.memory)-widths(d["dtype"]),"complete element range")
   return at
  def put(self,at,w,v):
   need(w in(4,8)and type(v)is int and 0<=v<1<<(8*w)and 0<=at<=len(self.memory)-w,"exact word store")
   self.memory[at:at+w]=v.to_bytes(w,"little");self.writes.append((at,w,v));return v
  def call(self,name,args):
   if name not in CUT:return super().call(name,args)
   need(self.functions[name]==primitives[name]["whole_utf8"],"complete primitive source identity "+name)
   self.trace.append((name,tuple(args)));self.calls[name]=self.calls.get(name,0)+1
   if name=="dptr":return self.node_pointer(args[1])
   if name=="getw":return self.get(args[1])
   if name=="tensor_dtype":return self.nodes[args[1]]["dtype"]
   if name=="dtype_width":return widths(args[0])
   if name=="taddr":return self.addr(args[1],args[2])
   if name=="tget":
    _,n,i=args;w=widths(self.nodes[n]["dtype"]);need(w<=8,"single-word tget refuses width16");at=self.addr(n,i)
    return int.from_bytes(self.memory[at:at+w],"little")
   if name=="typed_load":
    _,at,w=args;need(w in(4,8)and 0<=at<=len(self.memory)-w,"exact word load");return int.from_bytes(self.memory[at:at+w],"little")
   if name=="typed_store":return self.put(*args[1:])
   if name=="normalization_cast_allocate_r46_v1":
    _,parent,dt,req,own=args;need(req==0 and own==1,"original allocator flags")
    if self.fail_alloc:return 0
    self.make(4,dt,self.nodes[parent]["shape"],base=262144);count=math.prod(self.nodes[4]["shape"])
    self.memory[262144:262144+count*widths(dt)]=bytes([165])*(count*widths(dt));return 4
   if name=="normalization_cast_add_word_r46_v1":
    dt,a,b=args;need(dt in(0,4),"only actual F32/F64 scalar additions");return rounded_add(a,b,widths(dt))
   if name=="terror":self.error=args[1];return 0
   raise AssertionError("unknown fixed primitive")
 def fixture(functions,dt,parent_shape,view_shape,view_stride,offset,seed_stride=None,variant=0):
  v=VM(functions);v.make(1,dt,parent_shape,base=65536);v.make(2,dt,view_shape,view_stride,base=65536,offset=offset)
  v.make(3,dt,view_shape,seed_stride,base=131072)
  w=widths(dt);lane=w//2 if dt in(7,8)else w;values=[]
  finite=[-7.5,2.0,-0.0,0.25,16.0,-0.125,1.5,0.0]
  for i in range(math.prod(view_shape)):
   parts=[bits(finite[(i*3+variant)%len(finite)],lane)]
   if dt in(7,8):parts.append(bits(finite[(i*5+variant+2)%len(finite)],lane))
   at=v.addr(3,i);payload=b"".join(x.to_bytes(lane,"little")for x in parts);v.memory[at:at+w]=payload;values.append(parts)
  return v,values
 def expected(dt,parent_count,mapping,values,accumulate):
  w=widths(dt);lane=w//2 if dt in(7,8)else w;nlanes=2 if dt in(7,8)else 1
  out=[[0]*nlanes for _ in range(parent_count)]
  for index,parts in zip(mapping,values):
   for j,x in enumerate(parts):out[index][j]=rounded_add(out[index][j],x,lane)if accumulate else x
  return b"".join(x.to_bytes(lane,"little")for row in out for x in row)
 rows=[];legacy=0
 copyname="normalization_cast_view_backward_r46_v1";scattername="rankn_cast_ad_low_scatter_r46_v1"
 shapes=[[],[6],[2,3],[2,1,3],[2,1,2,3],[0],[2,0,3],[1,1,1,1]]
 for sh in shapes:
  perms=list(itertools.permutations(range(len(sh)))) or [()]
  for perm in perms:
   vsh=[sh[i]for i in perm];vst=[dense(sh)[i]for i in perm]
   mapping=addresses(vsh,vst)
   for dt in(0,4,7,8):
    for variant in range(3):
     seed_st=[x*2 for x in dense(vsh)]if variant==2 else None
     v,values=fixture(new,dt,sh,vsh,vst,0,seed_st,variant)
     before_input=bytes(v.memory[65536:131072]);before_seed=bytes(v.memory[131072:262144])
     result=v.call(copyname,[0,2,3,1]);need(result==4 and v.error==0,"permutation actual model result")
     n=math.prod(sh)*widths(dt);need(bytes(v.memory[262144:262144+n])==expected(dt,math.prod(sh),mapping,values,False),"exact permutation lanes")
     need(bytes(v.memory[65536:131072])==before_input and bytes(v.memory[131072:262144])==before_seed,"original parent and seed unchanged")
     if dt!=8:
      p,_=fixture(old,dt,sh,vsh,vst,0,seed_st,variant);pr=p.call(copyname,[0,2,3,1])
      need(pr==result and p.memory==v.memory and p.trace==v.trace and p.writes==v.writes,"whole old copy memory and primitive trace");legacy+=1
     rows.append(dict(kind="permutation",dtype=dt,shape=sh,perm=list(perm),seed_strided=variant==2,output=pin(bytes(v.memory[262144:262144+n]))))
 scatter=[([12],[6],[2],0),([13],[6],[2],1),([2,3],[3,2],[1,3],0),([3],[2,3],[0,1],0),([3],[2,2],[1,1],0),([3],[1,2,3],[0,0,1],0),([2,2,3],[2,1,2,3],[6,6,3,1],0),([7],[0,3],[3,1],0),([] ,[],[],0),([1],[2,2],[0,0],0)]
 for psh,vsh,vst,off in scatter:
  mapping=[off+x for x in addresses(vsh,vst)]
  need(all(i<math.prod(psh)for i in mapping),"fixed scatter fixture")
  for dt in(0,4,7,8):
   for variant in range(8):
    seed_st=[x*3 for x in dense(vsh)]if variant%2 else None
    v,values=fixture(new,dt,psh,vsh,vst,off,seed_st,variant)
    orig=bytes(v.memory[4096+672:4096+4*672])+bytes(v.memory[65536:262144]);result=v.call(scattername,[0,2,3,1]);need(result==4 and v.error==0,"scatter result")
    n=math.prod(psh)*widths(dt);need(bytes(v.memory[262144:262144+n])==expected(dt,math.prod(psh),mapping,values,True),"componentwise repeated-index sum")
    need(bytes(v.memory[4096+672:4096+4*672])+bytes(v.memory[65536:262144])==orig,"all original descriptors and inputs unchanged")
    if dt in(0,4):
     p,_=fixture(old,dt,psh,vsh,vst,off,seed_st,variant);pr=p.call(scattername,[0,2,3,1])
     need(pr==result and p.memory==v.memory and p.trace==v.trace and p.writes==v.writes,"whole old scatter memory and primitive trace");legacy+=1
    rows.append(dict(kind="scatter",dtype=dt,parent_shape=psh,shape=vsh,strides=vst,offset=off,variant=variant,output=pin(bytes(v.memory[262144:262144+n]))))
 failures=[]
 for name in(copyname,scattername):
  for dt in(0,4,7,8):
   v,_=fixture(new,dt,[2],[2],[1],0);v.fail_alloc=True;before=bytes(v.memory);r=v.call(name,[0,2,3,1])
   need(r==0 and bytes(v.memory)==before and not v.writes,"allocation failure has no effects");failures.append(dict(function=name,dtype=dt,kind="allocation",return_value=r))
 for name in(copyname,scattername):
  v,_=fixture(new,8,[2],[2],[1],0);v.nodes[2]["base"]+=16*2;before=bytes(v.memory[4096+672:4096+4*672])+bytes(v.memory[65536:262144]);r=v.call(name,[0,2,3,1])
  need(r==0 and v.error==9 and bytes(v.memory[4096+672:4096+4*672])+bytes(v.memory[65536:262144])==before,"corrupt mapping rejects without parent or seed writes")
  failures.append(dict(function=name,dtype=8,kind="out_of_range",return_value=r,error=v.error,output_may_have_been_initialized=name==scattername))
 mutants=[]
 for label,name,a,b in[
  ("copy-imaginary-offset",copyname,"int.add.checked(ccsource,cclane)","int.add.checked(ccsource,ccindex)"),
  ("copy-imaginary-lane",copyname,"typed_store\"}\n  ccone","typed_store\"}\n  ccone"),
  ("scatter-imaginary-seed",scattername,"cxcomponent,cxprevious_imag,cxseed_imag","cxcomponent,cxprevious_imag,cxseed_real"),
  ("scatter-component-type",scattername,"select(cxpacked,cxzero,cxfour)","select(cxpacked,cxfour,cxfour)"),
  ("clear-imaginary-zero",scattername,"cwlane,cwzero)","cwlane,cwlane)")]:
  if label=="copy-imaginary-lane":
   a="ccdest_imag,cclane,ccimag";b="ccdest_imag,cclane,ccreal"
  altered=dict(new);need(altered[name].count(a)>=1,"mutant exact source");altered[name]=altered[name].replace(a,b,1)
  caught=False
  try:
   dt=7 if label=="scatter-component-type" else 8
   psh,vsh,vst=([2],[2],[1])if name==copyname else([4]if label=="clear-imaginary-zero"else[3],[2,2],[1,1])
   v,values=fixture(altered,dt,psh,vsh,vst,0,variant=2);r=v.call(name,[0,2,3,1]);mapping=addresses(vsh,vst)
   n=math.prod(psh)*widths(dt)
   caught=r!=4 or bytes(v.memory[262144:262144+n])!=expected(dt,math.prod(psh),mapping,values,name==scattername)
  except (AssertionError,KeyError,OverflowError,ValueError):caught=True
  need(caught,"mutation detected "+label);mutants.append(dict(name=label,detected=True))
 return dict(status="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL",scope="Two complete loop bodies with explicitly pinned synthetic memory/allocation/scalar arithmetic cutpoints; graph and Owner admission are not qualified.",runtime=pin(runtime_raw),spec=pin(spec_raw),vm=pin(vm_raw),primitives=primitives,controls=rows,legacy_complete_trace_matches=legacy,failures=failures,mutants=mutants,total_controls=len(rows)+len(failures)+len(mutants),compiler_executed=False,native_executed=False,original100_qualified=False)
