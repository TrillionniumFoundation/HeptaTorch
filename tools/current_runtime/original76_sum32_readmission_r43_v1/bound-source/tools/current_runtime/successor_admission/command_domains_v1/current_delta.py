"""Frozen joint-v6 entry-prefix proof on the complete original noncomplex command domain."""
import hashlib,itertools,re,json
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("joint-v6 original-domain delta: "+message)

def complex_refusal_original_domain(a,h,G,C):
 need(a["tensor_dtype"]==h["tensor_dtype"] and a["dptr"]==h["dptr"] and a["getr"]==h["getr"] and a["getw"]==h["getw"],"entire canonical readers and dtype accessor retained")
 # All control values are partitioned by the exact constants appearing in this
 # complete current body; each interval is universal, not a sampled word.
 rows=[]
 special=sorted(set([*range(120),125,127,147,159,161,193,194,60014]))
 opcode_domains=[];next_value=0
 for value in special:
  if next_value<value:opcode_domains.append(G.Symbol("all-opcodes-"+str(next_value)+"-"+str(value-1),minimum=next_value,maximum=value-1))
  opcode_domains.append(value);next_value=value+1
 if next_value<=G.U64_MAX:opcode_domains.append(G.Symbol("all-remaining-opcodes",minimum=next_value))
 for opcode in opcode_domains:
  if opcode==2:
   kinds=[G.Symbol("binary-kind-below",0,0,256),G.Symbol("binary-kind-above",0,261,G.U64_MAX)]
  elif opcode==3:
   kinds=[G.Symbol("unary-kind-below",0,0,60121),*range(60122,60127),G.Symbol("unary-kind-above",0,60127,G.U64_MAX)]
  else:kinds=[G.Symbol("unconstrained-first-word")]
  modes=[0,1,2,3,4,5,6,G.Symbol("metadata-mode-above",0,7,G.U64_MAX)] if opcode in(96,147) else [G.Symbol("unconstrained-second-word")]
  for kind,mode,present in itertools.product(kinds,modes,itertools.product((False,True),repeat=3)):
   request,output,state=(G.Symbol(x)for x in("request","output","state"))
   record=G.Symbol("arbitrary-valid-record-address",minimum=32,maximum=1048480)
   at=G.Symbol("original-reply-offset");words=[kind,mode,G.Symbol("unconstrained-third-word")]
   def getr(args):
    need(args[0]==request,"original request only")
    if args[1]==record:return opcode
    for i,word in enumerate(words,1):
     if args[1]==G.add(record,8*i):return word
    raise ValueError("unadmitted original record read "+repr(args))
   lookups=[]
   def lookup(args):
    need(args[0]==state,"original lookup state")
    indices=[i for i,w in enumerate(words)if args[1]==w]
    need(indices,"exact original argument word")
    i=indices[0];value=1001+i if present[i]else 0
    lookups.append(dict(position=i+1,present=bool(value)));return value
   def dptr(args):
    need(args[0]==state and args[1]in(1001,1002,1003),"only admitted returned node descriptor")
    return args[1]*4096
   def getw(args):
    need(args[0]==state,"same original owner")
    if args[1]in(n*4096 for n in(1001,1002,1003)):return G.Symbol("complete-original-rank",minimum=0,maximum=4)
    if args[1]in(n*4096+576 for n in(1001,1002,1003)):return G.Symbol("complete-noncomplex-dtype",minimum=0,maximum=6)
    raise ValueError("unadmitted owner read "+repr(args))
   vm=G.GuardVM(a,inline={"complex_command_refusal_v1","tensor_dtype"},readers={"getr":getr,"dptr":dptr,"getw":getw},delegates={"scalar_peek_public":lookup})
   got=vm.run("complex_command_refusal_v1",(request,output,state,record,at))
   need(got==0,"every entire original opcode/control/availability partition passes without state, tensor, output or allocation writes")
   rows.append(dict(opcode=repr(opcode),first_word=repr(kind),second_word=repr(mode),availability=list(present),lookups=lookups,evidence=vm.evidence()))
 return dict(status="PASS_COMPLETE_ORIGINAL_NONCOMPLEX_REFUSAL_DOMAIN",actual_body_sha256=sha(a["complex_command_refusal_v1"]),opcode_domain=[0,G.U64_MAX],opcode_partitions=[repr(x)for x in opcode_domains],cases=len(rows),rows=rows,
  required_original_raw_packet_exclusion=dict(opcode=2,first_word_interval=[257,260]),all_original_raw_requests_must_be_physically_audited=True,
  dtype_domain=[0,6],rank_domain=[0,4],all_admitted_control_word_intervals_explicit=True,lookup_relation="existing complete original scalar_peek/public-node semantics; arbitrary absent/present results with original rank and dtype",read_only_lookup_source_proof_separately_required=True,
  writes_or_allocations=False,unadmitted_calls_possible=False,native_execution_performed=False,numerical_qualification=False)

def entry_guard_body(a,h,G,C,lookup_proof):
 need(lookup_proof["status"]=="PASS_COMPLETE_CURRENT_LOOKUPS_ON_ORIGINAL_OWNER_DOMAIN" and lookup_proof["complete_readonly_scalar_peek"]["no_state_error_write_allocation_or_tensor_kernel"]is True,"complete actual lookup-domain proof and entire read-only scalar peek required")
 raw=a["ua2019_entry"]
 first=b"block b12(";middle=b"block complex_original_dispatch(";end=b"block b13("
 need(raw.count(first)==raw.count(middle)==raw.count(end)==1,"unique complete current entry dispatch blocks")
 left=raw.index(first);mid=raw.index(middle);right=raw.index(end)
 need(left<mid<right,"entire prefix and original dispatch are adjacent")
 prefix=raw[left:mid];continuation=raw[mid:right]
 old=continuation.replace(middle,first,1)
 old=re.sub(rb"\bcomplex_old_(v[0-9]+)\b",rb"\1",old)
 need(b"complex_old_"not in old,"every renamed original SSA value is recovered")
 names=set(re.findall(rb"\b(v[0-9]+)\b",old))
 renamed=re.sub(rb"\b(v[0-9]+)\b",rb"complex_old_\1",old).replace(first,middle,1)
 need(renamed==continuation,"entire original dispatch alpha-renaming is bijective")
 recovered=raw[:left]+old+raw[right:]
 need(recovered.count(old)==1 and recovered.replace(old,prefix+renamed,1)==raw,"whole actual entry source round trip including all other instructions")
 normalized=recovered.replace(b"fn ua2019_entry(",b"fn entry(",1)
 original_guard=C.entry_guard(normalized,h["entry"])
 refusal=complex_refusal_original_domain(a,h,G,C)
 # The duplicated write stores the same old command index before the read-only
 # prefix. The first eight instructions of the recovered dispatch establish
 # the identical original index and record address for every valid index.
 _,blocks=C.blocks(recovered)
 need(blocks["b12"]["lines"][:7]==[
  '  v133:u64 = const() {"value":104}\n','  v134:u64 = call(v121,v133,v126) {"function":"putw"}\n',
  '  v135:u64 = const() {"value":32}\n','  v136:u64 = const() {"value":64}\n',
  '  v137:u64 = int.mul.wrap(v126,v136)\n','  v138:u64 = int.add.wrap(v135,v137)\n',
  '  v139:u64 = call(v119,v138) {"function":"getr"}\n'],"complete original duplicate index write and record formula")
 request,output,state,scratch=(G.Symbol(x)for x in("request","output","state","scratch"))
 # The original VM deliberately permits only concrete multiplication. Execute
 # every finite index admitted by the byte-exact original frame validator.
 count=G.Symbol("original-count",minimum=0,maximum=16383)
 at=G.Symbol("reply-at");floor=G.Symbol("saved-floor");limit=G.Symbol("unchanged-limit")
 prefix_rows=[];common_path=None;witness_stream=hashlib.sha256();first_evidence=None;last_evidence=None
 for index in range(16383):
  args=(request,output,state,scratch,count,limit,index,at,floor);writes=[];refusal_calls=[]
  def putw(xs):
   need(xs==(state,104,index),"exact byte-for-byte original index write")
   writes.append(xs);return 0
  def getr(xs):
   need(xs==(request,32+64*index),"same complete original record address")
   return G.Symbol("original-opcode")
  def checked_refusal(xs):
   need(xs==(request,output,state,32+64*index,at),"all five refusal arguments retain original identity")
   refusal_calls.append(xs);return 0
  vm=G.GuardVM(a,inline={"ua2019_entry"},readers={"getr":getr},delegates={"putw":putw,"complex_command_refusal_v1":checked_refusal})
  vm.terminal_blocks={("ua2019_entry","complex_original_dispatch")}
  got=vm.run("ua2019_entry",args,entry="b12")
  need(got==("unchanged-source-block-boundary","ua2019_entry","complex_original_dispatch",args) and len(writes)==len(refusal_calls)==1,"all arguments reach the entire preserved dispatch exactly once")
  evidence=vm.evidence()
  if common_path is None:common_path=evidence["blocks"]
  need(evidence["blocks"]==common_path,"every index takes the identical fully executed source path")
  witness_stream.update((json.dumps(dict(index=index,record_address=32+64*index,evidence=evidence),sort_keys=True,separators=(",",":"))+"\n").encode())
  prefix_rows.append(index)
  if first_evidence is None:first_evidence=evidence
  last_evidence=evidence
 need(prefix_rows==list(range(16383)),"entire finite valid index domain without gaps")
 return normalized,dict(status="PASS_ENTIRE_CURRENT_ENTRY_PREFIX_AND_ORIGINAL_GUARD",actual_sha256=sha(raw),normalized_sha256=sha(normalized),whole_actual_forward_inverse_exact=True,
  original_guard=original_guard,complete_refusal_domain=refusal,complete_lookup_domain=lookup_proof,entry_prefix=dict(cases=16383,complete_index_domain=[0,16382],all_indices_exhaustive=True,common_path=common_path,ordered_complete_evidence_sha256=witness_stream.hexdigest(),first_evidence=first_evidence,last_evidence=last_evidence),duplicate_write_is_original_index_identity=True,
  original_record_count_maximum=16383,required_raw_packet_exclusion=dict(opcode=2,first_word_interval=[257,260]),required_owner_operation_kind_excludes=[63320,63321],complete_raw_request_and_owner_domain_audit_mandatory=True,other_allocation_or_state_writes=False,
  original_actual_native_and_owner_observations_still_required=True,numerical_qualification=False)

def _success_readonly_contract(a,h,G,L):
 for name in ("resolve_handle","terror","getw","putw"):
  need(a[name]==h[name],"complete original lookup-error contract body: "+name)
 roots=("rankn_previous_public_node","resolve_handle")
 error_sites=[];pure={}
 for root in roots:
  _,_,blocks=G.parse(a[root])
  for label,(_,lines)in blocks.items():
   for i,line in enumerate(lines):
    m=G.ASSIGN.fullmatch(line)
    if not m or m[3]!="call":continue
    child=json.loads(m[5])["function"]
    if child=="terror":
     need(i==len(lines)-2 and lines[-1]=="  ret("+m[1]+")\n","every lookup error result immediately returns the original zero")
     error_sites.append(dict(function=root,block=label,instruction=line))
    elif child!="resolve_handle":
     pure[child]=L.readonly_closure(a,child,G)
 need(len(error_sites)==4,"all three public-lookup errors and original tagged-handle error")
 # The sole effectful child of resolve_handle returns zero on its error path.
 # A zero resolved handle is rejected before an owner row can be accepted.
 state=G.Symbol("original-owner")
 closure=L.readonly_closure(a,"so_tensor_live",G)
 def forbidden(args):raise ValueError("zero handle unexpectedly requires a memory read: "+repr(args))
 vm=G.GuardVM(a,inline=set(closure["complete_functions"])-{"getw","so_uget"},readers={"getw":forbidden,"so_uget":forbidden})
 need(vm.run("so_tensor_live",(state,0))==0,"complete zero-resolved-handle live test")
 errors=[]
 for initial in (0,G.Symbol("all-existing-errors",minimum=1)):
  memory={"error":initial};writes=[]
  def getw(args):need(args==(state,0),"only original error word");return memory["error"]
  def putw(args):
   need(args==(state,0,1),"only original first-error identity")
   memory["error"]=1;writes.append(args);return 0
  vm2=G.GuardVM(a,inline={"terror"},readers={"getw":getw},delegates={"putw":putw})
  need(vm2.run("terror",(state,1))==0 and memory["error"]==(1 if initial==0 else initial),"complete original first-error semantics")
  errors.append(dict(initial=repr(initial),writes=len(writes),evidence=vm2.evidence()))
 return dict(status="PASS_COMPLETE_ORIGINAL_LOOKUP_ACCEPTED_PATH_READONLY",public_alias_sha256=sha(a["rankn_previous_public_node"]),resolver_sha256=sha(a["resolve_handle"]),error_sites=error_sites,complete_pure_callees=pure,zero_resolved_handle=vm.evidence(),terror_zero_result_and_first_error=errors,
  accepted_nonzero_result_implies_no_effectful_error_path=True,repeat_query_on_accepted_unchanged_state_same_result=True,invalid_query_effects_preserved_by_exact_first_call=True)

def _scanad_original_selection(a,G,C,L):
 name="scanad3845_selected";_,blocks=C.blocks(a[name])
 need(set(blocks)=={"start","kind","no"},"complete current scan selection CFG")
 need(blocks["start"]["lines"]==[
  '  a1:u64 = const() {"value":8}\n','  a2:u64 = call(start_s,a1) {"function":"getw"}\n',
  '  a3:u64 = const() {"value":0}\n','  a4:bool = compare.gt(start_node,a3)\n',
  '  a5:bool = compare.lt(start_node,a2)\n','  a6:bool = bool.and(a4,a5)\n',
  '  branch a6 kind(start_s,start_node) no()\n'],"entire pure range prelude and both branches")
 state=G.Symbol("original-owner");node=G.Symbol("original-node");pointer=G.Symbol("original-descriptor")
 rows=[]
 for kind in (G.Symbol("original-kind-below-new-scan-tags",maximum=63319),G.Symbol("original-kind-above-new-scan-tags",minimum=63322)):
  def dptr(args):need(args==(state,node),"same old descriptor");return pointer
  def getw(args):need(args==(state,G.add(pointer,40)),"only exact operation-kind field");return kind
  vm=G.GuardVM(a,inline={name},readers={"dptr":dptr,"getw":getw})
  need(vm.run(name,(state,node),entry="kind")==0,"complete kind branch outside the two new scan tags")
  rows.append(dict(kind=repr(kind),evidence=vm.evidence()))
 vm=G.GuardVM(a,inline={name});need(vm.run(name,(),entry="no")==0,"other range branch also returns zero")
 readonly=L.readonly_closure(a,name,G)
 return dict(status="PASS_BOTH_COMPLETE_SCAN_SELECTION_SUCCESSORS_ON_ORIGINAL_OPERATION_KINDS",actual_sha256=sha(a[name]),complete_readonly_closure=readonly,start_branch_join_exhaustive=True,rows=rows,no_branch=vm.evidence(),
  required_original_operation_kind_excludes=[63320,63321],new_scan_operation_owner_rows_outside_original_protocol_domain=True,original_full_owner_snapshot_and_case_domain_validation_required=True)

def lookup_delta(a,h,G,C,L,retained_prove):
 # Retain the exact old proof, including its once-only original query checks,
 # on source continuations derived reversibly from the complete current body.
 normalized=dict(a);raw=a["valid"]
 before=b"  branch v7 refuse(s_inspect) resize_valid_geometry(s_inspect,v4,r_inspect)\n"
 after=b"  branch v7 refuse(s_inspect) done(r_inspect)\n"
 extra=b'block resize_valid_geometry(rvg_s:mutbuf,rvg_d:u64,rvg_prior:u64)\n  rvg_result:u64 = call(rvg_s,rvg_d) {"function":"resize_inplace_geometry_admit_v1"}\n  ret(rvg_result)\n'
 need(raw.count(before)==raw.count(extra)==1 and after not in raw,"one complete current geometry extension")
 normalized["valid"]=raw.replace(before,after,1).replace(extra,b"",1)
 need(normalized["valid"].replace(after,before,1).replace(b"end\n",extra+b"end\n",1)==raw,"whole current valid source round trip")
 previous=a["scanad3845_previous_public_node"];decl=b"fn scanad3845_previous_public_node("
 need(previous.count(decl)==1 and previous.startswith(decl),"whole retained rank wrapper declaration")
 normalized["public_node"]=previous.replace(decl,b"fn public_node(",1)
 need(normalized["public_node"].replace(b"fn public_node(",decl,1)==previous,"whole retained wrapper declaration inverse")
 preserved=retained_prove(normalized,h,G)
 pure_peek=L.readonly_closure(a,"scalar_peek_public",G)
 success=_success_readonly_contract(a,h,G,L);selection=_scanad_original_selection(a,G,C,L)
 rows=[]
 for accepted,rank,empty in itertools.product((False,True),range(5),(False,True)):
  state=G.Symbol("original-state");handle=G.Symbol("original-handle");pointer=G.Symbol("original-descriptor");calls=[];reads=[]
  inherited=1 if accepted else 0
  def old(args):need(args==(state,handle),"exact original valid arguments");calls.append(args);return inherited
  def dptr(args):need(args==(state,handle),"same original admitted descriptor");return pointer
  def getw(args):
   need(args[0]==state and isinstance(args[1],G.Symbol)and args[1].name==pointer.name,"exact original descriptor field")
   off=args[1].offset;reads.append(off)
   if off==0:return rank
   if off==8:return 0 if empty else G.Symbol("all-nonempty-numel",minimum=1)
   need(off in [96+8*i for i in range(rank)],"only original declared shape word")
   return G.Symbol("every-original-nonnegative-dimension-"+str(off),maximum=(1<<63)-1)
  vm=G.GuardVM(a,inline={"valid","resize_inplace_geometry_admit_v1"},readers={"dptr":dptr,"getw":getw},delegates={"rankn_previous_valid":old})
  need(vm.run("valid",(state,handle))==inherited and calls==[(state,handle)],"whole actual resize wrapper preserves every original valid lookup result and writes nothing")
  need(not empty or all(off in(0,8)for off in reads),"empty geometry never reads or constrains any dimension")
  rows.append(dict(accepted=accepted,rank=rank,empty=empty,evidence=vm.evidence()))
 public=[]
 for accepted in(False,True):
  state=G.Symbol("original-state");handle=G.Symbol("original-handle");node=G.Symbol("original-node",minimum=1,maximum=65535);pointer=G.Symbol("original-descriptor");inherited=node if accepted else 0;calls=[];selected=[]
  def old(args):need(args==(state,handle),"same original public query arguments");calls.append(args);return inherited
  def select(args):need(args==(state,node),"same original kind selection node");selected.append(args);return 0
  def dptr(args):need(args==(state,node),"same original rank descriptor");return pointer
  def getw(args):need(args==(state,pointer),"only old bounded-rank field");return G.Symbol("all-original-ranks",maximum=4)
  vm=G.GuardVM(a,inline={"public_node","scanad3845_previous_public_node"},readers={"dptr":dptr,"getw":getw},delegates={"rankn_previous_public_node":old,"scanad3845_selected":select})
  need(vm.run("public_node",(state,handle))==inherited and len(calls)==(2 if accepted else 1) and len(selected)==int(accepted),"complete actual scan wrapper, rejected query once and accepted read-only query twice")
  public.append(dict(accepted=accepted,query_count=len(calls),evidence=vm.evidence()))
 controls=[]
 for rank in range(1,5):
  for bad_index in range(rank):
   state=G.Symbol("control-owner");pointer=G.Symbol("control-descriptor");errors=[]
   def getw(args):
    need(args[0]==state and isinstance(args[1],G.Symbol)and args[1].name==pointer.name,"full negative-control descriptor origin")
    off=args[1].offset
    if off==0:return rank
    if off==8:return G.Symbol("control-nonzero-numel",minimum=1)
    need(off in[96+8*i for i in range(rank)],"full negative-control dimension read")
    return G.Symbol("all-high-bit-dimensions",minimum=1<<63)if off==96+8*bad_index else G.Symbol("all-nonnegative-dimensions",maximum=(1<<63)-1)
   def terror(args):need(args==(state,7),"exact current negative-dimension refusal");errors.append(args);return 0
   vm=G.GuardVM(a,inline={"resize_inplace_geometry_admit_v1"},readers={"getw":getw},delegates={"terror":terror})
   need(vm.run("resize_inplace_geometry_admit_v1",(state,pointer))==0 and len(errors)==1,"actual new guard retains every first-invalid-dimension failure")
   controls.append(dict(rank=rank,first_invalid_dimension=bad_index,evidence=vm.evidence()))
 return dict(status="PASS_COMPLETE_CURRENT_LOOKUPS_ON_ORIGINAL_OWNER_DOMAIN",source_continuations_only=True,
  preserved_entire_original_lookup_proof=preserved,whole_valid_extension_inverse=True,whole_preserved_public_wrapper_inverse=True,
  actual_body_sha256={name:sha(a[name])for name in("valid","public_node","scalar_peek_public","resize_inplace_geometry_admit_v1","scanad3845_selected","scanad3845_previous_public_node")},
  complete_readonly_scalar_peek=pure_peek,accepted_query_readonly=success,scan_selection=selection,all_original_geometry_partitions=rows,all_public_lookup_partitions=public,actual_negative_dimension_controls=controls,
  original_rank_domain=[0,4],original_public_flag_domain=[0,1],required_original_nonempty_dimensions=[0,(1<<63)-1],empty_dimensions_unconstrained=True,
  original_numeric_owner_and_resource_assertions_unchanged=True,numerical_qualification_transferred=False)

def initializer_delta(a,h,G,C,retained):
 raw=a["init_state"]
 extra=b'  session_mode_at:u64 = const() {"value":4064}\n  session_mode_legacy:u64 = const() {"value":3}\n  session_mode_initialized:u64 = call(v12,session_mode_at,session_mode_legacy) {"function":"putw"}\n'
 ending=b'  ret(v24)\nend\n'
 need(raw.count(extra)==1 and raw.endswith(extra+ending),"entire additional initialization suffix and original return")
 old=raw.replace(extra,b"",1)
 need(old==h["init_state"] and old[:-len(ending)]+extra+ending==raw,"whole original initializer recovered and entire current function reconstructed")
 normalized=dict(a);normalized["init_state"]=old
 original=retained(normalized,h,G,C)
 need(a["putw"]==h["putw"],"whole original exact word store")
 need(original["family_word4088_initially_zero"]is True and original["initialized_state_length_lower_bound"]>4072,"entire initialized owner spans the new word")
 need(4064+8<=4088 and 4064>72 and 4072<139264,"new word disjoint from existing header writes, family word and every owner row")
 # All three actual suffix instructions are retained verbatim. Give their sole
 # free input its exact original block-parameter identity, then execute them.
 fragment=b'fn initializer_mode_fragment(v12:mutbuf) -> (u64) effects(read,write,trap) entry(start)\nblock start(v12:mutbuf)\n'+extra+b'  ret(session_mode_initialized)\nend\n'
 state=G.Symbol("entire-original-owner");writes=[]
 def putw(args):
  need(args==(state,4064,3),"only the complete reserved mode word is initialized")
  writes.append(args);return 0
 vm=G.GuardVM({"initializer_mode_fragment":fragment},inline={"initializer_mode_fragment"},delegates={"putw":putw})
 need(vm.run("initializer_mode_fragment",(state,))==0 and writes==[(state,4064,3)],"actual complete added suffix executes one exact store")
 return dict(status="PASS_COMPLETE_CURRENT_INITIALIZER_WITH_EXPLICIT_RESERVED_MODE_WRITE",
  actual_sha256=sha(raw),original_sha256=sha(old),complete_forward_inverse_exact=True,
  preserved_entire_original_initializer_proof=original,actual_added_suffix=extra.decode(),
  suffix_fragment_sha256=sha(fragment),suffix_evidence=vm.evidence(),only_additional_write=dict(offset=4064,bytes=8,value=3),
  family_word4088_initially_zero=True,original_state_length_zero_fill_return_and_owner_initialization_unchanged=True,
  original_whole_owner_observations_still_required=True,numerical_qualification=False)

def unary57_outside_opcode(a,G,opcode):
 need(type(opcode)is int and opcode!=57,"original command outside the added single-opcode path")
 request,output,state=(G.Symbol(x)for x in("request","output","state"));single=[]
 def getr(args):
  need(args[0]==request and args[1]in(0,8,16,24,32,56,64,72,80,88),"all complete single-request reads")
  return opcode if args[1]==32 else G.Symbol("arbitrary-whole-request-word-"+str(args[1]))
 for length in(G.Symbol("all-short-request-lengths",maximum=95),96,G.Symbol("all-long-request-lengths",minimum=97)):
  vm=G.GuardVM(a,inline={"unary57_error_single_request_v1"},readers={"getr":getr});vm.buffer_lengths={request:length}
  need(vm.run("unary57_error_single_request_v1",(request,))==0,"entire actual single-request predicate rejects every other opcode for every buffer extent and all other words")
  single.append(dict(length=repr(length),evidence=vm.evidence()))
 rows=[]
 for ca,ra in itertools.product((G.Symbol("all-command-offsets-below32",maximum=31),32,G.Symbol("all-command-offsets-above32",minimum=33)),(G.Symbol("all-reply-offsets-below32",maximum=31),32,G.Symbol("all-reply-offsets-above32",minimum=33))):
  queries=[]
  def predicate(args):
   need(ca==32 and args==(request,),"only first-record request query at the original opcode address")
   queries.append(args);return 0
  vm=G.GuardVM(a,inline={"unary57_try_command_v1"},delegates={"unary57_error_single_request_v1":predicate})
  need(vm.run("unary57_try_command_v1",(request,output,state,ca,ra))==0,"all complete command/reply address partitions reject without effects")
  need(len(queries)==int(ca==32 and ra==32),"the whole packet predicate runs only at the exact original first-record address")
  rows.append(dict(command_at=repr(ca),reply_at=repr(ra),evidence=vm.evidence()))
 return dict(status="PASS_ENTIRE_UNARY57_PREFIX_OUTSIDE_OPCODE57",opcode=opcode,
  complete_source_sha256={name:sha(a[name])for name in("unary57_try_command_v1","unary57_error_single_request_v1")},
  all_unsigned_command_and_reply_offsets=True,all_native_buffer_extents=True,all_other_packet_words_unconstrained=True,
  exact_first_record_opcode_binding_required=True,single_request_partitions=single,command_reply_partitions=rows,
  new_state_error_output_or_allocation_effects=False,numerical_qualification=False)
