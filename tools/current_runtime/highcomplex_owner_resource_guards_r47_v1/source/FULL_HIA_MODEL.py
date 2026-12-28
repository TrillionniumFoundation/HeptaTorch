"""Full unchanged HIA interpreter, exact ordered byte reads and calls.
Namespace changes only prevent any primitive shortcut; every complete reader body executes."""
import copy,hashlib,re,types
MASK=(1<<64)-1
HIGH=1<<63
BASE=139264
VM_PIN=dict(bytes=16098,sha256="cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3")
NAMES=("so_slot_lookup","so_storage_live","private_hold")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify(S,vm_raw,fixture):
 need(pin(vm_raw)==VM_PIN and type(fixture)is bytes,"complete original VM and immutable complete Owner fixture")
 V=types.ModuleType("_resource_guards_full_original_VM");exec(compile(vm_raw,"SOURCE_MODEL.original.py","exec"),V.__dict__)
 methods={n:getattr(V.VM,n)for n in vars(V.VM)if type(getattr(V.VM,n))is types.FunctionType};primitives=copy.deepcopy(V.PRIMITIVES)
 deps={n:e["whole_utf8"]for n,e in S["dependencies"].items()}
 for n,e in S["dependencies"].items():need(pin(deps[n].encode())=={k:e[k]for k in("bytes","sha256")},"whole unchanged dependency")
 def namespace(side,prefix,mutated=None):
  functions={**deps,**{n:S["functions"][n][side]["whole_utf8"]for n in NAMES}}
  if mutated is not None:functions[mutated[0]]=mutated[1]
  result={};rows={}
  for name,body in functions.items():
   start="fn "+name+"(";need(body.count(start)==1,"whole definition")
   changed=body.replace(start,"fn "+prefix+name+"(",1)
   for target in functions:changed=changed.replace('"function":"'+target+'"','"function":"'+prefix+target+'"')
   need(set(re.findall(r'"function":"(\w+)"',changed))<={prefix+n for n in functions},"complete renamed call closure")
   need(not(prefix+name).startswith("r43_local_getw_")and prefix+name not in("dptr","getw","so_uget","selfmul_getw_capacity_pub4_v1"),"no primitive names")
   back=changed.replace("fn "+prefix+name+"(",start,1)
   for target in functions:back=back.replace('"function":"'+prefix+target+'"','"function":"'+target+'"')
   need(back==body,"whole namespace inverse")
   result[prefix+name]=changed;rows[name]=dict(before=dict(whole_utf8=body,**pin(body.encode())),after=dict(whole_utf8=changed,**pin(changed.encode())),whole_inverse=True)
  return result,rows
 A,pa=namespace("before","guard_before_");B,pb=namespace("after","guard_after_")
 class TraceBuffer(bytearray):
  def __init__(self,*args):super().__init__(*args);self.byte_reads=[]
  def __getitem__(self,key):
   if type(key)is int:self.byte_reads.append(key)
   return super().__getitem__(key)
 class TraceVM(V.VM):
  def __init__(self,functions,raw,prefix):
   super().__init__(functions,raw);self.memory=TraceBuffer(self.memory);self.call_trace=[];self.prefix=prefix
  def call(self,name,args):
   need(name.startswith(self.prefix),"all calls execute namespaced full bodies")
   self.call_trace.append((name.removeprefix(self.prefix),list(args)))
   return super().call(name,args)
 def execute(functions,prefix,case):
  v=TraceVM(functions,fixture,prefix)
  for at,value in case["writes"]:
   need(type(at)is int and 0<=at<=len(v.memory)-8 and type(value)is int and 0<=value<=MASK,"explicit complete mutation")
   v.memory[at:at+8]=value.to_bytes(8,"little")
  if case["truncate"]is not None:
   need(type(case["truncate"])is int and 0<=case["truncate"]<=len(v.memory),"explicit physical buffer truncation")
   del v.memory[case["truncate"]:]
  before=bytes(v.memory)
  try:outcome=dict(value=v.call(prefix+case["function"],case["arguments"]))
  except(AssertionError,IndexError,KeyError,TypeError,ValueError)as e:outcome=dict(error=type(e).__name__,message=str(e))
  need(bytes(v.memory)==before,"whole Owner buffer remains byte-identical")
  need(v.reads==len(v.memory.byte_reads),"each full HIA byte read counted")
  return v,outcome,pin(before)
 def word(at):
  need(0<=at<=len(fixture)-8,"complete actual fixture word")
  return int.from_bytes(fixture[at:at+8],"little")
 slots=word(BASE+16);need(0<slots<=1048576 and BASE+128+8*slots*64<=len(fixture),"complete actual eight slot tables")
 def row(kind,index):return 128+((kind-1)*slots+index-1)*64
 def token(kind,index,generation):return ((generation<<32)|(kind<<24)|index)&MASK
 live={k:[]for k in range(1,9)}
 for kind in range(1,9):
  for index in range(1,slots+1):
   r=row(kind,index);generation=word(BASE+r)
   if word(BASE+r+8)==1:
    need(0<generation<(1<<32),"actual live generation is encoded")
    live[kind].append((index,r,token(kind,index,generation)))
 def expected_lookup(kind,t):
  if kind==0 or kind>8 or(t>>24)&255!=kind:return 0
  index=t&16777215;generation=t>>32
  if index==0 or index>slots or generation==0:return 0
  r=row(kind,index)
  return r if word(BASE+r)==generation and word(BASE+r+8)==1 else 0
 def storage(t):
  r=expected_lookup(2,t)
  return r if r and word(BASE+r+40)>0 and word(BASE+r+48)>0 and word(BASE+r+56)==0 else 0
 cases=[]
 def add(label,function,arguments,writes=(),truncate=None,expected=None):
  cases.append(dict(label=label,function=function,arguments=list(arguments),writes=[list(x)for x in writes],truncate=truncate,expected=expected))
 for kind,rows in live.items():
  for index,r,t in rows:add("actual live slot "+str((kind,index)),"so_slot_lookup",[1,kind,t],expected=r)
 for index,r,t in live[2]:add("actual storage "+str(index),"so_storage_live",[1,t],expected=storage(t))
 valid_private=[]
 for index,r,t in live[6]:
  s=storage(word(BASE+r+16));length=word(BASE+s+24)if s else 0
  expected=(HIGH+word(BASE+s+16))&MASK if s and word(BASE+r+24)==1 else 0
  add("actual private hold "+str(index),"private_hold",[1,t,length],expected=expected)
  if expected:valid_private.append((r,t,length,s))
 need(live[1]and live[2]and valid_private,"actual complete construct supplies all three positive guard paths")
 k=1;i,r,t=live[k][0];g=t>>32
 for kind in(0,9,255,256,MASK):add("kind rejected "+str(kind),"so_slot_lookup",[1,kind,t],expected=0)
 for tok in(0,MASK,token(k,0,g),token(k,slots+1,g),token(2,i,g),token(k,i,0),token(k,i,(g+1)&0xffffffff)):
  add("token rejected "+str(tok),"so_slot_lookup",[1,k,tok],expected=0)
 for value in(0,2,MASK):add("slot live word "+str(value),"so_slot_lookup",[1,k,t],[(BASE+r+8,value)],expected=0)
 for kind in(1,8):
  for count in(0,1,slots,MASK,(1<<63),((1<<64)-128)//64):
   add("header width/wrap "+str((kind,count)),"so_slot_lookup",[1,kind,token(kind,1,1)],[(BASE+16,count)])
 sr,st=next((r,t)for i,r,t in live[2]if storage(t))
 for off,value in((40,0),(48,0),(56,1),(56,MASK),(0,0),(8,0)):
  add("storage rejection "+str((off,value)),"so_storage_live",[1,st],[(BASE+sr+off,value)],expected=0)
 pr,pt,length,ps=valid_private[0]
 for n in sorted({0,1,MASK,length^1}):
  add("private length "+str(n),"private_hold",[1,pt,n],expected=(HIGH+word(BASE+ps+16))&MASK if n==length else 0)
 for at,value in((BASE+pr+24,0),(BASE+pr+24,2),(BASE+pr+16,0),(BASE+ps+40,0),(BASE+ps+48,0),(BASE+ps+56,1),(BASE+pr,0),(BASE+pr+8,0)):
  add("private rejection "+str((at,value)),"private_hold",[1,pt,length],[(at,value)],expected=0)
 for value in(0,1,HIGH-1,HIGH,MASK):
  add("private data address wrap "+str(value),"private_hold",[1,pt,length],[(BASE+ps+16,value)],expected=(HIGH+value)&MASK)
 positive=[dict(label="positive lookup",function="so_slot_lookup",arguments=[1,k,t],writes=[],truncate=None,expected=r),dict(label="positive storage",function="so_storage_live",arguments=[1,st],writes=[],truncate=None,expected=sr),dict(label="positive private",function="private_hold",arguments=[1,pt,length],writes=[],truncate=None,expected=(HIGH+word(BASE+ps+16))&MASK)]
 for p in positive:
  v,value,_=execute(A,"guard_before_",p);need(value==dict(value=p["expected"]),"independent positive logical row/address oracle")
  trace=v.memory.byte_reads;need(len(trace)%8==0,"complete u64 read groups")
  starts=[]
  for pos in range(0,len(trace),8):
   group=trace[pos:pos+8];need(group==list(range(group[0],group[0]+8)),"ordered little-endian byte reads")
   if group[0]not in starts:starts.append(group[0])
  for start in starts:
   for prefix in range(8):add("physical truncated prefix "+str((p["function"],start,prefix)),p["function"],p["arguments"],truncate=start+prefix)
 records=[]
 for case in cases:
  a,av,before=execute(A,"guard_before_",case);b,bv,after=execute(B,"guard_after_",case)
  need(av==bv and before==after,"complete value/error and initial/final Owner identity")
  need(a.memory.byte_reads==b.memory.byte_reads,"every ordered actual byte read")
  need(a.call_trace==b.call_trace,"every ordered full HIA call/argument")
  need(a.reads==b.reads and b.steps<=a.steps,"all reads preserved; no longer CFG execution")
  ac={n.removeprefix("guard_before_"):v for n,v in a.calls.items()};bc={n.removeprefix("guard_after_"):v for n,v in b.calls.items()}
  need(ac==bc,"all full-HIA call counts")
  if case["expected"]is not None:need(av==dict(value=case["expected"]),"independent logical input/slot oracle")
  records.append(dict(case=case,outcome=av,whole_memory=before,before_steps=a.steps,after_steps=b.steps,reads=a.reads,calls=ac,complete_call_trace=a.call_trace,ordered_byte_reads=a.memory.byte_reads,whole_Owner_unchanged=True))
 changes=[]
 def mutation(name,label,before,after,control):
  body=S["functions"][name]["after"]["whole_utf8"];need(body.count(before)==1,"single explicit dynamic mutation")
  changes.append((name,label,body.replace(before,after,1),control))
 mutation(NAMES[0],"tag shift",'"value":24','"value":23',positive[0])
 needle='s_count:u64 = call(s_owner,s_offset) {"function":"so_uget"}'
 mutation(NAMES[0],"removed actual header read",needle,'s_count:u64 = const() {"value":'+str(slots)+'}',positive[0])
 bad_flags=dict(positive[1]);bad_flags["writes"]=[[BASE+sr+56,1]];bad_flags["expected"]=0
 mutation(NAMES[1],"ignored ownership flag","select(f_bad,f_zero,f_row)","select(f_bad,f_row,f_row)",bad_flags)
 body=S["functions"][NAMES[1]]["after"]["whole_utf8"]
 swapped=body.replace('"value":40','"value":TEMP',1).replace('"value":48','"value":40',1).replace('"value":TEMP','"value":48',1)
 changes.append((NAMES[1],"reordered refcount reads",swapped,positive[1]))
 mutation(NAMES[2],"wrong held length",'"value":24}\n  l_offset','"value":16}\n  l_offset',positive[2])
 negative=[]
 for name,label,body,case in changes:
  C,projection=namespace("after","guard_mutant_",(name,body))
  a,av,_=execute(B,"guard_after_",case);b,bv,_=execute(C,"guard_mutant_",case)
  need(av!=bv or a.memory.byte_reads!=b.memory.byte_reads or a.call_trace!=b.call_trace,"complete dynamic relation detects "+label)
  negative.append(dict(function=name,label=label,whole_mutant=body,case=case,baseline=av,mutant=bv,baseline_reads=a.memory.byte_reads,mutant_reads=b.memory.byte_reads,baseline_calls=a.call_trace,mutant_calls=b.call_trace,detected=True,namespace_inverse=projection[name]))
 need(len(negative)==5 and len(records)==len(cases),"complete declared model")
 need(all(getattr(V.VM,n)is method for n,method in methods.items())and V.PRIMITIVES==primitives,"original VM body methods and primitive whitelist unchanged")
 return dict(schema="r47.owner-read-guards.full-HIA-equivalence.v1",status="PASS_FULL_HIA_ORDERED_READ_AND_REFUSAL_MODELS_ONLY",VM=VM_PIN,fixture=pin(fixture),slots=slots,actual_live_rows={str(k):len(v)for k,v in live.items()},controls=records,negative_controls=negative,namespace_projections=dict(before=pa,after=pb),all_value_error_whole_memory_ordered_calls_and_byte_reads_equal=True,original_VM_methods_unchanged=True,primitive_shortcut_calls=0,Owner196_qualification=None,SOURCE_executed=False,native_qualification=None)
