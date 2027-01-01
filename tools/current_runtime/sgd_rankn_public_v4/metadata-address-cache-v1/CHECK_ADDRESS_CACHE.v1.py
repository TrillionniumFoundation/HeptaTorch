#!/usr/bin/env python3
"""Original-HIA guard/alias/trap diagnostics plus complete source preservation checks."""
import argparse,gzip,hashlib,itertools,json,os,resource,signal,struct,time,types
from pathlib import Path
MASK=(1<<64)-1;SIGN=1<<63;CAPACITY=139280;HEADER_END=139288
GUARD="r56_sgd_rankn_guarded_metadata_address_v5"
PERM="r56_sgd_rankn_shared_cached_permutation_v4"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def expected(length,address,words,avoid,capacity):
 if words>64 or length<HEADER_END:return 0
 span=words*8;end=(address+span)&MASK
 if end<address or(address^end)&SIGN:return 0
 absolute=address if address<SIGN else(139264+((capacity*552+144)&MASK)+(address&(SIGN-1)))&MASK
 last=(absolute+span)&MASK
 if last<absolute or absolute>=SIGN or last>=SIGN or last>length:return 0
 if avoid and not(last<=CAPACITY or absolute>=HEADER_END):return 0
 return absolute
def physical(address,capacity):return address if address<SIGN else(139264+capacity*552+144+(address&(SIGN-1)))&MASK
def store_word(b,at,value):
 need(0<=at<=len(b)-8,"complete diagnostic fixture word");struct.pack_into("<Q",b,at,value&MASK)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in("source","parent","vm","prepare","output"):p.add_argument("--"+k,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),"independent new diagnostic identity")
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True)
 prep=a.prepare.read_bytes();need(pin(prep)["git_blob_sha"]=="9ecc2513e02fef2bce97ce42fd62a4104a218891","whole original source constructor")
 P=types.ModuleType("_guard_preparation");exec(compile(prep,str(a.prepare),"exec"),P.__dict__)
 vmraw=a.vm.read_bytes();need(pin(vmraw)["git_blob_sha"]=="be8f6ebdd2f7eed5d037abc773f4ba2374912f0e","unchanged complete original VM")
 M=types.ModuleType("_guard_original_VM");exec(compile(vmraw,str(a.vm),"exec"),M.__dict__)
 parent=a.parent.read_bytes();need((len(parent),pin(parent)["sha256"])==P.OLD_RUNTIME,"fixed af72 complete parent")
 old=P.functions(parent.decode());candidate=(a.source/"runtime.hepta").read_bytes();new=P.functions(candidate.decode());relation=json.loads((a.source/"COMPLETE_SOURCE_RELATION.json").read_bytes())
 need(pin(candidate)==relation["new_runtime"]and new[GUARD]==P.NEW_HELPER and new[PERM]==old[PERM].replace(P.OLD_EDGE,P.NEW_EDGE),"entire candidate source and sole changed block")
 need(set(new)==set(old)|{GUARD}and all(new[n]==t for n,t in old.items()if n!=PERM),"all4523 unaffected bodies exact")
 before=M.parse(old[PERM].strip());after=M.parse(new[PERM].strip())
 need(before["params"]==after["params"]and set(before["blocks"])==set(after["blocks"]),"original public ABI and all original blocks")
 need(all(before["blocks"][k]==after["blocks"][k]for k in before["blocks"]if k!="snapshot"),"all original initialize/sort/swap/stop blocks exact")
 need(before["blocks"]["snapshot"]["params"]==after["blocks"]["snapshot"]["params"]and before["blocks"]["snapshot"]["code"][:-1]==after["blocks"]["snapshot"]["code"][:8],"all eight original snapshot queries precede any guard")
 closure=relation["closure"];need(all(new[n]==t for n,t in closure.items()),"whole actual comparison/guard/write closure")
 need(set(relation["writes"])=={"putw"},"only original byte-ordered permutation stores")
 proof_path=a.output/"COMPLETE_PROOF.jsonl.gz";proof=gzip.GzipFile(filename=str(proof_path),mode="wb",mtime=0);count=0
 def emit(x):
  nonlocal count
  proof.write(enc(x));count+=1
 emit({"kind":"complete_source_binding","constructor":pin(prep),"VM":pin(vmraw),"parent":pin(parent),"candidate":pin(candidate),"relation":pin((a.source/"COMPLETE_SOURCE_RELATION.json").read_bytes()),"whole_relation":relation})
 lengths=[0,8192,139287,139288,140000,300000]
 capacities=[0,1,64,MASK]
 addresses=[0,8,139272,139280,139287,139288,139992,299992,SIGN-8,SIGN-1,SIGN,SIGN+8,SIGN+4096,MASK-7,MASK]
 word_counts=[0,1,2,64,65]
 guard_cases=[]
 # Predeclared finite boundary corpus, not an exhaustive u64 enumeration.
 for length,capacity in itertools.product(lengths,capacities):
  for address,words,avoid in itertools.product(addresses,word_counts,[0,1]):
   guard_cases.append([length,capacity,address,words,avoid])
 (a.output/"GUARD_CASES.json").write_bytes(enc(guard_cases))
 buffers={};guard_steps=0;accepted=0
 for length,capacity in itertools.product(lengths,capacities):
  b=bytearray(length)
  if length>=HEADER_END:store_word(b,CAPACITY,capacity)
  buffers[(length,capacity)]=b
 for index,(length,capacity,address,words,avoid)in enumerate(guard_cases):
  b=buffers[(length,capacity)];original=bytes(b);vm=M.VM(closure);actual=vm.run(GUARD,[b,address,words,avoid]);guard_steps+=vm.steps
  want=expected(length,address,words,avoid,capacity);need(actual==want and bytes(b)==original and vm.stores==[],"actual original-HIA total readonly guard matches independent condition")
  offsets=[]
  if actual:
   accepted+=1
   # Every byte position in the admitted span is checked against the original
   # full u64 address equation. Values themselves remain dynamic in HIA.
   for offset in range(words*8):
    x=physical((address+offset)&MASK,capacity);y=(actual+offset)&MASK
    need(x==y and y<length and y<SIGN,"all admitted byte addresses equal original mapping")
   offsets=[0,words*8-1]if words else []
  emit({"kind":"guard","index":index,"input":[length,capacity,address,words,avoid],"actual":actual,"expected":want,"complete_span_byte_comparisons":words*8 if actual else 0,"span_endpoints":offsets,"steps":vm.steps,"calls":dict(vm.calls),"returns":vm.returns,"stores":vm.stores,"buffer_sha256_before_after":hashlib.sha256(original).hexdigest()})
 cases=[
  {"name":"physical-stable","rank":2,"shape":[2,3],"left":[3,1],"right":[3,1]},
  {"name":"zero-strides","rank":2,"shape":[2,3],"left":[0,1],"right":[1,0]},
  {"name":"singleton-broadcast","rank":2,"shape":[2,3],"left_shape":[1,3],"right_shape":[2,1],"left":[3,1],"right":[1,0]},
  {"name":"negative-strides","rank":2,"shape":[2,3],"left":[MASK,2],"right":[MASK-1,1]},
  {"name":"encoded-output-and-perm","rank":2,"shape":[2,3],"left":[1,3],"right":[3,1],"encoded":True},
  {"name":"encoded-perm-alias-output","rank":2,"shape":[2,3],"left":[1,3],"right":[3,1],"encoded":True,"alias":"output"},
  {"name":"perm-alias-left-shape","rank":2,"shape":[2,3],"left":[1,3],"right":[3,1],"alias":"left_shape"},
  {"name":"perm-alias-right-stride","rank":2,"shape":[2,3],"left":[1,3],"right":[3,1],"alias":"right_stride"},
  {"name":"capacity-overlap-fallback","rank":2,"shape":[2,3],"left":[1,3],"right":[3,1],"alias":"capacity"},
  {"name":"short-owner-header-fallback","rank":2,"shape":[2,3],"left":[1,3],"right":[3,1],"short":True},
  {"name":"zero-address-fallback","rank":2,"shape":[2,3],"left":[1,3],"right":[3,1],"zero_shape":True},
  {"name":"invalid-encoded-output-first-trap","rank":2,"shape":[2,3],"left":[1,3],"right":[3,1],"bad_shape":True},
  {"name":"rank-zero-no-added-guard","rank":0,"shape":[],"left":[],"right":[]},
  {"name":"rank-one-no-added-guard","rank":1,"shape":[3],"left":[1],"right":[1]},
  {"name":"rank-four-stable-ties","rank":4,"shape":[1,2,1,3],"left":[6,3,3,1],"right":[0,3,0,1]},
  {"name":"node-rank-larger-than-output-fallback","rank":2,"left_rank":4,"shape":[2,3],"left":[6,3,3,1],"right":[3,1]},
 ]
 (a.output/"PERMUTATION_CASES.json").write_bytes(enc(cases));permutation=[]
 for index,spec in enumerate(cases):
  rank=spec["rank"];length=20000 if spec.get("short") else 300000;b=bytearray(length);capacity=16
  if length>=HEADER_END:store_word(b,CAPACITY,capacity)
  page=5000;store_word(b,4096,page);nodes=[page+672,page+2*672]
  for role,node in zip(("left","right"),nodes):
   node_rank=spec.get(role+"_rank",rank);store_word(b,node,node_rank)
   shape=spec.get(role+"_shape",spec["shape"]+[1]*max(0,node_rank-rank))
   for i,x in enumerate(shape):store_word(b,node+96+i*8,x)
   for i,x in enumerate(spec[role]):store_word(b,node+128+i*8,x)
  output=12000 if spec.get("short") else 220000;perm=output+512
  for i,x in enumerate(spec["shape"]):store_word(b,output+i*8,x)
  if spec.get("encoded"):
   base=139264+capacity*552+144;output=SIGN+(output-base);perm=SIGN+(perm-base)
  alias=spec.get("alias")
  if alias=="output":perm=output
  elif alias=="left_shape":perm=nodes[0]+96
  elif alias=="right_stride":perm=nodes[1]+128
  elif alias=="capacity":perm=CAPACITY
  if spec.get("zero_shape"):output=0
  if spec.get("bad_shape"):output=SIGN+len(b)
  original=bytes(b);results=[]
  for profile,texts in(("original",old),("candidate",new)):
   current=bytearray(original);vm=M.VM(texts);result=None;error=None
   try:result=vm.run(PERM,[current,1,2,rank,output,perm,8])
   except M.SourceTrap as e:error={"type":type(e).__name__,"message":str(e),"hia_stack":getattr(e,"hia_stack",[])}
   results.append({"profile":profile,"result":result,"error":error,"whole_after_hex":current.hex(),"whole_after":pin(current),"stores":vm.stores,"steps":vm.steps,"calls":dict(vm.calls),"returns":vm.returns})
  left,right=results
  need(left["result"]==right["result"]and left["error"]==right["error"]and left["whole_after_hex"]==right["whole_after_hex"]and left["stores"]==right["stores"],"complete original/candidate permutation result bytes ordered stores and first trap")
  row={"kind":"complete_permutation","index":index,"spec":spec,"arguments":[1,2,rank,output,perm,8],"whole_before_hex":original.hex(),"whole_before":pin(original),"actual":results};emit(row)
  permutation.append({"name":spec["name"],"old_steps":left["steps"],"new_steps":right["steps"],"old_result":left["result"],"error":left["error"],"guard_calls":right["calls"].get(GUARD,0),"complete_buffer_and_ordered_stores_equal":True})
 # Mutants run the actual HIA helper, including its full original callees.
 mutants=[
  ("missing-header-readable",'compare.ge(length64,header_end)','compare.ge(header_end,length64)',[8192,0,SIGN,1,0]),
  ("rank-cap-65",'const() {"value":64}','const() {"value":65}',[300000,0,160000,65,0]),
  ("reversed-physical-extent",'compare.le(physical_end,ph_length)','compare.le(ph_length,physical_end)',[139288,0,139288,1,0]),
  ("wrong-capacity-overlap",'bool.or(no_write_guard,disjoint)','bool.or(no_write_guard,low_start)',[300000,0,139280,1,1]),
  ("same-tag-reversed",'compare.eq(changed_tag,zero)','compare.ne(changed_tag,zero)',[300000,0,SIGN+8,1,0]),
  ("deny-safe-physical-span",'compare.ge(physical_end,absolute)','compare.lt(physical_end,absolute)',[300000,0,160000,2,1]),
 ]
 refusals=[]
 for name,frm,to,case in mutants:
  need(new[GUARD].count(frm)==1,"one actual HIA mutant site");mut=dict(closure);mut[GUARD]=new[GUARD].replace(frm,to)
  length,capacity,address,words,avoid=case;b=bytearray(length)
  if length>=HEADER_END:store_word(b,CAPACITY,capacity)
  vm=M.VM(mut);actual=None;failure=None
  try:actual=vm.run(GUARD,[b,address,words,avoid])
  except M.SourceTrap as e:failure={"type":type(e).__name__,"message":str(e),"hia_stack":getattr(e,"hia_stack",[])}
  want=expected(length,address,words,avoid,capacity);need(failure is not None or actual!=want,"effective complete HIA guard mutation rejected")
  row={"kind":"mutant","name":name,"before":frm,"after":to,"complete_mutated_guard":mut[GUARD],"case":case,"expected":want,"actual":actual,"error":failure,"steps":vm.steps,"calls":dict(vm.calls),"stores":vm.stores};emit(row);refusals.append({k:row[k]for k in("name","case","expected","actual","error")})
 theorem={"kind":"conditional_source_argument","domain":"u64 and usize64; mutable byte buffer; sequential execution of the exact preserved sort CFG","logical_equation":"For each admitted delta in [0,8*words), guard proves no u64 wrap and unchanged bit63; mask(address+delta)=mask(address)+delta. object_address(address+delta)=(object_address(address)+delta) mod 2^64.","physical_equation":"Guard proves absolute+8*words <2^63, nonwrapping and <=buffer.len; therefore each original read/store addresses the same byte as its cached physical base and cannot newly trap.","capacity_stability":"Only putw writes inside the retained sorting closure. Initialized permutation entries are axes in [0,rank); each exchange preserves this multiset. Every store is in [absolute_perm,absolute_perm+8*rank), whose guard is disjoint from [139280,139288). Capacity therefore remains unchanged until the preserved sort returns.","alias":"Metadata may alias permutation. No metadata value is cached, so all original dynamic value reads and their order are retained. Only the capacity word must be disjoint from the sort write window.","fallback":"All six base addresses select their original values when any result is zero or either node rank exceeds output rank. Every inserted guard is readonly and cannot trap after its header length check. All original CFG blocks outside snapshot, and all snapshot queries before the inserted guards, are byte-identical.","first_trap":"Original prefix precedes guard unchanged. Guard cannot trap. Admitted body spans contain every initialized axis access, so removed capacity reads are both valid and invariant; fallback executes the exact original addresses. Original later calls are untouched.","limits":"No claim about concurrent external writes, non-64-bit usize, whole Owner admission, whole frontend semantics, or native code."};emit(theorem)
 proof.close();packed=proof_path.read_bytes();report={"status":"PASS_FIXED_ORIGINAL_HIA_GUARD_AND_COMPLETE_ALIAS_TRAP_DIAGNOSTICS","guard_cases":len(guard_cases),"accepted_guard_cases":accepted,"guard_steps":guard_steps,"permutation_cases":permutation,"effective_mutants":refusals,"complete_proof_gzip":pin(packed),"complete_proof_lines":count,"CPU_seconds":time.process_time()-cpu,"elapsed_seconds":time.monotonic()-start,"limits":{"CPU":10,"wall":15,"AS":268435456,"nice":19,"VM_maximum_steps_per_instance":20000000},"original_VM_unchanged":True,"host_callee_cuts":False,"native_executed":False,"public16_frame_regression_executed":False,"full_SOURCE_admission":None,"runtime_qualification":False}
 need(report["CPU_seconds"]<=10 and report["elapsed_seconds"]<=15,"actual independent diagnostic bounds")
 raw=enc(report);(a.output/"REPORT.json").write_bytes(raw);print(json.dumps({"status":report["status"],"guard_cases":len(guard_cases),"permutation_cases":len(permutation),"mutants":len(refusals),"CPU_seconds":report["CPU_seconds"],"elapsed_seconds":report["elapsed_seconds"],"report":pin(raw),"proof":pin(packed)},sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
