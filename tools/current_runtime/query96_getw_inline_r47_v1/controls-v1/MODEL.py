"""Full-HIA equivalence of the existing getter with its exact address closure inlined.
The unchanged original VM executes every header and payload byte read without primitives.
All original 186 boundary cases and 16 additional truncated-buffer cases remain identical.
"""
import copy,hashlib,re,types
MASK=(1<<64)-1
HIGH=1<<63
BASE=139264
VM_PIN=dict(bytes=16098,sha256="cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3")
NAMES=("r43_local_getw_scan3920v1_27",)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def verify(S,vm_raw):
 need(pin(vm_raw)==VM_PIN and set(S["functions"])==set(NAMES),"complete exact component and original VM")
 V=types.ModuleType("_query96_inline_original_full_body_vm")
 exec(compile(vm_raw,"SOURCE_MODEL.original.py","exec"),V.__dict__)
 methods={n:getattr(V.VM,n)for n in vars(V.VM)if type(getattr(V.VM,n))is types.FunctionType}
 primitive_before=copy.deepcopy(V.PRIMITIVES)
 deps={n:e["whole_utf8"]for n,e in S["dependencies"].items()}
 deps["getw"]=S["canonical"]["whole_utf8"]
 for n,e in S["dependencies"].items():need(pin(deps[n].encode())==e["pin"],"whole actual dependency "+n)
 need(pin(deps["getw"].encode())==ident(S["canonical"]),"whole canonical reader")
 projections={}
 def namespace(functions,prefix):
  result={};rows={}
  for name,body in functions.items():
   token="fn "+name+"(";need(body.count(token)==1,"single whole function name")
   changed=body.replace(token,"fn "+prefix+name+"(",1)
   for target in functions:changed=changed.replace('"function":"'+target+'"','"function":"'+prefix+target+'"')
   calls=re.findall(r'"function":"(\w+)"',changed)
   need(set(calls)<={prefix+n for n in functions},"complete renamed call closure")
   need(not(prefix+name).startswith("r43_local_getw_")and prefix+name not in("dptr","getw","so_uget","selfmul_getw_capacity_pub4_v1"),"no model read shortcut")
   back=changed.replace("fn "+prefix+name+"(",token,1)
   for target in functions:back=back.replace('"function":"'+prefix+target+'"','"function":"'+target+'"')
   need(back==body,"whole namespace inverse")
   result[prefix+name]=changed;rows[name]=dict(before=dict(whole_utf8=body,**pin(body.encode())),after=dict(whole_utf8=changed,**pin(changed.encode())),whole_inverse=True)
  return result,rows
 class TraceBuffer(bytearray):
  def __init__(self,*args):super().__init__(*args);self.byte_reads=[]
  def __getitem__(self,key):
   if type(key)is int:self.byte_reads.append(key)
   return super().__getitem__(key)
 size=180000
 initial=bytearray((i*37+13)%256 for i in range(size))
 initial[8:16]=(118).to_bytes(8,"little")
 initial[BASE+16:BASE+24]=(64).to_bytes(8,"little")
 initial=bytes(initial)
 slots_values=[0,1,64,1048576,MASK,((1<<64)-144)//552]
 plain=[0,1,7,8,BASE-1,BASE,BASE+16,size-8,size-7,size-1,size,HIGH-1]
 pooled_offsets=[0,1,7,8,5263,5264,5265,HIGH-1]
 for slots in slots_values:
  pb=(BASE+((552*slots+144)&MASK))&MASK
  for at in(0,1,BASE,size-8,size-1,MASK):
   off=(at-pb)&MASK
   if off<HIGH:pooled_offsets.append(off)
 pooled_offsets=sorted(set(pooled_offsets))
 cases=[(s,p)for s in slots_values for p in plain+[HIGH+x for x in pooled_offsets]]
 need(len(cases)==186 and len(set(cases))==186,"fixed whole 186 per-function boundary population")
 def execute(functions,name,pointer,slots,memory_limit=None):
  v=V.VM(functions,initial);v.memory=TraceBuffer(v.memory)
  v.memory[BASE+16:BASE+24]=slots.to_bytes(8,"little")
  if memory_limit is not None:
   need(type(memory_limit)is int and 0<=memory_limit<=len(v.memory),"explicit truncated-buffer boundary")
   del v.memory[memory_limit:]
  before=bytes(v.memory)
  try:outcome=dict(value=v.call(name,[1,pointer]))
  except (AssertionError,IndexError,KeyError,TypeError,ValueError)as e:outcome=dict(error=type(e).__name__,message=str(e))
  need(bytes(v.memory)==before,"whole read-only Owner memory")
  return v,outcome,pin(before)
 def expected_trace(pointer,slots,memory_limit):
  available=size if memory_limit is None else memory_limit
  trace=[]
  if pointer>=HIGH:
   for at in range(BASE+16,BASE+24):
    if at>=available:return trace,True,"pool_header"
    trace.append(at)
  addr=((BASE+((552*slots+144)&MASK)+(pointer&(HIGH-1)))&MASK)if pointer>=HIGH else pointer
  for j in range(8):
   at=(addr+j)&MASK
   if at>=available:return trace,True,"payload"
   trace.append(at)
  return trace,False,None
 bounded_cases=[(slots,pointer,None)for slots,pointer in cases]
 bounded_cases += [(64,HIGH,BASE+16+j)for j in range(8)]
 bounded_cases += [(64,0,j)for j in range(8)]
 need(len(bounded_cases)==202 and len(set(bounded_cases))==202,"original186 plus16 complete buffer-boundary cases")
 records=[]
 for name in NAMES:
  e=S["functions"][name]
  old=dict(deps);old[name]=e["before"]["whole_utf8"]
  new=dict(deps);new[name]=e["after"]["whole_utf8"]
  A,pa=namespace(old,"baseline_");B,pb=namespace(new,"candidate_")
  projections[name]=dict(before=pa,after=pb)
  for slots,pointer,memory_limit in bounded_cases:
   a,av,state=execute(A,"baseline_"+name,pointer,slots,memory_limit)
   b,bv,newstate=execute(B,"candidate_"+name,pointer,slots,memory_limit)
   trace,failure,failure_phase=expected_trace(pointer,slots,memory_limit)
   need(av==bv and state==newstate,"exact value/error and whole Owner state")
   need(a.memory.byte_reads==b.memory.byte_reads==trace,"complete ordered physical byte-read trace")
   need(a.reads==b.reads==len(trace),"all original byte reads counted")
   need(("error"in av)==failure,"independent exact byte-range error oracle")
   payload_reads=len(trace)-(8 if pointer>=HIGH and failure_phase!="pool_header"else 0)
   if failure_phase=="pool_header":removed_blocks=5+2*len(trace)
   elif failure:removed_blocks=2*payload_reads+(23 if pointer>=HIGH else 4)
   else:removed_blocks=39 if pointer>=HIGH else 20
   need(a.steps-b.steps==removed_blocks,"exact removed original helper/loop blocks including every trap prefix")
   ac={n.removeprefix("baseline_"):v for n,v in a.calls.items()}
   bc={n.removeprefix("candidate_"):v for n,v in b.calls.items()}
   expected=dict(ac);need(expected.pop("getw")==1 and expected.pop("object_address")==1,"one original canonical and address call inlined")
   if pointer>=HIGH:
    need(expected.pop("so_uget")==1,"original full header reader inlined")
    if failure_phase!="pool_header":need(expected.pop("so_data_base")==1,"original modular data base inlined")
   need(bc==expected=={name:1},"all and only exact original helper calls removed")
   records.append(dict(function=name,memory_limit=memory_limit,failure_phase=failure_phase,removed_blocks=removed_blocks,live_slots_decimal=str(slots),pointer_decimal=str(pointer),outcome={k:(str(v)if type(v)is int else v)for k,v in av.items()},whole_state=state,byte_read_addresses=trace,reads=a.reads,before_steps=a.steps,after_steps=b.steps,before_calls=ac,after_calls=bc))
 negatives=[]
 name=NAMES[0];original=S["functions"][name]["after"]["whole_utf8"]
 last_read="\n".join(original.splitlines()[-10:-2])+"\n"
 need('v140:u64 = const() {"value":7}'in last_read and 'v147:u64 = bit.or(v139,v146)'in last_read,"complete final payload byte span")
 mutations=[
  ("swapped incoming plain arguments",original.replace("b2(v0,v1)","b2(v1,v0)",1),BASE,64),
  ("return pointer",original.replace("ret(v147)","ret(v82)",1),BASE,64),
  ("duplicate first payload byte",original.replace('v92:u64 = const() {"value":1}','v92:u64 = const() {"value":0}',1),BASE,64),
  ("wrong payload high-byte shift",original.replace('v145:u64 = const() {"value":56}','v145:u64 = const() {"value":48}',1),BASE,64),
  ("missing final payload byte",original.replace(last_read,"",1).replace("ret(v147)","ret(v139)",1),BASE,64),
  ("wrong unsigned pooled boundary",original.replace("compare.ge(v1,v2)","compare.gt(v1,v2)",1),HIGH,64),
  ("duplicate first header byte",original.replace('v16:u64 = const() {"value":1}','v16:u64 = const() {"value":0}',1),HIGH,64),
  ("wrong header high-byte shift",original.replace('v69:u64 = const() {"value":56}','v69:u64 = const() {"value":48}',1),HIGH,MASK),
  ("wrong pooled storage stride",original.replace('v72:u64 = const() {"value":552}','v72:u64 = const() {"value":544}',1),HIGH,64),
  ("wrong pooled pointer mask",original.replace('v78:u64 = const() {"value":9223372036854775807}','v78:u64 = const() {"value":9223372036854775806}',1),HIGH+1,64)]
 need(all(body!=original for _,body,_,_ in mutations),"all ten explicit model mutations differ")
 for label,body,pointer,slots in mutations:
  old=dict(deps);old[name]=S["functions"][name]["before"]["whole_utf8"]
  new=dict(deps);new[name]=body
  A,_=namespace(old,"baseline_");B,_=namespace(new,"mutant_")
  a,av,_=execute(A,"baseline_"+name,pointer,slots)
  b,bv,_=execute(B,"mutant_"+name,pointer,slots)
  need(av!=bv or a.memory.byte_reads!=b.memory.byte_reads or a.reads!=b.reads,"dynamic mutation must differ "+label)
  negatives.append(dict(name=label,pointer_decimal=str(pointer),live_slots_decimal=str(slots),detected=True,baseline=av,mutant=bv,baseline_trace=a.memory.byte_reads,mutant_trace=b.memory.byte_reads,baseline_reads=a.reads,mutant_reads=b.reads))
 need(len(records)==202 and len(negatives)==10,"complete original202 and ten mutation population")
 need(all(getattr(V.VM,n)is method for n,method in methods.items())and V.PRIMITIVES==primitive_before,"original VM executable methods and primitive whitelist unchanged")
 return dict(schema="r47.query96.inlined-getter-full-HIA-equivalence.v1",status="PASS_202_FULL_HIA_READ_CONTROLS",original_VM=VM_PIN,functions=1,cases_per_function=202,original_boundary_cases=186,additional_truncated_buffer_cases=16,controls=records,mutation_controls=negatives,namespace_projections=projections,all_whole_memory_returns_errors_and_ordered_byte_reads_equal=True,canonical_read_call_removed=1,original_address_closure_inlined=True,all_original_header_and_payload_trap_prefixes_checked=True,exact_original_loop_block_delta_checked_per_case=True,live_slots_mutated_after_initial_layout_validation=True,original_VM_methods_unchanged=True,primitive_whitelist_unchanged=True,full_Owner196_executed=False,SOURCE_executed=False,native_resource_qualification=False)
