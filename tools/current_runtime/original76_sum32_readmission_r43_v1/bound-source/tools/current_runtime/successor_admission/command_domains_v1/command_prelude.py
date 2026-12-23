"""Complete current command prelude and explicit additional reserved metadata writes."""
import itertools,json,hashlib,re
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,m):
 if not ok:raise ValueError("joint-v6 command prelude: "+m)
def prove(a,h,G,C,D):
 refusal=D.complex_refusal_original_domain(a,h,G,C)
 need(refusal["status"]=="PASS_COMPLETE_ORIGINAL_NONCOMPLEX_REFUSAL_DOMAIN","complete actual refusal helper with explicit packet exclusion")
 need(a["memory_fill"]==h["memory_fill"]and a["putw"]==h["putw"],"entire original memory-store primitives")
 state=G.Symbol("complete-original-state");object_rows=[]
 for offset in(3640,4016):
  vm=G.GuardVM(a,inline=set(a))
  need(vm.run("object_address",(state,offset))==offset,"these complete original untagged header addresses are exact identities")
  object_rows.append(dict(offset=offset,evidence=vm.evidence()))
 raw=a["command"];first=raw.split(b"\n",1)[0]
 need(first.endswith(b" entry(saved_failure_dispatch)")and b"block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)\n"in raw,"complete current prelude and original six-argument continuation")
 newfirst=first.replace(b" entry(saved_failure_dispatch)",b" entry(start)")
 normalized=newfirst+b"\n"+raw.split(b"\n",1)[1]
 need(normalized.replace(newfirst,first,1)==raw,"entire source inverse changes only the explicit continuation entry label")
 rows=[];witnesses={}
 for opcode,dtype,live,error in itertools.product([x for x in range(115)if x!=3],range(4),(False,True),(0,9)):
  if opcode==2:words=[G.Symbol("all-original-binary-kinds-below257",maximum=256),G.Symbol("all-original-binary-kinds-above260",minimum=261)]
  else:words=[G.Symbol("all-original-first-words")]
  for word in words:
   request,output,state,record,at,floor=(G.Symbol(x)for x in("request","output","state","record","at","floor"));node=G.Symbol("node",minimum=1,maximum=65535);pointer=G.Symbol("descriptor")
   arguments=(request,output,state,record,at,floor);writes=[]
   def getr(args):
    need(args[0]==request and isinstance(args[1],G.Symbol)and args[1].name==record.name,"only the exact original record")
    return opcode if args[1].offset==0 else word if args[1].offset==8 else G.Symbol("original-record-word"+str(args[1].offset))
   def getw(args):
    need(args[0]==state,"same owner")
    if args[1]==0:return error
    if args[1]==4088:return 0
    need(isinstance(args[1],G.Symbol)and args[1].name==pointer.name,"only actual original selected descriptor")
    if args[1].offset==576:return dtype
    if args[1].offset==0:return G.Symbol("all-original-ranks",maximum=4)
    return G.Symbol("arbitrary-original-descriptor-"+str(args[1].offset))
   def dptr(args):need(args==(state,node),"same actual selected original node");return pointer
   def peek(args):need(args[0]==state,"same original read-only lookup");return node if live else 0
   def refuse(args):need(args==(request,output,state,record,at),"exact already-proved complex-refusal arguments");return 0
   def fill(args):need(args==(state,3640,152,0),"only the entire explicit gradient layout metadata reset");writes.append(["memory_fill",3640,152,0]);return 0
   def putw(args):need(args==(state,4016,0),"only the explicit saved-failure metadata word reset");writes.append(["putw",4016,8,0]);return 0
   delegates={"scalar_peek_public":peek,"rankn_previous_scalar_peek_public":peek,"complex_command_refusal_v1":refuse,"memory_fill":fill,"putw":putw}
   readers={"getr":getr,"getw":getw,"dptr":dptr}
   vm=G.GuardVM(a,inline=set(a)-set(delegates)-set(readers),delegates=delegates,readers=readers);vm.terminal_blocks={("command","start")}
   try:got=vm.run("command",arguments)
   except BaseException as e:raise ValueError(json.dumps(dict(opcode=opcode,dtype=dtype,live=live,error=str(e),first_word=repr(word),path=vm.path[-16:])))from e
   need(got==("unchanged-source-block-boundary","command","start",arguments),"the complete new prelude reaches the unchanged old dispatch arguments")
   expected=[["memory_fill",3640,152,0],["putw",4016,8,0]]if opcode in(57,58)else[]
   need(writes==expected,"all actual added state effects are precisely enumerated")
   ev=vm.evidence();key=sha(json.dumps(ev,sort_keys=True,separators=(",",":")).encode());witnesses.setdefault(key,ev)
   rows.append(dict(opcode=opcode,dtype=dtype,live=live,error=error,first_word=repr(word),added_writes=writes,evidence_sha256=key))
 return normalized,dict(status="PASS_COMPLETE_ACTUAL_COMMAND_PRELUDE_WITH_EXPLICIT_RESERVED_LOG_RESETS",actual_body_sha256=sha(raw),continuation_body_sha256=sha(normalized),complete_forward_inverse_exact=True,original_continuation_entry="start",actual_entry="saved_failure_dispatch",cases=len(rows),rows=rows,complete_evidence=witnesses,complex_refusal=refusal,original_memory_primitive_sha256={name:sha(a[name])for name in("memory_fill","putw","object_address")},actual_header_address_identity=object_rows,added_written_header_ranges=[[3640,3792],[4016,4024]],additional_write_trigger_opcodes=[57,58],original_owner_full_numeric_checks_required=True,original_raw_request_exclusion_required=dict(opcode=2,first_word_interval=[257,260]),claims_added_writes_equal_original_state=False,numerical_qualification=False)
