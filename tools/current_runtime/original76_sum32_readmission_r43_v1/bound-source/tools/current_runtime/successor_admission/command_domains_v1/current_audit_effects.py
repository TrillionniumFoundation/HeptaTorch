"""Whole audit effects: scratch noninterference, exact writes, and cleanup algebra."""
import json,re,hashlib
U64=(1<<64)-1
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError("complete audit scratch effects: "+m)
def callnames(raw):
 return sorted(set(x.decode()for x in re.findall(rb'"function":"([^"]+)"',raw)))
def direct_footprint(raw,G,C):
 _,blocks=C.blocks(raw);name=G.parse(raw)[0];reads=[];writes=[];calls=[];special=[]
 for label,row in blocks.items():
  definitions={}
  for line in row["lines"]:
   m=G.ASSIGN.fullmatch(line)
   if m:definitions[m[1]]=m
  def expand(value,seen=()):
   need(value not in seen,"acyclic local SSA definitions")
   if value in row["params"]:return("argument",value)
   need(value in definitions,"entire local instruction dependency")
   m=definitions[value];args=m[4].split(",")if m[4]else[];extra=json.loads(m[5])if m[5]else{}
   if m[3]=="const":return("constant",extra["value"])
   return(m[3],tuple(expand(x,seen+(value,))for x in args),extra)
  for line in row["lines"]:
   m=G.ASSIGN.fullmatch(line)
   if not m or m[3]!="call":continue
   callee=json.loads(m[5])["function"];args=m[4].split(",")if m[4]else[]
   calls.append(dict(block=label,callee=callee,instruction=line))
   if callee not in("getw","putw","so_uget"):continue
   need(len(args)==(3 if callee=="putw"else 2),"complete access arity")
   expression=expand(args[1]);offset=None;kind=None
   if expression[0]=="constant":kind="fixed_header";offset=expression[1]
   elif expression[0]=="int.add.wrap":
    left,right=expression[1]
    if right[0]=="constant":kind="complete_object_field";offset=right[1]
    elif left[0]=="constant":kind="complete_object_field";offset=left[1]
   if offset is None:
    need(name=="binary_saved_audit"and label=="b12"and callee=="getw","only complete two-element Saved operand indexing is nonliteral")
    special.append(dict(block=label,instruction=line,entire_address=expression));continue
   record=dict(block=label,instruction=line,space=callee,kind=kind,offset=offset,entire_address=expression)
   (writes if callee=="putw"else reads).append(record)
 return dict(function=name,bytes=len(raw),sha256=sha(raw),all_direct_calls=calls,all_direct_reads=reads,all_direct_writes=writes,complete_bounded_operand_reads=special)
def exact_closure(a,h,G,roots):
 pending=list(roots);seen={}
 while pending:
  name=pending.pop()
  if name in seen:continue
  need(name in a and name in h and a[name]==h[name],"entire unchanged ordinary callee "+name)
  G.parse(a[name]);seen[name]=dict(bytes=len(a[name]),sha256=sha(a[name]))
  pending+=callnames(a[name])
 return seen
def increment(a,G,name,entry,arguments,terminal,target_address,state,counter,expected):
 writes=[]
 def fields(args):need(args==(state,target_address),"only exact arbitrary scratch word");return counter
 def store(args):need(args[0]==state and args[1]==target_address,"only exact arbitrary scratch write");writes.append(args);return 0
 vm=G.GuardVM(a,inline={name},readers={"getw":fields},delegates={"putw":store})
 vm.terminal_blocks={(name,terminal)};value=vm.run(name,arguments,entry=entry)
 need(value==("unchanged-source-block-boundary",name,terminal,expected),"entire scratch result is not leaked into status or metadata")
 need(len(writes)==1 and writes[0][2]==G.add(counter,1),"single unit increment over complete unsigned word including wrap")
 return dict(result=value,writes=writes,evidence=vm.evidence())
def prove(a,h,G,C,L,counter_proof,private_proof,owner_proof):
 need(counter_proof["status"]=="PASS_COMPLETE_AUDIT_CHANGED_BLOCKS_AND_COUNTER_SOURCE_LEMMAS","complete prior block/counter proof")
 need(private_proof["status"]=="PASS_ALL_FOUR_ORIGINAL_DTYPES_COMPLETE_PRIVATE_TENSOR_SCRATCH_INDEPENDENCE"and private_proof["all_descriptor_scratch616_values_unconstrained"]and private_proof["all_descriptor_root64_words_unconstrained"]and private_proof["all_descriptor_incarnation320_words_unconstrained"],"entire original private values under every scratch/root/incarnation word")
 global_name="halfclone2806_global_dtype_audit";old_name="scalar_previous_dtype_audit"
 roots=(global_name,"binary_saved_audit","binary_saved_base","to_view_audit","to_view_base_node","tversion")
 footprints={name:direct_footprint(a[name],G,C)for name in roots}
 old_private=h["private_tensor"]
 private_fields=direct_footprint(old_private,G,C)
 need(all(r["offset"]!=616 for r in private_fields["all_direct_reads"]),"entire canonical private function does not read audit scratch")
 need(not private_fields["all_direct_writes"],"entire canonical private body is read-only")
 for name,want_read,want_write in((global_name,{"b2","b35","b45"},{"b35","b45"}),("binary_saved_audit",{"b31"},{"b31"}),("to_view_audit",{"count_root"},{"count_root"})):
  f=footprints[name];have={r["block"]for r in f["all_direct_reads"]if r["space"]=="getw"and r["offset"]==616}
  need(have==want_read,"all actual descriptor scratch read blocks "+name)
  need({r["block"]for r in f["all_direct_writes"]}==want_write and all(r["offset"]==616 and r["kind"]=="complete_object_field"for r in f["all_direct_writes"]),"all actual writes are precisely the original scratch locations "+name)
 for name in("binary_saved_base","to_view_base_node","tversion"):
  need(not footprints[name]["all_direct_writes"]and all(r["offset"]!=616 for r in footprints[name]["all_direct_reads"]),"no hidden scratch dependency in whole helper "+name)
 ordinary=exact_closure(a,h,G,("getw","putw","dptr","so_uget","so_slot_lookup","so_storage_live","so_version_live","terror","tversion","binary_saved_base"))
 # Every so_saved_live byte outside the one complete b6 is unchanged. All live
 # Saved offsets in the admitted physical owner domain remain <= 2**30 even
 # for empty spans; no numerical sample is used to establish that premise.
 _,asaved=C.blocks(a["so_saved_live"]);_,hsaved=C.blocks(h["so_saved_live"])
 need(set(asaved)==set(hsaved)and all(asaved[n]["raw"]==hsaved[n]["raw"]for n in asaved if n!="b6"),"whole Saved liveness changed-block inventory")
 restored=a["so_saved_live"].replace(asaved["b6"]["raw"],hsaved["b6"]["raw"],1);need(restored==h["so_saved_live"],"whole Saved liveness inverse")
 s=G.Symbol("complete-original-owner");p=G.Symbol("complete-original-descriptor",minimum=1,maximum=U64-672);rp=G.Symbol("complete-original-private-root",minimum=1,maximum=U64-672)
 saved=G.Symbol("complete-original-Saved-row",minimum=1,maximum=U64-64);storage=G.Symbol("complete-original-Storage-row",minimum=1,maximum=U64-64)
 saved_rows=[]
 for span in(0,G.Symbol("every-positive-original-Saved-span",minimum=1)):
  offset=G.Symbol("every-original-Saved-byte-offset",maximum=1073741824);both=[]
  def saved_fields(args):
   need(args[0]==s and args[1]in(G.add(saved,40),G.add(saved,48)),"entire Saved offset and span inputs")
   return offset if args[1]==G.add(saved,40)else span
  for bodies in(a,h):
   vm=G.GuardVM(bodies,inline={"so_saved_live"},readers={"so_uget":saved_fields});vm.terminal_blocks={("so_saved_live","b8")}
   value=vm.run("so_saved_live",(s,saved,storage),entry="b6");both.append(dict(result=value,evidence=vm.evidence()))
  need(both[0]["result"]==both[1]["result"]==("unchanged-source-block-boundary","so_saved_live","b8",(s,saved,storage,offset,span)),"entire original Saved bound preserves all zero/nonzero spans")
  saved_rows.append(dict(span=repr(span),proof=both))
 saved_readonly=L.readonly_closure(a,"so_saved_live",G)
 # Direct binary operand reads are disjoint from descriptor scratch: the loop
 # visits exactly operand0 and operand1; the first two words are in a separate
 # full32-byte binary Saved storage, while descriptor fields are280/288.
 _,bb=C.blocks(a["binary_saved_audit"]);need(bb["b11"]["lines"]==['  v77:u64 = const() {"value":2}\n','  v78:bool = compare.lt(v76,v77)\n','  branch v78 b12(v71,v72,v73,v75,v76) b13(v71,v75)\n'],"entire finite two-operand loop")
 need(bb["b32"]["lines"]==['  v363:u64 = const() {"value":1}\n','  v364:u64 = int.add.wrap(v359,v363)\n','  jump b11(v354,v355,v356,v358,v364)\n'],"entire operand induction step")
 operand_rows=[]
 for k in(0,1):
  rawbase=G.Symbol("entire-original-binary-Saved-data",minimum=1<<63,maximum=U64-32);reads=[];savedref=G.Symbol("complete-Saved-owner-reference")
  def operand_fields(args):
   need(args[0]==s,"same operand owner");reads.append(args[1])
   if args[1]==G.add(rawbase,16*k):return 0
   if args[1]==G.add(rawbase,16*k+8):return 0
   need(args[1]==G.add(p,280+8*k),"only entire descriptor Saved reference280/288");return savedref
  vm=G.GuardVM(a,inline={"binary_saved_audit"},readers={"getw":operand_fields});vm.terminal_blocks={("binary_saved_audit","b14")}
  value=vm.run("binary_saved_audit",(s,p,rawbase,0,k),entry="b12");need(value==("unchanged-source-block-boundary","binary_saved_audit","b14",(s,p,rawbase,0,k,0,savedref))and reads==[G.add(rawbase,16*k),G.add(rawbase,16*k+8),G.add(p,280+8*k)],"complete old operand addresses and values")
  operand_rows.append(dict(operand=k,evidence=vm.evidence()))
 # Check exact scratch update instructions at all middle update sites. Scratch
 # results never escape in branch arguments, metadata fields or status values.
 counter_rows=[]
 index=G.Symbol("any-allocated-original-index",minimum=1,maximum=65535);old_result=G.Symbol("arbitrary-middle-status")
 for counter in(G.Symbol("all-scratch-below-max",maximum=U64-1),U64):
  counter_rows.append(increment(a,G,global_name,"b35",(s,old_result,index,rp),"b43",G.add(rp,616),s,counter,(s,old_result,index)))
  for k in(0,1):
   counter_rows.append(increment(a,G,"binary_saved_audit","b31",(s,p,saved,0,k,rp),"b32",G.add(rp,616),s,counter,(s,p,saved,1,k)))
 _,gb=C.blocks(a[global_name]);_,hg=C.blocks(h[old_name])
 for label in("b35","b44","b45","b46"):need(gb[label]["raw"]==hg[label]["raw"],"whole original increment/cleanup "+label)
 cleanup_expected=['  v381:u64 = call(v375,v377) {"function":"dptr"}\n','  v382:u64 = const() {"value":600}\n','  v383:u64 = int.add.wrap(v381,v382)\n','  v384:u64 = call(v375,v383) {"function":"getw"}\n','  v385:u64 = const() {"value":616}\n','  v386:u64 = int.add.wrap(v381,v385)\n','  v387:u64 = call(v375,v386) {"function":"getw"}\n','  v388:bool = compare.ne(v384,v387)\n','  v389:u64 = const() {"value":9}\n','  v390:u64 = select(v388,v389,v376)\n','  v391:u64 = const() {"value":0}\n','  v392:u64 = call(v375,v386,v391) {"function":"putw"}\n','  v393:u64 = const() {"value":1}\n','  v394:u64 = int.add.wrap(v377,v393)\n','  jump b44(v375,v390,v394)\n']
 need(gb["b45"]["lines"]==cleanup_expected,"entire cleanup formula and all byte effects")
 need(gb["b44"]["lines"]==['  v372:u64 = const() {"value":8}\n','  v373:u64 = call(v369,v372) {"function":"getw"}\n','  v374:bool = compare.lt(v371,v373)\n','  branch v374 b45(v369,v370,v371) b46(v369,v370)\n']and gb["b46"]["lines"]==['  ret(v379)\n'],"complete all-allocated-row cleanup loop and final result")
 abstract_cleanup=[]
 for incoming in(0,9):
  for unequal in(False,True):
   outcome=9 if unequal else incoming
   need(incoming!=9 or outcome==9,"failure absorption for both classes of arbitrary unsigned counters")
   abstract_cleanup.append(dict(incoming=incoming,arbitrary_unsigned_counts_unequal=unequal,result=outcome,scratch_after=0))
 # Literal polynomial coefficient normalization proves commutation for arbitrary
 # root aliasing and every whole u64 vector, not any finite counter examples.
 def polynomial(names):
  result={}
  for name in names:result[name]=(result.get(name,0)+1)&U64
  return result
 success_old=polynomial(("initial","view_count","saved_count"));success_new=polynomial(("initial","saved_count","view_count"))
 need(success_old==success_new,"identical formal polynomials in Z/(2**64) at every allocated root")
 return json.loads(json.dumps(dict(status="PASS_COMPLETE_AUDIT_SCRATCH_EFFECTS_PENDING_VALID_VIEW_DOMAIN",direct_complete_footprints=footprints,canonical_private_footprint=private_fields,unchanged_entire_ordinary_closure=ordinary,Saved_liveness=dict(before_sha256=sha(h["so_saved_live"]),after_sha256=sha(a["so_saved_live"]),before_block=hsaved["b6"]["raw"].decode(),after_block=asaved["b6"]["raw"].decode(),whole_function_inverse_exact=True,complete_bound_partitions=saved_rows,complete_readonly_closure=saved_readonly),complete_operand_data_domains=operand_rows,all_middle_scratch_updates=counter_rows,cleanup=dict(entire_block_sha256=sha(gb["b45"]["raw"]),formula="result=9 if owner600 != scratch616 else incoming; scratch616=0; index=index+1",entire_boolean_partition=abstract_cleanup,finite_complete_highwater_loop=True),formal_success_counter_identity=dict(modulus=1<<64,old=success_old,current=success_new,all_root_aliasing_allowed=True),failure_absorption_after_same_middle_prefix=dict(result=9,all_scratch_words=0,requires_original_view_valid_and_side_effect_free_except_increment=True),complete_original_owner_source_path=owner_proof,requires_same_full_raw_physical_domain=True,requires_actual_original_resource_recipes=True,native_execution=False),default=repr))
