"""Original whole HIA audit and real so_uget/so_slot_at bodies.
Complete full-memory/call/byte-read/trap comparisons over explicit free-table controls."""
import copy,hashlib,itertools,re,types
MASK=(1<<64)-1
BASE=139264
VM_PIN={"bytes":16098,"sha256":"cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3"}
NAME="so_audit_records"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify(S,vm_raw,fixture):
 need(pin(vm_raw)==VM_PIN and type(fixture)is bytes,"complete original VM and immutable actual whole fixture")
 V=types.ModuleType("_free_tail_original_VM");exec(compile(vm_raw,"SOURCE_MODEL.original.py","exec"),V.__dict__)
 methods={n:getattr(V.VM,n)for n in vars(V.VM)if type(getattr(V.VM,n))is types.FunctionType};primitives=copy.deepcopy(V.PRIMITIVES)
 dependencies={n:e["whole_utf8"]for n,e in S["dependencies"].items()};need(set(dependencies)=={"so_uget","so_slot_at"},"complete executed read closure")
 for n,e in S["dependencies"].items():need(pin(e["whole_utf8"].encode())=={k:e[k]for k in("bytes","sha256")},"full dependency pin")
 def namespace(side,prefix,mutant=None,direct_entry=False):
  original={**dependencies,NAME:mutant if mutant is not None else S["functions"][NAME][side]["whole_utf8"]};result={};proof={}
  for n,body in original.items():
   projected=body;entry_projection=None
   if direct_entry and n==NAME:
    old_head=body.splitlines(keepends=True)[0];new_head="fn "+NAME+"(v48:mutbuf,v49:u64,v50:u64,v51:u64) -> (u64) effects(read,write,trap) entry(b9)\n"
    projected=new_head+body[len(old_head):];entry_projection=dict(before_header=old_head,after_header=new_head,all_original_blocks_unchanged=True,arguments=["buffer=1","kind=8","index=1","explicit_u64_row"],scope="Explicit direct-entry read/trap boundary only; not a product transform or native ABI.")
   head="fn "+n+"(";need(projected.count(head)==1,"one whole definition");a=projected.replace(head,"fn "+prefix+n+"(",1)
   for t in original:a=a.replace('"function":"'+t+'"','"function":"'+prefix+t+'"')
   back=a.replace("fn "+prefix+n+"(",head,1)
   for t in original:back=back.replace('"function":"'+prefix+t+'"','"function":"'+t+'"')
   need(back==projected and (entry_projection is None or entry_projection["before_header"]+back[len(entry_projection["after_header"]):]==body)and prefix+n not in V.PRIMITIVES and not(prefix+n).startswith("r43_local_getw_"),"full namespace inverse avoids shortcuts")
   result[prefix+n]=a;proof[n]=dict(before=dict(**pin(body.encode()),whole_utf8=body),after=dict(**pin(a.encode()),whole_utf8=a),entry_projection=entry_projection,whole_inverse=True)
  return result,proof
 A,pa=namespace("before","tail_before_");B,pb=namespace("after","tail_after_")
 DA,pda=namespace("before","direct_before_",direct_entry=True);DB,pdb=namespace("after","direct_after_",direct_entry=True)
 class TraceBuffer(bytearray):
  def __init__(self,*args):super().__init__(*args);self.byte_reads=[]
  def __getitem__(self,key):
   if type(key)is int:self.byte_reads.append(key)
   return super().__getitem__(key)
 class VM(V.VM):
  def __init__(self,functions,raw,prefix):
   super().__init__(functions,raw);self.memory=TraceBuffer(self.memory);self.prefix=prefix;self.call_trace=[]
  def call(self,n,args):
   need(n in(self.prefix+NAME,self.prefix+"so_uget",self.prefix+"so_slot_at"),"the declared free-row controls never enter other live-row paths")
   self.call_trace.append((n.removeprefix(self.prefix),list(args)));return super().call(n,args)
 def execute(functions,prefix,c):
  v=VM(functions,fixture,prefix);slots=c["slots"]
  need(1<=slots<=4 and BASE+128+8*slots*64<=len(v.memory),"bounded fresh modeled free tables")
  if c["entry_row"]is None:
   v.memory[BASE+128:BASE+128+8*slots*64]=bytes(8*slots*64)
   v.memory[BASE+16:BASE+24]=slots.to_bytes(8,"little")
  else:
   need(type(c["entry_row"])is int and 0<=c["entry_row"]<=MASK,"explicit exact u64 row")
   for off in range(16,64,8):
    for i in range(8):
     at=(BASE+((c["entry_row"]+off)&MASK)+i)&MASK
     if at<len(v.memory):v.memory[at]=0
   v.memory[BASE+16:BASE+24]=bytes(8)
  for at,value in c["writes"]:
   need(0<=at<=len(v.memory)-8 and type(value)is int and 0<=value<=MASK,"explicit exact fixture mutation");v.memory[at:at+8]=value.to_bytes(8,"little")
  if c["truncate"]is not None:del v.memory[c["truncate"]:]
  before=bytes(v.memory)
  args=[1]if c["entry_row"]is None else[1,8,1,c["entry_row"]]
  try:value=dict(value=v.call(prefix+NAME,args))
  except(AssertionError,IndexError,KeyError,ValueError,TypeError)as ex:value=dict(error=type(ex).__name__,message=str(ex))
  need(bytes(v.memory)==before and v.reads==len(v.memory.byte_reads),"whole Owner unchanged and every byte read accounted")
  return v,value,pin(before)
 def row(slots,kind,index):return BASE+128+((kind-1)*slots+index-1)*64
 cases=[]
 def add(label,slots=1,writes=(),truncate=None,expected=0,delta=None,entry_row=None):
  cases.append(dict(label=label,slots=slots,writes=[list(x)for x in writes],truncate=truncate,expected=expected,entry_row=entry_row,expected_block_reduction=14*8*slots if delta is None else delta))
 for slots in(1,2,4):add("all eight free tables slots "+str(slots),slots)
 add("zero slots header",writes=[(BASE+16,0)],delta=0)
 for kind,index in((1,1),(8,2)):
  p=row(2,kind,index);prior=(kind-1)*2+index-1
  for j,off in enumerate(range(16,64,8)):
   for word in(1,1<<63,MASK):add("first nonzero "+str((kind,index,off,word)),2,[(p+off,word)],expected=9,delta=14*prior+2+2*j)
 for bits in itertools.product((0,1),repeat=6):
  writes=[(row(1,1,1)+16+8*i,(MASK if x else 0))for i,x in enumerate(bits)]
  first=next((i for i,x in enumerate(bits)if x),None)
  add("all six word classes "+str(bits),writes=writes,expected=0 if first is None else 9,delta=112 if first is None else 2+2*first)
 for j,off in enumerate(range(16,64,8)):
  for partial in range(8):add("actual partial byte read "+str((off,partial)),truncate=row(1,1,1)+off+partial,expected={"error":"AssertionError","message":"actual buffer byte range"},delta=2+2*j)
 for label,writes in(("bad generation",[(row(1,1,1),1<<32)]),("bad live",[(row(1,1,1)+8,2)]),("live zero generation",[(row(1,1,1)+8,1)])):
  add(label,writes=writes,expected=9,delta=0)
 for gen in(1,(1<<32)-1):add("free generation retained "+str(gen),writes=[(row(1,1,1),gen)])
 for count in(1,64,1<<63,MASK):add("header count with immediate tail refusal "+str(count),writes=[(BASE+16,count),(row(1,1,1)+16,1)],expected=9,delta=2)
 wrap_rows=(0,MASK,MASK-7,MASK-15,MASK-16,MASK-31,MASK-55,MASK-56,(-BASE-16)&MASK,(-BASE-24)&MASK,(-BASE-20)&MASK,1<<63)
 for row_value in wrap_rows:
  first_bad=next((j for j,off in enumerate(range(16,64,8))if any(((BASE+((row_value+off)&MASK)+i)&MASK)>=len(fixture)for i in range(8))),None)
  add("whole HIA u64 row wrap "+str(row_value),entry_row=row_value,expected=0 if first_bad is None else{"error":"AssertionError","message":"actual buffer byte range"},delta=14 if first_bad is None else 2+2*first_bad)
 for j in range(6):
  for partial in range(8):add("wrap to physical zero partial byte "+str((j,partial)),entry_row=(-BASE-16)&MASK,truncate=j*8+partial,expected={"error":"AssertionError","message":"actual buffer byte range"},delta=2+2*j)
 for j in range(6):
  row_value=MASK-16;at=(BASE+((row_value+16+8*j)&MASK))&MASK
  add("wrap first nonzero "+str(j),entry_row=row_value,writes=[(at,1)],expected=9,delta=2+2*j)
 records=[]
 for c in cases:
  AF,AP,BF,BP=(A,"tail_before_",B,"tail_after_")if c["entry_row"]is None else(DA,"direct_before_",DB,"direct_after_")
  a,av,am=execute(AF,AP,c);b,bv,bm=execute(BF,BP,c)
  expected=c["expected"]if type(c["expected"])is dict else{"value":c["expected"]}
  need(av==bv==expected,"full value or exact original byte trap")
  need(am==bm and a.memory.byte_reads==b.memory.byte_reads and a.call_trace==b.call_trace,"complete state, ordered byte-read and actual call traces")
  need(a.reads==b.reads and a.steps-b.steps==c["expected_block_reduction"],"exact dynamic block reduction; all reads retained")
  ac={n.removeprefix(AP):v for n,v in a.calls.items()};bc={n.removeprefix(BP):v for n,v in b.calls.items()}
  need(ac==bc,"every complete executed HIA call count")
  records.append(dict(case=c,outcome=av,whole_initial_final_memory=am,before_steps=a.steps,after_steps=b.steps,reads=a.reads,calls=ac,complete_call_trace=a.call_trace,ordered_byte_reads=a.memory.byte_reads,whole_memory_unchanged=True))
 body=S["functions"][NAME]["after"]["whole_utf8"];negative=[]
 variants=[("wrong first address",'free16_offset:u64 = const() {"value":16}','free16_offset:u64 = const() {"value":24}',cases[0]),("wrong late address",'free48_offset:u64 = const() {"value":48}','free48_offset:u64 = const() {"value":56}',cases[0]),("inverted refusal","compare.ne(free16_word,free16_zero)","compare.eq(free16_word,free16_zero)",cases[0]),("skip final word","free56(free48_s,free48_kind,free48_index,free48_row)","b99(free48_s,free48_kind,free48_index)",next(c for c in cases if c["label"]=="all six word classes (0, 0, 0, 0, 0, 1)")),("eager second word",'  free16_zero:u64 = const() {"value":0}', '  eager_offset:u64 = const() {"value":24}\n  eager_address:u64 = int.add.wrap(v51,eager_offset)\n  eager_word:u64 = call(v48,eager_address) {"function":"so_uget"}\n  free16_zero:u64 = const() {"value":0}',next(c for c in cases if c["label"]=="all six word classes (1, 0, 0, 0, 0, 0)"))]
 for label,x,y,c in variants:
  need(body.count(x)==1,"one exact dynamic mutation");mutant=body.replace(x,y,1);C,pc=namespace("after","tail_mutant_",mutant)
  a,av,_=execute(B,"tail_after_",c);b,bv,_=execute(C,"tail_mutant_",c)
  need(av!=bv or a.memory.byte_reads!=b.memory.byte_reads or a.call_trace!=b.call_trace,"full original HIA relation rejects "+label)
  negative.append(dict(label=label,case=c,whole_mutant=mutant,baseline_outcome=av,mutant_outcome=bv,baseline_reads=a.memory.byte_reads,mutant_reads=b.memory.byte_reads,baseline_calls=a.call_trace,mutant_calls=b.call_trace,namespace_inverse=pc[NAME],detected=True))
 need(len(records)==227 and len(negative)==5,"complete declared full HIA boundary population")
 need(all(getattr(V.VM,n)is m for n,m in methods.items())and V.PRIMITIVES==primitives,"all original VM methods/primitive whitelist remain exact")
 return dict(schema="r47.free-tail.original-HIA-read-trap-boundaries.v1",status="PASS_FREE_ROW_FULL_HIA_BOUNDARIES_ONLY",VM=VM_PIN,original_fixture=pin(fixture),controls=records,negative_controls=negative,namespace_projections={"before":pa,"after":pb,"direct_before":pda,"direct_after":pdb},all_whole_memory_return_read_call_and_trap_equal=True,original_VM_methods_unchanged=True,primitive_shortcut_calls=0,scope="Explicit modeled free-table layouts over a fresh complete original Owner buffer; only the full audit free-row path and its real unsigned reader/address bodies execute. Live-row blocks are preserved by the separate whole-body relation. Explicit direct-entry header projections retain every original block byte and execute the actual reader path for arbitrary u64 row-wrap controls and all48 physical-zero partial-byte prefixes; they are not product ABI changes. No native or complete196 qualification.",Owner196_qualification=None,native_qualification=None)
